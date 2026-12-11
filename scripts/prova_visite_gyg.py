"""Prova di scripts/visite_gyg.py: visite guidate di GetYourGuide nella sezione Visite guidate (11/12/2026)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_gyg as VG

D = []
P = [["https://www.getyourguide.com/matera-l1/guided-visit-of-the-sassi-di-matera-t1/", "matera", "1", "guided-visit-of-the-sassi-di-matera", "1"],
     ["https://www.getyourguide.com/matera-l1/matera-homemade-ravioli-italian-cooking-class-t2/", "matera", "1", "matera-homemade-ravioli-italian-cooking-class", "2"],
     ["https://www.getyourguide.com/bologna-l2/forli-walking-tour-historic-center-t3/", "bologna", "2", "forli-walking-tour-historic-center", "3"],
     ["https://www.getyourguide.com/castro-l3/castro-penguins-in-chiloe-tour-t4/", "castro", "3", "castro-penguins-in-chiloe-tour", "4"],
     ["https://www.getyourguide.com/agra-l4/taj-mahal-guided-tour-t5/", "agra", "4", "taj-mahal-guided-tour", "5"],
     ["https://www.getyourguide.com/rome-l5/rome-colosseum-guided-tour-t6/", "rome", "5", "rome-colosseum-guided-tour", "6"]]
d = VG.filtra(P)
if [r[2] for r in d.get("mt", [])] != ["guided-visit-of-the-sassi-di-matera"]: D.append("Matera: deve restare solo la visita guidata, non il corso di cucina")
if [r[1] for r in d.get("fc", [])] != ["Forlì"] or d.get("bo"): D.append("una visita che comincia con Forlì va a Forlì-Cesena, non a Bologna")
if "le" in d: D.append("Castro del Cile finito a Lecce")
if d.get("rm", [[0, ""]])[0][1] != "Roma": D.append("«rome» di GetYourGuide non diventa Roma")
if sum(len(v) for v in d.values()) != 3: D.append(f"visite tenute: {d}")
s = VG.schede("mt", "2026-12-11", d)
if not s or s[0]["fino"] != "2027-02-09" or "partner_id=Y9VWGXI" not in s[0]["biglietti"] or s[0]["genere"] != "Visite guidate":
    D.append(f"scheda sbagliata: {s[:1]}")
print("\n".join(D) or "prova_visite_gyg: riuscita"); sys.exit(1 if D else 0)
