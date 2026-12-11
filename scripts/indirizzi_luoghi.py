"""Indirizzi dei luoghi di Events da OpenStreetMap (18/11/2026, per le pagine dei singoli eventi).

Google mostra un evento nei suoi risultati «Eventi» solo se la pagina dice l'indirizzo del luogo (via e numero).
I file degli eventi hanno il nome del luogo e la città, non l'indirizzo: questo programma lo prende da OpenStreetMap
(dati aperti, licenza ODbL: nelle pagine si cita «© OpenStreetMap contributors»), mai da Google.

Uso:  python3 scripts/indirizzi_luoghi.py            legge OpenStreetMap (Overpass) e abbina
      python3 scripts/indirizzi_luoghi.py --abbina   abbina soltanto, con i file già salvati (nessuna rete)

Scrive:
  dati/osm_luoghi_<città>.json   i luoghi di spettacolo di OpenStreetMap nella provincia (teatri, sale, club, cinema...)
  dati/indirizzi_luoghi.json     per ogni luogo di Events abbinato: via, numero, CAP, comune, coordinate, id OSM, punteggio
  dati/indirizzi_da_vedere.json  i luoghi non abbinati o abbinati con dubbio: li guarda Claude (o Stefano) e, se serve,
                                 li scrive a mano in dati/indirizzi_manuali.json, che vale sopra tutto il resto
Gira su GitHub (flusso «Indirizzi dei luoghi», il 2 del mese): Claude non apre pagine (REGOLE punto 1).
"""
import difflib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(RADICE, "dati")
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
# provincia (nome dell'area amministrativa di livello 6 in OpenStreetMap) e cartella dei dati di ogni città
CITTA = {k: (n, c or ".") for k, (n, c) in _CC.TUTTE.items()}   # 28/11/2026: tutte le città di citta_cfg.py
# OpenStreetMap chiama la provincia di Forlì-Cesena così
CITTA["fc"] = ("Forlì-Cesena", CITTA["fc"][1])
# luoghi di spettacolo in tutta la provincia; bar, pub e ristoranti (tantissimi) solo nel comune capoluogo
TIPI = ("theatre|arts_centre|cinema|nightclub|music_venue|concert_hall|events_venue|community_centre|social_centre|"
        "conference_centre|library|place_of_worship|exhibition_centre")
TIPI_COMUNE = "bar|pub|restaurant|cafe|biergarten"
SOGLIA = 0.80      # sopra: abbinato; fra DUBBIO e SOGLIA: da vedere
DUBBIO = 0.62
PAROLE_VUOTE = {"teatro", "il", "lo", "la", "i", "gli", "le", "di", "del", "della", "dei", "degli", "delle", "e", "ed",
                "sala", "club", "circolo", "arci", "auditorium", "spazio", "centro", "the", "a", "al", "alla", "da"}


