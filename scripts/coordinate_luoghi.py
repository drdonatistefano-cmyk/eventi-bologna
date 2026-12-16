"""Coordinate dei luoghi di Events per la scheda «Mappa» (30/11/2026, Stefano: «aggiungi una scheda con mappa provincia
e città in cui si possono vedere dove sono gli eventi, organizzala per schede»).

Per ogni luogo che compare negli eventi di una città (spettacoli, incontri, mostre, cinema, sport, serate) cerca il punto
sulla carta, sempre da fonti aperte e mai da Google:
  1. dati/coordinate_manuali.json            scritto a mano, vale sopra tutto («luogo|comune»: [lat, lon])
  2. dati/indirizzi_luoghi.json               i luoghi già abbinati a OpenStreetMap per gli indirizzi
  3. dati/osm_luoghi_<città>.json             i luoghi di OpenStreetMap della provincia, stesso abbinamento per nome
  4. Nominatim (OpenStreetMap), «nome, comune»: tenuto solo se il risultato sta nello stesso comune
  5. Nominatim, l'indirizzo della sala (cinema) se c'è
  6. il centro del comune, segnato «comune» (la mappa lo mostra come «nel comune di…», non come un punto preciso)
Le risposte di Nominatim restano in dati/coordinate_nominatim.json e non si richiedono più (una domanda al secondo,
come chiede la sua regola d'uso). Licenza ODbL: la mappa cita «© OpenStreetMap».

Scrive dati/coordinate_luoghi.json (tutte le città) e <cartella>/mappa.js (window.MAPPA_LUOGHI, solo i luoghi di quella
città: la pagina lo carica soltanto quando si apre la scheda Mappa).

Uso:  python3 scripts/coordinate_luoghi.py            con la rete (GitHub, flusso «Coordinate dei luoghi»)
      python3 scripts/coordinate_luoghi.py --senza-rete   solo i file già salvati (prove, chat)
"""
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402
from indirizzi_luoghi import norma, parole, somiglianza, leggi_overpass, riduci, SOGLIA  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(RADICE, "dati")
RETE = "--senza-rete" not in sys.argv
# 9/12/2026 (Stefano: «le mappe di events non funzionano, dalla scheda cinema di Roma non esce nulla»): il giro dell'8/12 è
# durato più delle 2 ore e mezza concesse da GitHub ed è stato fermato prima di scrivere: Roma, Napoli, Bari, Verona, Genova,
# Palermo, Lecce e Venezia sono rimaste senza nemmeno un punto. Ora c'è un tempo massimo (COORD_MINUTI): passato quello si
# usano solo le risposte già salvate (il resto al giro dopo), si comincia dalle città con più luoghi senza punto, si scrive
# dopo ogni città e i punti già trovati nei giri prima non si perdono.
_INIZIO = time.time()
MINUTI = float(os.environ.get("COORD_MINUTI") or 0)


def rete():
    """Si può ancora chiedere in rete: niente «--senza-rete» e il tempo massimo non è passato."""
    return RETE and (not MINUTI or time.time() - _INIZIO < MINUTI * 60)
CACHE_P = os.path.join(DATI, "coordinate_nominatim.json")
UA = {"User-Agent": "achevents-mappa/1.0 (redazione@achplaces.com)"}
FILE_DATI = ("eventi.js", "eventi-presto.js", "eventi-resto.js", "incontri.js", "visite.js", "mostre.js", "cinema.js",
             "serate.js")
PROVINCIA_OSM = {"fc": "Forlì-Cesena"}


def leggi_js(p):
    if not os.path.exists(p):
        return None
    t = open(p, encoding="utf-8").read()
    i = min([x for x in (t.find("{"), t.find("[")) if x >= 0], default=-1)
    if i < 0:
        return None
    j = max(t.rfind("}"), t.rfind("]"))
    try:
        return json.loads(t[i:j + 1])
    except ValueError:
        return None


