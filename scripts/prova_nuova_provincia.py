"""Prova (6/12/2026): «provincia nuova chiavi in mano» (scripts/nuova_provincia.py). Su una copia del repository prepara una
provincia finta (Reggio Emilia, sigla re) da un censimento finto, la accende con 6 eventi e controlla che
scripts/controlla_citta.py non dia errori: vuol dire che tutti i file che servono (perimetro, testi, salva.sh, flussi,
cartella, impronte, pagina) sono stati scritti. Controlla anche che i flussi restino YAML validi, che le sale del cinema
del censimento entrino (solo quelle con film), e che rifarlo una seconda volta non cambi niente."""
import json, os, shutil, subprocess, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIFETTI = []
CEN = {"sigla": "re", "nome": "Reggio Emilia", "data": "2026-12-06",
       "comuni": ["Reggio nell'Emilia", "Scandiano", "Correggio", "Guastalla"],
       "luoghi": [{"nome": "Cinema Al Corso", "cat": "cinema", "comune": "Reggio nell'Emilia", "fonti": ["mymovies"],
                   "mymovies": "https://www.mymovies.it/cinema/reggioemilia/reggioemilia/1/", "film_oggi": 4},
                  {"nome": "Cinema chiuso", "cat": "cinema", "comune": "Guastalla", "fonti": ["mymovies"], "mymovies": "https://x/2/", "film_oggi": 0},
                  {"nome": "Teatro Valli", "cat": "teatro", "comune": "Reggio nell'Emilia", "fonti": ["osm"], "sito": "https://www.iteatri.re.it"}]}


def gira(rad, *a):
    return subprocess.run([sys.executable, *a], cwd=rad, capture_output=True, text=True)


def main():
    tmp = tempfile.mkdtemp()
    rad = os.path.join(tmp, "r")
    shutil.copytree(RADICE, rad, ignore=shutil.ignore_patterns(".git", "evento", "__pycache__", "lib", "app"))
    try:
        os.makedirs(os.path.join(rad, "dati", "censimento_luoghi"), exist_ok=True)
        json.dump(CEN, open(os.path.join(rad, "dati", "censimento_luoghi", "re.json"), "w"))
        r = gira(rad, "scripts/nuova_provincia.py", "re", "Reggio Emilia", "--cartella", "reggio-emilia", "--capoluogo", "Reggio nell'Emilia")
        if r.returncode:
            DIFETTI.append("nuova_provincia.py è fallito: " + r.stderr[-300:])
            return
        sale = json.load(open(os.path.join(rad, "reggio-emilia", "dati", "cinema.json")))["sale"]
        if [s["nome"] for s in sale] != ["Cinema Al Corso"]:
            DIFETTI.append(f"sale del cinema dal censimento sbagliate: {[s['nome'] for s in sale]}")
        cfg = open(os.path.join(rad, "scripts", "citta_cfg.py")).read()
        if '"re": {' not in cfg or "Scandiano" not in cfg:
            DIFETTI.append("citta_cfg.py: manca il perimetro della provincia nuova")
        try:
            import yaml
            for f in os.listdir(os.path.join(rad, ".github", "workflows")):
                yaml.safe_load(open(os.path.join(rad, ".github", "workflows", f)))
        except ImportError:
            pass
        except Exception as e:
            DIFETTI.append(f"un flusso non è più YAML valido: {e}")
        # 6/12/2026: due province nuove di fila (la seconda non trovava più la fine di CITTA in citta.py: «},}»)
        json.dump(dict(CEN, sigla="zz", nome="Zeta"), open(os.path.join(rad, "dati", "censimento_luoghi", "zz.json"), "w"))
        r2 = gira(rad, "scripts/nuova_provincia.py", "zz", "Zeta", "--cartella", "zeta", "--capoluogo", "Zeta")
        r3 = gira(rad, "-c", "import sys;sys.path.insert(0,'scripts');import citta;print(sorted(citta.CITTA))")
        if r2.returncode or "zeta" not in r3.stdout or "reggio-emilia" not in r3.stdout:
            DIFETTI.append("seconda provincia di fila: " + (r2.stderr or r3.stderr or r3.stdout)[-300:])
        prima = {f: open(os.path.join(rad, f)).read() for f in ("scripts/citta_cfg.py", ".github/workflows/cinema.yml", "scripts/salva.sh")}
        gira(rad, "scripts/nuova_provincia.py", "re", "Reggio Emilia", "--cartella", "reggio-emilia", "--capoluogo", "Reggio nell'Emilia")
        for f, t in prima.items():
            if open(os.path.join(rad, f)).read() != t:
                DIFETTI.append(f"rifarlo una seconda volta cambia {f} (doppioni)")
        p = os.path.join(rad, "dati", "citta_attive.json")
        d = json.load(open(p)); d["attive"].append("re"); json.dump(d, open(p, "w"))
        ev = [{"id": "e%03d" % i, "data": "2099-12-10", "fino": "2099-12-10", "ora": "21:00", "artista": f"x{i}", "luogo": "Teatro Valli",
               "citta": "Reggio nell'Emilia", "genere": "Teatro"} for i in range(6)]
        open(os.path.join(rad, "reggio-emilia", "eventi.js"), "w").write("window.EVENTI_DATA=" + json.dumps({"aggiornato": "x", "eventi": ev}) + ";\n")
        gira(rad, "scripts/versioni.py"); gira(rad, "scripts/pagine_scorri.py")
        r = gira(rad, "scripts/controlla_citta.py")
        err = [x for x in r.stdout.splitlines() if x.startswith("ERRORE")]
        if err or r.returncode:
            DIFETTI.append("controlla_citta.py con la provincia nuova accesa: " + "; ".join(err)[:400])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
    if DIFETTI:
        print("prova_nuova_provincia: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print("prova_nuova_provincia: riuscita (provincia finta preparata, accesa, zero errori di controlla_citta)")
