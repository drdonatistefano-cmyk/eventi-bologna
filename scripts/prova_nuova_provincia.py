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
    sys.path.insert(0, os.path.join(RADICE, "scripts"))
    import nuova_provincia as N
    r = N.duplica_token("for f in a firenze/x.js firenze/y.js; do", "firenze", "rimini", "fi", "rn")
    if r != "for f in a firenze/x.js rimini/x.js firenze/y.js rimini/y.js; do":
        DIFETTI.append(f"duplica_token con il punto e virgola: {r}")
    tmp = tempfile.mkdtemp()
    rad = os.path.join(tmp, "r")
    shutil.copytree(RADICE, rad, ignore=shutil.ignore_patterns(".git", "evento", "__pycache__", "lib", "app"))
    try:
        os.makedirs(os.path.join(rad, "dati", "censimento_luoghi"), exist_ok=True)
        json.dump(CEN, open(os.path.join(rad, "dati", "censimento_luoghi", "qq.json"), "w"))
        r = gira(rad, "scripts/nuova_provincia.py", "qq", "Quarta Prova", "--cartella", "quarta-prova", "--capoluogo", "Reggio nell'Emilia")
        if r.returncode:
            DIFETTI.append("nuova_provincia.py è fallito: " + r.stderr[-300:])
            return
        sale = json.load(open(os.path.join(rad, "quarta-prova", "dati", "cinema.json")))["sale"]
        if [s["nome"] for s in sale] != ["Cinema Al Corso"]:
            DIFETTI.append(f"sale del cinema dal censimento sbagliate: {[s['nome'] for s in sale]}")
        cfg = open(os.path.join(rad, "scripts", "citta_cfg.py")).read()
        if '"qq": {' not in cfg or "Scandiano" not in cfg:
            DIFETTI.append("citta_cfg.py: manca il perimetro della provincia nuova")
        try:
            import yaml
            for f in os.listdir(os.path.join(rad, ".github", "workflows")):
                yaml.safe_load(open(os.path.join(rad, ".github", "workflows", f)))
        except ImportError:
            pass
        except Exception as e:
            DIFETTI.append(f"un flusso non è più YAML valido: {e}")
        # 13/12/2026: il passo del cinema della provincia nuova deve girare anche da solo (inputs.solo == 'qq', non 'fi')
        cin = open(os.path.join(rad, ".github", "workflows", "cinema.yml")).read()
        if "--citta qq" in cin and "inputs.solo == 'qq'" not in cin:
            DIFETTI.append("cinema.yml: il passo della provincia nuova ha ancora il filtro «solo» della città modello")
        # 6/12/2026: due province nuove di fila (la seconda non trovava più la fine di CITTA in citta.py: «},}»)
        json.dump(dict(CEN, sigla="zz", nome="Zeta"), open(os.path.join(rad, "dati", "censimento_luoghi", "zz.json"), "w"))
        r2 = gira(rad, "scripts/nuova_provincia.py", "zz", "Zeta", "--cartella", "zeta", "--capoluogo", "Zeta")
        r3 = gira(rad, "-c", "import sys;sys.path.insert(0,'scripts');import citta;print(sorted(citta.CITTA))")
        if r2.returncode or "zeta" not in r3.stdout or "quarta-prova" not in r3.stdout:
            DIFETTI.append("seconda provincia di fila: " + (r2.stderr or r3.stderr or r3.stdout)[-300:])
        sx = gira(rad, "scripts/prova_sintassi_flussi.py")
        if sx.returncode:
            DIFETTI.append("dopo due province nuove i flussi o salva.sh non sono più bash valido: " + sx.stdout[-400:])
        prima = {f: open(os.path.join(rad, f)).read() for f in ("scripts/citta_cfg.py", ".github/workflows/cinema.yml", "scripts/salva.sh")}
        gira(rad, "scripts/nuova_provincia.py", "qq", "Quarta Prova", "--cartella", "quarta-prova", "--capoluogo", "Reggio nell'Emilia")
        for f, t in prima.items():
            if open(os.path.join(rad, f)).read() != t:
                DIFETTI.append(f"rifarlo una seconda volta cambia {f} (doppioni)")
        p = os.path.join(rad, "dati", "citta_attive.json")
        d = json.load(open(p)); d["attive"].append("qq"); json.dump(d, open(p, "w"))
        ev = [{"id": "e%03d" % i, "data": "2099-12-10", "fino": "2099-12-10", "ora": "21:00", "artista": f"x{i}", "luogo": "Teatro Valli",
               "citta": "Reggio nell'Emilia", "genere": "Teatro"} for i in range(6)]
        open(os.path.join(rad, "quarta-prova", "eventi.js"), "w").write("window.EVENTI_DATA=" + json.dumps({"aggiornato": "x", "eventi": ev}) + ";\n")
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