def luoghi_della_citta(cart, capo):
    """{(luogo, comune): {"n": eventi, "indirizzo": ...}} da tutti i file dei dati della città."""
    out = {}
    for f in FILE_DATI:
        d = leggi_js(os.path.join(RADICE, cart, f))
        if d is None:
            continue
        righe = d if isinstance(d, list) else [x for k in ("eventi", "incontri", "visite", "mostre", "serate", "sale")
                                                 for x in (d.get(k) or []) if isinstance(x, dict)]
        for e in righe:
            luogo = (e.get("luogo") or e.get("sede") or (e.get("nome") if f == "cinema.js" else "") or "").strip()
            if not luogo:
                continue
            k = (luogo, (e.get("citta") or capo).strip())
            v = out.setdefault(k, {"n": 0, "indirizzo": ""})
            v["n"] += 1
            if f == "cinema.js" and e.get("indirizzo"):
                v["indirizzo"] = e["indirizzo"]
    return out


_cache = None
GIORNI_VUOTE = 14   # 3/12/2026: una risposta vuota di Nominatim vale 14 giorni, poi si richiede


def _vuota_valida(q):
    """3/12/2026: prima una risposta vuota restava per sempre e l'indirizzo non si richiedeva più. Il 30/11 Nominatim ha
    risposto vuoto anche a indirizzi che conosce («Piazza di Santo Stefano, Firenze», «Via Serraglio 20, Cesena»): 45
    luoghi sono rimasti al centro del comune pur avendo l'indirizzo scritto a mano. Ora la data della risposta vuota sta
    in _cache["_vuote"]; senza data (quelle di prima) o più vecchia di GIORNI_VUOTE si richiede."""
    import datetime
    d = (_cache.get("_vuote") or {}).get(q)
    if not d:
        return False
    try:
        return (datetime.date.today() - datetime.date.fromisoformat(d)).days < GIORNI_VUOTE
    except ValueError:
        return False


def _segna(q):
    """Annota la data di una risposta vuota, toglie la data se la risposta ora c'è."""
    import datetime
    v = _cache.setdefault("_vuote", {})
    if _cache.get(q):
        v.pop(q, None)
    else:
        v[q] = datetime.date.today().isoformat()


def nominatim(q, **extra):
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    # 30/11/2026: le risposte salvate prima non avevano il nome del posto trovato: quelle non vuote si richiedono una volta
    if not rete():
        return _cache.get(q) or photon(q) or _cache.get(q)
    if q in _cache and ((_cache[q] and "nome" in _cache[q][0]) or (not _cache[q] and _vuota_valida(q))):
        return _cache[q] or photon(q)
    par = {"q": q, "format": "jsonv2", "addressdetails": 1, "limit": 3, "countrycodes": "it", **extra}
    try:
        req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(par), headers=UA)
        r = json.load(urllib.request.urlopen(req, timeout=30))
        _cache[q] = [{"lat": float(x["lat"]), "lon": float(x["lon"]), "tipo": x.get("type", ""),
                      "nome": x.get("name") or (x.get("display_name") or "").split(",")[0],
                      "classe": x.get("category") or x.get("class", ""),
                      "comune": (x.get("address") or {}).get("city") or (x.get("address") or {}).get("town")
                      or (x.get("address") or {}).get("village") or (x.get("address") or {}).get("municipality") or ""}
                     for x in r]
        _segna(q)
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    except Exception as e:  # noqa: BLE001  «non letto» non è «non c'è»: si riprova al giro dopo
        print("Nominatim non letto per", q, e)
        time.sleep(1.1)
        return photon(q) or None
    time.sleep(1.1)
    return _cache[q] or photon(q)


_photon_ko = 0


def photon(q):
    """3/12/2026 (Stefano: «urgentissimo trovare gli indirizzi»): seconda strada, gratuita e con gli stessi dati aperti di
    OpenStreetMap (Photon di Komoot, photon.komoot.io), quando Nominatim risponde vuoto. Dal 30/11 Nominatim risponde
    vuoto da GitHub anche a indirizzi e musei che conosce (Piazza di Santo Stefano 5 Firenze, MAMbo). Stessa forma delle
    risposte di Nominatim, così valgono gli stessi controlli (stesso comune, dentro la provincia, nome giusto). Risposte
    in memoria con «P|» davanti; le vuote scadono come quelle di Nominatim."""
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    global _photon_ko
    k = "P|" + q
    if not rete() or _photon_ko >= 3:   # 9/12/2026: da GitHub Photon spesso non risponde (30 s a domanda): dopo 3 no di fila si salta
        return _cache.get(k) or []
    if k in _cache and (_cache[k] or _vuota_valida(k)):
        return _cache[k]
    try:
        url = "https://photon.komoot.io/api/?" + urllib.parse.urlencode({"q": q, "limit": 3})   # «lang=it» dà errore 400
        r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=8))
        _photon_ko = 0
        out = []
        for f in r.get("features") or []:
            pr, co = f.get("properties") or {}, (f.get("geometry") or {}).get("coordinates") or []
            if pr.get("countrycode", "IT").upper() != "IT" or len(co) != 2:
                continue
            via = " ".join(x for x in (pr.get("street"), pr.get("housenumber")) if x)
            out.append({"lat": float(co[1]), "lon": float(co[0]), "tipo": pr.get("osm_value", ""),
                        "nome": pr.get("name") or via, "classe": pr.get("osm_key", ""),
                        "comune": pr.get("city") or pr.get("town") or pr.get("village") or pr.get("municipality") or "",
                        "fonte": "photon"})
        _cache[k] = out
        _segna(k)
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    except Exception as e:  # noqa: BLE001
        _photon_ko += 1
        print("Photon non letto per", q, e)
        time.sleep(1.1)
        return []
    time.sleep(1.1)
    return _cache[k]


