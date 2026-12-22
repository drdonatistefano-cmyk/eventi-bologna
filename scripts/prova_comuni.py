"""Prova (22/12/2026) dei lettori dei siti dei comuni: modello nazionale (tema WordPress e Municipium) e io-Comune (Plone).
Senza rete: le pagine hanno la forma vera vista nelle sonde del 22/12 (Sondrio, Chieti, Monza, Reggio Emilia)."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402

oggi = datetime.date.today()
MESI = "Gennaio Febbraio Marzo Aprile Maggio Giugno Luglio Agosto Settembre Ottobre Novembre Dicembre".split()
it = lambda d: f"{d.day:02d} {MESI[d.month - 1]} {d.year}"
fra = oggi + datetime.timedelta(days=12); poi = oggi + datetime.timedelta(days=40); ieri = oggi - datetime.timedelta(days=30)

# ---------- 1. scheda del tema WordPress nazionale (Sondrio, Biella, Chieti) ----------
def scheda_wp(titolo, riga, luogo, via, ora="21:00", corto="Una serata in piazza.", costi="<p>Gratuito</p>", calendario=""):
    return f'''<header><h1 class="header-separator"> | </h1></header>
<div class="row cmp-heading"> <div class="col-lg-8 px-lg-4 py-lg-2" data-audio> <h1>{titolo}</h1> <h2 class="h4 py-2"> {riga}</h2> <p> {corto} </p> </div></div>
<article id="destinatari" class="it-page-section mb-5"> <h2>A chi è rivolto</h2> <p>A tutti</p> </article>
<article id="luogo" class="it-page-section mb-5"> <h2>Luogo</h2> <div class="card card-teaser"> <div class="card-body"> <h3 class="card-title h5 no_toc"> <a class="text-decoration-none" href="/luoghi/x/"> {luogo} </a> </h3> <div class="card-text"> <p>{via}</p> </div> </div> </div> </article>
<article id="date-e-orari" class="it-page-section mb-5"> <h2>Date e orari</h2> <div class="point-list"> <h3 class="point-list-aside"> <div class="point-date">30</div> <div class="point-month">Lug</div> </h3> <h3 class="card-title h5 m-0"> {ora} - Inizio evento </h3> </div> {calendario} </article>
<article id="costi" class="it-page-section mb-5"> <h2>Costi</h2> {costi} </article> <article id="contatti"> <h2>Contatti</h2> <h3 class="card-title">Ufficio cultura</h3> </article>'''
s = LS.scheda_comune(scheda_wp("Tributo a Stevie Wonder con la Nasty Big Band", it(fra), "Centro storico", "corso Marrucino"))
assert s == {"titolo": "Tributo a Stevie Wonder con la Nasty Big Band", "data": fra.isoformat(), "fino": fra.isoformat(), "ora": "21:00", "luogo": "Centro storico",
             "indirizzo": "corso Marrucino", "descrizione": "Una serata in piazza.", "ingresso": "gratuito", "corpo": ""}, s
lunga = scheda_wp("Luigi Bracchi", it(fra), "Museo", "Via Quadrio 27").replace('<article id="destinatari"', '<article id="cos-e" class="it-page-section"> <h2>Cos\'è</h2> <p>La mostra antologica ripercorre la carriera del pittore.</p> </article> <article id="destinatari"')
assert LS.scheda_comune(lunga)["corpo"] == "La mostra antologica ripercorre la carriera del pittore.", LS.scheda_comune(lunga)["corpo"]
s = LS.scheda_comune(scheda_wp("Presepe di Fratel Amilcare", f"dal {it(ieri)} al {it(poi)}", "Belletti Bona", "Via Belletti Bona, 20", ora="00:00", costi="<p>5 euro</p>"))
assert (s["data"], s["fino"], s["ora"], s["luogo"], s["ingresso"]) == (ieri.isoformat(), poi.isoformat(), "", "Belletti Bona", ""), s
# il collegamento «aggiungi al calendario» vale più della riga sotto il titolo (anche in UTC)
cal = f'<a href="https://calendar.google.com/calendar/r/eventedit?text=X&dates={poi:%Y%m%d}T200000Z/{poi:%Y%m%d}T220000Z">Aggiungi</a>'
s = LS.scheda_comune(scheda_wp("Concerto", it(fra), "Teatro", "Via Roma 1", calendario=cal))
assert s["data"] == poi.isoformat() and s["ora"] in ("21:00", "22:00"), s     # 20:00 UTC = 21:00 d'inverno, 22:00 d'estate
assert LS.scheda_comune("<html><h1 class='header-separator'> | </h1></html>")["titolo"] == "", "pagina senza scheda: niente"
# il nome del sito scritto come titolo di testa non è il titolo dell'evento (Crotone, censimento del 22/12)
assert LS.scheda_comune("<h1>Comune di Crotone</h1>" + scheda_wp("Lo Schiaccianoci", it(fra), "Teatro Comunale Vincenzo Scaramuzza", "Via Firenze").split("</header>")[1])["titolo"] == "Lo Schiaccianoci"

# scheda senza la riga della data sotto il titolo (Grosio): le date dai «punti»; senza anno vale quello di pubblicazione
def punti(*voci, sotto="h3"):
    return '<article id="date-e-orari"><h2>Date e orari</h2>' + "".join(
        f'<div class="point-list"> <{sotto} class="point-list-aside point-list-primary">' + (f'<div class="point-month">{a}</div>' if a else "") +
        f'<div class="point-date font-monospace">{g}</div> <div class="point-month font-monospace">{m}</div> </{sotto}> <h3 class="card-title h5 m-0"> 11:10 - Inizio evento </h3></div>' for a, g, m in voci) + '</article><article id="costi"></article>'
assert LS.date_punti(punti((2026, 27, "Dic"), (2027, 6, "Gen"))) == ("2026-12-27", "2027-01-06")
assert LS.date_punti(punti((0, 30, "Lug"))) == ("", ""), "senza anno e senza data di pubblicazione non si indovina"
pub = '<meta property="article:published_time" content="2026-11-20T10:00:00+00:00" />'
assert LS.date_punti(pub + punti((0, 27, "dic"), (0, 6, "gen"), sotto="h2")) == ("2026-12-27", "2027-01-06"), "pubblicato a novembre: dicembre di quest'anno, gennaio del prossimo"
assert LS.date_punti('<script>{"datePublished":"2025-08-01T10:00"}</script>' + punti((0, 22, "Ago"))) == ("2025-08-22", "2025-08-22"), "un evento vecchio resta vecchio"
grosio = f'<div class="row"><div><h1 data-audio>Serata in&#8230;cantata con I Mòt</h1> <p data-audio> presso il cantinone della Villa Visconti Venosta </p></div></div>' + pub + punti((0, 27, "Dic"))
sg = LS.scheda_comune(grosio)
assert (sg["titolo"], sg["data"], sg["ora"]) == ("Serata in…cantata con I Mòt", "2026-12-27", "11:10"), sg
# indirizzi delle schede: maiuscole (OpenCity), «appuntamenti», numero in mezzo; mai le pagine-filtro
import re as _re
for u, vale in (("/Vivere-il-comune/Eventi/DRONE-SHOW", True), ("/it-it/appuntamenti/apertura-scuola-di-musica-130267-1-0f9c", True), ("/eventi/3701771/concerto-di-natale", True),
                ("/evento/san-mauro-2026/", True), ("/it-it/vivere-il-comune/eventi/storico", False), ("/it-it/vivere-il-comune/eventi/oggi", False),
                ("/vivere-il-comune/eventi/", False), ("/eventi/eventi-principali", False), ("/notizie/3701771/calendario-raccolta", False)):
    assert bool(_re.search(LS.EV_COMUNE, u)) == vale, u

# ---------- 2. Municipium (Monza, Savona): elenco con tipo e date, scheda con luogo ----------
def carta(indirizzo, titolo, tipo, da, a):
    return f'''<article><span class="data"> Da {da.day} {MESI[da.month - 1].lower()} {da.year} <br/> a {a.day} {MESI[a.month - 1].lower()} {a.year} </span> <div class="category-top mt-3"> <div class="category text-decoration-none"> {tipo} </div> </div>
<a class="link-detail" data-element="event-link" href="{indirizzo}"> <h3 class="card-title h5"> {titolo} </h3> </a> <p class="card-text"> testo </p>
<a href="https://www.comune.monza.it/it/topics/55" class="link-argomenti">Tempo libero</a> <a class="read-more" href="{indirizzo}">Leggi di più</a></article>'''
def scheda_mu(titolo, luogo, via, ora="11:00"):
    return f'''<h1 class="header-separator"> | </h1> <h1 data-element="event-title" class="to-read">{titolo}</h1> <p class="to-read" data-element="event-description">Quindici artisti per un progetto condiviso</p>
<a id="luogo" class="anchor-content" href="#">Municipium</a> <h2>Luogo </h2> <div class="card card-teaser card-place"> <div class="card-body"> <h1 class="card-title h5"> <a href="/it/vivere/1"> {luogo} </a> </h1> <div class="card-text"> <p>{via}</p> </div> </div> </div>
<a id="date-e-orari" class="anchor-content" href="#">Municipium</a> <h2>Date e orari </h2> <span class="point-date">12</span> <span class="point-month">dic</span> <h1 class="card-title h5 m-0"> {ora} - Inizio evento </h1>'''
B = "https://www.comune.monza.it"
elenco = carta(B + "/it/eventi/ecosistemi-d-autore", "Ecosistemi d&#039;Autore", "Mostra", ieri, poi) + carta(B + "/it/eventi/concerto-di-capodanno-123", "Concerto di Capodanno", "Concerto", fra, fra) \
    + carta(B + "/it/eventi/mercatino", "Mercatino in piazza", "Fiera", fra, fra) + '<a href="/it/old-events">passati</a> <a href="/it/events?page=2">2</a>'
voci = LS.elenco_comune(B + "/it/events", elenco)
assert list(voci) == [B + "/it/eventi/ecosistemi-d-autore", B + "/it/eventi/concerto-di-capodanno-123", B + "/it/eventi/mercatino"], list(voci)
assert voci[B + "/it/eventi/ecosistemi-d-autore"] == {"cat": "Mostra", "date": (ieri.isoformat(), poi.isoformat())}
assert voci[B + "/it/eventi/concerto-di-capodanno-123"]["cat"] == "Concerto", "ogni carta prende il SUO tipo, non quello della carta prima"
s = LS.scheda_comune(scheda_mu("Ecosistemi d&#039;Autore", "Associazione Arti&lt;&gt;sta", "Vicolo Lambro, 1, 20900 Monza MB, Italia"))
assert s["titolo"] == "Ecosistemi d'Autore" and s["luogo"] == "Associazione Arti<>sta" and s["ora"] == "11:00" and s["data"] == "" and s["descrizione"].startswith("Quindici artisti"), s

# ---------- 3. il lettore «comune» intero: elenco + schede, tipo, luogo, comune ----------
PAG = {B + "/it/events": elenco,
       B + "/it/eventi/ecosistemi-d-autore": scheda_mu("Ecosistemi d&#039;Autore", "Galleria Civica", "Via Camperio 1"),
       B + "/it/eventi/concerto-di-capodanno-123": scheda_mu("Concerto di Capodanno", "Teatro Manzoni", "Via Manzoni 23", ora="17:30"),
       B + "/it/eventi/mercatino": scheda_mu("Mercatino in piazza", "Monza", "Piazza Trento")}
lette = []
LS.get = lambda u, n=0: (lette.append(u), (u, PAG.get(u, "")))[1]
LS.permesso = lambda u: True
conf = {"nome": "Comune di Monza – agenda", "comune": "Monza", "citta": "mb", "url": B + "/it/events", "metodo": "comune", "luogo_da_evento": True, "misto": True, "tipi": True}
grezzi = LS.m_comune(dict(conf))
assert [(g["titolo"], g["tipo_fonte"], g["sede"]) for g in grezzi] == [("Ecosistemi d'Autore", "mostra", "Galleria Civica, Monza"), ("Concerto di Capodanno", "spettacolo", "Teatro Manzoni, Monza"),
                                                                    ("Mercatino in piazza", "altro", "Monza")], grezzi
assert grezzi[0]["data"] == ieri.isoformat() and grezzi[0]["fino"] == poi.isoformat(), "Municipium: le date con l'anno vengono dall'elenco"
assert grezzi[2].get("solo_comune") is True
# nessun luogo scritto nella scheda (Sorgono): il comune fa da luogo
PAG[B + "/it/eventi/senza-luogo"] = scheda_mu("Festa in piazza", "", "").replace('<a id="luogo"', '<a id="altro"')
PAG[B + "/it/events"] = elenco + carta(B + "/it/eventi/senza-luogo", "Festa in piazza", "Concerto", fra, fra)
g4 = [g for g in LS.m_comune(dict(conf)) if g["titolo"] == "Festa in piazza"][0]
assert g4["sede"] == "Monza" and g4.get("solo_comune") is True, g4
PAG[B + "/it/events"] = elenco
ev, esito = LS.leggi(dict(conf))
per = {e["titolo"]: e for e in ev}
assert esito == "ok" and per["Concerto di Capodanno"]["luogo"] == "Teatro Manzoni" and per["Concerto di Capodanno"]["comune"] == "Monza" and per["Concerto di Capodanno"]["ora"] == "17:30", per
assert per["Ecosistemi d'Autore"]["tipo_fonte"] == "mostra" and per["Mercatino in piazza"]["luogo"] == "Monza"

# ---------- 4. tema WordPress: elenco di collegamenti, tipo dalle parole (il sito non lo scrive) ----------
W = "https://comune.sondrio.it"
PAG.update({W + "/vivere-il-comune/eventi/": f'<a href="{W}/eventi/luigi-bracchi/">a</a> <a href="{W}/eventi/consiglio-comunale/">b</a> <a href="{W}/eventi/incontro-con-lautore/">c</a> <a href="{W}/vivere-il-comune/eventi/page/2/">2</a> <a href="{W}/argomento/tempo-libero/">t</a>',
            W + "/eventi/luigi-bracchi/": scheda_wp("Luigi Bracchi. L'eleganza discreta del Novecento", f"dal {it(ieri)} al {it(poi)}", "Museo Valtellinese di Storia e Arte", "Via Quadrio 27", corto="Mostra antologica dedicata al pittore."),
            W + "/eventi/consiglio-comunale/": scheda_wp("Consiglio comunale", it(fra), "Palazzo Pretorio", "Piazza Campello 1", corto="Seduta ordinaria."),
            W + "/eventi/incontro-con-lautore/": scheda_wp("Incontro con l'autore: Paolo Cognetti", it(fra), "Biblioteca Rajna", "Via IV Novembre 20", ora="18:00", corto="Presentazione del nuovo romanzo.")})
cw = {"nome": "Comune di Sondrio – agenda", "comune": "Sondrio", "citta": "so", "url": W + "/vivere-il-comune/eventi/", "metodo": "comune", "luogo_da_evento": True, "misto": True, "tipi": True}
g = {x["titolo"]: x for x in LS.m_comune(dict(cw))}
assert len(g) == 3 and g["Luigi Bracchi. L'eleganza discreta del Novecento"]["tipo_fonte"] == "mostra" and g["Incontro con l'autore: Paolo Cognetti"]["tipo_fonte"] == "incontro" and g["Consiglio comunale"]["tipo_fonte"] == "", g
# di sera in un teatro è uno spettacolo, anche se il sito non scrive il tipo (Biella: «L'illusionista», Teatro Odeon, 20:45); di mattina al palazzetto no
PAG.update({W + "/vivere-il-comune/eventi/": f'<a href="{W}/eventi/lillusionista/">a</a> <a href="{W}/eventi/bear-wool-volley/">b</a>',
            W + "/eventi/lillusionista/": scheda_wp("L'illusionista", it(fra), "Teatro Odeon", "Via Torino 69", ora="20:45", corto="Con Luca Bono."),
            W + "/eventi/bear-wool-volley/": scheda_wp("Bear Wool Volley", it(fra), "Biella Forum", "Via Pajetta", ora="08:00", corto="Torneo giovanile.")})
g = {x["titolo"]: x for x in LS.m_comune(dict(cw))}
assert (g["L'illusionista"]["tipo_fonte"], g["L'illusionista"]["categorie"]) == ("spettacolo", "Teatro") and g["Bear Wool Volley"]["tipo_fonte"] == "", g

# ---------- 5. io-Comune (Plone): API, ore da UTC, tipo, luogo collegato, ripetizioni saltate ----------
def ev_plone(titolo, giorno, tipo, luogo, **altro):
    x = {"@id": "https://www.comune.reggioemilia.it/vivere-reggio-emilia/eventi/" + titolo.lower().replace(" ", "-"), "@type": "Event", "title": titolo, "description": "Uno spettacolo.",
         "start": f"{giorno}T19:30:00+00:00", "end": f"{giorno}T21:30:00+00:00", "whole_day": False, "recurrence": None,
         "tipologia_evento": {"title": tipo, "token": "x"}, "luoghi_correlati": [{"@type": "Venue", "title": luogo, "city": "Reggio Emilia"}] if luogo else [],
         "nome_sede": None, "city": None, "prezzo": {"blocks": {"a": {"@type": "slate", "plaintext": "Dai 12 ai 10 €"}}}}
    x.update(altro); return x
P = {"items_total": 3, "items": [ev_plone("Macbeth", fra.isoformat(), "Evento culturale » Manifestazione artistica » Spettacolo teatrale", "Teatro San Prospero"),
                                 ev_plone("Parole tra donne", fra.isoformat(), "Evento sociale", "Binario 49", recurrence="RRULE:FREQ=WEEKLY"),
                                 ev_plone("Arte in Battito", poi.isoformat(), [{"title": "Mostra", "token": "mostra"}], "", nome_sede="Chiostri di San Pietro", city="Reggio Emilia", whole_day=True,
                                          prezzo={"blocks": {"a": {"plaintext": "Ingresso gratuito"}}})]}
lette.clear()
LS.get = lambda u, n=0: (lette.append(u), (u, json.dumps(P)))[1]
cp = {"nome": "Comune di Reggio Emilia – agenda", "comune": "Reggio Emilia", "citta": "re", "url": "https://www.comune.re.it", "metodo": "plone", "luogo_da_evento": True, "misto": True, "tipi": True}
gp = LS.m_plone(dict(cp))
assert len(lette) == 1 and "++api++/@search?portal_type=Event" in lette[0] and "fullobjects=1" in lette[0], lette
assert [x["titolo"] for x in gp] == ["Macbeth", "Arte in Battito"], "gli appuntamenti che si ripetono si saltano"
m = gp[0]
assert m["ora"] in ("20:30", "21:30") and m["tipo_fonte"] == "spettacolo" and m["sede"] == "Teatro San Prospero, Reggio Emilia" and m["fonte"].endswith("/eventi/macbeth") and m["ingresso"] == "", m
assert gp[1]["tipo_fonte"] == "mostra" and gp[1]["ora"] == "" and gp[1]["sede"] == "Chiostri di San Pietro, Reggio Emilia" and gp[1]["ingresso"] == "gratuito", gp[1]
assert LS._ora_it("2026-12-18T08:00:00+00:00") == ("2026-12-18", "09:00") and LS._ora_it(None) == ("", "")

# ---------- 6. fonte che scrive solo il comune (Visit Lazio: «Corchiano (VT)») ----------
ld = '<script type="application/ld+json">{"@type":"Event","name":"Concerto di Natale","startDate":"%s","endDate":"%s","location":{"@type":"Place","name":"Corchiano (VT)","address":"Via Roma - 01030 Corchiano (VT)"},"url":"https://www.visitlazio.com/eventi-lazio/x/"}</script>' % (fra.isoformat(), fra.isoformat())
ld += '<script type="application/ld+json">{"@type":"Event","name":"Concerto a Rieti","startDate":"%s","location":{"@type":"Place","name":"Rieti (RI)","address":"Piazza - Rieti (RI)"}}</script>' % fra.isoformat()
pesi = []
LS.get = lambda u, n=0: (pesi.append(n), (u, ld))[1]
cl = {"nome": "Visit Lazio – eventi", "comune": "", "citta": "vt", "url": "https://www.visitlazio.com/eventi/", "metodo": "jsonld", "luogo_da_evento": True, "solo_comune": True, "misto": True, "peso": 6000000}
ev, esito = LS.leggi(dict(cl))
assert pesi == [6000000] and [(e["titolo"], e["luogo"], e["comune"]) for e in ev] == [("Concerto di Natale", "Corchiano", "Corchiano")], ev   # Rieti non è della provincia di Viterbo
print("prova_comuni: riuscita")
