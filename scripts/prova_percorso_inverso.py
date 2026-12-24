"""Prova (15/12/2026) del percorso inverso, senza rete: scelta dei luoghi e riconoscimento dei calendari."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import percorso_inverso as PI  # noqa: E402
cen = [{"nome": "Teatro Duni", "comune": "Matera", "cat": "teatro", "sito": "https://www.teatroduni.it/"},
       {"nome": "Cinema", "comune": "Matera", "cat": "cinema", "sito": "https://www.mymovies.it/cinema/x"},       # non è un sito proprio
       {"nome": "Già letto", "comune": "Matera", "cat": "teatro", "sito": "https://www.letto.it/", "coperto": True},
       {"nome": "Museo", "comune": "Matera", "cat": "museo", "sito": "https://www.musma.it/"}]
pl = [{"nome": "museo doppione", "comune_places": "matera-mt", "sito": "https://musma.it/chi-siamo"},
      {"nome": "palazzo lanfranchi", "comune_places": "matera-mt", "sito": "https://www.palazzo.it/"}]
c = PI.candidati("mt", cen, pl, {"letto.it"})
assert [x["nome"] for x in c] == ["Teatro Duni", "Museo", "palazzo lanfranchi"], c
assert PI.eventi_ld('<script type="application/ld+json">{"@graph":{"@type":"Event","startDate":"2027-01-10"}}</script>', "2026-12-15") == 1
assert PI.eventi_ld('<script type="application/ld+json">[{"@type":"Event","startDate":"2025-01-10"}]</script>', "2026-12-15") == 0
assert PI.ics_futuri("BEGIN:VCALENDAR\nDTSTART;VALUE=DATE:20270105\nDTSTART:20250101T100000\nEND:VCALENDAR", "2026-12-15") == 1
risposte = {"https://www.teatroduni.it/wp-json/tribe/events/v1/events?per_page=20&start_date=2026-12-15": json.dumps({"events": [{}, {}]}),
            "https://www.teatroduni.it/wp-json/wp/v2/types": json.dumps({"post": {"rest_base": "posts"}, "spettacolo": {"rest_base": "spettacoli"}})}
risposte["https://www.teatroduni.it/wp-json/wp/v2/spettacoli?per_page=5&_fields=title,modified,link"] = json.dumps([{"title": {"rendered": "Amleto"}, "modified": "2026-12-01T10:00:00"}])
tr = PI.guarda(cen[0], lambda u: (200, risposte.get(u, "")), "2026-12-15")
assert {t["metodo"] for t in tr} == {"tribe", "wp"} and tr[0]["futuri"] == 2, tr
w = [t for t in tr if t["metodo"] == "wp"][0]
assert w["url"].endswith("/wp-json/wp/v2/spettacoli") and w["ultima"] == "2026-12-01" and w["esempi"] == [["2026-12-01", "Amleto"]], w
assert PI.esempi_ics("BEGIN:VEVENT\nDTSTART:20270105T200000\nSUMMARY:Concerto\nEND:VEVENT\nBEGIN:VEVENT\nDTSTART:20250101\nSUMMARY:Vecchio\nEND:VEVENT", "2026-12-15") == [["2027-01-05", "Concerto"]]
assert PI.esempi_ld('<script type="application/ld+json">{"@type":"Event","name":"Luce","startDate":"2027-01-10"}</script>', "2026-12-15") == [["2027-01-10", "Luce"]]
# un tipo «evento» senza schede non conta più
assert {t["metodo"] for t in PI.guarda(cen[0], lambda u: (200, risposte.get(u, "") if "spettacoli?" not in u else "[]"), "2026-12-15")} == {"tribe"}

# ---------- 22/12/2026: accensione automatica e riparazione delle fonti in pausa ----------
import regole_auto  # noqa: F401,E402  (voce_lettore lo usa)
# quanti luoghi hanno lo stesso sito
c2 = PI.candidati("mt", [{"nome": "Biblioteca", "comune": "Matera", "cat": "biblioteca", "sito": "https://www.comune.x.it/bib"},
                         {"nome": "Museo", "comune": "Matera", "cat": "museo", "sito": "https://www.comune.x.it/museo"}], [], set())
assert len(c2) == 1 and c2[0]["quanti"] == 2, c2
# luoghi scritti negli eventi
assert PI.sedi_tribe([{"venue": {"venue": "Teatro delle Muse", "city": "Ancona"}}, {"venue": {"venue": "Teatro Sperimentale", "city": "Ancona"}}, {"venue": []}]) == ["Teatro Sperimentale, Ancona", "Teatro delle Muse, Ancona"]
assert PI.sedi_ics("BEGIN:VEVENT\nDTSTART:20270105T200000\nLOCATION:Sala Rossa\\, Via Roma 1\nEND:VEVENT\nBEGIN:VEVENT\nDTSTART:20250105\nLOCATION:Vecchia\nEND:VEVENT", "2026-12-22") == ["Sala Rossa, Via Roma 1"]
assert PI.sedi_ld('<script type="application/ld+json">[{"@type":"Event","startDate":"2027-01-10","location":{"name":"Teatro Verdi"}},{"@type":"Event","startDate":"2020-01-10","location":{"name":"Vecchio"}}]</script>', "2026-12-22") == ["Teatro Verdi"]
OGGI = "2026-12-22"
tr = lambda **k: dict({"metodo": "ics", "url": "https://www.museoman.it/?ical=1", "futuri": 5, "esempi": [["2027-01-10", "Concerto d'inverno"]], "sedi": [], "titolo_sito": ""}, **k)
# il sito è suo: parola forte nel dominio, nel titolo o nei luoghi degli eventi; un nome comune vuole tipo e comune insieme
man = {"nome": "Museo d'arte della provincia di Nuoro", "comune": "Nuoro", "cat": "museo", "da": "censimento", "sito": "http://www.museoman.it/"}
assert not PI.suo(man, tr()) and PI.suo(man, tr(titolo_sito="MAN – Museo d'Arte Provincia di Nuoro"))
bib = {"nome": "Biblioteca Comunale di Settimo San Pietro", "comune": "Settimo San Pietro", "cat": "biblioteca", "da": "censimento"}
assert not PI.suo(bib, tr(url="https://www.muasinnai.com/?ical=1", titolo_sito="MUA – Museo e archivio di Sinnai")), "sito di un altro luogo"
carpi = {"nome": "Teatro Comunale", "comune": "Carpi", "cat": "teatro", "da": "censimento"}
assert PI.suo(carpi, tr(url="https://teatrocarpi.it/?ical=1")) and not PI.suo(carpi, tr(url="https://www.spettacoli.it/?ical=1"))
assert PI.suo({"nome": "Museo Diocesano", "comune": "Matera"}, tr(url="https://x.it/", sedi=["Museo Diocesano"])) is False   # solo parole comuni: non basta
# voce del lettore: regole prudenti
v, perche = PI.voce_lettore("nu", man, tr(titolo_sito="MAN Museo d'Arte Provincia di Nuoro"), OGGI)
assert v and v["metodo"] == "ics" and v["misto"] and v["nome"] == man["nome"] and v["comune"] == "Nuoro" and not v.get("luogo_da_evento"), v
assert PI.voce_lettore("nu", man, tr(), OGGI) == (None, "non si capisce se il sito è di questo luogo (nome assente da dominio, titolo ed eventi)")
assert PI.voce_lettore("nu", dict(man, cat="cinema"), tr(), OGGI)[0] is None
assert "eventi futuri" in PI.voce_lettore("nu", man, tr(futuri=2), OGGI)[1]
assert "chiusure" in PI.voce_lettore("nu", man, tr(esempi=[["2027-01-01", "Museo chiuso"], ["2027-01-02", "Corso di ceramica"]]), OGGI)[1]
assert "senza lettore" in PI.voce_lettore("nu", man, tr(metodo="wp"), OGGI)[1]
assert "chiusure" in PI.voce_lettore("mt", man, tr(esempi=[["2026-12-24", "Santa Messa"], ["2026-12-25", "Santa Messa di Natale"]]), OGGI)[1], "il calendario delle messe non è un cartellone"
# calendario di più luoghi dello stesso comune → agenda, col comune del sito; con altri comuni → il comune deve essere scritto
muse = {"nome": "Teatro Sperimentale Lirio Arena", "comune": "Ancona", "cat": "teatro", "da": "censimento"}
v, _ = PI.voce_lettore("an", muse, tr(metodo="tribe", url="https://www.teatrodellemuse.org/", sedi=["Teatro delle Muse, Ancona", "Teatro Sperimentale, Ancona"]), OGGI, ["Ancona", "Jesi"])
assert v["nome"] == "Agenda – teatrodellemuse.org" and v["luogo_da_evento"] and v["comune"] == "Ancona" and not v.get("comune_obbligatorio") and v["url"] == "https://www.teatrodellemuse.org", v
assert v.get("genere") == "Teatro" and "misto" not in v, "il calendario di un teatro: ciò che non è musica è Teatro"
assert PI.voce_lettore("ts", dict(man, cat="biblioteca"), tr(titolo_sito="MAN Museo Provincia", esempi=[["2027-01-10", "Razstava Aline Likar – leplj"], ["2027-01-11", "Onkraj obzorja, več"]]), OGGI)[1] == "titoli non in italiano"
v, _ = PI.voce_lettore("an", muse, tr(sedi=["Teatro delle Muse, Ancona", "Teatro Pergolesi, Jesi"]), OGGI, ["Ancona", "Jesi"])
assert v["comune"] == "" and v["comune_obbligatorio"] and v["citta"] == "an", v
# sito condiviso da più luoghi: agenda se gli eventi dicono dove, altrimenti niente
assert PI.voce_lettore("fc", dict(muse, quanti=3), tr(sedi=[]), OGGI)[1].startswith("sito condiviso")
assert PI.voce_lettore("fc", dict(muse, quanti=3), tr(sedi=["Piazza Ricasoli"]), OGGI)[0]["luogo_da_evento"]
# accendi: un dominio una volta sola in tutta la guida, mai un sito già letto, mai due lettori con lo stesso nome
mem = {"province": {"nu": [dict(man, trovati=[tr(titolo_sito="MAN Museo d'Arte Provincia di Nuoro")])],
                    "ss": [dict(man, comune="Sassari", trovati=[tr(titolo_sito="MAN Museo d'Arte Provincia di Nuoro")])],
                    "ca": [{"nome": "Teatro Già Letto", "comune": "Cagliari", "cat": "teatro", "da": "censimento", "sito": "https://letto.it/",
                            "trovati": [tr(url="https://letto.it/?ical=1")]}]}}
letti = {"ca": [{"nome": "Altro", "url": "https://letto.it/programma", "metodo": "elenco"}]}
acc, salt = PI.accendi(mem, letti, OGGI)
assert [(s, v["nome"]) for s, v in acc] == [("nu", man["nome"])] and letti["nu"][0]["url"].endswith("?ical=1") and "ss" not in letti, (acc, salt)
assert PI.accendi(mem, letti, OGGI) == ([], []), "rilanciato due volte non fa doppioni"
# fonti in pausa: solo i siti dei luoghi, non le famiglie uguali per tutte le province
letti = {"bo": [{"nome": "Teatro Dehon", "url": "https://www.teatrodehon.it/stagione/", "metodo": "elenco", "comune": "Bologna", "scopri": False},
                {"nome": "Il Tacco di Bacco – concerti", "url": "https://iltaccodibacco.it/x/", "metodo": "jsonld", "standard": True},
                {"nome": "Xceed – serate e club", "url": "https://xceed.me/it/bologna/events", "metodo": "elenco"},
                {"nome": "Attivo", "url": "https://attivo.it/", "metodo": "elenco"}]}
pausa = {"bo": ["Teatro Dehon", "Il Tacco di Bacco – concerti", "Xceed – serate e club"]}
dr = PI.da_riparare(letti, pausa)
assert [v["nome"] for _, v in dr] == ["Teatro Dehon"], dr
# 24/12/2026: le fonti ACCESE cadute a zero di colpo si guardano subito (non dopo tre giri a zero); non le standard, non
# quelle già in pausa, non chi dava poco anche prima, non chi ha solo un errore di lettura
r = lambda *n: [{"data": f"2026-12-{10 + i:02d}", "sul_sito": x, "esito": "ok"} for i, x in enumerate(n)]
resa = {"bo": {"Attivo": r(47, 49, 47, 0), "Teatro Dehon": r(20, 20, 20, 0), "Il Tacco di Bacco – concerti": r(50, 50, 50, 0), "Xceed – serate e club": r(30, 30, 30, 0)}}
assert [v["nome"] for _, v in PI.cadute(letti, resa, pausa)] == ["Attivo"], PI.cadute(letti, resa, pausa)
for storia in (r(47, 49, 47, 45), r(3, 2, 4, 0), r(47, 0), r(0, 9, 9, 0, 0, 0, 0)):
    assert PI.cadute(letti, {"bo": {"Attivo": storia}}, pausa) == [], storia
assert PI.cadute(letti, {"bo": {"Attivo": r(47, 49, 47) + [{"data": "2026-12-24", "sul_sito": 0, "esito": "errore: x"}]}}, pausa) == []
# ripara: non risponde / senza calendario / riparata col metodo giusto (un rilancio non cambia più niente)
assert PI.ripara(letti["bo"][0], lambda u: (0, ""), OGGI) == ("non risponde", None)
assert PI.ripara(letti["bo"][0], lambda u: (200, "<html><title>Teatro Dehon</title></html>"), OGGI) == ("senza calendario leggibile", None)
ics = "BEGIN:VCALENDAR\n" + "".join("BEGIN:VEVENT\nDTSTART:202701%02dT210000\nSUMMARY:Spettacolo %d\nEND:VEVENT\n" % (d, d) for d in (10, 11, 12)) + "END:VCALENDAR"
rete = lambda u: (200, ics if u == "https://www.teatrodehon.it/?ical=1" else "<html><title>Teatro Dehon</title></html>")
stato, nuova = PI.ripara(letti["bo"][0], rete, OGGI)
assert stato == "riparata" and nuova["metodo"] == "ics" and nuova["url"] == "https://www.teatrodehon.it/?ical=1" and nuova["nome"] == "Teatro Dehon" and "scopri" not in nuova and "riparata da sola" in nuova["nota_riparata"], (stato, nuova)
assert PI.ripara(nuova, rete, OGGI) == ("calendario leggibile, lettore da guardare", None)
# il calendario deve essere del locale: non quello di tutti i locali del sito che lo ospita, né quello di un sito con un altro nome
ld_tanti = "".join('<script type="application/ld+json">{"@type":"Event","name":"Serata %d","startDate":"2027-01-1%d","location":{"name":"%s"}}</script>' % (i, i, n) for i, n in enumerate(("Priscilla Club", "Hall", "Cube Club")))
pris = {"nome": "Priscilla Club", "comune": "Mantova", "url": "https://rivieradisco.it/tickets/priscilla-club-disco/", "metodo": "jsonld"}
assert PI.ripara(pris, lambda u: (200, ld_tanti if u == "https://rivieradisco.it/tickets/priscilla-club-disco/" else "<html><title>Riviera Disco</title></html>"), OGGI) == ("il sito ha il calendario di più luoghi", None)
altro = {"nome": "Teatro Verdi", "comune": "Pisa", "url": "https://www.spettacoli-toscana.it/verdi/", "metodo": "elenco"}
rete2 = lambda u: (200, ics if u == "https://www.spettacoli-toscana.it/?ical=1" else "<html><title>Spettacoli in Toscana</title></html>")
assert PI.ripara(altro, rete2, OGGI) == ("il calendario trovato non porta il nome del locale", None)
# salute: lo stato e da quante volte
sal = {}
PI.segna_salute(sal, "bo", "Teatro Dehon", "non risponde", "2026-12-20"); PI.segna_salute(sal, "bo", "Teatro Dehon", "non risponde", "2026-12-27")
assert sal["bo"]["Teatro Dehon"] == {"stato": "non risponde", "dal": "2026-12-20", "visto": "2026-12-27", "volte": 2}, sal
PI.segna_salute(sal, "bo", "Teatro Dehon", "non risponde", "2026-12-27")
assert sal["bo"]["Teatro Dehon"]["volte"] == 2, "lo stesso giorno non conta due volte"
PI.segna_salute(sal, "bo", "Teatro Dehon", "riparata", "2027-01-03")
assert sal["bo"]["Teatro Dehon"] == {"stato": "riparata", "dal": "2027-01-03", "visto": "2027-01-03", "volte": 1}
# la sede degli eventi «tribe» porta anche la città (serve alle agende di più luoghi)
import locali_sito as LS2  # noqa: E402
assert LS2.sede_tribe({"venue": "Teatro Sperimentale", "city": "Ancona"}) == "Teatro Sperimentale, Ancona" and LS2.sede_tribe([]) == "" and LS2.sede_tribe({"venue": "Sala &amp; Co"}) == "Sala & Co"

# ---------- 22/12/2026: censimento dei siti dei comuni ----------
import re  # noqa: E402
wd = {"results": {"bindings": [{"istat": {"value": "014061"}, "nome": {"value": "Sondrio"}, "sito": {"value": "http://www.provincia.so.it/sondrio"}},
                               {"istat": {"value": "014061"}, "nome": {"value": "Sondrio"}, "sito": {"value": "https://www.comune.sondrio.it/"}},
                               {"istat": {"value": "14"}, "nome": {"value": "Sondrio"}, "sito": {"value": "https://www.provincia.so.it/"}},        # la provincia, non il comune
                               {"istat": {"value": "999999"}, "nome": {"value": "Paese Inventato"}, "sito": {"value": "https://x.it/"}},
                               {"istat": {"value": "108033"}, "nome": {"value": "Monza"}, "sito": {"value": "https://www.comune.monza.it"}}]}}
assert PI.siti_dei_comuni(wd, {"Sondrio": "SO", "Monza": "MB"}) == {"so": {"Sondrio": "https://www.comune.sondrio.it/"}, "mb": {"Monza": "https://www.comune.monza.it"}}
# guarda_comune: sito giù, sito senza elenco, modello nazionale (conta solo eventi in arrivo con data e luogo), io-Comune
scheda = lambda t, d, l: {"titolo": t, "data": d, "fino": d, "ora": "", "luogo": l, "indirizzo": "", "descrizione": "", "ingresso": ""}
el = lambda f, h: {u: {"cat": "", "date": ("", "")} for u in re.findall(r'href="([^"]+/eventi/[a-z-]+/)"', h)} if "eventi/" in f else {}
SITO = {"https://comune.x.it/": '<a href="/vivere-il-comune/eventi/">Eventi</a>',
        "https://comune.x.it/vivere-il-comune/eventi/": '<a href="https://comune.x.it/eventi/uno/">1</a><a href="https://comune.x.it/eventi/due/">2</a><a href="https://comune.x.it/eventi/tre/">3</a>',
        "https://comune.x.it/eventi/uno/": "UNO", "https://comune.x.it/eventi/due/": "DUE", "https://comune.x.it/eventi/tre/": "TRE"}
SCHEDE = {"UNO": scheda("Concerto di Natale", "2026-12-26", "Teatro Sociale"), "DUE": scheda("Vecchio", "2026-07-30", "Piazza"), "TRE": scheda("Senza luogo", "2027-01-05", ""), "": scheda("", "", "")}
rete = lambda u: (u, SITO.get(u, ""))
r = PI.guarda_comune("https://comune.x.it/", rete, OGGI, el, lambda h: SCHEDE.get(h, SCHEDE[""]))
assert r == {"metodo": "comune", "url": "https://comune.x.it/vivere-il-comune/eventi/", "schede": 3, "futuri": 2,
             "esempi": [["2026-12-26", "Concerto di Natale", "Teatro Sociale"], ["2027-01-05", "Senza luogo", ""]]}, r   # senza luogo scritto il comune fa da luogo
assert PI.guarda_comune("https://giu.it/", lambda u: (u, ""), OGGI, el, None) is None
# l'elenco con gli eventi schema.org (siti «it-it/appuntamenti»): lettore «jsonld»; il collegamento della prima pagina vale anche con le maiuscole
ldc = '<script type="application/ld+json">[{"@type":"Event","name":"Concerto di Capodanno","startDate":"2027-01-01","location":{"name":"Salone"}}]</script>'
r = PI.guarda_comune("https://www.comune.y.it/", lambda u: (u, '<a href="/it-it/appuntamenti">Appuntamenti</a>' if u.endswith(".it/") else (ldc if u.endswith("/it-it/appuntamenti") else "")), OGGI, el, None)
assert r["metodo"] == "jsonld" and r["url"] == "https://www.comune.y.it/it-it/appuntamenti" and r["futuri"] == 1, r
oc = {"https://www.comune.z.it/": '<a href="/Vivere-il-comune/Eventi">Eventi</a>', "https://www.comune.z.it/Vivere-il-comune/Eventi": "ELENCO"}
r = PI.guarda_comune("https://www.comune.z.it/", lambda u: (u, oc.get(u, "")), OGGI, lambda f, h: {"https://www.comune.z.it/Vivere-il-comune/Eventi/DRONE-SHOW": {"cat": "", "date": ("", "")}} if h == "ELENCO" else {},
                     lambda h: scheda("Drone show", "2026-12-31", ""))
assert r["metodo"] == "comune" and r["url"].endswith("/Vivere-il-comune/Eventi") and r["futuri"] == 1, r
assert PI.guarda_comune("https://comune.x.it/", lambda u: (u, "<html>benvenuti</html>" if u == "https://comune.x.it/" else ""), OGGI, el, None) is None
plone = lambda u: (u.replace("comune.re.it", "comune.reggioemilia.it") if u == "https://www.comune.re.it/" else u,
                   '<div id="app" class="plone">io-comune</div>' if "++api++" not in u else json.dumps({"items_total": 108, "items": [{"title": "Macbeth"}]}))
r = PI.guarda_comune("https://www.comune.re.it/", plone, OGGI, el, None)
assert r["metodo"] == "plone" and r["url"] == "https://www.comune.reggioemilia.it" and r["futuri"] == 108, r
# accendi_comuni: solo con eventi in arrivo, un sito una volta sola, niente doppioni al secondo lancio
ag = {"province": {"so": [{"comune": "Sondrio", "sito": "https://www.comune.sondrio.it/", "metodo": "comune", "url": "https://comune.sondrio.it/vivere-il-comune/eventi/", "futuri": 3, "schede": 6},
                          {"comune": "Tirano", "sito": "https://www.comune.tirano.so.it/", "metodo": "comune", "url": "https://www.comune.tirano.so.it/eventi/", "futuri": 0, "schede": 4}],
                   "re": [{"comune": "Reggio nell'Emilia", "sito": "https://www.comune.re.it/", "metodo": "plone", "url": "https://www.comune.reggioemilia.it", "futuri": 108, "schede": 108}],
                   "po": [{"comune": "Prato", "sito": "https://www.comune.prato.it/", "metodo": "comune", "url": "https://www.comune.prato.it/it/eventi/", "futuri": 5, "schede": 9}]}}
letti = {"po": [{"nome": "Magnolfi Nuovo", "url": "https://www.comune.prato.it/it/vivere-il-comune/eventi/pagina4213.html", "metodo": "elenco"}]}
acc, salt = PI.accendi_comuni(ag, letti, OGGI)
assert [(s, v["nome"], v["metodo"]) for s, v in acc] == [("so", "Comune di Sondrio – agenda", "comune"), ("re", "Comune di Reggio nell'Emilia – agenda", "plone")], acc
assert salt == [("so", "Tirano", "nessun evento in arrivo letto bene")] and len(letti["po"]) == 1, (salt, letti["po"])
v = letti["so"][0]
assert v["comune"] == "Sondrio" and v["citta"] == "so" and v["luogo_da_evento"] and v["misto"] and v["tipi"] and "accesa da sola" in v["nota"], v
assert PI.accendi_comuni(ag, letti, OGGI)[0] == [], "rilanciato non fa doppioni"
print("prova_percorso_inverso: riuscita")
