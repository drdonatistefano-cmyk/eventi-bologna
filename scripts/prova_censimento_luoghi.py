"""Prova (6/12/2026): il censimento dei luoghi (scripts/censimento_luoghi.py), senza rete.

Controlla che:
- nomi diversi dello stesso luogo si riconoscano («Cinema Teatro San Rocco» = «San Rocco») e luoghi diversi no
  («UCI Cinemas Meridiana» ≠ «UCI Cinemas Bicocca», «Palazzo Vecchio» ≠ «Arena Cappuccine»);
- lo stesso luogo trovato da OpenStreetMap, Wikidata e MyMovies diventi uno solo, con tutte le fonti;
- il confronto con la guida segni «già nella guida» quello che c'è (anche con nome diverso ma stesso posto) e lasci
  «da guardare» il resto: il caso vero del 6/12 è Palazzo Vecchio di Bagnacavallo (film oggi su MyMovies, assente);
- un cinema con film oggi abbia la priorità più alta, uno senza film la più bassa;
- LEGGIMI.md si scriva con i buchi;
- il flusso «Censimento dei luoghi» esista, giri il 1° del mese e salvi dati/censimento_luoghi."""
import os, re, shutil, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import censimento_luoghi as C  # noqa: E402
DIFETTI = []


def atteso(cosa, ok):
    if not ok:
        DIFETTI.append(cosa)


atteso("San Rocco", C.stesso_nome("Cinema Teatro San Rocco", "San Rocco", "Lugo"))
atteso("UCI Meridiana ≠ Bicocca", not C.stesso_nome("UCI Cinemas Meridiana", "Uci Cinemas Bicocca"))
atteso("Palazzo Vecchio ≠ Arena Cappuccine", not C.stesso_nome("Palazzo Vecchio", "Cinema Arena Cappuccine", "Bagnacavallo"))
atteso("Lumière = Cinema Lumière", C.stesso_nome("Lumière", "Cinema Lumière"))
atteso("slug di mymovies", C.slug_mm("Sant'Agata sul Santerno") == "santagatasulsanterno")

grezzi = [
    {"nome": "Cinema Palazzo Vecchio", "cat": "cinema", "fonti": ["osm"], "comune": "Bagnacavallo", "lat": 44.4169, "lon": 11.9772, "sito": ""},
    {"nome": "Palazzo Vecchio", "cat": "cinema", "fonti": ["mymovies"], "comune": "Bagnacavallo", "lat": None, "lon": None,
     "mymovies": "https://www.mymovies.it/cinema/ravenna/bagnacavallo/21597/", "film_oggi": 1, "sito": ""},
    {"nome": "Arena Cappuccine", "cat": "cinema", "fonti": ["osm"], "comune": "Bagnacavallo", "lat": 44.4150, "lon": 11.9800, "sito": ""},
    {"nome": "Teatro Goldoni", "cat": "teatro", "fonti": ["osm"], "comune": "Bagnacavallo", "lat": 44.4170, "lon": 11.9760, "sito": "https://x.it"},
    {"nome": "Teatro Carlo Goldoni", "cat": "teatro", "fonti": ["wikidata"], "comune": "Bagnacavallo", "lat": 44.41702, "lon": 11.97601, "sito": ""},
    {"nome": "Cinema Teatro San Rocco", "cat": "cinema", "fonti": ["mymovies"], "comune": "Lugo", "lat": None, "lon": None,
     "mymovies": "https://www.mymovies.it/cinema/ravenna/lugo/5611/", "film_oggi": 0, "sito": ""},
]
u = C.unisci(grezzi)
pv = [l for l in u if "Vecchio" in l["nome"]]
atteso(f"Palazzo Vecchio da due fonti = un luogo (trovati {len(pv)})", len(pv) == 1 and pv[0]["fonti"] == ["mymovies", "osm"])
atteso("Teatro Goldoni da OSM e Wikidata = un luogo", len([l for l in u if "Goldoni" in l["nome"]]) == 1)
atteso("l'arena resta a parte", len([l for l in u if "Cappuccine" in l["nome"]]) == 1)
noti = [{"nome": "Cinema Arena Cappuccine", "comune": "Bagnacavallo", "cosa": "sala del cinema"},
        {"nome": "Teatro Comunale Goldoni", "comune": "Bagnacavallo", "cosa": "eventi", "lat": 44.41701, "lon": 11.97602}]
c = {l["nome"]: l for l in C.confronta(u, noti)}
atteso("Arena Cappuccine già nella guida", c["Arena Cappuccine"]["coperto"])
atteso("Goldoni già nella guida (stesso posto)", any(v["coperto"] for k, v in c.items() if "Goldoni" in k))
atteso("Palazzo Vecchio da guardare", not pv[0]["coperto"])
atteso("priorità: cinema con film oggi = 0", C.priorita(pv[0]) == 0)
atteso("priorità: San Rocco senza film = 2", C.priorita(c["Cinema Teatro San Rocco"]) == 2)

