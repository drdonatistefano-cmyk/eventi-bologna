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
# calendario di più luoghi dello stesso comune → agenda, col comune del sito; con altri comuni → il comune deve essere scritto
muse = {"nome": "Teatro Sperimentale Lirio Arena", "comune": "Ancona", "cat": "teatro", "da": "censimento"}
v, _ = PI.voce_lettore("an", muse, tr(metodo="tribe", url="https://www.teatrodellemuse.org/", sedi=["Teatro delle Muse, Ancona", "Teatro Sperimentale, Ancona"]), OGGI, ["Ancona", "Jesi"])
assert v["nome"] == "Agenda – teatrodellemuse.org" and v["luogo_da_evento"] and v["comune"] == "Ancona" and not v.get("comune_obbligatorio") and v["url"] == "https://www.teatrodellemuse.org", v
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
# ripara: non risponde / senza calendario / riparata col metodo giusto (un rilancio non cambia più niente)
assert PI.ripara(letti["bo"][0], lambda u: (0, ""), OGGI) == ("non risponde", None)
assert PI.ripara(letti["bo"][0], lambda u: (200, "<html><title>Teatro Dehon</title></html>"), OGGI) == ("senza calendario leggibile", None)
ics = "BEGIN:VCALENDAR\n" + "".join("BEGIN:VEVENT\nDTSTART:202701%02dT210000\nSUMMARY:Spettacolo %d\nEND:VEVENT\n" % (d, d) for d in (10, 11, 12)) + "END:VCALENDAR"
rete = lambda u: (200, ics if u == "https://www.teatrodehon.it/?ical=1" else "<html><title>Teatro Dehon</title></html>")
stato, nuova = PI.ripara(letti["bo"][0], rete, OGGI)
assert stato == "riparata" and nuova["metodo"] == "ics" and nuova["url"] == "https://www.teatrodehon.it/?ical=1" and nuova["nome"] == "Teatro Dehon" and "scopri" not in nuova and "riparata da sola" in nuova["nota_riparata"], (stato, nuova)
assert PI.ripara(nuova, rete, OGGI) == ("calendario leggibile, lettore da guardare", None)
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
print("prova_percorso_inverso: riuscita")
