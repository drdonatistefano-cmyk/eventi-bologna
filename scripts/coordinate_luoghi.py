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
CACHE_P = os.path.join(DATI, "coordinate_nominatim.json")
UA = {"User-Agent": "achevents-mappa/1.0 (redazione@achplaces.com)"}
FILE_DATI = ("eventi.js", "eventi-presto.js", "eventi-resto.js", "incontri.js", "mostre.js", "cinema.js", "sport.js",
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
        righe = d if isinstance(d, list) else [x for k in ("eventi", "incontri", "mostre", "serate", "sale")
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


def nominatim(q, **extra):
    global _cache
    if _cache is None:
        _cache = json.load(open(CACHE_P, encoding="utf-8")) if os.path.exists(CACHE_P) else {}
    # 30/11/2026: le risposte salvate prima non avevano il nome del posto trovato: quelle non vuote si richiedono una volta
    if (q in _cache and (not _cache[q] or "nome" in _cache[q][0])) or not RETE:
        return _cache.get(q)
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
        json.dump(_cache, open(CACHE_P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    except Exception as e:  # noqa: BLE001  «non letto» non è «non c'è»: si riprova al giro dopo
        print("Nominatim non letto per", q, e)
        time.sleep(1.1)
        return None
    time.sleep(1.1)
    return _cache[q]


def pezzi(luogo):
    """Il nome intero e poi i suoi pezzi: «Castello Sforzesco - Sala Bertarelli» si trova come «Castello Sforzesco»,
    «FAI - Villa Necchi Campiglio» come «Villa Necchi Campiglio». Un pezzo corto o generico («Nobel», «Sala») non si prova:
    troverebbe un bar con lo stesso nome."""
    s = re.sub(r"\(.*?\)", " ", luogo)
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
    return max(somiglianza(a, b), somiglianza(b, a))


TIPI_SPETTACOLO = {"theatre", "cinema", "arts_centre", "museum", "gallery", "library", "concert_hall"}


def nome_giusto(q, x, comune):
    """Il posto trovato si chiama come il luogo; oppure è un luogo di spettacolo e ha in comune almeno una parola che lo
    distingue (non il nome della città): «Triennale Milano» è «Triennale di Milano», «Republic Milano» non è un consolato."""
    n = x.get("nome", "")
    if simile(q, n) >= 0.75:
        return True
    generiche = parole(comune) | {"cinema", "cine", "cineteatro", "museo", "galleria", "biblioteca", "casa", "bar", "milano"}
    a, b = parole(q) - generiche, parole(n) - generiche
    # solo per sale, teatri, musei e biblioteche: tutte le parole che distinguono il luogo ci sono, e al più una in più
    return x.get("tipo") in TIPI_SPETTACOLO and bool(a) and a <= b and len(b) - len(a) <= 1


INDIRIZZO = re.compile(r"^(via|viale|piazza|piazzale|corso|largo|vicolo|strada|galleria)\b.*\d", re.I)
NON_LUOGHI = ("highway", "boundary", "place", "landuse", "railway", "waterway")


def stesso_comune(a, b):
    return norma(a) == norma(b) or norma(a).startswith(norma(b) + " ") or norma(b).startswith(norma(a) + " ")


def indice_osm(osm):
    """Parola importante -> luoghi che la contengono: si confrontano solo i candidati con almeno una parola in comune
    (Milano ha 5.700 luoghi in OpenStreetMap: confrontarli tutti con tutti richiedeva minuti)."""
    ind = {}
    for o in osm:
        for n in [o["nome"]] + o.get("altri_nomi", []):
            for w in parole(n):
                ind.setdefault(w, []).append(o)
    return ind


def dall_osm(luogo, comune, ind):
    migliori, visti = [], set()
    cand = [o for w in parole(luogo) for o in ind.get(w, [])]
    for o in cand:
        if id(o) in visti:
            continue
        visti.add(id(o))
        if not o.get("lat"):
            continue
        s = max([somiglianza(luogo, o["nome"])] + [somiglianza(luogo, x) for x in o.get("altri_nomi", [])])
        if o.get("comune") and comune:
            if not stesso_comune(o["comune"], comune):
                continue
            s += 0.05
        if s >= SOGLIA:
            migliori.append((s, o))
    migliori.sort(key=lambda x: -x[0])
    if not migliori:
        return None
    if len(migliori) > 1 and migliori[0][0] - migliori[1][0] < 0.05:
        a, b = migliori[0][1], migliori[1][1]
        if abs(a["lat"] - b["lat"]) + abs(a["lon"] - b["lon"]) > 0.004:      # due posti diversi con lo stesso nome
            return None
    return migliori[0][1]


def main():
    manuali_p = os.path.join(DATI, "coordinate_manuali.json")
    manuali = json.load(open(manuali_p, encoding="utf-8")) if os.path.exists(manuali_p) else {}
    indirizzi = json.load(open(os.path.join(DATI, "indirizzi_luoghi.json"), encoding="utf-8"))
    tutto, conta = {}, {}
    for k, cfg in _CC.TUTTE.items():
        capo, cart = cfg[0], (cfg[1] or ".")
        luoghi = luoghi_della_citta(cart, capo)
        if not luoghi:
            continue
        osm_p = os.path.join(DATI, f"osm_luoghi_{k}.json")
        if not os.path.exists(osm_p) and RETE:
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
            if chiave in manuali:
                p = [*manuali[chiave][:2], "luogo"]
            elif indirizzi.get(chiave, {}).get("lat"):
                p = [indirizzi[chiave]["lat"], indirizzi[chiave]["lon"], "luogo"]
            var = pezzi(luogo)
            if p is None:
                for q in var:
                    o = dall_osm(q, comune, ind)
                    if o:
                        p = [o["lat"], o["lon"], "luogo"]
                        break
            if p is None and INDIRIZZO.search(luogo):      # il luogo è scritto come un indirizzo («Via Antonio Raimondi 15»)
                r = [x for x in (nominatim(f"{luogo}, {comune}") or []) if x["comune"] and stesso_comune(x["comune"], comune)
                     and x["classe"] != "boundary"]
                if r:
                    p = [r[0]["lat"], r[0]["lon"], "luogo"]
            if p is None:
                for q in var:
                    # il posto trovato deve chiamarsi come il luogo: «Republic Milano» non è un consolato della Repubblica
                    r = [x for x in (nominatim(f"{q}, {comune}") or []) if x["comune"] and stesso_comune(x["comune"], comune)
                         and x["classe"] not in NON_LUOGHI and nome_giusto(q, x, comune)]
                    if r:
                        p = [r[0]["lat"], r[0]["lon"], "luogo"]
                        break
            if p is None and info["indirizzo"]:            # l'indirizzo della sala (cinema)
                r = [x for x in (nominatim(info["indirizzo"]) or []) if x["comune"] and stesso_comune(x["comune"], comune)
                     and x["classe"] != "boundary"]
                if r:
                    p = [r[0]["lat"], r[0]["lon"], "luogo"]
            if p is None:
                r = [x for x in (nominatim(f"{comune}, provincia di {prov}") or nominatim(f"{comune}, {prov}") or nominatim(f"{comune}, Italia") or [])
                     if x["classe"] in ("boundary", "place")]
                if r:
                    p = [r[0]["lat"], r[0]["lon"], "comune"]
            if p is None:
                c["manca"] += 1
                continue
            c[p[2]] += 1
            uscita[chiave] = [round(p[0], 5), round(p[1], 5), p[2]]
        tutto.update(uscita)
        conta[capo] = c
        js = "window.MAPPA_LUOGHI=" + json.dumps(uscita, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + ";\n"
        open(os.path.join(RADICE, cart, "mappa.js"), "w", encoding="utf-8").write(js)
        print(f"{capo}: {len(luoghi)} luoghi, {c['luogo']} col punto preciso, {c['comune']} solo nel comune, {c['manca']} senza punto")
    json.dump(dict(sorted(tutto.items())), open(os.path.join(DATI, "coordinate_luoghi.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    json.dump(conta, open(os.path.join(DATI, "coordinate_conta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
