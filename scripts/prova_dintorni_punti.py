"""Prova (16/12/2026, chat Dinners): i sigilli «Nei dintorni» della pagina di un luogo e i punti da cui partono.
- «Dove mangiare» (Dinners) entro 2 km (Stefano 15/12 21:40: «riduci a 2 km»), «Cosa vedere» (Places) resta a 3 km;
  la scritta sotto il sigillo dice gli stessi km del link.
- Il centro di Trieste è a Trieste: prima «Trieste, città metropolitana di Trieste» rispondeva col quartiere Trieste di Roma.
- Un punto di un giro di prima fuori dal comune non si tiene più («Chiesa del Carmine Alessandria» era in Sicilia).
- I tre punti corretti a mano stanno dentro il loro comune.
Senza rete: usa solo le risposte salvate in dati/coordinate_nominatim.json."""
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
sys.argv = [sys.argv[0], "--senza-rete"]
import coordinate_luoghi as C  # noqa: E402

D = []
html = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()   # il modello di tutte le pagine (pagine_scorri.py)
m = re.search(r'\[\["ddin","https://achdinners\.com/","Dove mangiare",(\d+)\],\["dpla","https://achplaces\.com/","Cosa vedere",(\d+)\]\]', html)
if not m:
    D.append("scorri/index.html: non trovo l'elenco dei due sigilli con i loro km")
elif (m.group(1), m.group(2)) != ("2", "3"):
    D.append(f"km dei sigilli: Dinners {m.group(1)}, Places {m.group(2)} (attesi 2 e 3)")
blocco = html[html.find('[["ddin"'):html.find('[["ddin"') + 900]
for pezzo in ('","+v[3]+","', '"entro "+v[3]+" km"', '" entro "+v[3]+" km da "'):
    if pezzo not in blocco:
        D.append(f"link, scritta o etichetta non usano i km del sigillo: manca {pezzo}")
if re.search(r'entro 3 km|,3,"\+encodeURIComponent', blocco):
    D.append("resta un «3 km» scritto fisso nel blocco dei sigilli")

ts = C.centro("Trieste", "Trieste")
if not ts or C.km(ts, (45.6495, 13.7768)) > 5:
    D.append(f"centro di Trieste: {ts}")
if C.vecchio_buono([37.56884, 13.45506, "luogo"], "Alessandria", "Alessandria"):
    D.append("un vecchio punto in Sicilia viene tenuto per Alessandria")
if not C.vecchio_buono([44.91458, 8.61618, "luogo"], "Alessandria", "Alessandria"):
    D.append("il punto giusto della Chiesa del Carmine viene scartato")

man = json.load(open(os.path.join(RADICE, "dati", "coordinate_manuali.json"), encoding="utf-8"))
for k, prov, giusto in [("Chiesa del Carmine Alessandria|Alessandria", "Alessandria", (44.9146, 8.6162)),
                        ("Teatro di Roma|Roma", "Roma", (41.8956, 12.4759)),    # Teatro Argentina
                        ("Trieste|Trieste", "Trieste", (45.6505, 13.7678))]:
    p = man.get(k)
    if not p or C.km(p, giusto) > 0.3:
        D.append(f"punto a mano di {k}: {p}")
    elif not C.dentro(p, k.split("|")[1], prov):
        D.append(f"punto a mano di {k} fuori dal comune")

for x in D:
    print("FALLITA", x)
print("prova_dintorni_punti:", "riuscita" if not D else f"{len(D)} problemi")
sys.exit(1 if D else 0)
