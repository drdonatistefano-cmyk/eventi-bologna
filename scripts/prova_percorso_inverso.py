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
print("prova_percorso_inverso: riuscita")
