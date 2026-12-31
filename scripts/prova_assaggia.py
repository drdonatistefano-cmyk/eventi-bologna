"""Prova di scripts/assaggia.py (31/12/2026): conta solo gli eventi futuri, dà le sedi, riconosce i modelli di link."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assaggia as A
h = ('<script type="application/ld+json">[{"@type":"MusicEvent","name":"Serata","startDate":"2027-01-10T22:00","location":{"@type":"Place","name":"Club Uno","address":{"addressLocality":"Voghera"}}},'
     '{"@type":"MusicEvent","name":"Vecchia","startDate":"2025-01-10T22:00","location":{"@type":"Place","name":"Club Due"}}]</script>'
     + "".join(f'<a href="/evento/{i}-serata">x</a>' for i in range(5)) + "<p>10 gennaio 2027</p>")
g = A.giudizio("https://esempio.it/eventi", h, "2026-12-31")
D = []
if g["schema"] != 1: D.append(f"eventi futuri {g['schema']}, atteso 1")
if not g["sedi"] or "Club Uno" not in g["sedi"][0][0]: D.append(f"sedi {g['sedi']}")
if ("/evento/*", 5) not in g["link"]: D.append(f"link {g['link']}")
if g["date"] < 1: D.append("date scritte non contate")
for d in D: print("FALLITA", d)
print(f"prova_assaggia: {len(D)} problemi"); sys.exit(1 if D else 0)
