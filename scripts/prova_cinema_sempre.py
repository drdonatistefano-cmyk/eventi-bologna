#!/usr/bin/env python3
"""Prova: il Cinema resta aggiornato (20/12/2026, Stefano: «a Bologna domani solo 3 film? … verifica tutta Italia e cambia
la regola in modo che sia sempre aggiornato»).
  1. un giro della sera non cancella le proiezioni di oggi lette la mattina (cinema_auto.unisci_oggi);
  2. i giorni passati non restano nei dati (cinema.py);
  3. la riserva rilancia dalle 6 e guarda tutte le province, senza giri a vuoto per quelle piccole;
  4. la pagina dice perché per domani ci sono poche sale (i siti pubblicano gli orari la mattina stessa)."""
import datetime, json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts")); sys.argv = sys.argv[:1]
import cinema_auto as C
err = []
oggi = datetime.date(2026, 12, 20)
vec = [{"nome": "A", "film": [{"titolo": "Dune", "orari": ["16:00", "21:00"], "giorni": {"2026-12-20": ["16:00", "21:00"], "2026-12-19": ["18:00"]}},
                              {"titolo": "Già iniziato", "orari": ["15:00"], "giorni": {"2026-12-20": ["15:00"]}}]}]
new = [{"nome": "A", "film": [{"titolo": "Dune", "orari": ["21:00"], "giorni": {"2026-12-20": ["21:00"], "2026-12-21": ["18:00"]}}]}]
C.unisci_oggi(vec, new, oggi)
f = {x["titolo"]: x for x in new[0]["film"]}
if f["Dune"]["giorni"] != {"2026-12-20": ["16:00", "21:00"], "2026-12-21": ["18:00"]}: err.append(f"unione Dune: {f['Dune']['giorni']}")
if "Già iniziato" not in f or f["Già iniziato"]["orari"] != ["15:00"]: err.append("il film del pomeriggio è sparito col giro della sera")
# 2. cinema.py toglie i giorni passati
ieri = (datetime.date.today() - datetime.timedelta(days=3)).isoformat(); oggi_v = datetime.date.today().isoformat()
d = {"aggiornato": oggi_v, "giorno_orari": oggi_v, "sale": [{"id": "c1", "nome": "S", "citta": "X", "tipo": "Multisala", "fonte": "https://a.it",
     "film": [{"titolo": "T", "orari": ["20:00"], "giorni": {ieri: ["20:00"], oggi_v: ["20:00"]}}]}]}
with tempfile.TemporaryDirectory() as t:
    a, b = os.path.join(t, "c.json"), os.path.join(t, "c.js")
    json.dump(d, open(a, "w")); subprocess.run([sys.executable, os.path.join(R, "scripts", "cinema.py"), a, b], capture_output=True)
    o = open(b).read()
    if ieri in o: err.append("cinema.py ha lasciato un giorno passato")
# 3. riserva
r = open(os.path.join(R, ".github", "workflows", "riserva.yml")).read()
for k in ("ora.hour >= 6", '/*/dati/cinema_stato.json', "c in grandi"):
    if k not in r: err.append(f"riserva.yml: manca «{k}»")
# 4. la pagina
p = open(os.path.join(R, "scorri", "index.html")).read()
if "AVVISO_C" not in p or "rangoQuando(stato.quando)[0]>oggi" not in p: err.append("scorri/index.html: manca l'avviso per gli orari di domani")
if err:
    print(f"PROVA CINEMA SEMPRE: {len(err)} errori"); [print("  " + e) for e in err]; sys.exit(1)
print("PROVA CINEMA SEMPRE: tutto ok")