def pezzi(luogo):
    """Il nome intero e poi i suoi pezzi: «Castello Sforzesco - Sala Bertarelli» si trova come «Castello Sforzesco»,
    «FAI - Villa Necchi Campiglio» come «Villa Necchi Campiglio». Un pezzo corto o generico («Nobel», «Sala») non si prova:
    troverebbe un bar con lo stesso nome."""
    s = re.sub(r"\(.*?\)", " ", luogo)
    s = re.sub(r"\s+e altri luoghi\s*$", "", s, flags=re.I)          # «Tomba di Dante e altri luoghi»: il primo luogo
    s = re.sub(r"\s*/\s*via .*$", "", s, flags=re.I)                   # «Ritmolento / via San Donato 149»
    s = re.sub(r"\s+[-–—]\s+appartenente a.*$", "", s, flags=re.I).strip()
    out = [luogo.strip(), s]
    for x in re.split(r"\s+[-–—|:]\s+|:\s+|,\s+", s):
        x = x.strip()
        if len(parole(x)) >= 2 and len(x) >= 8:
            out.append(x)
    visti, r = set(), []
    for x in out:
        if x and norma(x) not in visti:
            visti.add(norma(x))
            r.append(x)
    return r


def simile(a, b):
    """30/11/2026 (Stefano: l'Oratorio di San Filippo Neri di Bologna era finito in Appennino, l'Auditorium di Santo Stefano
    al Ponte su una trattoria): il nome deve essere lo stesso nei due sensi. Tutte le parole che distinguono l'uno ci sono
    nell'altro, e l'altro ne ha al più una in più. 1 = stesso nome, 0 = no."""
    pa, pb = parole(a), parole(b)
    if not pa or not pb:
        return 0.0
    corto, lungo = (pa, pb) if len(pa) <= len(pb) else (pb, pa)
    return 1.0 if corto <= lungo and len(lungo - corto) <= 1 and (len(corto) >= 2 or len(lungo) == 1) else 0.0


RAGGIO = {"Ravenna": 24, "Milano": 13, "Firenze": 11, "Bologna": 11, "Ferrara": 20, "Modena": 12, "Forlì": 13, "Cesena": 14}


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))


_centri = {}


def centro(comune, prov):
    """Il centro del comune (Nominatim, salvato): serve per scartare un punto che cade fuori dal comune."""
    k = f"{comune}|{prov}"
    if k not in _centri:
        # 30/11/2026: Firenze è Città metropolitana, «provincia di Firenze» dà strade a caso: si prova ogni forma finché una
        # risponde col comune vero (confine o centro abitato), non la prima che risponde
        r = []
        for q in (f"{comune}, provincia di {prov}", f"{comune}, città metropolitana di {prov}", f"{comune}, {prov}", f"{comune}, Italia"):
            # 16/12/2026 (chat Dinners): «Trieste, città metropolitana di Trieste» rispondeva col quartiere Trieste di Roma e il
            # centro di Trieste finiva a Roma (tutti i luoghi di Trieste «fuori dal comune»): un risultato che dice un altro
            # comune non è il centro di questo
            r = [x for x in (nominatim(q) or []) if x["classe"] in ("boundary", "place")
                 and (not x.get("comune") or stesso_comune(x["comune"], comune))]
            if r:
                break
        _centri[k] = (r[0]["lat"], r[0]["lon"]) if r else None
    return _centri[k]


