"""Prova (7/12/2026) di scripts/copertura_comuni.py: per una provincia finta, un teatro con eventi in guida è coperto, un
locale senza eventi né fonte è un buco del suo comune, e ogni comune ISTAT compare anche senza luoghi."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copertura_comuni as K
D = []
cen = {"comuni": ["Alfa", "Beta", "Gamma"], "luoghi": [
    {"nome": "Teatro Verdi", "cat": "teatro", "comune": "Alfa"},
    {"nome": "Club Luna", "cat": "musica", "comune": "Beta", "sito": "https://luna.example"},
    {"nome": "Cinema Odeon", "cat": "cinema", "comune": "Alfa"}]}
import json, builtins
_open = builtins.open
K.os.path.exists = lambda p: True
K.json.load = lambda f: cen if "censimento" in getattr(f, "name", "") else {"pagine": []} if "fonti" in getattr(f, "name", "") else {}
class F:
    def __init__(self, n): self.name = n
builtins.open = lambda p, *a, **k: F(p)
K.dati_guida = lambda s: ([{"luogo": "Teatro Verdi", "citta": "Alfa", "data": "2999-01-01"}], [{"nome": "Odeon", "film": [1]}])
K.fonti_nomi = lambda s: []
try:
    per = K.copertura("zz")
finally:
    builtins.open = _open
if set(per) != {"Alfa", "Beta", "Gamma"}: D.append(f"comuni: {list(per)}")
if per["Alfa"]["coperti"]["teatro"] != 1 or per["Alfa"]["coperti"]["cinema"] != 1: D.append(f"Alfa: {per['Alfa']}")
if per["Beta"]["coperti"]["musica"] != 0 or not per["Beta"]["buchi"] or "Club Luna" not in per["Beta"]["buchi"][0]: D.append(f"Beta: {per['Beta']}")
for x in D: print("FALLITA", x)
print("prova_copertura_comuni:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