import json  # noqa: E402
tmp = tempfile.mkdtemp()
try:
    C.USCITA = tmp
    rap = {"sigla": "ra", "nome": "Ravenna", "iso": "IT-RA", "data": "2026-12-06", "fonti": {"osm": 4, "wikidata": 1, "mymovies": 2},
           "errori": [], "comuni": ["Bagnacavallo", "Lugo"], "luoghi": [dict(l, priorita=C.priorita(l)) for l in u]}
    # 6/12: nella cartella ci sono anche i calendari_<sigla>.json (senza «nome»): scrivi non deve cadere
    json.dump({"sigla": "ra", "data": "2026-12-06", "luoghi": []}, open(os.path.join(tmp, "calendari_ra.json"), "w"))
    C.scrivi([rap])
    t = open(os.path.join(tmp, "LEGGIMI.md"), encoding="utf-8").read()
    atteso("LEGGIMI.md con Palazzo Vecchio in rosso", re.search(r"🔴 \*\*[^*]*Palazzo Vecchio\*\* \(Bagnacavallo\)", t) is not None)
    atteso("LEGGIMI.md senza l'arena già coperta", "Arena Cappuccine" not in t)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# le sale del cinema con film oggi entrano in cinema.json (una volta sola), quelle senza film no
import json  # noqa: E402
tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, "ravenna", "dati")); os.makedirs(os.path.join(tmp, "cen"))
    json.dump({"aggiornato": "", "sale": [{"id": "c016", "nome": "Cinema Arena Cappuccine", "citta": "Bagnacavallo", "film": []}]},
              open(os.path.join(tmp, "ravenna", "dati", "cinema.json"), "w"))
    C.USCITA = os.path.join(tmp, "cen")
    json.dump({"sigla": "ra", "data": "2026-12-06", "luoghi": [dict(l, priorita=C.priorita(l)) for l in u]},
              open(os.path.join(tmp, "cen", "ra.json"), "w"))
    n1 = C.applica_cinema("ra", tmp)
    n2 = C.applica_cinema("ra", tmp)
    sale = json.load(open(os.path.join(tmp, "ravenna", "dati", "cinema.json")))["sale"]
    atteso(f"Palazzo Vecchio aggiunto una volta sola ({n1}, poi {n2})", len(n1) == 1 and "Palazzo Vecchio" in n1[0] and not n2)
    atteso("San Rocco (nessun film) non aggiunto", not any("Rocco" in s["nome"] for s in sale))
    nuova = [s for s in sale if "Vecchio" in s["nome"]]
    atteso("la sala nuova ha il campo mymovies e un id nuovo", nuova and nuova[0].get("mymovies") and nuova[0]["id"] == "c017")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

wf = open(os.path.join(RADICE, ".github", "workflows", "censimento_luoghi.yml"), encoding="utf-8").read()
atteso("flusso: aggiunge le sale del cinema", "--applica" in wf)
atteso("flusso: il 1° del mese", bool(re.search(r'cron: "\d+ \d+ 1 \* \*"', wf)))   # 10/12/2026: l'ora si è spostata alle 4:53
atteso("flusso: salva dati/censimento_luoghi", "dati/censimento_luoghi" in wf and "salva.sh" in wf)

# 6/12/2026: più province nuove nello stesso giro (--nuova rn:Rimini --nuova re:Reggio_Emilia) e nome inglese nelle sonde
chiamate = []
_cen, _scr = C.censisci, C.scrivi
C.censisci = lambda s, n=None, p=None: chiamate.append((s, n)) or {"sigla": s, "fonti": {}, "luoghi": [], "errori": []}
C.scrivi = lambda r: None
try:
    C.main(["--citta", "ra", "--nuova", "rn:Rimini", "--nuova", "re:Reggio_Emilia"])
finally:
    C.censisci, C.scrivi = _cen, _scr
atteso("--nuova: tre province nello stesso giro", chiamate == [("ra", None), ("rn", "Rimini"), ("re", "Reggio Emilia")])
atteso("nome inglese per Torino", C.INGLESE.get("torino") == "turin")
import calendari_luoghi as CL  # noqa: E402
atteso("calendari: provincia non ancora preparata tenuta da parte", "non ancora nella guida" in open(CL.__file__, encoding="utf-8").read())

# 6/12/2026: comuni ufficiali ISTAT (CSV con ; e intestazioni lunghe) e confronto con OpenStreetMap e perimetro
csv_finto = ("Codice Regione;Denominazione in italiano;Denominazione altra lingua;Sigla automobilistica;Altro\n"
             "08;Rimini;;RN;x\n08;Riccione;;RN;x\n08;Poggio Torriana;;RN;x\n08;Bologna;;BO;x\n")
