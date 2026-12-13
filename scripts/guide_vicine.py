"""Collegamenti da Events alle altre guide, comune per comune: scrive scorri/guide_vicine.json.
uso: python3 scripts/guide_vicine.py [--places FILE_O_URL] [--dinners FILE_O_URL]
     python3 scripts/guide_vicine.py --se-serve   → rilegge Places e Dinners solo se nei dati di Events c'è un comune mai visto
     Gira da solo SOLO quando serve (3/12/2026 07:00, Stefano: «automatico ma solo se necessario, non tutti i giorni»):
     - quando Places o Dinners pubblicano una mappa del sito con comuni/città cambiati: il loro flusso «Pagine per Google»
       manda l'avviso «guide-cambiate» a eventi-bologna (.github/workflows/guide_vicine.yml);
     - quando cambiano i dati di Events: con --se-serve, senza rete, guarda se c'è un comune nuovo; se no, si ferma subito.
     (predefiniti: https://achplaces.com/sitemap-1.xml e https://achdinners.com/sitemap-pagine.xml)

3/12/2026 00:16, Stefano: «pubblica, ma fai attenzione che tutti i link con Places e Dinners siano gestiti e corretti».
Per ogni comune che compare nei dati di Events (spettacoli, serate, incontri, mostre, cinema, sport delle 7 città) cerca la
pagina vera del comune su Places (/comune/<nome>-<pv>/) e su Dinners (/citta/<nome>-<pv>/) nelle loro mappe del sito: si
mette un link solo se la pagina esiste davvero. A parità di nome vince la provincia delle città di Events.
Formato: {"comuni": {"Bologna": {"p": "https://achplaces.com/comune/bologna-bo/", "d": "https://achdinners.com/citta/bologna-bo/"}, …},
          "fonti": {...}, "quando": "AAAA-MM-GG"}"""
import datetime, json, os, re, sys, unicodedata, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pagine_eventi import leggi_js  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 9/12/2026 (Stefano: «hai controllato tutti i link con Places … per tutte le province?»): l'elenco era scritto a mano con
# le prime 7 città e Roma, Napoli, Torino… non avevano i link verso Places e Dinners. Ora le città vengono da
# scripts/citta_cfg.py, l'unico elenco: una provincia nuova entra da sola (prova_guide_vicine.py lo controlla).
import citta_cfg as _CC  # noqa: E402
CARTELLE = [c for _n, c in _CC.TUTTE.values()]
FILE = [("eventi.js", "eventi", "citta"), ("serate.js", "serate", "citta"), ("incontri.js", "incontri", "citta"), ("visite.js", "visite", "citta"),
        ("mostre.js", "mostre", "citta"), ("sport.js", "eventi", "citta"), ("cinema.js", "sale", "citta")]
PROV_EVENTS = list(_CC.TUTTE)
CAPO = {c: ("Forlì" if c == "forli-cesena" else n) for n, c in _CC.TUTTE.values()}


