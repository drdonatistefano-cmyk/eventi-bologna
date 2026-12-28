#!/usr/bin/env python3
"""Il programma mandato dal cinema vale nei suoi giorni e solo per la sua sala (nomi inventati)."""
import datetime, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import cinema_posta as C
ok = True
def prova(n, v):
    global ok; ok &= bool(v); print("OK  " if v else "NO  ", n)
def dati():
    return {"sale": [
        {"id": "c1", "nome": "Sala Esempio", "film": [
            {"titolo": "Film A", "giorni": {"2026-12-31": ["16:00"], "2027-01-01": ["10:00"]}, "orari": ["16:00"], "biglietti": "https://b.it"},
            {"titolo": "Film Vecchio", "giorni": {"2027-01-01": ["9:00"]}, "orari": []}]},
        {"id": "c2", "nome": "Altra", "film": [{"titolo": "Film B!", "regia": "Tizio", "giorni": {"2027-01-01": ["20:00"]}, "orari": []}]}]}
P = [{"cartella": "x", "sala": "c1", "nome": "Sala esempio", "dal": "2027-01-01", "al": "2027-01-02",
      "film": [{"titolo": "FILM A", "orari": ["18:00"]}, {"titolo": "Film B", "orari": ["21:30", "17:00"]}]}]
G = datetime.date
d = dati(); n = C.applica(d, "x", G(2026, 12, 31), P); f = {C.chiave(a["titolo"]): a for a in d["sale"][0]["film"]}
prova("una sala cambiata", n == 1)
prova("nei suoi giorni sostituisce, gli altri restano", f["film a"]["giorni"] == {"2026-12-31": ["16:00"], "2027-01-01": ["18:00"], "2027-01-02": ["18:00"]})
prova("il film che il cinema non dà più esce", "film vecchio" not in f)
prova("film nuovo con i dati del gemello, orari in ordine e biglietteria della sala", f["film b"]["regia"] == "Tizio" and f["film b"]["giorni"]["2027-01-02"] == ["17:00", "21:30"] and f["film b"]["biglietti"] == "https://b.it")
prova("gli orari di oggi sono quelli di oggi", f["film a"]["orari"] == ["16:00"] and f["film b"]["orari"] == [])
prova("l'altra sala non cambia", d["sale"][1] == dati()["sale"][1])
prima = repr(d); C.applica(d, "x", G(2026, 12, 31), P); prova("due volte dà lo stesso", repr(d) == prima)
d = dati(); prova("programma passato o di un'altra provincia: niente", C.applica(d, "x", G(2027, 1, 3), P) == 0 and C.applica(d, "y", G(2027, 1, 1), P) == 0)
prova("cinema_auto lo applica", "cinema_posta.applica(" in open(os.path.join(QUI, "cinema_auto.py"), encoding="utf-8").read())
prova("il file vero si legge", isinstance(C.leggi(), list))
sys.exit(0 if ok else 1)
