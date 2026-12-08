"""Prova (8/12/2026): ogni provincia di scripts/citta_cfg.py ha le fonti standard (Tacco di Bacco in 8 categorie, Xceed)
in dati/locali_sito.json, salvo le eccezioni in dati/fonti_standard.json; nuova_provincia.py le aggiunge da sola."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fonti_standard as FS
D = []
L = json.load(open(FS.LOC, encoding="utf-8")); cfg = json.load(open(FS.STD, encoding="utf-8"))
for s in FS.CC.TUTTE:
    m = FS.mancanti(s, L, cfg)
    if m: D.append(f"{s}: mancano {', '.join(e['nome'] for e in m)} (python3 scripts/fonti_standard.py {s})")
if FS.slug("pa", "tacco", {}) != "palermo" or FS.slug("fc", "tacco", cfg) != "cesena": D.append("slug sbagliato")
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nuova_provincia.py"), encoding="utf-8").read()
if "fonti_standard" not in src: D.append("nuova_provincia.py non aggiunge le fonti standard")
for x in D[:12]: print("FALLITA", x)
print("prova_fonti_standard:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