def slug(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def leggi(dove):
    if re.match(r"https?://", dove):
        with urllib.request.urlopen(urllib.request.Request(dove, headers={"User-Agent": "AchEvents/1.0"}), timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    return open(dove, encoding="utf-8").read()


def pagine(testo, parte):
    """{slug del comune: {provincia: url}} dalle <loc> …/<parte>/<slug>-<pv>/"""
    r = {}
    for u in re.findall(r"<loc>([^<]+)</loc>", testo):
        m = re.search(rf"/{parte}/([a-z0-9-]+)-([a-z]{{2}})/?$", u)
        if m:
            r.setdefault(m.group(1), {})[m.group(2)] = u if u.endswith("/") else u + "/"
    return r


# 13/12/2026: lo stesso comune ha nomi diversi nelle guide e nei dati (Places «reggio-emilia», Dinners «reggio-nell-emilia»;
# Events «Reggio Calabria», le guide «Reggio di Calabria»); a volte il luogo è il nome della provincia. Si provano in ordine.
STESSO = [["Reggio Emilia", "Reggio nell'Emilia"], ["Reggio Calabria", "Reggio di Calabria"],
          ["Verbano-Cusio-Ossola", "Verbania"], ["Forlì-Cesena", "Forlì"], ["Pesaro e Urbino", "Pesaro"],
          ["Massa-Carrara", "Massa"], ["Barletta-Andria-Trani", "Barletta"], ["Monza e della Brianza", "Monza"],
          ["Monza e Brianza", "Monza"], ["Bolzano/Bozen", "Bolzano"], ["Aosta/Aoste", "Aosta"]]


def nomi_uguali(n):
    """il nome e i suoi equivalenti, come slug, senza doppioni (il nome stesso per primo)"""
    out = [slug(n)]
    for g in STESSO:
        if slug(n) in {slug(x) for x in g}:
            out += [slug(x) for x in g]
    return list(dict.fromkeys(out))


def scegli(per_prov):
    if not per_prov:
        return ""
    for p in PROV_EVENTS:
        if p in per_prov:
            return per_prov[p]
    return next(iter(per_prov.values())) if len(per_prov) == 1 else ""


def guida_nuova(p, d):
    """dalle vecchie pagine per Google alla guida nuova (10/12/2026)"""
    m = re.search(r"/comune/([a-z0-9-]+-[a-z]{2})/?$", p or "")
    p = f"https://achplaces.com/#{m.group(1)}" if m else p
    d = "https://achdinners.com/" if d else d
    return p, d


def provincia_events():
    """{comune: sigla} per i comuni dentro il perimetro delle province di Events (scripts/citta_cfg.py)"""
    r = {}
    for k in PROV_EVENTS:
        try:
            for c in _CC.comuni(k):
                r.setdefault(c, k)
        except Exception:  # noqa: BLE001
            pass
    return r


def comuni_events():
    nomi = set(CAPO.values())
    for c in CARTELLE:
        for f, lista, campo in FILE:
            p = os.path.join(RADICE, c, f)
            if os.path.isfile(p):
                for x in leggi_js(p).get(lista) or []:
                    if x.get(campo):
                        nomi.add(x[campo].strip())
    return sorted(nomi)


def main(argv):
    dest = os.path.join(RADICE, "scorri", "guide_vicine.json")
    if "--se-serve" in argv:
        try:
            visti = set(json.load(open(dest, encoding="utf-8")).get("visti") or [])
        except (OSError, ValueError):
            visti = set()
        nuovi = [n for n in comuni_events() if n not in visti]
        if not nuovi:
            print("guide_vicine: nessun comune nuovo nei dati di Events, niente da fare")
            return 0
        print(f"guide_vicine: comuni nuovi nei dati di Events: {nuovi[:12]}")
    pl = argv[argv.index("--places") + 1] if "--places" in argv else "https://achplaces.com/sitemap-1.xml"
    di = argv[argv.index("--dinners") + 1] if "--dinners" in argv else "https://achdinners.com/sitemap-pagine.xml"
    P, D = pagine(leggi(pl), "comune"), pagine(leggi(di), "citta")
    # 13/12/2026 (Stefano 18:47: «i collegamenti tra Events, Places, Dinners… devono funzionare al meglio, soprattutto con le
    # province nuove»): Dinners pubblica comuni.json, i comuni che la sua guida sa aprire (#<comune>-<pv>, almeno un locale).
    # Con quell'elenco «Dove mangiare» c'è in ogni comune con locali (prima solo nei 241 con la vecchia pagina /citta/:
    # 134 comuni di Events su 755). Se l'elenco non si legge, si resta alle vecchie pagine, dicendolo.
    dc = argv[argv.index("--dinners-comuni") + 1] if "--dinners-comuni" in argv else "https://achdinners.com/comuni.json"
    DC = None
    if dc != "nessuno":
        try:
            DC = set(json.loads(leggi(dc)).get("comuni") or [])
            if len(DC) < 1000:
                print(f"guide_vicine: comuni.json di Dinners troppo corto ({len(DC)}): uso le vecchie pagine /citta/")
                DC = None
        except Exception as e:  # noqa: BLE001
            print(f"guide_vicine: comuni.json di Dinners non letto ({e}): uso le vecchie pagine /citta/")
    if len(P) < 1000 or len(D) < 100:
        print(f"guide_vicine: mappe del sito troppo corte (Places {len(P)}, Dinners {len(D)}): non scrivo niente")
        return 1
    out, senza, tutti = {}, [], comuni_events()
    pv_di = provincia_events()
    for n in tutti:
        uguali = nomi_uguali(n)
        s = uguali[0]
        p = next((scegli(P[x]) for x in uguali if x in P and scegli(P[x])), "")
        d = next((scegli(D[x]) for x in uguali if x in D and scegli(D[x])), "")
        pv = pv_di.get(n) or next((re.search(r"-([a-z]{2})/$", u).group(1) for u in (p, d) if u), "")
        if not pv and DC is not None:   # 13/12/2026: provincia dall'elenco di Dinners, se il nome è di un comune solo (o uno in Events)
            pv = next((v for v in (scegli({x[len(u) + 1:]: x[len(u) + 1:] for x in DC if x.startswith(u + "-") and len(x) == len(u) + 3})
                                    for u in uguali) if v), "")
        # 10/12/2026 (Stefano: «mi raccomando poi i collegamenti con places, dinners e dishes»): Ach's Dishes apre la
        # provincia con achdishes.com/#provincia-<sigla> (le ricette e i prodotti di quel territorio), per ogni provincia
        r = f"https://achdishes.com/#provincia-{pv}" if pv else ""
        # 10/12/2026 10:03 (Stefano: «I collegamenti rimandano a stralci dei vecchi siti non ai nuovi»): le pagine
        # /comune/ e /citta/ sono le vecchie pagine per Google. Places apre il comune nella guida nuova con
        # achplaces.com/#<comune>-<pv>; la guida nuova di Dinners non ha ancora un indirizzo per comune: si apre la guida.
        p, d = guida_nuova(p, d)
        if DC is not None:
            d = next((f"https://achdinners.com/#{x}-{pv}" for x in uguali if pv and f"{x}-{pv}" in DC), "")
        if p or d or r:
            out[n] = {k: v for k, v in (("p", p), ("d", d), ("s", r)) if v}
        if not (p or d):
            senza.append(n)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    # se collegamenti e comuni visti sono gli stessi il file non si tocca (niente commit per la sola data)
    try:
        vecchio = json.load(open(dest, encoding="utf-8"))
        prima, visti_prima = vecchio.get("comuni"), vecchio.get("visti")
    except (OSError, ValueError):
        prima, visti_prima = None, None
    if prima == out and visti_prima == tutti:
        print(f"guide_vicine: niente di nuovo ({len(out)} comuni con un link)")
        return 0
    if prima:
        nuovi = sorted(n for n in out if out[n] != prima.get(n))
        tolti = sorted(n for n in prima if n not in out)
        print(f"guide_vicine: cambiati o nuovi {nuovi[:12]}; tolti {tolti[:12]}")
    json.dump({"quando": datetime.date.today().isoformat(), "fonti": {"places": pl, "dinners": dc if DC is not None else di}, "comuni": out, "visti": tutti},
              open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"guide_vicine: {len(out)} comuni con un link (Places {sum('p' in v for v in out.values())}, "
          f"Dinners {sum('d' in v for v in out.values())}, Dishes {sum('s' in v for v in out.values())}); senza pagina: {len(senza)} {senza[:8]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