def dentro(p, comune, prov):
    c = centro(comune, prov)
    return c is None or km(p, c) <= RAGGIO.get(comune, 9)


def vecchio_buono(p, comune, prov):
    """16/12/2026 (chat Dinners): un punto di un giro di prima si tiene solo se cade ancora dentro il comune. Prima si teneva
    sempre, e un errore restava per sempre: «Chiesa del Carmine Alessandria» stava ad Alessandria della Rocca (Sicilia,
    911 km), presa una volta perché «alessandria della rocca» comincia con «alessandria»."""
    return dentro((p[0], p[1]), comune, prov)


TIPI_SPETTACOLO = {"theatre", "cinema", "arts_centre", "museum", "gallery", "library", "concert_hall"}


def nome_giusto(q, x, comune):
    """Il posto trovato si chiama come il luogo; oppure è un luogo di spettacolo e ha in comune almeno una parola che lo
    distingue (non il nome della città): «Triennale Milano» è «Triennale di Milano», «Republic Milano» non è un consolato."""
    n = x.get("nome", "")
    if simile(q, n) >= 1:
        return True
    generiche = parole(comune) | {"cinema", "cine", "cineteatro", "museo", "galleria", "biblioteca", "casa", "bar", "milano"}
    a, b = parole(q) - generiche, parole(n) - generiche
    # solo per sale, teatri, musei e biblioteche: tutte le parole che distinguono il luogo ci sono, e al più una in più
    return x.get("tipo") in TIPI_SPETTACOLO and bool(a) and a <= b and len(b) - len(a) <= 1


INDIRIZZO = re.compile(r"^(via|viale|piazza|piazzale|corso|largo|vicolo|strada|galleria)\b.*\d", re.I)
NON_LUOGHI = ("highway", "boundary", "place", "landuse", "railway", "waterway")


def piazza(luogo, comune, prov):
    nome = re.sub(r"\s*\(.*$", "", luogo).strip()
    nome = re.split(r"\s+(?:sino|fino)\b", nome)[0].strip()
    for x in nominatim(f"{nome}, {comune}") or []:
        if x["comune"] and stesso_comune(x["comune"], comune) and x["classe"] in ("highway", "place") \
                and norma(x.get("nome", "")) == norma(nome) and dentro((x["lat"], x["lon"]), comune, prov):
            return [x["lat"], x["lon"], "luogo"]
    return None


def nome_esatto(luogo, comune):
    """Un luogo che OpenStreetMap segna come area (prato, parco, arena): vale solo col nome uguale e nel comune giusto."""
    for x in nominatim(f"{luogo}, {comune}") or []:
        if (x["comune"] and stesso_comune(x["comune"], comune) and x["classe"] in ("landuse", "leisure", "tourism", "amenity")
                and simile(luogo, x.get("nome", "")) >= 1):
            return [x["lat"], x["lon"], "luogo"]
    return None


def nominatim_strutturato(via, civ, comune):
    """Ricerca per campi (via e comune separati): trova indirizzi che la ricerca libera sbaglia («Via Mozart 16, Milano»
    finiva a Trezzano). Per ogni risultato tiene tutti i nomi di luogo dell'indirizzo (frazione, paese, comune), perché
    Nominatim a volte mette come «città» la frazione (Poggioraso per Sestola)."""
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    k = f"S2|{via}|{civ}|{comune}"
    if not rete():
        return _cache.get(k)
    if k in _cache and (_cache[k] or _vuota_valida(k)):
        return _cache[k]
    par = {"street": f"{civ} {via}".strip(), "city": comune, "country": "Italia", "format": "jsonv2",
           "addressdetails": 1, "limit": 3}
    try:
        req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(par), headers=UA)
        r = json.load(urllib.request.urlopen(req, timeout=30))
        _cache[k] = [{"lat": float(x["lat"]), "lon": float(x["lon"]), "classe": x.get("category") or x.get("class", ""),
                      "nome": x.get("name") or "",
                      "comuni": {kk: v for kk, v in (x.get("address") or {}).items()
                                 if kk in ("city", "town", "village", "municipality", "suburb", "hamlet")}}
                     for x in r]
        _segna(k)
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    except Exception as e:  # noqa: BLE001
        print("Nominatim non letto per", k, e)
        time.sleep(1.1)
        return None
    time.sleep(1.1)
    return _cache[k]


