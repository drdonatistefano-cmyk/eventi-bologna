"""Prova di film_wikidata.py e della pulizia dei titoli in cinema_auto.py (5/12/2026), senza rete: risposte finte.
- un film con la voce di Wikipedia e senza genere/regia viene completato (regia, genere nella parola della guida, paese,
  anno, durata, interpreti);
- i campi che ci sono già non si toccano; un film letto si ricorda e non si rilegge;
- titoli: «26Â° River to River - 52 Blue» → «52 Blue» per la ricerca, codifica sbagliata riparata."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_wikidata as W
import cinema_auto as CA

DIFETTI = []
CHIAMATE = []
RISPOSTE = {
    "pageprops": {"query": {"pages": {"1": {"pageprops": {"wikibase_item": "Q1"}}}}},
    "claims": {"entities": {"Q1": {"claims": {
        "P57": [{"mainsnak": {"datavalue": {"value": {"id": "Q10"}}}}],
        "P136": [{"mainsnak": {"datavalue": {"value": {"id": "Q20"}}}}, {"mainsnak": {"datavalue": {"value": {"id": "Q21"}}}}],
        "P495": [{"mainsnak": {"datavalue": {"value": {"id": "Q30"}}}}],
        "P577": [{"mainsnak": {"datavalue": {"value": {"time": "+2025-11-27T00:00:00Z"}}}}],
        "P2047": [{"mainsnak": {"datavalue": {"value": {"amount": "+98", "unit": "http://www.wikidata.org/entity/Q7727"}}}}],
        "P161": [{"mainsnak": {"datavalue": {"value": {"id": f"Q4{i}"}}}} for i in range(4)]}}}},
    "labels": {"entities": {"Q10": {"labels": {"it": {"value": "Ficarra e Picone"}}}, "Q20": {"labels": {"it": {"value": "film commedia"}}},
                            "Q21": {"labels": {"it": {"value": "film drammatico"}}}, "Q30": {"labels": {"it": {"value": "Italia"}}},
                            "Q40": {"labels": {"it": {"value": "Salvatore Ficarra"}}}, "Q41": {"labels": {"it": {"value": "Valentino Picone"}}},
                            "Q42": {"labels": {"en": {"value": "Anna Rossi"}}}}},
}


def scarica(url):
    CHIAMATE.append(url)
    if "pageprops" in url: return json.dumps(RISPOSTE["pageprops"])
    if "props=claims" in url: return json.dumps(RISPOSTE["claims"])
    if "props=labels" in url: return json.dumps(RISPOSTE["labels"])
    raise AssertionError("indirizzo inatteso " + url)


with tempfile.TemporaryDirectory() as tmp:
    W.CACHE = os.path.join(tmp, "film_wikidata.json")
    d = {"sale": [{"film": [
        {"titolo": "È andata così", "scheda": "https://it.wikipedia.org/wiki/%C3%88_andata_cos%C3%AC_%28film%29"},
        {"titolo": "Già completo", "genere": "Horror", "regia": "Tizio", "interpreti": "Caio", "scheda": "https://it.wikipedia.org/wiki/X"},
        {"titolo": "Mezzo", "genere": "Animazione", "scheda": "https://it.wikipedia.org/wiki/%C3%88_andata_cos%C3%AC_%28film%29"},
        {"titolo": "Senza voce"},
        {"titolo": "Senza interpreti", "genere": "Commedia", "regia": "Ficarra e Picone", "scheda": "https://it.wikipedia.org/wiki/%C3%88_andata_cos%C3%AC_%28film%29"}]}]}
    log = []
    n = W.arricchisci(d, log, scarica, attesa=0)
    f = d["sale"][0]["film"]
    atteso = {"regia": "Ficarra e Picone", "genere": "Commedia, Drammatico", "paese": "Italia", "anno": 2025, "durata": 98,
              "interpreti": "Salvatore Ficarra, Valentino Picone e Anna Rossi"}
    for k, v in atteso.items():
        if f[0].get(k) != v: DIFETTI.append(f"{k}: «{f[0].get(k)}» invece di «{v}»")
    if f[1].get("genere") != "Horror" or "paese" in f[1]: DIFETTI.append("ha toccato un film già completo")
    if f[2].get("genere") != "Animazione" or f[2].get("regia") != "Ficarra e Picone": DIFETTI.append(f"campi esistenti non rispettati: {f[2]}")
    if len(f[3]) != 1: DIFETTI.append("ha toccato un film senza voce di Wikipedia")
    if f[4].get("interpreti") != "Salvatore Ficarra, Valentino Picone e Anna Rossi" or f[4].get("genere") != "Commedia":
        DIFETTI.append(f"film con regia e genere: interpreti non completati o campi cambiati: {f[4]}")   # 8/12/2026
    if n != 1: DIFETTI.append(f"completati {n} invece di 1 (il secondo è già completo, il terzo aveva già il genere)")
    prima = len(CHIAMATE)
    W.arricchisci({"sale": [{"film": [{"titolo": "di nuovo", "scheda": f[0]["scheda"]}]}]}, [], scarica, attesa=0)
    if len(CHIAMATE) != prima: DIFETTI.append("un film già letto è stato riletto")
    if not os.path.exists(W.CACHE): DIFETTI.append("memoria dei film non scritta")

for t, atteso in [("26Â° River to River - 52 Blue", "52 Blue"), ("Starlet - Rassegna Sean Baker", "Starlet"),
                  ("Il Gruffalò + la Strega Autism Friendly", "Il Gruffalò"), ("È andata così", "È andata così"),
                  ("Hunger Games - L'alba sulla mietitura", "Hunger Games - L'alba sulla mietitura"),
                  ("Rocky in", "Rocky"), ("Kiki – Consegne a Domicilio in", "Kiki – Consegne a Domicilio")]:   # 8/12/2026, Firenze
    if CA.titolo_pulito(t) != atteso: DIFETTI.append(f"titolo_pulito({t!r}) = {CA.titolo_pulito(t)!r}, atteso {atteso!r}")
import re as _re
if _re.sub(r"\(([^()]{2,40})\)\s*(?=\1)", "", "Spider-Man: (Brand New) Brand New Day").strip() != "Spider-Man: Brand New Day": DIFETTI.append("parentesi ripetuta non tolta")
if "re.sub(r\"\\(([^()]{2,40})\\)\\s*(?=\\1)\"" not in open(CA.__file__, encoding="utf-8").read(): DIFETTI.append("cinema_auto non toglie la parentesi ripetuta")
if not CA.NON_FILM.search("Galliera Prenotazioni") or CA.NON_FILM.search("È andata così"): DIFETTI.append("NON_FILM sbagliato")
if CA.rassegna_di("26° River to River - Calorie") != "26° River to River" or CA.rassegna_di("È andata così"): DIFETTI.append("rassegna_di sbagliata")
if 'f["descrizione"] = f"Proiezione della rassegna' not in open(CA.__file__, encoding="utf-8").read(): DIFETTI.append("film di rassegna senza descrizione")
if CA.ripara("26Â° River to River") != "26° River to River": DIFETTI.append("ripara non ripara «Â°»")
if W.genere_guida("film d'animazione") != "Animazione" or W.genere_guida("film di fantascienza") != "Fantascienza":
    DIFETTI.append("generi di Wikidata non tradotti nelle parole della guida")

_cm = '{"@type":"ScreeningEvent","name":"Rocky in versione originale","startDate":"%sT21:00:00+01:00"}' % CA.datetime.date.today().isoformat()
_f = CA.leggi_cinemap(_cm, "https://www.cinemap.it/firenze/cinema/adriano-firenze", CA.datetime.date.today())
if not _f or _f[0]["titolo"] != "Rocky" or not _f[0].get("versione"): DIFETTI.append(f"cinemap: «Rocky in versione originale» letto come {[x.get('titolo') for x in _f]}")
if 'f.get("genere") and f.get("regia") and f.get("interpreti")' not in open(W.__file__, encoding="utf-8").read(): DIFETTI.append("i film con regia e genere ma senza interpreti non si completano")
if DIFETTI:
    print("prova_film_wikidata: FALLITA"); [print("  -", x) for x in DIFETTI]; sys.exit(1)
print("prova_film_wikidata: riuscita")
