"""Collegamenti da Events alle altre guide, comune per comune: scrive scorri/guide_vicine.json.
uso: python3 scripts/guide_vicine.py [--places FILE_O_URL] [--dinners FILE_O_URL]
     Gira da solo ogni giorno (.github/workflows/guide_vicine.yml, 3/12/2026): una città nuova su Places o Dinners, o un
     comune nuovo nei dati di Events, ha il suo link il giorno dopo.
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
CARTELLE = ["", "milano", "firenze", "ferrara", "ravenna", "modena", "forli-cesena"]
FILE = [("eventi.js", "eventi", "citta"), ("serate.js", "serate", "citta"), ("incontri.js", "incontri", "citta"),
        ("mostre.js", "mostre", "citta"), ("sport.js", "eventi", "citta"), ("cinema.js", "sale", "citta")]
PROV_EVENTS = ["bo", "mi", "fi", "fe", "ra", "mo", "fc"]
CAPO = {"": "Bologna", "milano": "Milano", "firenze": "Firenze", "ferrara": "Ferrara", "ravenna": "Ravenna", "modena": "Modena",
        "forli-cesena": "Forlì"}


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


def scegli(per_prov):
    if not per_prov:
        return ""
    for p in PROV_EVENTS:
        if p in per_prov:
            return per_prov[p]
    return next(iter(per_prov.values())) if len(per_prov) == 1 else ""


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
    pl = argv[argv.index("--places") + 1] if "--places" in argv else "https://achplaces.com/sitemap-1.xml"
    di = argv[argv.index("--dinners") + 1] if "--dinners" in argv else "https://achdinners.com/sitemap-pagine.xml"
    P, D = pagine(leggi(pl), "comune"), pagine(leggi(di), "citta")
    if len(P) < 1000 or len(D) < 100:
        print(f"guide_vicine: mappe del sito troppo corte (Places {len(P)}, Dinners {len(D)}): non scrivo niente")
        return 1
    out, senza = {}, []
    for n in comuni_events():
        s = slug(n)
        p, d = scegli(P.get(s, {})), scegli(D.get(s, {}))
        if p or d:
            out[n] = {k: v for k, v in (("p", p), ("d", d)) if v}
        else:
            senza.append(n)
    dest = os.path.join(RADICE, "scorri", "guide_vicine.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    # 3/12 06:52 (Stefano: «rendi automatico questo passaggio»): gira ogni giorno da solo (.github/workflows/guide_vicine.yml);
    # se i collegamenti sono gli stessi il file non si tocca, così non nasce un commit al giorno per la sola data
    try:
        prima = json.load(open(dest, encoding="utf-8")).get("comuni")
    except (OSError, ValueError):
        prima = None
    if prima == out:
        print(f"guide_vicine: niente di nuovo ({len(out)} comuni con un link)")
        return 0
    if prima:
        nuovi = sorted(n for n in out if out[n] != prima.get(n))
        tolti = sorted(n for n in prima if n not in out)
        print(f"guide_vicine: cambiati o nuovi {nuovi[:12]}; tolti {tolti[:12]}")
    json.dump({"quando": datetime.date.today().isoformat(), "fonti": {"places": pl, "dinners": di}, "comuni": out},
              open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    print(f"guide_vicine: {len(out)} comuni con un link (Places {sum('p' in v for v in out.values())}, "
          f"Dinners {sum('d' in v for v in out.values())}); senza pagina: {len(senza)} {senza[:8]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