def giusto_comune(nomi, comune):
    """Il risultato è nel comune cercato: uno dei suoi nomi di luogo è il comune; oppure non ha né città né paese
    (solo frazione, località o «Unione dei comuni», come per Villa Smeraldi a Bentivoglio). Se ha una città o un paese
    diverso, è un altro comune (Via Mozart 16 → Trezzano sul Naviglio, non Milano)."""
    if any(stesso_comune(v, comune) for v in nomi.values()):
        return True
    return not (nomi.get("city") or nomi.get("town"))


# 9/12/2026: OpenStreetMap chiama alcuni comuni col nome corto: senza questo, ogni indirizzo di Reggio nell'Emilia veniva
# scartato («Reggio Emilia» ≠ «Reggio nell'Emilia») e il luogo finiva al centro del comune
STESSO_NOME = {"reggio nell emilia": "reggio emilia", "reggio di calabria": "reggio calabria", "forli": "forli",
               "bitritto bari": "bitritto"}


def _comune(a):
    n = norma(a)
    return STESSO_NOME.get(n, n)


def stesso_comune(a, b):
    a, b = _comune(a), _comune(b)
    return a == b or a.startswith(b + " ") or b.startswith(a + " ")


def indice_osm(osm):
    """Parola importante -> luoghi che la contengono: si confrontano solo i candidati con almeno una parola in comune
    (Milano ha 5.700 luoghi in OpenStreetMap: confrontarli tutti con tutti richiedeva minuti)."""
    ind = {}
    for o in osm:
        for n in [o["nome"]] + o.get("altri_nomi", []):
            for w in parole(n):
                ind.setdefault(w, []).append(o)
    return ind


def dall_osm(luogo, comune, ind, prov):
    migliori, visti = [], set()
    for o in [o for w in parole(luogo) for o in ind.get(w, [])]:
        if id(o) in visti or not o.get("lat"):
            continue
        visti.add(id(o))
        if max([simile(luogo, o["nome"])] + [simile(luogo, x) for x in o.get("altri_nomi", [])]) < 1:
            continue
        if o.get("comune"):
            if not stesso_comune(o["comune"], comune):
                continue
        elif not dentro((o["lat"], o["lon"]), comune, prov):      # senza comune scritto: deve cadere dentro il comune
            continue
        migliori.append(o)
    if not migliori:
        return None
    # 9/12/2026: a parità, prima quello col nome uguale (Teatro Massimo → «Teatro Massimo Vittorio Emanuele», non «al Massimo»)
    migliori.sort(key=lambda o: 0 if norma(luogo) in [norma(x) for x in [o["nome"]] + o.get("altri_nomi", [])] else 1)
    if any(abs(a["lat"] - migliori[0]["lat"]) + abs(a["lon"] - migliori[0]["lon"]) > 0.004 for a in migliori[1:]):
        return None                                               # due posti diversi con lo stesso nome: non si sceglie
    return migliori[0]


# 9/12/2026 17:22 (Stefano: «se con un metodo non risolvi trovane un altro, e poi un altro, finché l'obiettivo è raggiunto»):
# due strade in più prima del centro del comune, per i luoghi che OpenStreetMap non trova per nome con Nominatim.
#  - Wikidata: cerca il nome, prende le coordinate (P625) se il posto cade nel comune e si chiama come il luogo
#  - Overpass: cerca in OpenStreetMap, dentro il comune, un posto il cui nome contiene le parole che distinguono il luogo
def _web_json(url, data=None, timeout=40):
    req = urllib.request.Request(url, data=data, headers=UA)
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def wikidata(luogo, comune, prov):
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    k = f"W|{luogo}|{comune}"
    if k not in _cache:
        if not rete():
            return None
        trovati = []
        try:
            r = _web_json("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
                {"action": "wbsearchentities", "search": luogo, "language": "it", "limit": 5, "format": "json"}))
            ids = [x["id"] for x in r.get("search", []) if simile(luogo, x.get("label", "")) >= 1
                   or any(simile(luogo, a) >= 1 for a in (x.get("aliases") or []))]
            if ids:
                e = _web_json("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
                    {"action": "wbgetentities", "ids": "|".join(ids), "props": "claims", "format": "json"}))
                for i in ids:
                    for c in (e.get("entities", {}).get(i, {}).get("claims", {}).get("P625") or []):
                        v = ((c.get("mainsnak") or {}).get("datavalue") or {}).get("value") or {}
                        if "latitude" in v:
                            trovati.append([round(v["latitude"], 6), round(v["longitude"], 6)])
        except Exception as ex:  # noqa: BLE001
            print("Wikidata non letto per", luogo, ex)
            return None
        _cache[k] = trovati
        time.sleep(0.5)
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    buoni = [c for c in _cache[k] if dentro(tuple(c), comune, prov)]
    if buoni and all(abs(a[0] - buoni[0][0]) + abs(a[1] - buoni[0][1]) < 0.004 for a in buoni):
        return [buoni[0][0], buoni[0][1], "luogo"]
    return None


