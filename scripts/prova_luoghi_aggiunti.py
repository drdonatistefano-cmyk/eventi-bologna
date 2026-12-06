"""Prova (6/12/2026): dati/luoghi_aggiunti.json si legge, ogni luogo ha nome, comune della provincia e categoria del
censimento, i siti sono https; censimento_luoghi.aggiunti() li porta dentro con la fonte «a mano»."""
import json, os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import censimento_luoghi as C  # noqa: E402
import citta_cfg as CC  # noqa: E402
D = []
d = json.load(open(os.path.join(RADICE, "dati", "luoghi_aggiunti.json"), encoding="utf-8"))
cat_ok = set(C.CATEGORIE.values()) | {"cinema"}
for sigla, lista in d.items():
    if sigla.startswith("_"): continue
    if sigla not in CC.TUTTE: D.append(f"sigla sconosciuta {sigla}"); continue
    comuni = {c.lower() for c in CC.comuni(sigla)} if sigla in CC.CITTA else None
    for x in lista:
        if not x.get("nome") or x.get("cat") not in cat_ok: D.append(f"{sigla}: voce incompleta {x}")
        if comuni is not None and x.get("comune", "").lower() not in comuni: D.append(f"{sigla}: comune fuori provincia {x.get('comune')}")
        if x.get("sito") and not x["sito"].startswith("https://"): D.append(f"{sigla}: sito non https {x['sito']}")
    g = C.aggiunti(sigla)
    if len(g) != len(lista) or any(v["fonti"] != ["a mano"] for v in g): D.append(f"{sigla}: aggiunti() non li porta tutti")
if D:
    print("prova_luoghi_aggiunti: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_luoghi_aggiunti: riuscita")
