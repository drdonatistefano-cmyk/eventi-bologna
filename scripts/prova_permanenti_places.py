"""Prova (15/12/2026) di permanenti_places.raccogli: per provincia, senza doppioni, senza quelle chiuse."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import permanenti_places as PP  # noqa: E402
a = {"titolo": "Vicinati", "sede": "Ex Ospedale San Rocco", "comune": "Matera", "inizio": "2025-01-01", "fine": "2030-12-31", "fonte": "x"}
r = PP.raccogli({"mt": {"permanenti": [a, dict(a), dict(a, titolo="Chiusa", fine="2026-01-01")]}, "bo": {"aggiunti": []}}, "2026-12-15")
assert r == {"mt": [a]}, r
import regole_auto as _RA
assert not _RA.permanente("2025-05-21", "2026-12-20", "2026-12-15")   # lunga ma chiude fra 5 giorni: resta in Events
assert _RA.permanente("2013-12-03", "2030-12-31", "2026-12-15")       # allestimento stabile: a Places
print("prova_permanenti_places: riuscita")
