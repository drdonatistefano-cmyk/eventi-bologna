"""Prova (26/12/2026) dei circuiti teatrali regionali: scripts/circuiti.py, metodo «circuito» di locali_sito.py e nomi dei
teatri (regole_auto). Pagine finte con la stessa forma di quelle vere, senza rete."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circuiti as C, locali_sito as LS, regole_auto as RA  # noqa: E402,E401


def prende(r): return [(x["titolo"], x["data"], x["ora"], x["sede"]) for x in r]


# Sardegna: senza anno vale il primo giorno dopo la pubblicazione; due sere; sala fra parentesi; trattino attaccato
S = json.dumps([{"link": "https://www.cedacsardegna.it/x/", "date": "2026-10-05T10:00:00", "title": {"rendered": "Il gelo"}, "content": {"rendered":
     "<p>[et_pb_tab]<span>\u2666 </span>Carbonia, Teatro Centrale &#8211; 15 dicembre ore 20.30</p><p>\u2666 Sanluri, Teatro Akinu Congia- 12 gennaio ore 20.30</p>"
     "<p>\u2666 Cagliari, Teatro Massimo (sala M1), 6 e 7 aprile ore 20.30 [/et_pb_tab] testo</p><p>\u2666 Oristano, Teatro Garau &#8211; 14 novembre 2026 ore 21</p>"}}])
r = C.cedac([S])
assert prende(r) == [("Il gelo", "2026-12-15", "20:30", "Teatro Centrale, Carbonia"), ("Il gelo", "2027-01-12", "20:30", "Teatro Akinu Congia, Sanluri"),
                     ("Il gelo", "2027-04-06", "20:30", "Teatro Massimo, Cagliari"), ("Il gelo", "2027-04-07", "20:30", "Teatro Massimo, Cagliari"),
                     ("Il gelo", "2026-11-14", "21:00", "Teatro Garau, Oristano")], prende(r)

# Puglia: la recita delle 10:30 di un lunedì è per le scuole
P = "".join(f'''<div class="event-dates"><ul><li class="single_data"><div class="data_event_single" style="x">{g}<br><strong>H: {o}</strong> </div></li></ul></div>
 <div class="events_dati"><div class="sottosezione" style="x"><em>Anna Rossi</em></div><a class="title_event no-translate" href="https://www.pugliaculture.it/evento/{n}/">{n}</a>
 <a style="x" href="https://www.pugliaculture.it/categoria/prosa/">Prosa</a><strong>Teatro:</strong> <a href="t">Teatro Verdi</a> - <a href="c">San Severo</a></div><div class="event-details">'''
            for g, o, n in (("martedì 12 gen 2027", "21:00", "uno"), ("lunedì 18 gen 2027", "10:30", "scuole")))
r = C.leggi("puglia", "api", lambda u, d=None: json.dumps([{"link": "https://r/"}]) if u == "api" else P)
assert prende(r) == [("uno", "2027-01-12", "21:00", "Teatro Verdi, San Severo")] and r[0]["chi"] == "Anna Rossi", r

U = '<h4 class="date-card__title h4"><a href="https://u/s/">Antigone</a></h4> <p class="date-card__infos p6">Mar 12 Gen 2027 - 20:45 - Teatro Caio Melisso - Carla Fendi - <em>Spoleto</em></p>'
chiesto = []
r = C.leggi("umbria", "https://u/calendario/", lambda u, d=None: chiesto.append(d) or U)
assert prende(r) == [("Antigone", "2027-01-12", "20:45", "Teatro Caio Melisso - Carla Fendi, Spoleto")] and set(chiesto[0]) == {"from", "to"}, r

A1 = '<a href="https://www.ater.emr.it/it/teatri-e-stagioni/stagione-russi/12">x</a><a href="https://www.ater.emr.it/it/news/art-bonus">n</a>'
A2 = ('<div><img class="x" data-src="https://static.ater.emr.it/assets/a.jpg" alt="Figli" /><h3>Figli</h3><p>Edoardo Pesce</p><p>Correggio (RE), Teatro Asioli</p>'
      '<a href="https://www.ater.emr.it/it/teatri-e-stagioni/stagione-russi/12">Altre informazioni</a><p>Venerdì 20 Novembre 2026</p><p>Ore 20:30</p><p>Sabato 21 Novembre 2026</p><p>Ore 18:00</p><a href="https://b.it/1">Acquista</a></div>')
r = C.leggi("ater", "https://www.ater.emr.it/it", lambda u, d=None: A2 if u.endswith("stagione-russi") else A1)
assert prende(r) == [("Figli", "2026-11-20", "20:30", "Teatro Asioli, Correggio"), ("Figli", "2026-11-21", "18:00", "Teatro Asioli, Correggio")], r
assert r[0]["biglietti"] == "https://b.it/1" and r[0]["chi"] == "Edoardo Pesce", r[0]


def rapp(i, nome, teatro, comune, data="2027-02-19", ora="20.45", web=True):
    return json.dumps({"id": f"{i:08d}-0000-0000-0000-000000000000", "created_at": "a", "updated_at": "b", "name": nome, "orario": ora, "data_rapp": data, "stato_web": web,
                       "ref_spettacolo": {"name": nome, "slug": "s", "compagnia_teatrale": "Compagnia Alfa"}, "teatro_id": {"name": teatro, "comune_web": comune}}, separators=(",", ":"))


r = C.arteven(["<script>x([" + ",".join([rapp(1, "UNO", "TEATRO VILLA DEI LEONI - MIRA (VE)", "Mira"), rapp(2, "DUE", "TEATRO COMUNALE (SALA MAGGIORE) - VICENZA (VI)", None),
               rapp(3, "TRE", "PORTO TOLLE - TEATRO PARROCCHIALE DI SCARDOVARI (RO)", None), rapp(4, "NO", "TEATRO X - MIRA (VE)", "Mira", web=False)]) + "])</script>"])
assert [x["sede"] for x in r] == ["Teatro Villa dei Leoni, Mira", "Teatro Comunale, Vicenza", "Teatro Parrocchiale di Scardovari, Porto Tolle"], [x["sede"] for x in r]

# in provincia: solo i suoi comuni; due comuni vicini nel tempo non sono repliche, due sere nello stesso teatro sì
import datetime  # noqa: E402
g = lambda n: datetime.date.today() + datetime.timedelta(days=n)  # noqa: E731
LS._CIRCUITI["cedac"] = [C.serata("Basta poco", g(10), "20:30", "https://f/", "Teatro Centrale", "Carbonia"), C.serata("Basta poco", g(11), "20:30", "https://f/", "Teatro Comunale", "San Gavino Monreale"),
                         C.serata("Basta poco", g(12), "20:30", "https://f/", "Teatro Comunale", "San Gavino Monreale"), C.serata("Basta poco", g(13), "20:30", "https://f/", "Teatro Garau", "Oristano")]
ev, esito = LS.leggi({"nome": "CeDAC", "metodo": "circuito", "circuito": "cedac", "url": "https://www.cedacsardegna.it/", "citta": "su", "luogo_da_evento": True, "comune_obbligatorio": True})
assert esito == "ok" and [(e["comune"], e["data"], e["fino"]) for e in ev] == [("Carbonia", g(10).isoformat(), g(10).isoformat()), ("San Gavino Monreale", g(11).isoformat(), g(12).isoformat())], (esito, ev)

# lo stesso teatro scritto in modi diversi; il «Teatro Comunale» di un comune non è quello di un altro
G = {("Teatro Asioli", "Correggio"): 3, ("Teatro Comunale Città di Vicenza", "Vicenza"): 9, ("Teatro Civico", "Schio"): 2, ("Teatro Toniolo di Mestre", "Venezia"): 1, ("Teatro Toniolo", "Venezia"): 4}
for nome, com, atteso in (("Teatro Bonifazio Asioli", "Correggio", "Teatro Asioli"), ("Teatro Comunale", "Vicenza", "Teatro Comunale Città di Vicenza"), ("Teatro Comunale", "Thiene", "Teatro Comunale di Thiene"),
                          ("Teatro Civico", "Schio", "Teatro Civico"), ("Teatro Toniolo", "Venezia", "Teatro Toniolo"), ("Teatro Garau", "Oristano", "Teatro Garau"), ("Teatro Comunale di Russi", "Russi", "Teatro Comunale di Russi")):
    assert RA.luogo_del_circuito(nome, com, G) == atteso, (nome, com, RA.luogo_del_circuito(nome, com, G))
assert not RA.stesso_teatro("Teatro Civico", "Teatro Civico Oriana Fallaci", "Ozieri") and RA.stesso_teatro("Teatro Oriana Fallaci", "Teatro Civico Oriana Fallaci", "Ozieri")
assert not RA.stesso_teatro("Teatro La Fenice", "Sale Apollinee Del Teatro La Fenice", "Venezia") and RA.stesso_teatro("Sala Umberto", "Teatro Sala Umberto", "Roma")   # 27/12/2026: una sala dentro un teatro
assert not RA.stesso_teatro("Teatro Al Massimo", "Teatro Massimo", "Palermo") and RA.luogo_del_circuito("Teatro Al Massimo", "Palermo", {("Teatro Massimo", "Palermo"): 40, ("Teatro Al Massimo", "Palermo"): 3}) == "Teatro Al Massimo"
s = lambda a, o, f, l="Teatro Lyrick": {"artista": a, "ora": o, "fonte": f, "luogo": l, "citta": "Assisi", "data": "2027-01-05"}  # noqa: E731
assert RA.stessa_sala_e_ora(s("Titizé", "21:15", "https://www.a.it/x"), s("Compagnia Finzi Pasca", "21:15", "https://shop.b.it/y")) and RA.stessa_sala_e_ora(s("Leonardo Manera - Corto circuito", "21:00", "https://a.it"), s("Cortocircuito", "", "https://a.it"))
assert not RA.stessa_sala_e_ora(s("Uno", "21:00", "https://a.it/1"), s("Due", "21:00", "https://a.it/2")) and not RA.stessa_sala_e_ora(s("Uno", "n.d.", "https://a.it"), s("Due", "n.d.", "https://b.it")) and not RA.stessa_sala_e_ora(s("Uno", "21:00", "https://a.it"), s("Due", "21:00", "https://b.it", "Altro"))
f = RA.frase_circuito({"titolo": "Uno", "data": "2027-01-08", "fino": "2027-01-08", "ora": "20:45", "chi": "Anna Rossi"}, "Auditorium Comunale", "Assemini", "Coda.")
assert f == "In scena Anna Rossi, all'Auditorium Comunale, ad Assemini, venerdì 8 gennaio alle 20:45. Coda.", f
assert "dal 12 al 14 gennaio" in RA.frase_circuito({"titolo": "U", "data": "2027-01-12", "fino": "2027-01-14", "chi": "regia X"}, "Teatro Comunale di Thiene", "Thiene", "")
e = {"luogo": "Teatro Feronia", "citta": "Macerata"}
assert RA.comune_vero(e, {"luogo": "Teatro Feronia", "citta": "San Severino Marche"}, "Macerata") and e["citta"] == "San Severino Marche"
assert not RA.comune_vero({"luogo": "Teatro Lauro Rossi", "citta": "Macerata"}, {"luogo": "Teatro Vaccaj", "citta": "Tolentino"}, "Macerata")
Q = {("Teatro Vaccaj", "Tolentino"), ("Teatro Comunale", "Carpi"), ("Teatro Verdi", "Pollenza"), ("Teatro Verdi", "Macerata")}
assert RA.comune_dal_luogo("Teatro Vaccaj", "Macerata", "Macerata", Q) == "Tolentino" and RA.comune_dal_luogo("Teatro Comunale", "Modena", "Modena", Q) == "Modena"
assert RA.comune_dal_luogo("Teatro Astra", "Vicenza", "Vicenza", {("Teatro Astra", "Schio")}) == "Vicenza"
assert RA.comune_dal_luogo("Teatro Verdi", "Macerata", "Macerata", Q) == "Macerata"
for a, b in (("VE NE DICO QUATTRO", "Ve ne Dico Quattro"), ("IL RITRATTO DI DORIAN GRAY", "Il Ritratto di Dorian Gray"), ("RICCARDO III", "Riccardo III"), ("L’ATTRICE", "L’Attrice"),
             ("Onora i padri– Una nuova Satira", "Onora i padri – Una nuova Satira"), ("Napoleon- Il fantasma", "Napoleon. Il fantasma"), ("MOLIÈRE. L’arte della beffa", "Molière. L’arte della beffa"), ("DITEGLI SEMPRE DI SÌ", "Ditegli Sempre di Sì"),
             ("Al Cavallino Bianco", "Al Cavallino Bianco"), ("Win for life", "Win for life"), ("ARIANNA E TESEO. UNA STORIA", "Arianna e Teseo. Una Storia"), ("Caravaggio – di chiaro", "Caravaggio. Di chiaro")):
    assert C.titolo(a) == b, (a, C.titolo(a))
# 26/12/2026, regioni che mancavano. Lombardia: il comune sta nel nome del teatro
assert [C.comune_nel_nome(x) for x in ("Teatro del Tiracollo - Lonato del Garda (BS)", "Teatro Marconi | Calcinato (BS)", "Teatro Lirico di Magenta", "Teatro Sant’Afra (BS)", "Sala senza comune")] == [
    ("Teatro del Tiracollo", "Lonato del Garda"), ("Teatro Marconi", "Calcinato"), ("Teatro Lirico", "Magenta"), ("Teatro Sant'Afra", "Brescia"), ("Sala senza comune", "")]
L = '<div itemprop="location"><span itemprop="name">Teatro Duse - Besozzo (VA)</span></div>{"@type": "Event","name": "PIETRE", "url": "https://c/p/", "startDate": "2027-2-13T20:45+1:00"}'
assert prende(C.leggi("claps", "api", lambda u, d=None: '[{"link":"https://c/p/"}]' if u == "api" else L)) == [("Pietre", "2027-02-13", "20:45", "Teatro Duse, Besozzo")]
# Alto Adige: calendario a mesi; gli incontri con gli attori non sono spettacoli
B = ('<h2> Gennaio 2027 </h2><span class="day-number "> 11 </span><a href="/s/1"> <div class="event"> <div class="event-title"> Autoritratto </div> <div class="event-details"> 20:30 - Merano </div></div></a>'
     '<span class="day-number "> 12 </span><a href="/s/2"> <div class="event"> <div class="event-title"> Wednesday Theater Club <br/> Lo Zar </div> <div class="event-details"> 18:30 - Bolzano </div></div></a>')
assert prende(C.bolzano([B])) == [("Autoritratto", "2027-01-11", "20:30", "Teatro Puccini, Merano")], C.bolzano([B])

# date a parole: elenco, da… a…, senza anno; il giorno della settimana smaschera l'anno sbagliato o la stagione vecchia
O = datetime.date(2026, 12, 26)
dd = lambda t: [x.isoformat()[2:] for x in C.date_it(t, O)]  # noqa: E731
for t, a in (("19-20-21 Febbraio 2027", ["27-02-19", "27-02-20", "27-02-21"]), ("Martedì 16 e mercoledì 17 marzo 2027", ["27-03-16", "27-03-17"]), ("Dal 15 Gen al 17 Gen", ["27-01-15", "27-01-16", "27-01-17"]),
             ("da venerdì 30 aprile a domenica 2 maggio", ["27-04-30", "27-05-01", "27-05-02"]), ("giovedì 25 febbraio 2026", ["27-02-25"]), ("sabato 17 e domenica 18 gennaio", []), ("26, 27 e 28 febbraio", ["27-02-26", "27-02-27", "27-02-28"])):
    assert dd(t) == a, (t, dd(t))

assert dd("16 — 24 Gennaio 2027") == [f"27-01-{g}" for g in range(16, 25)]
assert dd("22.23 Febbraio 2027") == ["27-02-22", "27-02-23"] and dd("18/19 Gennaio 2027") == ["27-01-18", "27-01-19"] and dd("ore 20.45 9 gennaio 2027") == ["27-01-09"]
assert dd("Ven 29/01 2027") == ["27-01-29"] and dd("31 gennaio e 1 febbraio 2025") == ["25-01-31", "25-02-01"] and dd("31 dicembre e 1 gennaio 2027") == ["26-12-31", "27-01-01"]
# titoli gridati a tratti
for t, a in (("ALESSANDRO HABER in LA COSCIENZA DI ZENO", "Alessandro Haber in La Coscienza di Zeno"), ("ABP in Concerto", "ABP in Concerto"), ("ENRICO IV_Una commedia", "Enrico IV. Una commedia"), ("MM Contemporary Dance", "MM Contemporary Dance")):
    assert C.titolo(t) == a, C.titolo(t)

assert C.titolo("Non e' Vero ma ci Credo") == "Non è Vero ma ci Credo" and C.titolo("Pane e 'nduja") == "Pane e 'nduja"
assert C.titolo("FINCHÈ GIUDICE NON CI SEPARI") == "Finché Giudice non ci Separi" and C.titolo("I'M NOT A HERO") == "I'm Not a Hero"
assert [C.genere_certo(x) and C.genere_certo(x)[1] for x in ("Prosa", "danza", "Teatro Ragazzi", "opera", "Tragedia classica", "concerto classica", "jazz", "eventi", "")] == ["Prosa", "Danza", "Prosa", "Opera", "Prosa", "Concerto di musica classica", "Concerto jazz", None, None]
# la guida ha l'artista, il circuito il titolo e gli interpreti: stessa serata
tk = lambda s: {w for w in s.lower().replace(",", " ").split() if len(w) > 2}  # noqa: E731
assert RA.stessa_serata("Nuzzo e Di Biase", "Corrado Nuzzo, Maria Di Biase", tk) and RA.stessa_serata("Ettore Bassi - Il sindaco pescatore", "Ettore Bassi", tk) and not RA.stessa_serata("Il badante", "Paolo Ruffini", tk) and not RA.stessa_serata("Aida", "", tk)

# lettore «a modello»: una riga dell'elenco basta per un teatro
v = {"url": "https://t.it/s/", "luogo": "Teatro Civico", "comune": "Vercelli", "modello": r"(?m)^(?P<data>\d{1,2} \w+ 20\d\d)(?: ore (?P<ora>[\d.]+))? - (?P<tit>.+)$"}
r = C.modello(v, "<style>x</style><p>21 gennaio 2027 - Ditegli sempre di sì</p><p>16 maggio 2027 ore 17.30 - Di Whisky e di vino</p>", O)
assert prende(r) == [("Ditegli sempre di sì", "2027-01-21", "", "Teatro Civico, Vercelli"), ("Di Whisky e di vino", "2027-05-16", "17:30", "Teatro Civico, Vercelli")], r
v = {"url": "https://t.it/s/", "luogo": "T", "comune": "C", "su": "html", "modello": r"(?s)<h1>(?P<tit>[^<]+)</h1>(?P<data>.*?)</p>"}
r = C.modello(v, "<h1>CARI GENITORI</h1>SAB 10 APRILE 2027 ORE 20:45<br/>DOM 11 APRILE 2027 ORE 18:00</p><h1>La scommessa. Dramma in...</h1>5 marzo 2027</p>", O)
assert prende(r) == [("Cari Genitori", "2027-04-10", "20:45", "T, C"), ("Cari Genitori", "2027-04-11", "18:00", "T, C"), ("La scommessa", "2027-03-05", "", "T, C")], r

# i periodi come li scrivono i teatri (26/12/2026): frecce, trattini, barre, mesi inglesi
assert dd("7 > 17 gennaio")[::10] == ["27-01-07", "27-01-17"] and dd("27 → 31 gennaio")[-1] == "27-01-31" and dd("29 gennaio / 7 febbraio")[-1] == "27-02-07" and dd("28 gennaio - 31 gennaio 2027") == ["27-01-28", "27-01-29", "27-01-30", "27-01-31"]
assert dd("12 Jan 27") == ["27-01-12"] and dd("02 May 27") == ["27-05-02"]
# interpreti: maiuscoli a parole normali, senza «di e con»; il comune scritto prima del luogo; un articolo solo non è un titolo
assert C.nomi("ENZO CASERTANO e BEATRICE FAZI") == "Enzo Casertano e Beatrice Fazi" and C.nomi("Claire & Anthony") == "Claire & Anthony" and C.nomi("BTS") == "BTS"
v = {"url": "https://t.it/s/", "luogo": "", "comune": "", "su": "html", "modello": r"<b>(?P<tit>[^<]+)</b><i>(?P<com>[^<-]+) - (?P<sede>[^<]+)</i>(?P<data>[^<]+)(?=<)"}
r = C.modello(v, "<b>Viva la mamma</b><i>Aprilia - Teatro Europa</i>8 gennaio 2027<b>Closer</b><i>Aprilia - Teatro Europa</i>9 gennaio 2027<b>Le</b><i>A - T</i>9 gennaio 2027<", O)
assert prende(r) == [("Viva la mamma", "2027-01-08", "", "Teatro Europa, Aprilia"), ("Closer", "2027-01-09", "", "Teatro Europa, Aprilia")], r

assert dd("12 martedì gennaio") == ["27-01-12"] and dd("03-01-2027") == ["27-01-03"] and C.nomi("Di Marco Show") == "Di Marco Show"
# elenco in ordine di data che comincia dalla stagione passata: il «14 maggio» in cima è già stato, quello in fondo no
v = {"url": "https://t.it/s/", "luogo": "T", "comune": "C", "in_ordine": True, "modello": r"(?m)^(?P<tit>\w+)\n(?P<data>\d+ \w+)$"}
r = C.modello(v, "<p>Vecchio</p><p>14 maggio</p><p>Oscar</p><p>28 dicembre</p><p>Fedra</p><p>23 febbraio</p><p>Finale</p><p>16 maggio</p>", O)
assert [x["titolo"] for x in r] == ["Oscar", "Fedra", "Finale"], r
v = {"url": "https://t.it/s/", "luogo": "T", "comune": "C", "avanti": True, "modello": r"(?m)^(?P<tit>\w+)\n(?P<data>\d+ \w+)$"}
assert [x["data"] for x in C.modello(v, "<p>Fedra</p><p>30 giugno</p><p>Rondine</p><p>18 settembre</p>", O)] == ["2027-06-30", "2027-09-18"]
assert C.genere_certo("Opere") == ("Teatro", "Opera")
# biglietterie SecuTix: il cinema resta fuori (avviso, giorni di fila, versione originale), il comune si ricava dalla sala
q = lambda t, d, s, x="": f'<section id="prod_1" class="p product_season_Z"><a class="title ">{t}</a><p class="sem date">{d}</p><p><span class="site">{s}</span></p>{x}</section>'  # noqa: E731
G1 = '<span class="unique"><span class="day">domenica 7 marzo 2027</span> <span class="time"> 17:30 </span></span>'
GG = '<span class="range">da <span class="day">sabato 2 gennaio 2027</span> a <span class="day">martedì 5 gennaio 2027</span></span>'
r = C.biglietteria([q("PEDALA", G1, "Teatro Zandonai") + q("FILM", GG, "Teatro Zandonai") + q("FILM", G1, "Teatro Comunale di Dambel") + q("HEXE", G1, "Teatro Zandonai", "Prima di confermare") + q("SCUSA", G1, "Teatro Comunale di Dambel") + q("KLM", G1, "Teatro Zandonai") + q("KLM VOS", G1, "Teatro Zandonai")])
assert prende(r) == [("Pedala", "2027-03-07", "17:30", "Teatro Zandonai, Rovereto"), ("Scusa", "2027-03-07", "17:30", "Teatro Comunale di Dambel, Dambel")], r

# stagioni lette in chat: il file è tutto leggibile, ogni testata ha teatro, comune vero, fonte e data
r = C.letti([open(C.FILE_LETTI, encoding="utf-8").read()])
comuni = {x.lower() for x in json.load(open(os.path.join(os.path.dirname(C.FILE_LETTI), "comuni_italia.json"), encoding="utf-8"))["comuni"]}
assert len(r) > 200 and all(x["fonte"].startswith("https://") and x["titolo"] and x["sede"].rsplit(", ", 1)[1].lower().replace("’", "'") in comuni for x in r), [x for x in r if x["sede"].rsplit(", ", 1)[1].lower().replace("’", "'") not in comuni][:3]
assert C.titolo("La tripla vita di Michele SParacino") == "La tripla vita di Michele Sparacino" and C.titolo("VIVA LA MAMMA !") == "Viva la Mamma!"
# 26/12/2026: «6 Gennaio ore 17 / 6 Gennaio ore 19» (Modica), «Ven01Gen» (Il Contato), «Fausto Leali / in concerto» (Orfeo)
v = {"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<data>(?:\d\d? \w+ ore \d\d?(?:[:.]\d\d)?\n)+)(?P<tit>[^\n]+)"}
r = C.modello(v, "<p>6 Gennaio ore 17</p><p>7 Gennaio ore 18:30</p><p>Biancaneve</p>", O)
assert [(x["data"][5:], x["ora"]) for x in r] == [("01-06", "17:00"), ("01-07", "18:30")], r
v = {"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<chi>[^\n]+)\n(?P<tit>[^\n]+)\n(?P<data>\w+)$"}
r = C.modello(v, "<p>FAUSTO LEALI</p><p>in concerto</p><p>Ven01Gen</p>", O)
assert [(x["titolo"], x["data"][5:]) for x in r] == [("Fausto Leali in concerto", "01-01")], r
r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<tit>[^\n]+)\n(?P<data>\w+)$"}, "<p>La Fanciulla di Neve</p><p>6GEN2027</p>", O)
assert [(x["titolo"], x["data"]) for x in r] == [("La Fanciulla di Neve", "2027-01-06")], r   # 26/12/2026: visitasondrio.it
r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<data>[\d.]+)\n(?P<tit>[^\n]+)$"}, "<p>09.01.27</p><p>Human Error</p>", O)
assert [(x["titolo"], x["data"]) for x in r] == [("Human Error", "2027-01-09")], r   # 27/12/2026: audiodromealiveclub.it
r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<tit>[^\n]+)\n(?P<data>\d[^\n]+)$"}, "<p>🌸 tootsie il musical 🌸</p><p>3.4.8 Aprile 2027</p>", O)
assert [(x["titolo"], x["data"]) for x in r] == [("Tootsie il musical", "2027-04-0" + g) for g in "348"], r   # 27/12/2026: Teatro ABC di Catania
r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "genere": "Classica", "modello": r"(?m)^(?P<data>\d\d \w+ \w+)\n(?P<cat>[^\n]+)\n(?P<tit>[^\n]+)$"}, "<p>08 gennaio venerdì</p><p>Concerti 2026/27</p><p>Quartetto</p><p>08 gennaio giovedì</p><p>Concerti</p><p>Vecchio</p>", O)
assert [(x["titolo"], x["data"], x["genere_certo"][0]) for x in r] == [("Quartetto", "2027-01-08", "Classica")], r   # La Fenice: il giorno della settimana dice l'anno
for t, attese in (("19. 21 gennaio", 3), ("22>24 gennaio", 3), ("20 / 24 gennaio", 5), ("12Gen / 13Gen", 2), ("16Gen/30Gen", 2)):   # Quirino, Fontana, Litta, Pordenone
    r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "modello": r"(?m)^(?P<data>\d[^\n]+)\n(?P<tit>[^\n]+)$"}, f"<p>{t.replace('>', '&gt;')}</p><p>Carmen</p>", O)
    assert len(r) == attese, (t, r)
r = C.modello({"url": "https://t.it/", "luogo": "", "comune": "Milano", "sedi": {"Litta": "Teatro Litta, Milano"}, "modello": r"(?m)^(?P<tit>[^\n]+)\n(?P<sede>Teatro Litta), (?P<data>[^\n]+)$"}, "<p>Otello</p><p>Teatro Litta, 12 gennaio</p>", O)
assert r[0]["sede"] == "Teatro Litta", r   # il comune lo dice già la voce
# 27/12/2026: due periodi con la «e» in mezzo (Teatro Troisi), le repliche di due settimane in una scheda sola (Ambra Jovinelli)
assert [d.isoformat()[5:] for d in C.date_it("17 - 20 dicembre 2026 e 1 - 3 gennaio 2027", O)] == ["12-17", "12-18", "12-19", "12-20", "01-01", "01-02", "01-03"]
r = C.modello({"url": "https://t.it/", "luogo": "T", "comune": "C", "periodo": True, "modello": r"(?m)^(?P<tit>[^\n]+)\n(?P<data>Dal [^\n]+)$"}, "<p>La Cosa Giusta</p><p>Dal 13 al 24 gennaio 2027</p>", O)
assert [(x["data"], x["fino"]) for x in r] == [("2027-01-13", "2027-01-24")], r

# ogni voce «a modello» ha l'espressione che si compila, con titolo e data
import re  # noqa: E402
for s, voci in json.load(open(os.path.join(os.path.dirname(C.FILE_LETTI), "locali_sito.json"), encoding="utf-8")).items():
    for c in voci if isinstance(voci, list) else []:
        if c.get("metodo") == "modello":
            g = re.compile(c["modello"]).groupindex
            assert "tit" in g and ("data" in g or "iso" in g) and (c.get("comune") or c.get("comune_obbligatorio")), (s, c["nome"])

# il nome lungo del Nazionale di Milano non vale a Roma
import subprocess  # noqa: E402
for s, a in (("mi", "Teatro Nazionale Italiana Assicurazioni"), ("rm", "None")):
    x = subprocess.run([sys.executable, "-B", "-c", "import aggiorna as A; print(A.STESSO_LUOGO.get('Teatro Nazionale'))", "--citta", s], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
    assert x.stdout.strip().endswith(a), (s, x.stdout[-200:], x.stderr[-300:])

print("prova_circuiti: riuscita")
