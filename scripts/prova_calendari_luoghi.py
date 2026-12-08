"""Prova (6/12/2026): scripts/calendari_luoghi.py senza rete. Date future contate bene (formati italiani, niente date
passate né oltre sei mesi), link del programma scelti prima degli altri (e quelli con l'anno), e --applica che mette in
dati/fonti.json solo le pagine buone, una volta sola e mai un sito già presente."""
import datetime, json, os, shutil, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import calendari_luoghi as K  # noqa: E402
D = []
oggi = datetime.date(2026, 12, 6)
t = "Sab 12 dicembre ore 21 · 20/12/2026 · 3 gennaio 2027 · 15 gen · 1 marzo 2025 (passata) · 10 settembre 2027 (lontana) · 12 dicembre"
if K.date_future(t, oggi) != 4:
    D.append(f"date future: attese 4, contate {K.date_future(t, oggi)}")
h = ('<a href="/chi-siamo">Chi siamo</a><a href="/stagione-2026-2027/">Stagione 2026/2027</a><a href="/eventi/">Eventi</a>'
     '<a href="https://altro.it/programma">Programma altrui</a><a href="/programma.pdf">PDF</a><a href="/news">News</a>')
l = K.link_programma("https://www.teatro.it/", h, oggi)
if not l or l[0] != "https://www.teatro.it/stagione-2026-2027/":
    D.append(f"primo link del programma sbagliato: {l[:3]}")
lm = K.link_programma("https://www.museo.it/", '<a href="/eventi/">Eventi</a><a href="/mostre-in-corso/">Mostre in corso</a>', oggi, K.PAROLE_MOSTRE)
if not lm or lm[0] != "https://www.museo.it/mostre-in-corso/":
    D.append(f"museo: la pagina delle mostre va prima degli eventi: {lm}")
if any("altro.it" in x or x.endswith(".pdf") for x in l):
    D.append("link di altri siti o PDF non vanno presi")
# 6/12/2026: i cinema (CinemaCity Ravenna, concerti di Imaginaction): la pagina degli eventi dal vivo prima delle altre,
# e la sala già nella guida per i film viene guardata lo stesso
lc = K.link_programma("https://www.cinemacity.it/", '<a href="/film/">Film</a><a href="/content/eventi">Eventi &amp; Vos</a>', oggi, K.PAROLE_LIVE)
if not lc or lc[0] != "https://www.cinemacity.it/content/eventi":
    D.append(f"cinema: la pagina degli eventi va prima dei film: {lc}")
if "cinema" not in K.CAT_FONTE or "spettacoli" not in K.CAT_FONTE["cinema"][1]:
    D.append("cinema: manca nei calendari (copre spettacoli)")
src = open(K.__file__, encoding="utf-8").read()
if '(l["coperto"] and l["cat"] != "cinema")' not in src:
    D.append("cinema: una sala già nella guida per i film va guardata lo stesso per gli eventi dal vivo")
import re as _re  # noqa: E402
if not _re.search(K.SPECIALI["cinema"][1], "Nel nome delle donne | ESIBIZIONI LIVE con Sabrina Salerno") or _re.search(K.SPECIALI["cinema"][1], "Spider-Man: Brand New Day ore 21"):
    D.append("cinema: il tema «dal vivo» non riconosce le esibizioni o prende i film")
tmp = tempfile.mkdtemp()
try:
    K.CEN, K.FONTI = tmp, os.path.join(tmp, "fonti.json")
    json.dump({"pagine": [{"citta": "ra", "nome": "Già", "url": "https://www.gia.it/eventi", "tipo": "teatro", "copre": ["spettacoli"], "sorveglia": True}],
               "buchi": []}, open(K.FONTI, "w"))
    json.dump({"sigla": "ra", "data": "2026-12-06", "luoghi": [
        {"nome": "Teatro Goldoni", "comune": "Bagnacavallo", "cat": "teatro", "sito": "x", "pagina": "https://www.goldoni.it/stagione/", "date_future": 12, "esito": "ok"},
        {"nome": "Teatro Già", "comune": "Lugo", "cat": "teatro", "sito": "x", "pagina": "https://gia.it/programma", "date_future": 9, "esito": "ok"},
        {"nome": "Teatro Http", "comune": "Lugo", "cat": "teatro", "sito": "x", "pagina": "http://http.it/stagione", "date_future": 9, "esito": "ok"},
        {"nome": "Scuola di teatro X", "comune": "Lugo", "cat": "teatro", "sito": "x", "pagina": "https://scuola.it/corsi", "date_future": 9, "esito": "ok"},
        {"nome": "Club Vuoto", "comune": "Lugo", "cat": "musica", "sito": "x", "pagina": "https://vuoto.it/", "date_future": 1, "esito": "poche date future"}]},
        open(os.path.join(tmp, "calendari_ra.json"), "w"))
    n1, n2 = K.applica("ra"), K.applica("ra")
    f = json.load(open(K.FONTI))
    if n1 != ["Teatro Goldoni (Bagnacavallo)"] or n2:
        D.append(f"applica: aggiunte {n1}, poi {n2}")
    nuova = [p for p in f["pagine"] if "Goldoni" in p["nome"]]
    if not nuova or not nuova[0]["sorveglia"] or nuova[0]["tipo"] != "teatro":
        D.append("la pagina nuova deve essere sorvegliata e di tipo teatro")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
# 8/12/2026: un link malformato (Genova, «http://[caldera_form id=…]») si salta, non fa fallire il censimento
import datetime as _dt
if K.link_programma("https://x.it/", '<a href="http://[caldera_form id=CF5]/p">programma</a><a href="/programma">programma</a>', _dt.date.today()) != ["https://x.it/programma"]:
    D.append("link malformato non saltato")
if D:
    print("prova_calendari_luoghi: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_calendari_luoghi: riuscita")
