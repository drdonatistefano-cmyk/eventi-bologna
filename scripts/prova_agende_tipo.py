"""Prova (22/12/2026) delle agende pubbliche col tipo scritto dalla fonte: regole_auto.tipo_fonte, genere_con_tipo,
genere_da_tipo e il lettore OpenCity (locali_sito.m_opencity), senza rete."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS, regole_auto as RA  # noqa: E402

# 1. il tipo scritto dalla fonte
for testo, atteso in (("Mostra", "mostra"), ("Mostre/Arte", "mostra"), ("Incontri e convegni", "incontro"), ("Concerto", "spettacolo"),
                      ("Teatro ragazzi", "spettacolo"), ("Musica/Danza", "spettacolo"), ("Cinema", "altro"), ("Laboratori", "altro"),
                      ("Visite guidate", "visita"), ("Feste/Tradizioni", "altro"), ("Sport", "altro"), ("Eventi sociali", "altro"),
                      ("Evento culturale, Manifestazione artistica, Spettacolo teatrale", "spettacolo"), ("Presentazione libri", "incontro"),
                      ("Teatro/Cinema", ""), ("Evento culturale", ""), ("", ""), (None, "")):
    assert RA.tipo_fonte(testo) == atteso, (testo, RA.tipo_fonte(testo))

# 2. genere dal tipo, quando il titolo non basta
TG = {"Classica": "Concerto", "Pop e altra musica": "Concerto", "Rock": "Concerto", "Jazz": "Concerto"}
mb = lambda t: ""
assert RA.genere_da_tipo("Teatro", "Il malato", TG, mb) == ("Teatro", "Prosa") and RA.genere_da_tipo("Danza", "x", TG, mb) == ("Teatro", "Danza")
assert RA.genere_da_tipo("Concerti", "Vasco", TG, mb) == ("Pop e altra musica", "Concerto") and RA.genere_da_tipo("Sport", "x", TG, mb) is None
c = {"nome": "Agenda", "misto": True}
ev = lambda titolo, tf, cat="": {"titolo": titolo, "tipo_fonte": tf, "categorie": cat, "descrizione": ""}
assert RA.genere_con_tipo(c, ev("Mercatino di Natale", "altro"), TG, mb) == "altro, tipo scritto dalla fonte"
assert RA.genere_con_tipo(c, ev("Dialoghi sul clima", "incontro"), TG, mb) == "incontro, tipo scritto dalla fonte"
assert RA.genere_con_tipo(c, ev("Spazi cólti", "mostra"), TG, mb) == ("Pop e altra musica", "")
assert RA.genere_con_tipo(c, ev("Il malato immaginario", "spettacolo", "Teatro"), TG, mb) == ("Teatro", "Prosa"), "dal tipo, se il titolo non basta"
assert RA.genere_con_tipo(c, ev("Trio Debussy", "spettacolo", "Concerti"), TG, mb)[0] == "Classica", "dal titolo, se si riconosce"
assert RA.genere_con_tipo(c, ev("Notte bianca", "spettacolo", "Concerti"), TG, mb) == ("Pop e altra musica", "Concerto"), "«Concerti» della fonte non vuol dire classica"
assert RA.genere_con_tipo(c, ev("Laboratorio di ceramica", "spettacolo", "Teatro"), TG, mb) == "non è uno spettacolo"
# una stagione intera non è uno spettacolo con la sua data; tre giorni di repliche sì
assert "rassegna" in RA.genere_con_tipo(c, dict(ev("Teatro comunale di Pergine", "spettacolo", "Teatro"), data="2026-09-19", fino="2027-05-10"), TG, mb)
assert RA.genere_con_tipo(c, dict(ev("Il malato immaginario", "spettacolo", "Teatro"), data="2027-01-08", fino="2027-01-10"), TG, mb) == ("Teatro", "Prosa")
# il testo lungo della scheda dice che è una mostra (Sondrio: «Luigi Bracchi», la parola non è né nel titolo né nella riga breve)
assert RA.tipo_agenda("Luigi Bracchi. L'eleganza discreta del Novecento", "Fino al 31 gennaio", "La mostra antologica ripercorre la carriera del pittore valtellinese.") == "mostra"
assert RA.tipo_agenda("Concerto di Natale", "", "Durante la serata sarà visitabile la mostra dei presepi.") == "", "una parola da spettacolo nel titolo vince"
assert RA.tipo_agenda("Sondrio Natale 2026", "", "Il programma delle feste in città.") == ""
assert RA.genere_con_tipo(c, ev("Serata danzante", ""), TG, mb) == RA.genere_evento(c, ev("Serata danzante", ""), TG, mb), "senza tipo: come prima"
assert RA.genere_con_tipo(c, dict(ev("Titolo qualsiasi", ""), genere="Teatro", tipo_genere=""), TG, mb)[0] == "Teatro", "il genere scritto dalla fonte (Citynews) vale come prima"

# 2 bis. agende pubbliche senza tipo scritto: dalle parole
for (t, d), atteso in ((("Luigi Bracchi. L'eleganza discreta del Novecento", "Mostra antologica dedicata al pittore."), "mostra"),
                       (("El Costo Humano De Los Agrotoxicos", "Reportage fotografico di Pablo Piovano"), "mostra"),
                       (("Mostra dei presepi", ""), "mostra"), (("Incontro con l'autore: Paolo Cognetti", "Presentazione"), "incontro"),
                       (("Concerto di Natale", "Mostra di talenti locali"), ""), (("Consiglio comunale", "Seduta ordinaria."), ""),
                       (("Visita guidata al castello", ""), "visita"), (("Mercatino di Natale", ""), "altro")):
    assert RA.tipo_agenda(t, d) == atteso, (t, RA.tipo_agenda(t, d))

# 3. lettore OpenCity (forma vera della risposta di cultura.trentino.it del 22/12/2026)
fra = (datetime.date.today() + datetime.timedelta(days=20)).isoformat()
ieri = (datetime.date.today() - datetime.timedelta(days=200)).isoformat()
nome = lambda t: [{"name": {"ita-IT": t, "eng-GB": "x"}}]
def hit(nodo, titolo, tipo, ini, fin, luogo, comune, **altro):
    d = {"titolo": titolo, "tipo_evento": nome(tipo), "from_time": ini, "to_time": fin, "orario_svolgimento": "", "luogo_svolgimento": None,
         "luogo_della_cultura": nome(luogo) if luogo else [], "comune": nome(comune) if comune else [], "informazioni": "<p>Una serata di musica.</p>", "costi": ""}
    d.update(altro)
    return {"metadata": {"mainNodeId": nodo}, "data": {"ita-IT": d}}
RASSEGNA = hit(900000, "Generi misti 2026-2027", "Teatro", fra + "T18:30:00+01:00", None, "Teatro Comunale di Pergine", "Pergine Valsugana", rassegna=1)
P1 = {"searchHits": [RASSEGNA, hit(747996, "Spazi cólti", "Mostra", ieri + "T00:00:00+02:00", fra + "T00:00:00+01:00", "Parco delle Terme di Levico", "Levico Terme", costi="<p>Ingresso libero</p>"),
                     hit(756518, "Vulnerabili beni in Biblioteca", "Incontri e convegni", fra + "T00:00:00+01:00", None, "Biblioteca comunale", "Trento", orario_svolgimento="<p>ore 17.00</p>"),
                     {"metadata": {"mainNodeId": 1}, "data": {"ger-DE": {"titolo": "Nur Deutsch"}}}],
      "nextPageQuery": "http://www.cultura.trentino.it/api/opendata/v2/content/search/pagina2"}
P2 = {"searchHits": [hit(800001, "Orchestra Haydn", "Concerto", fra + "T20:30:00+01:00", fra + "T22:30:00+01:00", "Auditorium Santa Chiara", "Trento"),
                     hit(800002, "Concerto a Verona", "Concerto", fra + "T21:00:00+01:00", None, "Teatro Filarmonico", "Verona"),
                     hit(800003, "Senza luogo", "Concerto", fra + "T21:00:00+01:00", None, "", "Trento")], "nextPageQuery": None}
lette = []
def rete(u, n=0):
    lette.append(u)
    return u, json.dumps(P2 if u.endswith("pagina2") else P1)
LS.get = rete; LS.permesso = lambda u: True
conf = {"nome": "Trentino Cultura – agenda della provincia", "url": "https://www.cultura.trentino.it", "metodo": "opencity", "citta": "tn", "comune": "",
        "luogo_da_evento": True, "comune_obbligatorio": True, "misto": True, "tipi": True}
grezzi = LS.m_opencity(conf)
assert len(lette) == 2 and "calendar%5B%5D" in lette[0] and lette[1] == "https://www.cultura.trentino.it/api/opendata/v2/content/search/pagina2", lette
assert [g["titolo"] for g in grezzi] == ["Spazi cólti", "Vulnerabili beni in Biblioteca", "Orchestra Haydn", "Concerto a Verona", "Senza luogo"]
m = grezzi[0]
assert m["tipo_fonte"] == "mostra" and m["sede"] == "Parco delle Terme di Levico, Levico Terme" and m["ingresso"] == "gratuito" and m["data"] == ieri and m["fino"] == fra
assert m["fonte"] == "https://www.cultura.trentino.it/content/view/full/747996" and m["ora"] == ""
assert grezzi[1]["ora"] == "17:00" and grezzi[1]["tipo_fonte"] == "incontro" and grezzi[2]["ora"] == "20:30" and grezzi[2]["tipo_fonte"] == "spettacolo"
# attraverso la catena di pulizia: luogo e comune dall'evento, solo i comuni della provincia, niente evento senza luogo
ev, esito = LS.leggi(dict(conf))
assert esito == "ok" and [e["titolo"] for e in ev] == ["Spazi cólti", "Orchestra Haydn", "Vulnerabili beni in Biblioteca"] or sorted(e["titolo"] for e in ev) == ["Orchestra Haydn", "Spazi cólti", "Vulnerabili beni in Biblioteca"], [e["titolo"] for e in ev]
per = {e["titolo"]: e for e in ev}
assert per["Orchestra Haydn"]["luogo"] == "Auditorium Santa Chiara" and per["Orchestra Haydn"]["comune"] == "Trento" and per["Orchestra Haydn"]["tipo_fonte"] == "spettacolo"
assert per["Spazi cólti"]["comune"] == "Levico Terme" and per["Spazi cólti"]["ingresso"] == "gratuito" and per["Spazi cólti"]["tipo_fonte"] == "mostra"
assert "Concerto a Verona" not in per and "Senza luogo" not in per
# 4. l'API che non risponde alla prima richiesta si riprova una volta (22/12: Trentino Cultura vuota nella seconda prova)
giri = []
def rete_lenta(u, n=0):
    giri.append(u)
    return u, ("" if len(giri) == 1 else json.dumps(P2 if u.endswith("pagina2") else P1))
LS.get = rete_lenta
assert len(LS.m_opencity(dict(conf, pausa=0))) == 5 and len(giri) == 3, giri
# 27/12/2026: agende dei Comuni: pagine-contenitore e cose che non sono spettacoli restano fuori, gli spettacoli entrano
cc = {"nome": "Comune – agenda", "metodo": "comune", "misto": True}
def ec(t, a="2098-01-10", b="", d=""): return {"titolo": t, "data": a, "fino": b or a, "ora": "21:00", "descrizione": d, "tipo_fonte": "", "categorie": ""}
for t, a, b in (("Natale di spettacoli a teatro", "2098-12-01", "2099-01-06"), ("Marcia della Pace", "2098-01-01", ""), ("Karaoke Party", "2098-01-06", ""), ("Camminata di San Silvestro", "2098-12-31", "")):
    assert isinstance(RA.genere_con_tipo(cc, ec(t, a, b, "spettacolo e musica dal vivo"), TG, mb), str), t
assert isinstance(RA.genere_con_tipo(cc, ec("Concerto di Capodanno", d="concerto dell'orchestra"), TG, mb), tuple)
assert isinstance(RA.genere_con_tipo(cc, ec("Finale di partita", d="Spettacolo teatrale"), TG, mb), tuple)
import locali_sito as LS27
assert LS27.pulisci_titolo("Rassegna Teatrale 26/27: Terzo Tempo")[0] == "Terzo Tempo" and LS27.pulisci_titolo("Rassegna teatrale")[0] == "Rassegna teatrale"
print("prova_agende_tipo: riuscita")