GENERICHE = {"cinema", "teatro", "museo", "galleria", "bar", "pub", "club", "caffe", "ristorante", "osteria", "trattoria",
             "chiesa", "sala", "spazio", "centro", "auditorium", "parco", "villa", "palazzo", "piazza", "casa", "circolo"}


_ovp_ko = 0


def overpass_nome(luogo, comune, prov):
    global _cache, _ovp_ko
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    k = f"O|{luogo}|{comune}"
    if k not in _cache:
        if not rete() or _ovp_ko >= 3:   # dopo 3 no di fila Overpass si salta (il giro dopo riprova)
            return None
        dist = sorted((w for w in parole(luogo) if w not in GENERICHE and w not in parole(comune) and len(w) > 2),
                      key=len, reverse=True)[:2]
        if not dist:
            _cache[k] = []
            return None
        rx = ".*".join(re.escape(w) for w in dist) if len(dist) == 1 else f"({re.escape(dist[0])}.*{re.escape(dist[1])}|{re.escape(dist[1])}.*{re.escape(dist[0])})"
        q = (f'[out:json][timeout:40];area["name"="{comune}"]["admin_level"="8"]->.c;'
             f'nwr["name"~"{rx}",i](area.c);out center tags 20;')
        trovati = None
        from indirizzi_luoghi import OVERPASS
        for url in OVERPASS[:2]:
            try:
                r = _web_json(url, data=urllib.parse.urlencode({"data": q}).encode(), timeout=25)
                trovati = []
                for el in r.get("elements", []):
                    t = el.get("tags", {})
                    lat = el.get("lat") or (el.get("center") or {}).get("lat")
                    lon = el.get("lon") or (el.get("center") or {}).get("lon")
                    if lat and not t.get("highway"):
                        trovati.append({"nome": t.get("name", ""), "lat": lat, "lon": lon})
                _ovp_ko = 0
                break
            except Exception as ex:  # noqa: BLE001
                print("Overpass (nome) non letto per", luogo, ex, flush=True)
                time.sleep(2)
        if trovati is None:
            _ovp_ko += 1
            return None
        _cache[k] = trovati
        time.sleep(1)
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    buoni = [x for x in _cache[k] if (simile(luogo, x["nome"]) >= 1 or simile(re.sub(r"\s+-\s+.*$", "", luogo), x["nome"]) >= 1)
             and dentro((x["lat"], x["lon"]), comune, prov)]
    if buoni and all(abs(a["lat"] - buoni[0]["lat"]) + abs(a["lon"] - buoni[0]["lon"]) < 0.004 for a in buoni):
        return [buoni[0]["lat"], buoni[0]["lon"], "luogo"]
    return None


# 9/12/2026 20:46 (Stefano: «colloca tutto sulla mappa»): un'altra strada ancora, Overture Maps (elenco aperto e gratuito
# dei luoghi, diverso da OpenStreetMap). I candidati li scarica scripts/overture_luoghi.py in dati/overture_<sigla>.json.
_OVT = {}


def overture(luogo, comune, prov, sigla):
    if sigla not in _OVT:
        p = os.path.join(DATI, f"overture_{sigla}.json")
        _OVT[sigla] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    buoni = [x for x in _OVT[sigla] if simile(luogo, x["nome"]) >= 1
             and (stesso_comune(x["comune"], comune) if x.get("comune") else True)
             and dentro((x["lat"], x["lon"]), comune, prov)]
    if buoni and all(abs(a["lat"] - buoni[0]["lat"]) + abs(a["lon"] - buoni[0]["lon"]) < 0.004 for a in buoni):
        return [buoni[0]["lat"], buoni[0]["lon"], "luogo"]
    return None


