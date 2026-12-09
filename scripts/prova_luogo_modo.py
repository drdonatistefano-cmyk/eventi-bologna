"""Prova (9/12/2026, Stefano: «quando si va su luoghi di Places che hanno eventi compaia regolarmente … fondamentali le
visite guidate»). Il pulsante «Eventi qui» di Places apre https://achevents.com/<città>/?luogo=<nome>&modo=<sezione>:
la pagina deve accettare ogni sezione (s, k, i, m, v, c, p), non solo mostre, spettacoli e club, in tutte le pagine delle
città generate da pagine_scorri.py."""
import glob, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
male = []
for p in ["scorri/index.html"] + sorted(glob.glob(os.path.join(R, "*", "index.html"))) + [os.path.join(R, "index.html")]:
    p = os.path.join(R, p) if not os.path.isabs(p) else p
    t = open(p, encoding="utf-8").read()
    if 'Q.get("luogo")' not in t: continue
    if not re.search(r"\^\[skimvcp\]\$/\.test\(mq", t): male.append(os.path.relpath(p, R))
# l'elenco pubblico delle città accese (dati/citta_pubbliche.json, letto da Places) è uguale a dati/citta_attive.json
import json
sys.path.insert(0, os.path.join(R, "scripts")); import citta_cfg as CC
pub = json.load(open(os.path.join(R, "dati", "citta_pubbliche.json"), encoding="utf-8"))["citta"]
if list(pub) != CC.attive(R) or any(pub[k][1] != CC.TUTTE[k][1] for k in pub):
    male.append("dati/citta_pubbliche.json diverso dalle città accese (rilancia scripts/pagine_scorri.py)")
print("prova_luogo_modo: " + ("riuscita" if not male else "FALLITA: " + ", ".join(male)))
sys.exit(1 if male else 0)