uff = C.comuni_istat("rn", csv_finto)
atteso("ISTAT: i comuni della provincia RN", uff == ["Poggio Torriana", "Riccione", "Rimini"])
r = C.confronta_comuni("rn", uff, ["Rimini", "Riccione", "Torriana"], ["Rimini", "Riccione", "Poggio Torriana", "Gabicce"])
atteso("confronto: Poggio Torriana manca in OSM, Torriana (vecchio comune) non è ISTAT",
       r["mancano_in_osm"] == ["Poggio Torriana"] and r["in_osm_non_istat"] == ["Torriana"])
atteso("confronto: Gabicce nel perimetro ma fuori provincia", r["nel_perimetro_non_istat"] == ["Gabicce"] and r["mancano_nel_perimetro"] == [])

atteso("nomi OSM → ISTAT: Reggio Emilia e Torriana", C.abbina_nomi(["Reggio Emilia", "Torriana", "Rimini"], ["Reggio nell'Emilia", "Poggio Torriana"])
       == {"Reggio Emilia": "Reggio nell'Emilia", "Torriana": "Poggio Torriana"})
tmp2 = tempfile.mkdtemp()
try:   # un censimento senza OpenStreetMap non sostituisce quello di prima
    C.USCITA = tmp2
    json.dump({"sigla": "ra", "nome": "Ravenna", "fonti": {"osm": 9}, "luoghi": [], "errori": [], "data": "x"}, open(os.path.join(tmp2, "ra.json"), "w"))
    C.scrivi([{"sigla": "ra", "nome": "Ravenna", "fonti": {}, "luoghi": [], "errori": ["OpenStreetMap: Overpass non risponde"], "data": "y"}])
    atteso("OpenStreetMap muto: resta il censimento di prima", json.load(open(os.path.join(tmp2, "ra.json")))["fonti"] == {"osm": 9})
finally:
    shutil.rmtree(tmp2, ignore_errors=True)

# 6/12/2026: comune esatto con is_in (segnaposto dopo ogni punto, anche quando un punto non ha comune)
_sc = C.scarica
C.scarica = lambda u, dati=None, pausa=0, prove=2: json.dumps({"elements": [
    {"type": "area", "tags": {"name": "Torino", "admin_level": "8"}}, {"type": "segno", "tags": {"n": "0"}},
    {"type": "segno", "tags": {"n": "1"}},
    {"type": "area", "tags": {"name": "Beinasco", "admin_level": "8"}}, {"type": "segno", "tags": {"n": "2"}}]})
try:
    atteso("comune esatto: Torino, niente, Beinasco", C.comuni_esatti([(45.03, 7.66), (44.0, 10.0), (45.02, 7.58)]) == ["Torino", "", "Beinasco"])
finally:
    C.scarica = _sc

if DIFETTI:
    print("prova_censimento_luoghi: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
print("prova_censimento_luoghi: riuscita")


# 7/12/2026 (Stefano: «per ogni provincia cerca discoteche, ex discoteche, sale da ballo»): la richiesta a OpenStreetMap
# comprende balere e sale da ballo, che diventano «musica» (i club del censimento)
import inspect as _ins
_q = _ins.getsource(C.osm)
if 'leisure"~"^(dance|dance_hall)$' not in _q or "dancing|dance_hall|disco" not in _q:
    print("FALLITA: il censimento non cerca le sale da ballo"); sys.exit(1)
print("prova_censimento_luoghi: sale da ballo comprese")

# 15/12/2026 (Stefano: «palazzetti sport, multisale, chiese sconsacrate»): la ricerca su OpenStreetMap li comprende
_q = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "censimento_luoghi.py"), encoding="utf-8").read()
for _x in ("exhibition_centre", "sports_hall", "palazzetto", "disused:amenity", "ex[ -](chiesa"):
    assert _x in _q, f"censimento: manca «{_x}» nella ricerca"
print("prova_censimento_luoghi: palazzetti, fiere ed ex chiese comprese")

# 2/1/2027 (Cobra): «--tutte» parte dalle province censite da più tempo e si ferma prima del taglio del flusso, salvando ciò che ha fatto
_v, _s, _o = [], [], [0]
_vecchi = (C.censisci, C.scrivi, C.time.time, C.censita_il)
try:
    C.censita_il = lambda s: "" if s == "mb" else "2026-12-06"
    C.censisci = lambda s, *a: (_v.append(s), _o.__setitem__(0, _o[0] + 3600), {"sigla": s, "fonti": {}, "luoghi": [], "errori": []})[2]
    C.scrivi, C.time.time = (lambda r: _s.append(len(r))), (lambda: _o[0])
    C.main(["--tutte"])
finally:
    C.censisci, C.scrivi, C.time.time, C.censita_il = _vecchi
assert _v[0] == "mb" and _s == [4], f"censimento a tempo: {_v[:3]} {_s}"
print("prova_censimento_luoghi: il giro di tutte le province si ferma in tempo e salva")
