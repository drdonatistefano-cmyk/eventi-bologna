"""Prova delle agende negli Incontri (12/12/2026): per una provincia con il Tacco di Bacco tra le fonti si leggono le
pagine «incontri» e «libri» della stessa città; una presentazione di libro va in «Libri», una conferenza negli incontri."""
import datetime, os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["incontri_auto.py", "pn", "--prova"]
sys.path.insert(0, QUI)
import incontri_auto as I
import locali_sito as LS
viste = []
g = (I.OGGI + datetime.timedelta(days=3)).isoformat()
def finto(c):
    viste.append(c["url"])
    if c["url"].endswith("/libri/"):
        return [{"titolo": "Presentazione del libro di Mario Rossi", "data": g, "fino": g, "ora": "18:00", "luogo": "Libreria Al Segno", "comune": "Pordenone", "fonte": "https://iltaccodibacco.it/x/1.html", "descrizione": "Ingresso libero"}], "ok"
    return [{"titolo": "Conferenza sul Friuli romano", "data": g, "fino": g, "ora": "20:30", "luogo": "Auditorium Concordia", "comune": "Pordenone", "fonte": "https://iltaccodibacco.it/x/2.html", "descrizione": ""}], "ok"
LS.leggi = finto
out = I.agende()
assert any(u.endswith("/pordenone/incontri/") for u in viste) and any(u.endswith("/pordenone/libri/") for u in viste), viste
gen = {v["artista"]: v["genere"] for v in out}
assert gen == {"Presentazione del libro di Mario Rossi": "Libri", "Conferenza sul Friuli romano": "Incontri e conferenze"}, gen
assert [v["disp"] for v in out if v["genere"] == "Libri"] == ["gratuito"]
print("prova_incontri_agende: riuscita")
