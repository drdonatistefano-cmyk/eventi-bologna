"""Prova del lettore degli SPETTACOLI dai giornali Citynews (14/12/2026, metodo «citynews» di locali_sito.py; mostre e incontri
li legge scripts/citynews.py dell'altra chat, con la sua prova_citynews.py). Senza rete: get() e permesso() sono finti.
Controlla: elenco per date e pagine successive, stop alla pagina vuota, solo concerti/teatri/serate, genere dal tipo,
ora dal testo, luogo dal JSON-LD, metodo registrato e genere passato da leggi()."""
import datetime, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import locali_sito as LS

DIFETTI = []
def atteso(nome, a, b):
    if a != b: DIFETTI.append(f"{nome}: {a!r} (atteso {b!r})")

oggi = datetime.date.today(); fine = oggi + datetime.timedelta(days=120)
D = f"https://www.pisatoday.it/eventi/dal/{oggi}/al/{fine}/"
dopo = (oggi + datetime.timedelta(days=5)).isoformat()
def ld(nome, sede): return ('<script type="application/ld+json">{"@type":"Event","name":"%s","startDate":"%s",'
                            '"location":{"@type":"Place","name":"%s","address":", Pisa, "}}</script>' % (nome, dopo, sede))
PAG = {
    D: '<a href="/eventi/concerto-a.html">a</a><a href="/eventi/commedia-b.html">b</a><a href="/eventi/tipo/concerti/">x</a>',
    D + "pag/2/": '<a href="//www.pisatoday.it/eventi/incontro-c.html">c</a><a href="/eventi/serata-d.html">d</a>',
    D + "pag/3/": '<a href="/eventi/concerto-a.html">di nuovo</a>',
    "https://www.pisatoday.it/eventi/concerto-a.html": '<a href="/eventi/tipo/concerti/">Concerti</a><h1>Rock</h1> sabato alle 21.30 ' + ld("Concerto A", "Teatro Verdi"),
    "https://www.pisatoday.it/eventi/commedia-b.html": '<a href="/eventi/tipo/teatri/">Teatri</a><h1>B</h1> ' + ld("Commedia B", "Teatro Rossi"),
    "https://www.pisatoday.it/eventi/incontro-c.html": '<a href="/eventi/tipo/incontri/">Incontri</a><h1>C</h1> ore 18:00 ' + ld("Libro C", "Libreria"),
    "https://www.pisatoday.it/eventi/serata-d.html": '<a href="/eventi/tipo/disco-feste/">Feste</a><h1>D</h1> ' + ld("Serata D", "Lumiere"),
}
lette = []
LS.get = lambda u, n=0: (lette.append(u), (u, PAG.get(u, "")))[1]
LS.permesso = lambda u: True
r = LS.m_citynews({"url": "https://www.pisatoday.it/eventi/", "pagine_max": 5})
atteso("eventi tenuti", [e["titolo"] for e in r], ["Concerto A", "Commedia B", "Serata D"])
atteso("pagina vuota ferma l'elenco", D + "pag/4/" in lette, False)
g = {e["titolo"]: (e["genere"], e["tipo_genere"], e["ora"], e["sede"]) for e in r}
atteso("concerto", g.get("Concerto A", ("",))[0:3], ("", "", "21:30"))
atteso("teatro", g.get("Commedia B", ("",))[0], "Teatro")
atteso("serata", g.get("Serata D", ("",))[0:2], ("Serate e club", "Serata"))
atteso("luogo dal JSON-LD", "Teatro Verdi" in (g.get("Concerto A") or ("", "", "", ""))[3], True)
atteso("metodo registrato", "citynews" in LS.METODI, True)
src = open(LS.__file__).read()
atteso("leggi() passa il genere", '"genere": e.get("genere", "")' in src, True)
# 19/12/2026: dal 16/12 la regola sta in regole_auto.genere_evento (eventi_auto la chiama), non più in eventi_auto.py
atteso("eventi_auto usa il genere della fonte", 'if e.get("genere"): return e["genere"]' in open(os.path.join(os.path.dirname(LS.__file__), "regole_auto.py")).read()
       and "RA.genere_con_tipo(" in open(os.path.join(os.path.dirname(LS.__file__), "eventi_auto.py")).read()   # 22/12/2026: eventi_auto chiama
       and "return genere_evento(c, e, TIPO_G, genere_mb)" in open(os.path.join(os.path.dirname(LS.__file__), "regole_auto.py")).read(), True)   # genere_con_tipo, che senza tipo passa a genere_evento
print("\n".join(DIFETTI) if DIFETTI else "prova_citynews_spettacoli: tutto giusto")
sys.exit(1 if DIFETTI else 0)
