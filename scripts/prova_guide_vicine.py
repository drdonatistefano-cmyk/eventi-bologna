"""Prova di guide_vicine.py (link di Events verso Places e Dinners, comune per comune).
uso: python3 scripts/prova_guide_vicine.py
Con mappe del sito finte, in una copia della cartella: una città nuova su Dinners fa nascere il suo link; rilanciato senza
novità il file non cambia; mappe troppo corte → non scrive niente ed esce con 1; a parità di nome vince la provincia di Events."""
import json, os, shutil, subprocess, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = []


def sitemap(base, parte, nomi):
    return "<urlset>" + "".join(f"<url><loc>{base}/{parte}/{n}/</loc></url>" for n in nomi) + "</urlset>"


def main():
    # 9/12/2026: tutte le città di citta_cfg.TUTTE (Roma, Napoli, Palermo…), non un elenco scritto a mano con le prime 7
    sys.path.insert(0, os.path.join(RADICE, "scripts"))
    import citta_cfg, guide_vicine
    ok.append(("tutte le città di Events hanno i link verso Places e Dinners",
               set(guide_vicine.CARTELLE) == {c for _n, c in citta_cfg.TUTTE.values()}))
    d = tempfile.mkdtemp()
    for x in ["scripts", "dati"] + [c for _n, c in citta_cfg.TUTTE.values() if c]:
        if os.path.isdir(os.path.join(RADICE, x)):
            shutil.copytree(os.path.join(RADICE, x), os.path.join(d, x), ignore=shutil.ignore_patterns("*.html", "__pycache__"))
    for f in ("eventi.js", "serate.js", "incontri.js", "mostre.js", "sport.js", "cinema.js", "index.html"):
        if os.path.isfile(os.path.join(RADICE, f)):
            shutil.copy(os.path.join(RADICE, f), d)
    pl = [f"comune-{i}-xx" for i in range(1200)] + ["bologna-bo", "milano-mi", "firenze-fi", "ferrara-fe", "ravenna-ra",
                                                   "modena-mo", "forli-fc", "cesena-fc", "valverde-ct", "valverde-pv"]
    di = [f"citta-{i}-yy" for i in range(150)] + ["bologna-bo", "milano-mi"]
    P, D = os.path.join(d, "p.xml"), os.path.join(d, "d.xml")
    open(P, "w").write(sitemap("https://achplaces.com", "comune", pl))
    open(D, "w").write(sitemap("https://achdinners.com", "citta", di))
    cmd = [sys.executable, os.path.join(d, "scripts", "guide_vicine.py"), "--places", P, "--dinners", D, "--dinners-comuni", "nessuno"]
    run = lambda: subprocess.run(cmd, capture_output=True, text=True)
    dest = os.path.join(d, "scorri", "guide_vicine.json")
    r = run()
    j = json.load(open(dest))["comuni"]
    ok.append(("prima volta: Bologna con Places e Dinners", j.get("Bologna") == {"p": "https://achplaces.com/#bologna-bo", "d": "https://achdinners.com/",
                                                                                "s": "https://achdishes.com/#provincia-bo"}))
    ok.append(("Firenze senza pagina Dinners: solo Places", j.get("Firenze") == {"p": "https://achplaces.com/#firenze-fi", "s": "https://achdishes.com/#provincia-fi"}))
    # 10/12/2026: Ach's Dishes per ogni comune delle province di Events, anche senza pagina su Places e Dinners
    ok.append(("Dishes: Padova apre la provincia di Padova", j.get("Padova", {}).get("s") == "https://achdishes.com/#provincia-pd"))
    m1 = os.path.getmtime(dest)
    t1 = open(dest).read()
    r = run()
    ok.append(("rilanciato senza novità: file uguale", open(dest).read() == t1 and "niente di nuovo" in r.stdout))
    open(D, "w").write(sitemap("https://achdinners.com", "citta", di + ["firenze-fi"]))
    r = run()
    j = json.load(open(dest))["comuni"]
    ok.append(("Dinners aggiunge Firenze: il link nasce", j["Firenze"].get("d") == "https://achdinners.com/" and "Firenze" in r.stdout))
    open(D, "w").write(sitemap("https://achdinners.com", "citta", ["solo-xx"]))
    t2 = open(dest).read()
    r = run()
    ok.append(("mappa troppo corta: esce con 1 e non scrive", r.returncode == 1 and open(dest).read() == t2))
    open(D, "w").write(sitemap("https://achdinners.com", "citta", di + ["firenze-fi"]))
    r = subprocess.run(cmd + ["--se-serve"], capture_output=True, text=True)
    ok.append(("--se-serve senza comuni nuovi: si ferma senza rete", r.returncode == 0 and "niente da fare" in r.stdout))
    j = json.load(open(dest))
    j["visti"] = [v for v in j["visti"] if v != "Bologna"]
    json.dump(j, open(dest, "w"))
    r = subprocess.run(cmd + ["--se-serve"], capture_output=True, text=True)
    ok.append(("--se-serve con un comune nuovo: rilegge le mappe", "comuni nuovi" in r.stdout and "Bologna" in json.load(open(dest))["visti"]))
    # 13/12/2026: con comuni.json di Dinners «Dove mangiare» va a #<comune>-<pv> in ogni comune con locali, anche senza
    # pagina /citta/; i nomi diversi (Reggio Emilia / reggio-nell-emilia) si trovano; senza locali nessun link
    CJ = os.path.join(d, "comuni.json")
    json.dump({"comuni": [f"paese-{i}-zz" for i in range(1100)] + ["firenze-fi", "reggio-nell-emilia-re", "bologna-bo"]}, open(CJ, "w"))
    j0 = json.load(open(dest)); j0["visti"] = []; json.dump(j0, open(dest, "w"))
    cmd2 = cmd[:-1] + [CJ]
    r = subprocess.run(cmd2, capture_output=True, text=True)
    j = json.load(open(dest))["comuni"]
    ok.append(("comuni.json: Firenze ha «Dove mangiare» con #firenze-fi", j.get("Firenze", {}).get("d") == "https://achdinners.com/#firenze-fi"))
    ok.append(("comuni.json: Milano senza locali nell'elenco: niente link a Dinners", "d" not in j.get("Milano", {"d": 1})))
    ok.append(("comuni.json: le fonti dicono l'elenco usato", json.load(open(dest))["fonti"]["dinners"] == CJ))
    open(CJ, "w").write('{"comuni": ["corto-xx"]}')
    r = subprocess.run(cmd2, capture_output=True, text=True)
    ok.append(("comuni.json troppo corto: si torna alle pagine /citta/, dicendolo", "troppo corto" in r.stdout))
    sys.path.insert(0, os.path.join(RADICE, "scripts"))
    import guide_vicine as G
    ok.append(("nomi uguali: Reggio Emilia prova anche reggio-nell-emilia", G.nomi_uguali("Reggio Emilia") == ["reggio-emilia", "reggio-nell-emilia"]))
    ok.append(("nomi uguali: un nome qualsiasi resta solo", G.nomi_uguali("Imola") == ["imola"]))
    pag = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
    ok.append(("la pagina usa l'indirizzo di Dinners dell'elenco", 'g.d&&g.d.indexOf("#")>0?g.d:' in pag))
    ok.append(("stesso nome in due province: vince quella di Events", G.scegli({"ct": "a", "fc": "b"}) == "b"))
    ok.append(("stesso nome fuori da Events: nessun link (non si tira a indovinare)", G.scegli({"zy": "a", "zz": "b"}) == ""))  # sigle inesistenti: dal 13/12 Pavia (pv) è in Events
    shutil.rmtree(d, ignore_errors=True)
    for n, v in ok:
        print(("ok   " if v else "NO   ") + n)
    print("prova_guide_vicine:", "riuscita" if all(v for _, v in ok) else "fallita")
    return 0 if all(v for _, v in ok) else 1


if __name__ == "__main__":
    sys.exit(main())
