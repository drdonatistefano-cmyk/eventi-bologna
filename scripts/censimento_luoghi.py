#!/usr/bin/env python3
"""Censimento dei luoghi di una provincia: che cosa c'è e che cosa la guida non legge ancora.

6/12/2026, Stefano: «imposta la ricerca in prospettiva per le altre province in modo che non scappino più eventi del
genere [Palazzo Vecchio di Bagnacavallo, l'Arena del Carmine di Lugo] e rifai un giro reimpostando tutti i principi di
ricerca, le fonti eccetera … deve essere una roba plug and play».

Per ogni provincia mette insieme, da fonti aperte e gratuite, i luoghi dove succedono le cose che la guida mostra:
  - OpenStreetMap (Overpass): cinema, teatri, sale da concerto, centri d'arte, locali con musica, musei e gallerie,
    e i comuni della provincia (per sapere dove sta ogni luogo);
  - Wikidata: cinema, teatri, sale da concerto e musei della provincia (con sito ufficiale), esclusi quelli chiusi;
  - MyMovies: le sale di ogni comune (robots.txt di mymovies.it permette tutto), con i film di oggi se ci sono.
Poi confronta con quello che la guida già legge: le sale di <cartella>/dati/cinema.json, i luoghi degli eventi, delle
mostre, degli incontri e delle serate, le pagine della mappa delle fonti (dati/fonti.json) e le coordinate note.
Scrive dati/censimento_luoghi/<sigla>.json (tutto) e dati/censimento_luoghi/LEGGIMI.md (i buchi, per provincia).

Uso (gira nel flusso «Censimento dei luoghi», GitHub, minuti gratuiti; da qui la rete non arriva):
    python3 scripts/censimento_luoghi.py --citta ra [--citta fe ...] | --tutte | --sigla xx --nome "Nome" (provincia nuova)
    python3 scripts/censimento_luoghi.py --confronta     # solo il confronto, senza rete, sui file già scaricati
Prova: scripts/prova_censimento_luoghi.py.
"""
import html, json, math, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402

USCITA = os.path.join(RADICE, "dati", "censimento_luoghi")
UA = "AchEventsCensimento/1.0 (+https://achevents.com; guida degli eventi, censimento mensile dei luoghi)"
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter"]   # 8/12: terzo specchio (Roma senza risposta con 7 province in parallelo)
WIKIDATA = "https://query.wikidata.org/sparql"
# sigla -> pagina provincia su mymovies (quando non è in citta_cfg)
MYMOVIES = {"bo": "bologna", "mi": "milano"}
CATEGORIE = {"cinema": "cinema", "theatre": "teatro", "concert_hall": "teatro", "arts_centre": "teatro",
             "nightclub": "musica", "music_venue": "musica", "events_venue": "evento", "museum": "museo", "gallery": "museo",
             "library": "biblioteca", "exhibition_centre": "evento"}   # 6/12/2026: biblioteche, i luoghi degli incontri e delle presentazioni
STOP = {"cinema", "cine", "cinemas", "multisala", "multiplex", "teatro", "teatri", "museo", "musei", "civico", "civica",
        "comunale", "sala", "club", "arena", "auditorium", "galleria", "gallery", "centro", "spazio", "della", "delle",
        "dello", "degli", "dei", "del", "di", "da", "la", "il", "lo", "le", "gli", "the", "and", "e", "ed", "al", "alla",
        "alle", "nazionale", "museum", "theatre", "theater", "palazzo", "parrocchiale", "san", "santa", "santo", "nuovo",
        "casa", "circolo", "arci", "associazione", "aps", "live", "music", "art", "arte", "moderna", "contemporanea"}


