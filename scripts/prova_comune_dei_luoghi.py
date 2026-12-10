"""Prova (10/12/2026): dati/comune_dei_luoghi.json vale in scripts/aggiorna.py: un luogo «fuori» provincia si toglie, un luogo
col comune giusto si sposta in quel comune; il file si legge e i comuni sono della provincia."""
import json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as C
D = []
d = json.load(open(os.path.join(R, "dati", "comune_dei_luoghi.json"), encoding="utf-8"))
for s, v in d.items():
    if s.startswith("_"): continue
    for l, c in v.get("comune", {}).items():
        if s in C.CITTA and c not in C.comuni(s): D.append(f"{s}: {l} → {c} non è un comune della provincia")
ev = [{"id": "e1", "artista": "Concerto uno", "data": "2099-01-10", "ora": "21:00", "luogo": "New Age Club", "citta": "Venezia",
       "genere": "Rock", "tipo": "Concerto", "descrizione": "Un concerto.", "fonte": "https://x.it/1"},
      {"id": "e2", "artista": "Concerto due", "data": "2099-01-11", "ora": "21:00", "luogo": "Teatro Goldoni", "citta": "Venezia",
       "genere": "Rock", "tipo": "Concerto", "descrizione": "Un concerto.", "fonte": "https://x.it/2"}]
evb = [{"id": "e1", "artista": "Notte", "data": "2099-01-10", "ora": "23:00", "luogo": "LALUNA I Quellenhof", "citta": "Bolzano",
        "genere": "Serate e club", "tipo": "Serata", "descrizione": "Una serata.", "fonte": "https://x.it/3"}]
with tempfile.TemporaryDirectory() as t:
    for sig, lista in (("ve", ev), ("bz", evb)):
        src, out = os.path.join(t, sig + ".json"), os.path.join(t, sig + ".js")
        json.dump(lista, open(src, "w"))
        r = subprocess.run([sys.executable, os.path.join(R, "scripts", "aggiorna.py"), src, "--citta", sig, "--out", out, "--oggi", "2098-12-01"],
                           cwd=t, capture_output=True, text=True)
        if not os.path.exists(out): D.append(f"{sig}: niente scritto: {r.stdout[-300:]}"); continue
        x = open(out).read()
        if sig == "ve" and ("New Age Club" in x or "Teatro Goldoni" not in x): D.append("ve: New Age Club (Roncade, Treviso) non tolto o Goldoni perso")
        if sig == "bz" and '"citta":"San Martino in Passiria"' not in x: D.append("bz: Quellenhof non spostato a San Martino in Passiria")
if D:
    print("prova_comune_dei_luoghi: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_comune_dei_luoghi: riuscita")
