"""Prova di scripts/citynews.py senza rete: link delle schede, dati di una mostra (date dal testo), di un incontro (ora),
scarto di una scheda senza luogo."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citynews as C  # noqa: E402

lista = ('<a href="https://www.pisatoday.it/eventi/mostra-pisa-1946.html">x</a><a href="/eventi/incontro-con-autore.html">y</a>'
         '<a href="//www.pisatoday.it/eventi/weekend/cosa-fare.html">z</a><a href="https://www.pisatoday.it/eventi/mostra-pisa-1946.html">x</a>')
assert C.link_schede(lista, "www.pisatoday.it") == ["https://www.pisatoday.it/eventi/mostra-pisa-1946.html",
                                                     "https://www.pisatoday.it/eventi/incontro-con-autore.html"], C.link_schede(lista, "www.pisatoday.it")


def pagina(ev, corpo):
    return f'<script type="application/ld+json">{json.dumps([{"@type": "WebSite"}, ev])}</script><body>{corpo}</body>'


m = C.scheda(pagina({"@type": "Event", "name": "Mostra 'Pisa 1946, dalle macerie al futuro' al Museo di San Matteo", "startDate": "2026-11-06",
                     "location": {"@type": "Place", "name": "Museo nazionale di San Matteo", "address": "Piazza San Matteo in Soarta, 1, Pisa"}},
                    "<p>I Musei nazionali dal 6 novembre al 10 gennaio propongono la mostra. Orari dal martedì al sabato.</p>"), "u")
assert m["titolo"] == "Pisa 1946, dalle macerie al futuro" and m["inizio"] == datetime.date(2026, 11, 6), m
assert m["fine"] == datetime.date(2027, 1, 10) and m["luogo"] == "Museo nazionale di San Matteo", m
i = C.scheda(pagina({"@type": "Event", "name": "Presentazione del libro 'Il mare' di Anna Rossi", "startDate": "2026-12-18",
                     "location": {"@type": "Place", "name": "Libreria Erasmus", "address": "Pisa"}},
                    "<p>Venerdì 18 dicembre alle 17.30 la presentazione. Ingresso libero.</p>"), "u")
assert i["titolo"] == "Il mare" and i["ora"] == "17:30" and i["gratis"] and i["fine"] == i["inizio"], i
assert C.scheda(pagina({"@type": "Event", "name": "Festa", "startDate": "2026-12-18", "location": {"name": "Location varie"}}, "")) is None
assert C.scheda("<p>niente</p>") is None
# un «dal … al …» che non parte dal giorno d'inizio della scheda non cambia la fine
z = C.scheda(pagina({"@type": "Event", "name": "Mostra X", "startDate": "2026-12-01", "location": {"name": "Gamec"}},
                    "<p>Il museo è chiuso dal 24 al 26 dicembre.</p>"))
assert z["fine"] == z["inizio"], z
n = C.scheda(pagina({"@type": "Event", "name": "Alla Fondazione Fioroni di Legnago la mostra “Comune sentire”", "startDate": "2026-11-07",
                     "location": {"name": "Fondazione Fioroni", "address": "Legnago"}}, "<p>dal 7 novembre al 31 gennaio 2027</p>"))
assert n["titolo"] == "Comune sentire" and n["fine"] == datetime.date(2027, 1, 31), n
print("prova_citynews: riuscita")
