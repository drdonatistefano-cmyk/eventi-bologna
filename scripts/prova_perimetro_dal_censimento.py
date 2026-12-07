"""Prova (8/12/2026) di scripts/perimetro_dal_censimento.py: con il censimento la zona del solo capoluogo diventa capoluogo +
«Provincia» con gli altri comuni; le zone fatte a mano (più di due) non si toccano."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perimetro_dal_censimento as P
D = []
t = tempfile.mkdtemp(); os.makedirs(os.path.join(t, "dati", "censimento_luoghi"))
json.dump({"comuni": ["Alfa", "Beta", "Gamma"]}, open(os.path.join(t, "dati", "censimento_luoghi", "zz.json"), "w"))
json.dump({"comuni": ["Uno", "Due", "Tre"]}, open(os.path.join(t, "dati", "censimento_luoghi", "yy.json"), "w"))
P.R = t
cfg = ('    "zz": {\n        "cartella": "zz", "nome": "Alfa", "minimo": 5,\n        "zone": {\n            "Alfa": ["Alfa"],\n        },\n    },\n'
       '    "yy": {\n        "cartella": "yy", "nome": "Uno", "minimo": 5,\n        "zone": {\n            "A": ["Uno"],\n            "B": ["Due"],\n            "C": ["Tre"],\n        },\n    },\n')
n, msg = P.aggiorna("zz", cfg)
if '"Provincia": ["Beta", "Gamma"]' not in n or '"Alfa": ["Alfa"]' not in n: D.append(f"zone nuove: {msg}")
n2, msg2 = P.aggiorna("yy", n)
if n2 != n: D.append("zone fatte a mano toccate")
for x in D: print("FALLITA", x)
print("prova_perimetro_dal_censimento:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
