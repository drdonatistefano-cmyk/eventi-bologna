"""Prova (8/12/2026): le mostre del Tacco di Bacco entrano nella lettura automatica (tacco_mostre in scripts/eventi_auto.py,
chiamata tra le fonti) per le città che hanno il Tacco, e le province nuove hanno le categorie vita notturna, jazz, cabaret,
danza e musical in dati/locali_sito.json."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
D = []
if "def tacco_mostre" not in src: D.append("tacco_mostre mancante")
m = re.search(r"^for f in \(([^)]*)\):", src, re.M)
if not m or "tacco_mostre" not in m.group(1): D.append("tacco_mostre non chiamata tra le fonti")
if "/mostre/" not in src: D.append("indirizzo della categoria mostre mancante")
L = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
for s, slug in {"rm": "roma", "ve": "venezia", "ge": "genova", "ba": "bari", "le": "lecce", "na": "napoli", "pa": "palermo", "vr": "verona"}.items():
    u = set()   # 14/12/2026: «url» può essere anche un elenco di pagine (Zero – agenda)
    for e in L.get(s, []): u.update(e["url"] if isinstance(e["url"], list) else [e["url"]])
    for cat in ("nightlife", "jazz", "cabaret", "danza", "musical"):
        if f"https://iltaccodibacco.it/{slug}/{cat}/" not in u: D.append(f"{s}: manca {cat}")
for x in D: print("FALLITA", x)
print("prova_tacco_mostre:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