# 9/12/2026 21:02 (Stefano): punti letti sulla mappa da scripts/cerca_mappa.py (nome uguale e punto nel comune già controllati)
_CERCATI = []


def punto_cercato(chiave, comune, prov):
    if not _CERCATI:
        p = os.path.join(DATI, "punti_cercati.json")
        _CERCATI.append(json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {})
    v = _CERCATI[0].get(chiave) or {}
    if v.get("lat") and dentro((v["lat"], v["lon"]), comune, prov):
        return [v["lat"], v["lon"], "luogo"]
    return None


def main():
    manuali_p = os.path.join(DATI, "coordinate_manuali.json")
    manuali = json.load(open(manuali_p, encoding="utf-8")) if os.path.exists(manuali_p) else {}
    indirizzi = json.load(open(os.path.join(DATI, "indirizzi_luoghi.json"), encoding="utf-8"))
    # gli indirizzi scritti a mano o trovati con Xweb valgono sopra quelli abbinati da soli (stesso file degli indirizzi delle schede)
    im_p = os.path.join(DATI, "indirizzi_manuali.json")
    if os.path.exists(im_p):
        im = json.load(open(im_p, encoding="utf-8"))
        for k_, v_ in im.items():
            if isinstance(v_, dict) and v_.get("via"):
                indirizzi[k_] = {**v_, "lat": None, "lon": None}
    out_p, conta_p = os.path.join(DATI, "coordinate_luoghi.json"), os.path.join(DATI, "coordinate_conta.json")
    vecchio = json.load(open(out_p, encoding="utf-8")) if os.path.exists(out_p) else {}
    conta_v = json.load(open(conta_p, encoding="utf-8")) if os.path.exists(conta_p) else {}
    tutto, conta = {}, {}
    giro = []
    for k, cfg in _CC.TUTTE.items():
        capo, cart = cfg[0], (cfg[1] or ".")
        luoghi = luoghi_della_citta(cart, capo)
        if luoghi:
            giro.append((sum((vecchio.get(f"{l}|{c}") or [0, 0, ""])[2] != "luogo" for l, c in luoghi), k, capo, cart, luoghi))
    giro.sort(key=lambda x: -x[0])   # prima le città con più luoghi senza punto
    for _manca, k, capo, cart, luoghi in giro:
        osm_p = os.path.join(DATI, f"osm_luoghi_{k}.json")
        # 9/12/2026: si rilegge anche un file di prima senza musei (le mostre restavano al centro del comune)
        senza_musei = os.path.exists(osm_p) and not any(o.get("tipo") in ("museum", "gallery")
                                                         for o in json.load(open(osm_p, encoding="utf-8")))
        if (not os.path.exists(osm_p) or senza_musei) and rete():
            try:
                osm = [o for o in (riduci(x) for x in leggi_overpass(PROVINCIA_OSM.get(k, capo))) if o["nome"]]
                json.dump(osm, open(osm_p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            except Exception as e:  # noqa: BLE001
                print(capo, ": OpenStreetMap non letto", e)
        osm = json.load(open(osm_p, encoding="utf-8")) if os.path.exists(osm_p) else []
        ind = indice_osm(osm)
        prov = PROVINCIA_OSM.get(k, capo)
        uscita, c = {}, {"luogo": 0, "comune": 0, "manca": 0}
        for (luogo, comune), info in sorted(luoghi.items(), key=lambda x: -x[1]["n"]):
            chiave = f"{luogo}|{comune}"
            p = None
            ind_noto = indirizzi.get(chiave, {})
            if chiave in manuali:
                p = [*manuali[chiave][:2], "luogo"]
            if p is None and ind_noto.get("via"):           # l'indirizzo scritto (sito del luogo, pagina dell'evento, Xweb)
                via, civ = ind_noto["via"], str(ind_noto.get("civico") or "").strip()
                com = ind_noto.get("comune") or comune
                for q in ([f"{via} {civ}, {com}"] if civ else []) + [f"{via}, {com}"]:
                    r = [x for x in (nominatim(q) or []) if x["comune"] and stesso_comune(x["comune"], com)
                         and x["classe"] != "boundary" and dentro((x["lat"], x["lon"]), com, prov)]
                    if r:
                        p = [r[0]["lat"], r[0]["lon"], "luogo"]
                        break
                if p is None:                               # stessa via cercata per campi
                    r = [x for x in (nominatim_strutturato(via, civ, com) or [])
                         if dentro((x["lat"], x["lon"]), com, prov) and giusto_comune(x["comuni"], com)]
                    if r:
                        p = [r[0]["lat"], r[0]["lon"], "luogo"]
            if p is None and ind_noto.get("lat") and dentro((ind_noto["lat"], ind_noto["lon"]), comune, prov):
                p = [ind_noto["lat"], ind_noto["lon"], "luogo"]
            var = pezzi(luogo)
            if p is None:
                for q in var:
                    o = dall_osm(q, comune, ind, prov)
                    if o:
                        p = [o["lat"], o["lon"], "luogo"]
                        break
            if p is None and INDIRIZZO.search(luogo):      # il luogo è scritto come un indirizzo («Via Antonio Raimondi 15»)
                r = [x for x in (nominatim(f"{luogo}, {comune}") or []) if x["comune"] and stesso_comune(x["comune"], comune)
                     and x["classe"] != "boundary" and dentro((x["lat"], x["lon"]), comune, prov)]
                if r:
                    p = [r[0]["lat"], r[0]["lon"], "luogo"]
            if p is None:
                for q in var:
                    r = [x for x in (nominatim(f"{q}, {comune}") or []) if x["comune"] and stesso_comune(x["comune"], comune)
                         and x["classe"] not in NON_LUOGHI and nome_giusto(q, x, comune)
                         and dentro((x["lat"], x["lon"]), comune, prov)]
                    if r:
                        p = [r[0]["lat"], r[0]["lon"], "luogo"]
                        break
            if p is None and info["indirizzo"]:            # l'indirizzo della sala (cinema)
                r = [x for x in (nominatim(info["indirizzo"]) or []) if x["comune"] and stesso_comune(x["comune"], comune)
                     and x["classe"] != "boundary" and dentro((x["lat"], x["lon"]), comune, prov)]
                if r:
                    p = [r[0]["lat"], r[0]["lon"], "luogo"]
            if p is None and re.match(r"(?i)(piazza|piazzale|piazzetta|largo|viale|via)\b", luogo) and not re.search(r"\d", luogo):
                p = piazza(luogo, comune, prov)                # una piazza o un viale: è una strada per OpenStreetMap
            if p is None and nome_esatto(luogo, comune):     # un parco, un'arena, un ippodromo: OSM li segna come aree
                p = nome_esatto(luogo, comune)
            if p is None:
                p = wikidata(luogo, comune, prov)            # 9/12/2026: altra strada, Wikidata
            if p is None:
                p = overpass_nome(luogo, comune, prov)       # 9/12/2026: altra strada, il nome dentro il comune
            if p is None:
                p = overture(luogo, comune, prov, k)         # 9/12/2026: altra strada, Overture Maps
            if p is None:
                p = punto_cercato(chiave, comune, prov)      # 9/12/2026: altra strada, il punto letto sulla mappa
            if p is None and (vecchio.get(chiave) or [None, None, ""])[2] == "luogo" and vecchio_buono(vecchio[chiave], comune, prov):
                p = vecchio[chiave]                          # il punto preciso trovato in un giro di prima
            if p is None:
                cc = centro(comune, prov)
                if cc:
                    p = [cc[0], cc[1], "comune"]
            if p is None:
                c["manca"] += 1
                continue
            c[p[2]] += 1
            uscita[chiave] = [round(p[0], 5), round(p[1], 5), p[2]]
        tutto.update(uscita)
        conta[capo] = c
        js = "window.MAPPA_LUOGHI=" + json.dumps(uscita, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + ";\n"
        open(os.path.join(RADICE, cart, "mappa.js"), "w", encoding="utf-8").write(js)
        print(f"{capo}: {len(luoghi)} luoghi, {c['luogo']} col punto preciso, {c['comune']} solo nel comune, {c['manca']} senza punto"
              + (" (tempo finito: solo risposte salvate)" if RETE and not rete() else ""), flush=True)
        # si scrive dopo ogni città: se il giro viene fermato, quello che ha trovato resta
        json.dump(dict(sorted({**vecchio, **tutto}.items())), open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        json.dump({**conta_v, **conta}, open(conta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # giro finito: restano solo i luoghi di oggi
    json.dump(dict(sorted(tutto.items())), open(out_p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump(conta, open(conta_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