def chiave(s):
    s = unicodedata.normalize("NFD", html.unescape(str(s or "")).lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def parole(s, comune=""):
    via = set(chiave(comune).split())
    p = {w for w in chiave(s).split() if len(w) >= 3 and w not in STOP and w not in via}
    return p or {w for w in chiave(s).split() if len(w) >= 3 and w not in STOP}   # «Cinema Marconi» a Sasso Marconi


def stesso_nome(a, b, comune=""):
    """«Cinema Teatro San Rocco» = «San Rocco»; «UCI Cinemas Meridiana» = «Uci Meridiana»; nomi diversi = no."""
    pa, pb = parole(a, comune), parole(b, comune)
    if not pa or not pb:
        return chiave(a) == chiave(b)
    if pa <= pb or pb <= pa:
        return True
    comuni = pa & pb
    return len(comuni) >= 2 or any(len(w) >= 6 for w in comuni)


def distanza(a, b):
    """metri fra due punti (lat, lon)."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371000 * 2 * math.asin(math.sqrt(h))


def slug_mm(c):   # mymovies: «Casola Valsenio» -> casolavalsenio, «Sant'Agata sul Santerno» -> santagatasulsanterno
    return re.sub(r"[^a-z0-9]", "", chiave(c))


def scarica(url, dati=None, pausa=1.0, prove=2):
    for i in range(prove):
        try:
            time.sleep(pausa)
            req = urllib.request.Request(url, data=dati, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9",
                                                                  "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=200) as r:
                return r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            # 6/12/2026: una pagina che non c'è (404, 410) non si riprova: con i 312 comuni di Torino le pagine
            # inesistenti di MyMovies, riprovate dopo 10 secondi, facevano durare il censimento più di un'ora
            if e.code in (404, 410) or i == prove - 1:
                raise
            time.sleep(10)
        except Exception:
            if i == prove - 1:
                raise
            time.sleep(10)


# ---------------------------------------------------------------- fonti
def osm(iso):
    q = f"""[out:json][timeout:600];
area["ISO3166-2"="{iso}"]->.p;
(nwr(area.p)["amenity"~"^(cinema|theatre|arts_centre|nightclub|music_venue|events_venue|concert_hall|library)$"];
 nwr(area.p)["tourism"~"^(museum|gallery)$"];
 nwr(area.p)["leisure"~"^(dance|dance_hall)$"];
 nwr(area.p)["amenity"~"^(dancing|dance_hall|disco)$"];
 nwr(area.p)["amenity"="exhibition_centre"];
 nwr(area.p)["leisure"~"^(sports_hall|sports_centre|stadium)$"]["name"~"^(pala|palazzetto|palasport|palazzo dello sport)",i];
 nwr(area.p)["disused:amenity"="place_of_worship"]["name"];
 nwr(area.p)["name"~"^ex[ -](chiesa|convento|oratorio|chiostro|monastero)",i];);
out center tags;
rel(area.p)["boundary"="administrative"]["admin_level"="8"];
out center tags;
node(area.p)["place"~"^(town|village|hamlet|suburb|quarter|neighbourhood)$"];
out;"""
    ultimo = None
    for giro in range(5):        # 8/12: 5 giri (Roma); 6/12: Ferrara e Forlì-Cesena senza risposta (troppe richieste di fila): si riprova dopo una pausa
        for u in OVERPASS:
            try:
                return json.loads(scarica(u, urllib.parse.urlencode({"data": q}).encode(), pausa=2 + 40 * giro))["elements"]
            except Exception as e:
                ultimo = e
    raise RuntimeError(f"Overpass non risponde: {ultimo}")


def comuni_esatti(punti, lotto=80):
    """6/12/2026 (Hiroshima Mon Amour di Torino messo a Beinasco: il centro del comune più vicino sbaglia vicino alle città
    grandi): il comune vero di ogni punto con is_in di Overpass, a lotti; dopo ogni punto un segnaposto (make) per non
    perdere l'allineamento quando un punto non ha comune. punti: [(lat, lon)] → [nome del comune o ""]."""
    out = []
    for k0 in range(0, len(punti), lotto):
        pezzo = punti[k0:k0 + lotto]
        q = "[out:json][timeout:180];\n" + "\n".join(
            f'is_in({la},{lo})->.a{i};area.a{i}["admin_level"="8"];out tags;make segno n="{i}";out;' for i, (la, lo) in enumerate(pezzo))
        ris = None
        for u in OVERPASS:
            try:
                ris = json.loads(scarica(u, urllib.parse.urlencode({"data": q}).encode(), pausa=2))["elements"]
                break
            except Exception:
                continue
        if ris is None:
            out += [""] * len(pezzo)
            continue
        nomi, cur = {}, None
        for e in ris:
            if e.get("type") == "segno":
                nomi[int(e.get("tags", {}).get("n", -1))] = cur or ""
                cur = None
            elif e.get("tags", {}).get("name"):
                cur = cur or e["tags"]["name"]
        out += [nomi.get(i, "") for i in range(len(pezzo))]
    return out


def wikidata(iso):
    q = f"""SELECT ?item ?itemLabel ?comuneLabel ?coord ?sito ?tipo WHERE {{
  ?prov wdt:P300 "{iso}" .
  VALUES (?classe ?tipo) {{ (wd:Q41253 "cinema") (wd:Q24354 "teatro") (wd:Q1060829 "teatro") (wd:Q33506 "museo") (wd:Q207694 "museo") }}
  ?item wdt:P31/wdt:P279? ?classe ; wdt:P131+ ?prov .
  FILTER NOT EXISTS {{ ?item wdt:P576 [] }}
  FILTER NOT EXISTS {{ ?item wdt:P3999 [] }}
  OPTIONAL {{ ?item wdt:P131 ?comune . }}
  OPTIONAL {{ ?item wdt:P625 ?coord . }}
  OPTIONAL {{ ?item wdt:P856 ?sito . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "it,en". }}
}}"""
    t = scarica(WIKIDATA + "?" + urllib.parse.urlencode({"query": q, "format": "json"}), pausa=2)
    return json.loads(t)["results"]["bindings"]


def mymovies(prov, comuni):
    """Le sale della provincia su mymovies (robots.txt di mymovies.it permette tutto), con quanti film hanno oggi.
    mymovies divide per località, non per comune (Porretta Terme, Bazzano, Lagaro…): le località si prendono dai link
    delle sue pagine, più i nomi dei comuni. Link di una sala: //www.mymovies.it/cinema/<prov>/<località>/<id>/ con
    title="Programmazione del cinema NOME di LOCALITÀ"."""
    sale, visti, fatte = [], set(), set()
    coda = [prov] + [slug_mm(c) for c in comuni]
    while coda:
        loc = coda.pop(0)
        if loc in fatte:
            continue
        fatte.add(loc)
        url = f"https://www.mymovies.it/cinema/{prov}/" + ("" if loc == prov else f"{loc}/")
        try:
            h = scarica(url)
        except Exception:
            continue      # località senza pagina
        if os.environ.get("ESEMPI") and not os.path.exists(os.path.join(USCITA, "esempi", f"{prov}-comune.html")):
            os.makedirs(os.path.join(USCITA, "esempi"), exist_ok=True)
            open(os.path.join(USCITA, "esempi", f"{prov}-comune.html"), "w", encoding="utf-8").write(h)
        for l in re.findall(rf'href="(?:https?:)?//www\.mymovies\.it/cinema/{prov}/([a-z0-9]+)/"', h):
            if l not in fatte and l not in coda and l != "provincia":
                coda.append(l)
        for m in re.finditer(rf'href="(?:https?:)?//www\.mymovies\.it/cinema/{prov}/(?:([a-z0-9]+)/)?(\d+)/"\s+title="Programmazione del cinema (.*?) di ([^"]+)"', h):
            l, idc, nome, dove = m.groups()
            l = l or slug_mm(html.unescape(dove))
            if idc in visti:
                continue
            visti.add(idc)
            com = next((c for c in comuni if slug_mm(c) == l), "")
            sale.append({"nome": html.unescape(nome).strip(), "comune_mm": l, "localita": html.unescape(dove).strip(), "comune": com,
                         "url": m.group(0).split('"')[1].replace("//www", "https://www", 1) if m.group(0).split('"')[1].startswith("//")
                         else m.group(0).split('"')[1]})
    for s in sale:   # i film di oggi: la pagina della sala
        try:
            h = scarica(s["url"])
            if os.environ.get("ESEMPI") and not os.path.exists(os.path.join(USCITA, "esempi", f"{prov}-sala.html")):
                open(os.path.join(USCITA, "esempi", f"{prov}-sala.html"), "w", encoding="utf-8").write(h)
            corpo = h[h.find("<h1>"):] if "<h1>" in h else h
            s["film_oggi"] = 0 if re.search(r"Non sono presenti film in programmazione", corpo, re.I) else corpo.count("OGGI AL CINEMA")
            ind = re.search(r'<p class="sottotitolo">\s*(.*?)(?:\.\s*Telefono|<br|</p>)', corpo, re.S)
            if ind:
                s["indirizzo"] = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", ind.group(1)))).strip()
        except Exception:
            s["film_oggi"] = None
    return sale


INGLESE = {"milano": "milan", "firenze": "florence", "torino": "turin", "roma": "rome", "napoli": "naples", "venezia": "venice",
           "genova": "genoa", "padova": "padua", "mantova": "mantua", "siracusa": "syracuse"}


def sonde(nome, prov_mm):
    """per una provincia nuova: quali indirizzi delle fonti automatiche esistono (codici per citta_cfg.py)."""
    s, out = re.sub(r"[^a-z0-9]+", "-", chiave(nome)).strip("-"), {}
    en = INGLESE.get(s, s)   # 6/12/2026: DICE e technoairlines usano il nome inglese (milan, florence, turin)
    nomi = list(dict.fromkeys([en, s]))
    prove = {"mymovies": [(prov_mm, f"https://www.mymovies.it/cinema/{prov_mm}/")],
             "movieplayer": [(s, f"https://movieplayer.it/cinema/{s}/")],
             "arte": [(s, f"https://www.arte.it/calendario-arte/{s}/")],
             "dice": [(x, f"https://dice.fm/browse/{x}") for x in nomi],
             # 6/12/2026: serate nei club (serate.py legge il codice «techno» di citta_cfg); la pagina deve avere le serate
             "techno": [(x, f"https://www.technoairlines.com/events/{x}") for x in nomi]}
    for k, lista in prove.items():
        for cod, url in lista:
            try:
                h = scarica(url)
                if k == "techno" and "Techno events in" not in h:   # il sito risponde anche per città che non ha
                    continue
                if k == "dice" and "__NEXT_DATA__" not in h:
                    continue
                if len(h) > 2000 and not re.search(r"pagina non trovata|page not found|404", h[:3000], re.I):
                    out[k] = cod
                    break
            except Exception:
                pass
    return out


# ---------------------------------------------------------------- controllo dei comuni (6/12/2026)
# Stefano 6/12 19:07: «guarda bene anche la provincia, i comuni». L'elenco ufficiale dei comuni è quello dell'ISTAT
# (aggiornato a ogni fusione); il censimento li confronta con i comuni di OpenStreetMap e con il perimetro di citta_cfg.
ISTAT = "https://www.istat.it/storage/codici-unita-amministrative/Elenco-comuni-italiani.csv"


def comuni_istat(sigla, testo=None):
    """I comuni della provincia (sigla automobilistica) secondo l'ISTAT. testo: il CSV già letto (per le prove)."""
    import csv
    import io
    if testo is None:
        req = urllib.request.Request(ISTAT, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            grezzo = r.read()
        for cod in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                testo = grezzo.decode(cod)
                break
            except UnicodeDecodeError:
                continue
    righe = list(csv.reader(io.StringIO(testo), delimiter=";"))
    testa = [chiave(x) for x in righe[0]]
    i_nome = next(i for i, x in enumerate(testa) if x.startswith("denominazione in italiano"))
    i_sigla = next(i for i, x in enumerate(testa) if x.startswith("sigla automobilistica"))
    return sorted({r[i_nome].strip() for r in righe[1:] if len(r) > max(i_nome, i_sigla) and r[i_sigla].strip().lower() == sigla.lower()})


def confronta_comuni(sigla, ufficiali, osm_comuni, perimetro=None):
    """Differenze fra l'elenco ISTAT e quelli di OpenStreetMap e di citta_cfg (per nome normalizzato)."""
    k = lambda l: {chiave(x): x for x in l}  # noqa: E731
    u, o = k(ufficiali), k(osm_comuni)
    out = {"istat": len(ufficiali), "osm": len(osm_comuni),
           "mancano_in_osm": sorted(u[x] for x in u.keys() - o.keys()),
           "in_osm_non_istat": sorted(o[x] for x in o.keys() - u.keys())}
    if perimetro is not None:
        pz = k(perimetro)
        out["perimetro"] = len(perimetro)
        out["mancano_nel_perimetro"] = sorted(u[x] for x in u.keys() - pz.keys())
        out["nel_perimetro_non_istat"] = sorted(pz[x] for x in pz.keys() - u.keys())
    return out


def abbina_nomi(osm_nomi, istat_nomi):
    """{nome OSM: nome ISTAT} per le coppie che si riconoscono (tutte le parole significative di uno nell'altro, una sola scelta)."""
    out = {}
    par = lambda s: {w for w in chiave(s).split() if len(w) > 2 and w not in ("nell", "nella", "del", "della", "di", "sul", "sulla")}  # noqa: E731
    for o in osm_nomi:
        cand = [u for u in istat_nomi if par(o) and (par(o) <= par(u) or par(u) <= par(o))]
        if len(cand) == 1:
            out[o] = cand[0]
    return out


def controlla_comuni(sigle):
    """Stampa e restituisce il confronto per ogni sigla (dal censimento salvato e da citta_cfg)."""
    tutto = {}
    for s in sigle:
        try:
            uff = comuni_istat(s)
        except Exception as e:
            print(f"{s}: elenco ISTAT non letto ({e})")
            continue
        try:
            cen = json.load(open(os.path.join(USCITA, f"{s}.json"), encoding="utf-8")).get("comuni", [])
        except (OSError, ValueError):
            cen = []
        per = CC.comuni(s) if s in CC.CITTA else None
        r = confronta_comuni(s, uff, cen, per)
        tutto[s] = r
        ok = not r["mancano_in_osm"] and not r["in_osm_non_istat"] and not r.get("mancano_nel_perimetro") and not r.get("nel_perimetro_non_istat")
        print(f"{s}: ISTAT {r['istat']}, censimento {r['osm']}" + (f", perimetro {r['perimetro']}" if per is not None else "")
              + (" — tutto combacia" if ok else ""))
        for c in ("mancano_in_osm", "in_osm_non_istat", "mancano_nel_perimetro", "nel_perimetro_non_istat"):
            if r.get(c):
                print(f"   {c}: {', '.join(r[c])}")
    return tutto


# ---------------------------------------------------------------- quello che la guida già legge
def leggi_js(p):
    try:
        t = open(p, encoding="utf-8").read()
        return json.loads(t[t.index("{"):t.rindex("}") + 1])
    except (OSError, ValueError):
        return {}


def noti(sigla):
    """luoghi già coperti: [{nome, comune, cosa, lat, lon}]"""
    out = []
    cart = CC.TUTTE.get(sigla, ("", sigla))[1] if sigla in CC.TUTTE else None
    base = os.path.join(RADICE, cart) if cart else RADICE
    if cart is None:
        return out
    try:
        for s in json.load(open(os.path.join(base, "dati", "cinema.json"), encoding="utf-8"))["sale"]:
            out.append({"nome": s["nome"], "comune": s.get("citta", ""), "cosa": "sala del cinema"})
    except (OSError, ValueError, KeyError):
        pass
    for f, lista, campo in (("eventi.js", "eventi", "luogo"), ("mostre.js", "mostre", "sede"), ("incontri.js", "incontri", "luogo"), ("visite.js", "visite", "luogo"),
                            ("serate.js", "serate", "luogo")):
        d = leggi_js(os.path.join(base, f))
        for e in d.get(lista, []) or []:
            if e.get(campo):
                out.append({"nome": e[campo], "comune": e.get("citta", ""), "cosa": f.replace(".js", "")})
    try:
        for p in json.load(open(os.path.join(RADICE, "dati", "fonti.json"), encoding="utf-8"))["pagine"]:
            if p.get("citta") == sigla:
                out.append({"nome": p["nome"].split("–")[0].strip(), "comune": "", "cosa": "mappa delle fonti"})
    except (OSError, ValueError, KeyError):
        pass
    try:
        nomec = CC.TUTTE[sigla][0]
        for k, v in json.load(open(os.path.join(RADICE, "dati", "coordinate_luoghi.json"), encoding="utf-8")).items():
            nome, _, comune = k.rpartition("|")
            for o in out:
                if o["nome"] == nome and not o.get("lat"):
                    o["lat"], o["lon"] = v[0], v[1]
            if comune == nomec and not any(o["nome"] == nome for o in out):
                out.append({"nome": nome, "comune": comune, "cosa": "coordinate note", "lat": v[0], "lon": v[1]})
    except (OSError, ValueError):
        pass
    return out


# ---------------------------------------------------------------- unione e confronto
def comune_di(lat, lon, comuni_pt, citta=""):
    if citta:
        for n in comuni_pt:
            if chiave(n) == chiave(citta):
                return n
    if lat is None or not comuni_pt:
        return citta
    return min(comuni_pt, key=lambda n: distanza((lat, lon), comuni_pt[n]))


def aggiunti(sigla):
    """dati/luoghi_aggiunti.json: {"<sigla>": [{"nome", "comune", "cat", "sito"}]} → luoghi grezzi con fonte «a mano»."""
    try:
        d = json.load(open(os.path.join(RADICE, "dati", "luoghi_aggiunti.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out = []
    for x in d.get(sigla, []):
        if x.get("nome") and x.get("cat") in set(CATEGORIE.values()) | {"cinema"}:
            out.append({"nome": x["nome"], "cat": x["cat"], "fonti": ["a mano"], "comune": x.get("comune", ""),
                        "lat": None, "lon": None, "sito": x.get("sito", ""), "nota": x.get("nota", "")})
    return out


def unisci(grezzi):
    """luoghi da più fonti -> uno solo se stesso comune e stesso nome, o a meno di 120 metri con un nome in comune."""
    out = []
    for g in grezzi:
        for o in out:
            vicino = g.get("lat") and o.get("lat") and distanza((g["lat"], g["lon"]), (o["lat"], o["lon"])) < 120
            if (chiave(g["comune"]) == chiave(o["comune"]) and stesso_nome(g["nome"], o["nome"], g["comune"])) or \
               (vicino and (o["cat"] == g["cat"] or stesso_nome(g["nome"], o["nome"], g["comune"]))):
                o["fonti"] = sorted(set(o["fonti"]) | set(g["fonti"]))
                for k in ("sito", "lat", "lon", "mymovies", "film_oggi", "indirizzo", "wikidata", "osm"):
                    if g.get(k) is not None and o.get(k) in (None, ""):
                        o[k] = g[k]
                if len(g["nome"]) > len(o["nome"]) and g["fonti"][0] != "mymovies":
                    o["altri_nomi"] = sorted(set(o.get("altri_nomi", [])) | {o["nome"]})
                    o["nome"] = g["nome"]
                break
        else:
            out.append(dict(g))
    return out


def confronta(luoghi, gia):
    for l in luoghi:
        l["coperto"], l["coperto_da"] = False, ""
        for n in gia:
            ok = (not n["comune"] or not l["comune"] or chiave(n["comune"]) == chiave(l["comune"])) and \
                 any(stesso_nome(nome, n["nome"], l["comune"]) for nome in [l["nome"], *l.get("altri_nomi", [])])
            if not ok and n.get("lat") and l.get("lat"):
                ok = distanza((n["lat"], n["lon"]), (l["lat"], l["lon"])) < 60 and bool(parole(n["nome"]) & parole(l["nome"]) or l["cat"] not in ("museo", "biblioteca"))
            if ok:
                l["coperto"], l["coperto_da"] = True, f'{n["cosa"]}: {n["nome"]}'
                break
    return luoghi


def priorita(l):
    """0 = da sistemare subito (cinema con film oggi), 1 = probabile (con sito o in due fonti), 2 = da guardare."""
    if l["cat"] == "cinema" and (l.get("film_oggi") or 0) > 0:
        return 0
    if l.get("sito") or len(l["fonti"]) >= 2:
        return 1
    return 2


def censisci(sigla, nome=None, prov_mm=None):
    iso = "IT-" + sigla.upper()
    nome = nome or CC.TUTTE.get(sigla, (sigla,))[0]
    prov_mm = prov_mm or (CC.CITTA.get(sigla, {}).get("mymovies") or MYMOVIES.get(sigla) or slug_mm(nome))
    rap = {"sigla": sigla, "nome": nome, "iso": iso, "data": time.strftime("%Y-%m-%d"), "fonti": {}, "errori": []}
    grezzi, comuni_pt = [], {}
    t0 = time.time()
    passo = lambda cosa: print(f"  {sigla}: {cosa} ({int(time.time() - t0)} s)", flush=True)  # noqa: E731
    passo("inizio")
    try:
        el = osm(iso)
        for e in el:
            t = e.get("tags", {})
            c = e.get("center") or ({"lat": e["lat"], "lon": e["lon"]} if "lat" in e else None)
            if t.get("admin_level") == "8" and t.get("name") and c:
                comuni_pt[t["name"]] = (c["lat"], c["lon"])
        for e in el:   # frazioni e località → comune più vicino (Bazzano → Valsamoggia, Porretta Terme → Alto Reno Terme)
            t = e.get("tags", {})
            if t.get("place") and t.get("name") and "lat" in e and comuni_pt and t["name"] not in comuni_pt:
                rap.setdefault("localita", {})[chiave(t["name"])] = comune_di(e["lat"], e["lon"], comuni_pt)
        for e in el:
            t = e.get("tags", {})
            tipo = t.get("amenity") if t.get("amenity") in CATEGORIE else t.get("tourism")
            if t.get("leisure") in ("dance", "dance_hall") or t.get("amenity") in ("dancing", "dance_hall", "disco"):
                tipo = "nightclub"   # 7/12/2026 (Stefano: «discoteche, ex discoteche, sale da ballo»): balere e sale da ballo → club
            # 15/12/2026 (Stefano: «palazzetti sport, multisale, chiese sconsacrate ecc»): palazzetti → luoghi di eventi (concerti,
            # spettacoli); chiese dismesse ed ex chiese, conventi, oratori → spazi delle mostre
            if t.get("leisure") in ("sports_hall", "sports_centre", "stadium"): tipo = "events_venue"
            elif t.get("disused:amenity") == "place_of_worship" or re.match(r"(?i)ex[ -](chiesa|convento|oratorio|chiostro|monastero)", t.get("name", "")): tipo = "gallery"
            if tipo not in CATEGORIE or not t.get("name"):
                continue
            c = e.get("center") or {"lat": e.get("lat"), "lon": e.get("lon")}
            grezzi.append({"nome": t["name"], "cat": CATEGORIE[tipo], "fonti": ["osm"], "osm": f'{e["type"]}/{e["id"]}',
                           "comune": comune_di(c.get("lat"), c.get("lon"), comuni_pt, t.get("addr:city", "")),
                           "_citta_osm": bool(t.get("addr:city")),
                           "lat": c.get("lat"), "lon": c.get("lon"),
                           "sito": t.get("website") or t.get("contact:website") or ""})
        # comune esatto per i luoghi di OpenStreetMap senza addr:city (il più vicino dei centri sbaglia nelle città grandi)
        senza = [g for g in grezzi if g.get("lat") is not None and not g.get("_citta_osm")]
        if senza:
            esatti = comuni_esatti([(g["lat"], g["lon"]) for g in senza])
            cambiati = 0
            for g, c in zip(senza, esatti):
                if c and c != g["comune"]:
                    g["comune"], cambiati = c, cambiati + 1
            rap["fonti"]["comune esatto"] = sum(1 for c in esatti if c)
            passo(f"comune esatto per {rap['fonti']['comune esatto']} luoghi ({cambiati} corretti)")
        for g in grezzi:
            g.pop("_citta_osm", None)
        rap["fonti"]["osm"] = len(grezzi)
        passo("OpenStreetMap letto")
    except Exception as e:
        rap["errori"].append(f"OpenStreetMap: {e}")
    rap["comuni"] = sorted(comuni_pt) or (CC.comuni(sigla) if sigla in CC.CITTA else [nome])
    try:   # 6/12/2026: l'elenco ufficiale ISTAT vale più di OpenStreetMap (fusioni recenti, nomi esatti)
        uff = comuni_istat(sigla)
        if uff:
            rap["controllo_comuni"] = confronta_comuni(sigla, uff, rap["comuni"], CC.comuni(sigla) if sigla in CC.CITTA else None)
            rap["comuni_osm"], rap["comuni"] = rap["comuni"], uff
            rap["fonti"]["istat"] = len(uff)
            # nomi di OpenStreetMap diversi da quelli ISTAT («Reggio Emilia» → «Reggio nell'Emilia»): i luoghi prendono il nome ufficiale
            cc = rap["controllo_comuni"]
            rin = abbina_nomi(cc["in_osm_non_istat"], cc["mancano_in_osm"])
            if rin:
                rap["comuni_rinominati"] = rin
                for g in grezzi:
                    if g.get("comune") in rin:
                        g["comune"] = rin[g["comune"]]
    except Exception as e:
        rap["errori"].append(f"ISTAT: {e}")
    try:
        n0 = len(grezzi)
        for b in wikidata(iso):
            lat = lon = None
            m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", b.get("coord", {}).get("value", ""))
            if m:
                lon, lat = float(m.group(1)), float(m.group(2))
            com = b.get("comuneLabel", {}).get("value", "")
            grezzi.append({"nome": b["itemLabel"]["value"], "cat": b["tipo"]["value"], "fonti": ["wikidata"],
                           "wikidata": b["item"]["value"].rsplit("/", 1)[-1], "lat": lat, "lon": lon,
                           "comune": comune_di(lat, lon, comuni_pt, com if com in comuni_pt else ""),
                           "sito": b.get("sito", {}).get("value", "")})
        rap["fonti"]["wikidata"] = len(grezzi) - n0
        passo("Wikidata letto")
    except Exception as e:
        rap["errori"].append(f"Wikidata: {e}")
    try:
        mm = mymovies(prov_mm, rap["comuni"])
        for s in mm:
            dove = re.search(r"- ([^-()]+?) \([^)]*\)\s*\.?\s*$", re.sub(r"\s*Sito\b.*$", "", s.get("indirizzo", "")))
            dove = dove.group(1).strip() if dove else ""
            com = s["comune"] or ""
            for cand in (dove, s.get("localita", ""), s["comune_mm"]):
                if com or not cand:
                    continue
                com = next((c for c in rap["comuni"] if slug_mm(c) == slug_mm(cand)), "") or rap.get("localita", {}).get(chiave(cand), "")
            com = com or ""      # sconosciuto: il confronto guarda solo il nome
            grezzi.append({"nome": s["nome"], "cat": "cinema", "fonti": ["mymovies"], "comune": com, "lat": None, "lon": None,
                           "mymovies": s["url"], "film_oggi": s.get("film_oggi"), "indirizzo": s.get("indirizzo", ""), "sito": ""})
        rap["fonti"]["mymovies"] = len(mm)
        passo("MyMovies letto")
    except Exception as e:
        rap["errori"].append(f"MyMovies: {e}")
    # 6/12/2026: luoghi che le fonti aperte non hanno (club e circoli spesso mancano su OpenStreetMap), scritti a mano in
    # dati/luoghi_aggiunti.json; entrano come gli altri e i calendari ne provano il sito ogni mese.
    agg = aggiunti(sigla)
    grezzi += agg
    if agg:
        rap["fonti"]["a mano"] = len(agg)
    if sigla not in CC.TUTTE:      # provincia nuova: i codici delle fonti per nuova_provincia.py
        rap["sonde"] = sonde(nome, prov_mm)
    rap["luoghi"] = confronta(unisci(grezzi), noti(sigla))
    for l in rap["luoghi"]:
        l["priorita"] = priorita(l)
    rap["luoghi"].sort(key=lambda l: (l["coperto"], l["priorita"], l["cat"], l["comune"], l["nome"]))
    return rap


# ---------------------------------------------------------------- scrittura
NOMI_CAT = {"cinema": "Cinema", "teatro": "Teatri e sale da concerto", "musica": "Locali con musica", "evento": "Spazi per eventi",
            "museo": "Musei e gallerie (mostre)", "biblioteca": "Biblioteche (incontri e presentazioni)"}


def riassunto(rap):
    r = [f"## {rap['nome']} ({rap['sigla']}) — {rap['data']}", ""]
    tot = len(rap["luoghi"])
    cop = sum(l["coperto"] for l in rap["luoghi"])
    r.append(f"Fonti: " + ", ".join(f"{k} {v}" for k, v in rap["fonti"].items()) + f" · comuni {len(rap.get('comuni', []))}"
             + f" · luoghi {tot}, già nella guida {cop}" + (f" · **errori: {'; '.join(rap['errori'])}**" if rap["errori"] else ""))
    cc = rap.get("controllo_comuni")
    if cc:   # 6/12/2026: comuni ufficiali ISTAT contro OpenStreetMap e perimetro della guida
        dif = [f"{n}: {', '.join(cc[c])}" for c, n in (("mancano_in_osm", "non su OpenStreetMap"), ("in_osm_non_istat", "su OpenStreetMap ma non ISTAT"),
               ("mancano_nel_perimetro", "**mancano nel perimetro della guida**"), ("nel_perimetro_non_istat", "**nel perimetro ma non ISTAT**")) if cc.get(c)]
        r.append(f"Comuni ISTAT {cc['istat']}" + (" — combaciano con OpenStreetMap" + (" e col perimetro" if "perimetro" in cc else "") if not dif else " · " + " · ".join(dif)))
    r.append("")
    for cat, titolo in NOMI_CAT.items():
        manca = [l for l in rap["luoghi"] if l["cat"] == cat and not l["coperto"]]
        if not manca:
            continue
        r.append(f"### {titolo}: {len(manca)} da guardare")
        for l in manca[:40 if cat in ("museo", "biblioteca") else 60]:
            seg = {0: "🔴", 1: "🟠", 2: "⚪"}[l["priorita"]]
            extra = [", ".join(l["fonti"])]
            if l.get("film_oggi") is not None:
                extra.append(f"film oggi {l['film_oggi']}")
            if l.get("sito"):
                extra.append(l["sito"])
            if l.get("mymovies"):
                extra.append(l["mymovies"])
            r.append(f"- {seg} **{l['nome']}** ({l['comune'] or '?'}) — " + " · ".join(extra))
        if len(manca) > 60:
            r.append(f"- … e altri {len(manca) - 60} (nel file {rap['sigla']}.json)")
        r.append("")
    return "\n".join(r)


def scrivi(rapporti):
    os.makedirs(USCITA, exist_ok=True)
    for rap in rapporti:
        vecchio = os.path.join(USCITA, f"{rap['sigla']}.json")
        # 6/12/2026: se OpenStreetMap non ha risposto (Ravenna, Overpass vuoto) il censimento è a metà: si tiene quello di prima
        if any(e.startswith("OpenStreetMap") for e in rap.get("errori", [])) and os.path.exists(vecchio):
            print(f"{rap['sigla']}: OpenStreetMap non ha risposto, tengo il censimento di prima", flush=True)
            continue
        json.dump(rap, open(vecchio, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tutti = []
    for f in sorted(os.listdir(USCITA)):
        if f.endswith(".json"):
            try:
                d = json.load(open(os.path.join(USCITA, f), encoding="utf-8"))
                if "nome" in d and "sigla" in d and "fonti" in d:   # 6/12: non i calendari_<sigla>.json dei calendari
                    tutti.append(d)
            except ValueError:
                pass
    testa = ["# Censimento dei luoghi (cinema, teatri, locali, musei) per provincia", "",
             "Scritto da `scripts/censimento_luoghi.py` (flusso «Censimento dei luoghi», il 1° del mese e a mano). "
             "Fonti aperte: OpenStreetMap, Wikidata, MyMovies. «Da guardare» = c'è nelle fonti ma non nella guida "
             "(né sale del cinema, né luoghi di eventi/mostre/incontri/serate, né mappa delle fonti).",
             "🔴 cinema con film oggi (da aggiungere subito) · 🟠 con sito ufficiale o in due fonti · ⚪ da verificare (può essere chiuso).", ""]
    open(os.path.join(USCITA, "LEGGIMI.md"), "w", encoding="utf-8").write("\n".join(testa + [riassunto(r) for r in tutti]) + "\n")


def applica_cinema(sigla, rad=RADICE):
    """Le sale del cinema trovate dal censimento con film oggi su mymovies e che la guida non ha: entrano in
    <cartella>/dati/cinema.json col campo «mymovies»; cinema_auto.py le legge dal giorno dopo (come le sale nuove che la
    scoperta del lunedì aggiunge da movieplayer e CineMap, con «auto»: true). Restituisce i nomi aggiunti."""
    import citta_cfg as cc
    cart = cc.TUTTE.get(sigla, (None, None))[1]
    if cart is None:
        return []
    pr = os.path.join(USCITA, f"{sigla}.json")
    pc = os.path.join(rad, cart, "dati", "cinema.json") if cart else os.path.join(rad, "dati", "cinema.json")
    if not os.path.exists(pr) or not os.path.exists(pc):
        return []
    rap, d = json.load(open(pr, encoding="utf-8")), json.load(open(pc, encoding="utf-8"))
    note = {s.get("mymovies") for s in d["sale"]}
    # perimetro della guida: i comuni di citta_cfg; per Milano (guida della città e dei comuni vicini, non di tutta la
    # Città metropolitana) quelli dove la guida ha già sale o eventi; Bologna tutta la Città metropolitana
    perim = None
    if sigla in cc.CITTA:
        perim = {chiave(c) for c in cc.comuni(sigla)}
    elif sigla == "mi":
        ev = leggi_js(os.path.join(rad, cart, "eventi.js")).get("eventi", [])
        perim = {chiave(s.get("citta", "")) for s in d["sale"]} | {chiave(e.get("citta", "")) for e in ev} | {"milano"}
    nuove = []
    for l in rap["luoghi"]:
        if l["cat"] != "cinema" or l["coperto"] or not l.get("mymovies") or not (l.get("film_oggi") or 0) or l["mymovies"] in note:
            continue
        alias = cc.CITTA.get(sigla, {}).get("alias", {})
        l = dict(l, comune=alias.get(l["comune"].lower(), l["comune"]))   # frazioni e località → comune
        if not l["comune"] or (perim is not None and chiave(l["comune"]) not in perim):
            continue      # comune sconosciuto: resta nel LEGGIMI.md da guardare a mano
        if any(chiave(s.get("citta", "")) == chiave(l["comune"]) and stesso_nome(s["nome"], l["nome"], l["comune"]) for s in d["sale"]):
            continue
        nid = "c%03d" % (1 + max([int(s["id"][1:]) for s in d["sale"] if re.match(r"c\d+$", s["id"])] or [0]))
        nome = re.sub(r"^(CINEMA|Cinema)\s+", "Cinema ", l["nome"].strip()).replace("CINEMA ", "Cinema ")
        if not nome.lower().startswith(("cinema", "cine", "multisala", "uci", "the space", "arena", "teatro", "sala", "pop up")):
            nome = "Cinema " + nome
        d["sale"].append({"id": nid, "nome": nome, "citta": l["comune"], "indirizzo": l.get("indirizzo", ""),
                          "tipo": "Multisala" if re.search(r"multi|plex|uci|space", nome, re.I) else "Arena" if re.search(r"arena", nome, re.I)
                          else "D'essai", "sito": l.get("sito", "") if str(l.get("sito", "")).startswith("https://") else "",
                          "fonte": l["mymovies"], "mymovies": l["mymovies"], "film": [], "auto": True, "censimento": rap["data"]})
        nuove.append(f"{nome} ({l['comune']})")
    # sale che la guida ha già ma che movieplayer e CineMap non leggono (Kursaal di Porretta, 0 film): il campo «mymovies»
    # fa leggere a cinema_auto la pagina di mymovies quando le altre fonti non danno film
    aggiornate = 0
    for l in rap["luoghi"]:
        if l["cat"] == "cinema" and l["coperto"] and l.get("mymovies") and l["mymovies"] not in note:
            nome = l["coperto_da"].split(": ", 1)[-1]
            for s in d["sale"]:
                if s["nome"] == nome and not s.get("mymovies"):
                    s["mymovies"] = l["mymovies"]
                    note.add(l["mymovies"])
                    aggiornate += 1
                    break
    if nuove or aggiornate:
        json.dump(d, open(pc, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(pc, "a", encoding="utf-8").write("\n")
    return nuove


ORE_TUTTE = 3.5   # il flusso si ferma a 5,5 ore e dopo il censimento ci sono ancora sale e calendari


def censita_il(sigla):
    """data dell'ultimo censimento della provincia ("" = mai: passa per prima)"""
    try:
        return str(json.load(open(os.path.join(USCITA, f"{sigla}.json"), encoding="utf-8")).get("data") or "")
    except (OSError, ValueError):   # muto: mai censita
        return ""


def main(a):
    if "--controlla-comuni" in a:   # 6/12/2026: comuni ISTAT contro censimento e perimetro (stampa, non salva)
        i = a.index("--controlla-comuni")
        sig = a[i + 1].replace(",", " ").split() if len(a) > i + 1 and not a[i + 1].startswith("--") else list(CC.TUTTE)
        controlla_comuni(sig)
        return
    if "--confronta" in a:   # senza rete: rifà solo il confronto coi dati di oggi
        rap = []
        for f in sorted(os.listdir(USCITA)):
            if re.match(r"^[a-z]{2}\.json$", f):
                r = json.load(open(os.path.join(USCITA, f), encoding="utf-8"))
                r["luoghi"] = confronta(r["luoghi"], noti(r["sigla"]))
                for l in r["luoghi"]:
                    l["priorita"] = priorita(l)
                r["luoghi"].sort(key=lambda l: (l["coperto"], l["priorita"], l["cat"], l["comune"], l["nome"]))
                rap.append(r)
        scrivi(rap)
        return
    sigle = []
    if "--tutte" in a:
        # 2/1/2027 (Cobra): il giro del mese su 108 province è stato tagliato dopo 5 ore e mezza senza salvare niente. Si parte
        # dalle province censite da più tempo e dopo ORE_TUTTE ore ci si ferma e si salva: le altre al giro dopo
        sigle = sorted(CC.TUTTE, key=censita_il)
    for i, x in enumerate(a):
        if x == "--citta":
            sigle += [s for s in a[i + 1].replace(",", " ").split() if s]
    nuove = [x.split(":", 1) for i, x in enumerate(a[1:]) if a[i] == "--nuova"]   # 6/12/2026: più province nuove in un giro
    nuova = None
    if "--sigla" in a:
        nuova = (a[a.index("--sigla") + 1], a[a.index("--nome") + 1] if "--nome" in a else None,
                 a[a.index("--mymovies") + 1] if "--mymovies" in a else None)
    if "--applica" in a:   # solo le sale del cinema (gli altri luoghi si guardano a mano: dati/censimento_luoghi/LEGGIMI.md)
        for s in (sigle or [f[:-5] for f in os.listdir(USCITA) if re.match(r"^[a-z]{2}\.json$", f)]):
            n = applica_cinema(s)
            print(f"{s}: sale del cinema aggiunte {len(n)}" + (": " + ", ".join(n) if n else ""))
        return
    rap, inizio = [], time.time()
    for s in dict.fromkeys(sigle):
        if "--tutte" in a and time.time() - inizio > ORE_TUTTE * 3600:
            print(f"tempo finito: {len(rap)} province censite, le altre {len(set(sigle)) - len(rap)} al prossimo giro", flush=True)
            break
        rap.append(censisci(s))
    if nuova:
        rap.append(censisci(*nuova))
    for s, n in nuove:
        rap.append(censisci(s, n.replace("_", " ")))   # «nuova:re:Reggio_Emilia»
    scrivi(rap)
    for r in rap:
        print(f"{r['sigla']}: " + ", ".join(f"{k} {v}" for k, v in r["fonti"].items())
              + f"; luoghi {len(r['luoghi'])}, da guardare {sum(not l['coperto'] for l in r['luoghi'])}"
              + (f"; ERRORI {r['errori']}" if r["errori"] else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
