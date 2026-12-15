"""Prova (15/12/2026) della memoria delle schede di Artribune (artribune_recenti.aggiorna), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import artribune_recenti as AR  # noqa: E402
letti = []
def leggi(l):
    letti.append(l)
    return {"a": {"titolo": "A", "inizio": "2026-12-01", "fine": "2026-12-18", "sede": "Casa di Ortega", "comune": "Matera"},
            "b": {"titolo": "B", "inizio": "2026-01-01", "fine": "2026-02-01", "sede": "X", "comune": "Roma"}}.get(l)
mem = {"c": {"titolo": "C", "fine": "2027-01-01", "modified": "1"}, "a": {"titolo": "A", "fine": "2026-12-18", "modified": "vecchio"}}
nuova, n = AR.aggiorna(mem, [{"link": "a", "modified": "nuovo"}, {"link": "b", "modified": "1"}, {"link": "c", "modified": "1"},
                             {"link": "d", "modified": "1"}], leggi, "2026-12-15")
assert letti == ["a", "b", "d"] and n == 3, letti            # «c» non cambiata: non si rilegge
assert set(nuova) == {"a", "c", "d"}, nuova                  # «b» chiusa esce; «d» vuota resta per non rileggerla
assert nuova["a"]["modified"] == "nuovo" and nuova["d"].get("vuota")
print("prova_artribune_recenti: riuscita")