def norma(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def parole(s):
    return {w for w in norma(s).split() if w not in PAROLE_VUOTE and len(w) > 1}


def somiglianza(a, b):
    """Fra 0 e 1: parole importanti in comune e somiglianza del testo intero."""
    pa, pb = parole(a), parole(b)
    if not pa or not pb:
        return 0.0
    comuni = len(pa & pb) / len(pa)      # a = nome del luogo in Events: tutte le sue parole importanti devono esserci
    testo = difflib.SequenceMatcher(None, norma(a), norma(b)).ratio()
    # 18/11/2026: contano le parole che distinguono il luogo; la sola somiglianza delle lettere abbinava
    # «Auditorium San Fedele» con «Auditorium caffe». Ogni parola importante del nome più corto deve esserci.
    return round(comuni * 0.85 + testo * 0.15, 3) if comuni >= 0.99 else round(comuni * 0.6, 3)


def leggi_overpass(provincia):
    # 9/12/2026 (mappe di Events): la provincia anche col nome lungo («Roma Capitale», «Città metropolitana di …»), e i musei
    # e le gallerie (in OpenStreetMap sono «tourism», non «amenity»: senza, le mostre finivano al centro del comune).
    # Una domanda sola per tutta la provincia andava in «504» per le città grandi (Roma, Torino, Napoli…): ora quattro domande
    # piccole, una per genere di luogo; se una non risponde si tengono le altre.
    pr = re.escape(provincia)
    aree = (f'area["admin_level"="6"]["name"~"^((Città metropolitana|Provincia) di )?{pr}( Capitale)?$"]->.a;'
            f'area["name"="{provincia}"]["admin_level"="8"]->.c;')
    pezzi = [f'nwr["amenity"~"^({TIPI})$"]["name"](area.a);', 'nwr["leisure"~"^(stadium|sports_centre)$"]["name"](area.a);',
             'nwr["tourism"~"^(museum|gallery)$"]["name"](area.a);', f'nwr["amenity"~"^({TIPI_COMUNE})$"]["name"]["addr:street"](area.c);']
    tutti, ko, ultimo = [], 0, None
    for pz in pezzi:
        dati = urllib.parse.urlencode({"data": f"[out:json][timeout:170];{aree}({pz});out center tags;"}).encode()
        for url in OVERPASS:
            try:
                req = urllib.request.Request(url, data=dati, headers={"User-Agent": "achevents-indirizzi/1.0 (+https://achevents.com)"})
                with urllib.request.urlopen(req, timeout=180) as r:
                    tutti += json.load(r).get("elements", [])
                break
            except Exception as e:  # noqa: BLE001
                ultimo = e
                time.sleep(5)
        else:
            ko += 1
    if ko == len(pezzi):
        raise RuntimeError(f"Overpass non risponde per {provincia}: {ultimo}")
    if ko:
        print(f"Overpass: {ko} domande su {len(pezzi)} senza risposta per {provincia} ({ultimo})", flush=True)
    return tutti


def riduci(el):
    t = el.get("tags", {})
    lat = el.get("lat") or (el.get("center") or {}).get("lat")
    lon = el.get("lon") or (el.get("center") or {}).get("lon")
    return {"nome": t.get("name", ""), "altri_nomi": [t[k] for k in ("alt_name", "official_name", "short_name", "old_name") if t.get(k)],
            "via": t.get("addr:street", ""), "civico": t.get("addr:housenumber", ""), "cap": t.get("addr:postcode", ""),
            "comune": t.get("addr:city", ""), "tipo": t.get("amenity") or t.get("leisure") or t.get("tourism", ""),
            "lat": lat, "lon": lon, "osm": f"{el.get('type')}/{el.get('id')}", "sito": sito_aperto(t.get("website") or t.get("contact:website", ""))}


# 11/12/2026 (coerenza del privato: «dati Google nei repository pubblici»): su OpenStreetMap qualcuno scrive come sito un
# indirizzo di Google Maps; in un repository pubblico non si tiene (REGOLE 2.1): il sito resta vuoto.
GOOGLE_MAPPE = re.compile(r"(maps\.google|google\.[a-z.]+/maps|maps\.app\.goo\.gl|goo\.gl/maps)", re.I)


def sito_aperto(s):
    return "" if GOOGLE_MAPPE.search(s or "") else (s or "")


def luoghi_di_events(cart):
    p = os.path.join(RADICE, cart, "eventi.js")
    if not os.path.exists(p):
        return {}
    t = open(p, encoding="utf-8").read()
    out = {}
    for e in json.loads(t[t.index("{"):t.rindex("}") + 1]).get("eventi", []):
        if e.get("luogo"):
            k = (e["luogo"], e.get("citta") or "")
            out[k] = out.get(k, 0) + 1
    return out


CACHE = os.path.join(DATI, "osm_indirizzi_dal_punto.json")
_cache = None
RETE = "--abbina" not in sys.argv


def indirizzo_dal_punto(o):
    """Luoghi segnati in OpenStreetMap senza via e numero (succede ai teatri disegnati come edificio): l'indirizzo
    del punto lo dice Nominatim, il servizio di ricerca di OpenStreetMap (una domanda al secondo, come chiede la sua
    regola d'uso). Le risposte restano in dati/osm_indirizzi_dal_punto.json e non si richiedono più."""
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    if o["osm"] not in _cache and RETE and o.get("lat"):
        try:
            u = ("https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&"
                 + urllib.parse.urlencode({"lat": o["lat"], "lon": o["lon"]}))
            req = urllib.request.Request(u, headers={"User-Agent": "achevents-indirizzi/1.0 (redazione@achplaces.com)"})
            a = json.load(urllib.request.urlopen(req, timeout=30)).get("address", {})
            _cache[o["osm"]] = {"via": a.get("road", ""), "civico": a.get("house_number", ""), "cap": a.get("postcode", ""),
                                "comune": a.get("city") or a.get("town") or a.get("village") or ""}
            json.dump(_cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        except Exception as e:  # noqa: BLE001
            print("Nominatim non letto per", o["nome"], e)
        time.sleep(1.1)
    r = _cache.get(o["osm"]) or {}
    return {k: r.get(k) or o.get(k, "") for k in ("via", "civico", "cap", "comune")}


def abbina(k, osm, venues):
    risultati, da_vedere = {}, []
    for (luogo, citta), n in sorted(venues.items(), key=lambda x: -x[1]):
        migliori = []
        for o in osm:
            # un teatro, un auditorium o un cinema non è un bar o un ristorante con un nome simile
            if re.search(r"\b(teatro|auditorium|cinema|conservatorio|basilica|chiesa)\b", norma(luogo)) and o["tipo"] in TIPI_COMUNE.split("|"):
                continue
            s = max([somiglianza(luogo, o["nome"])] + [somiglianza(luogo, x) for x in o["altri_nomi"]])
            # stesso comune: piccolo aiuto; comune diverso dichiarato: penalità
            # comune diverso dichiarato da OpenStreetMap: non è lo stesso luogo (San Vittore di Milano non è quello di Villa Cortese)
            if o["comune"] and citta:
                if norma(o["comune"]) != norma(citta):
                    continue
                s += 0.05
            migliori.append((round(s, 3), o))
        migliori.sort(key=lambda x: -x[0])
        chiave = f"{luogo}|{citta}"
        if migliori and migliori[0][0] >= SOGLIA and (len(migliori) == 1 or migliori[0][0] - migliori[1][0] >= 0.05
                                                       or (migliori[0][1]["via"] and migliori[0][1]["via"] == migliori[1][1]["via"])
                                                       or migliori[0][1]["osm"] == migliori[1][1]["osm"]):
            s, o = migliori[0]
            if not (o["via"] and o["civico"]):
                o = {**o, **indirizzo_dal_punto(o)}
            if o["civico"] and not re.match(r"^\d{1,4}[A-Za-z]?(/\w{1,3})?$", o["civico"].strip()):
                o = {**o, "civico": ""}      # numeri strani dal servizio («2an01»): meglio nessun indirizzo che uno sbagliato
            if not (o["via"] and o["civico"]):
                da_vedere.append({"luogo": luogo, "citta": citta, "eventi": n, "citta_guida": k,
                                  "candidati": [{"punteggio": s, "nome": o["nome"], "indirizzo": "senza via e numero", "osm": o["osm"]}]})
                continue
            risultati[chiave] = {**{x: o[x] for x in ("via", "civico", "cap", "comune", "lat", "lon", "osm", "nome")},
                                 "comune": o["comune"] or citta, "punteggio": s, "fonte": "OpenStreetMap"}
        else:
            da_vedere.append({"luogo": luogo, "citta": citta, "eventi": n, "citta_guida": k,
                              "candidati": [{"punteggio": s, "nome": o["nome"], "indirizzo": f"{o['via']} {o['civico']}, {o['comune']}",
                                             "osm": o["osm"]} for s, o in migliori[:3] if s >= DUBBIO - 0.1]})
    return risultati, da_vedere


def main():
    os.makedirs(DATI, exist_ok=True)
    solo_abbina = "--abbina" in sys.argv
    tutti, vedere = {}, []
    for k, (provincia, cart) in CITTA.items():
        f = os.path.join(DATI, f"osm_luoghi_{k}.json")
        if not solo_abbina:
            try:
                osm = [riduci(x) for x in leggi_overpass(provincia)]
                osm = [o for o in osm if o["nome"]]
                json.dump(osm, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
                print(f"{provincia}: {len(osm)} luoghi da OpenStreetMap ({sum(1 for o in osm if o['via'] and o['civico'])} con via e numero)")
            except Exception as e:  # noqa: BLE001  «non sono riuscito a guardare» non è «non c'è» (REGOLE 8 bis.6)
                print(f"{provincia}: OpenStreetMap non letto ({e}); uso il file salvato, se c'è")
            time.sleep(5)
        if not os.path.exists(f):
            continue
        osm = json.load(open(f, encoding="utf-8"))
        r, v = abbina(k, osm, luoghi_di_events(cart))
        tutti.update(r)
        vedere += v
        print(f"{provincia}: {len(r)} luoghi abbinati, {len(v)} da vedere")
    manuali_p = os.path.join(DATI, "indirizzi_manuali.json")
    manuali = json.load(open(manuali_p, encoding="utf-8")) if os.path.exists(manuali_p) else {}
    for chiave in manuali.get("_esclusi", []):     # abbinamenti sbagliati o incerti, tolti da chi li ha guardati
        tutti.pop(chiave, None)
    for chiave, ind in manuali.items():
        if chiave.startswith("_"):
            continue
        tutti[chiave] = {**ind, "fonte": ind.get("fonte", "scritto a mano")}
        vedere = [x for x in vedere if f"{x['luogo']}|{x['citta']}" != chiave]
    json.dump(dict(sorted(tutti.items())), open(os.path.join(DATI, "indirizzi_luoghi.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(vedere, open(os.path.join(DATI, "indirizzi_da_vedere.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"in tutto {len(tutti)} indirizzi, {len(vedere)} luoghi da vedere")


if __name__ == "__main__":
    main()
