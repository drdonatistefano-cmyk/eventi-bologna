"""Indice delle schede di Mentelocale degli ultimi mesi, per provincia (17/12/2026).

Stefano 17/12 09:50: «fai la stessa cosa con le 10 ottiche per spettacoli ed incontri». Nella ricerca (sonde del 17/12) le
province deboli avevano gli spettacoli su Mentelocale ma noi non li vedevamo: la pagina della provincia mostra solo i
prossimi giorni (Campobasso: «Dai dintorni» Benevento e Foggia), mentre la scheda del Teatro Savoia del 27/11 era uscita
settimane prima. Mentelocale pubblica in robots.txt le sue mappe del sito (sitemap/N.xml) con ogni scheda e la data di
aggiornamento; le schede hanno i dati strutturati schema.org Event (data, luogo, comune). Qui si leggono le mappe una volta
per giro e si tengono, per ogni provincia di Mentelocale (la parte dell'indirizzo dopo il dominio), le schede aggiornate
negli ultimi GIORNI giorni, dalla più nuova. Le leggono scripts/eventi_auto.py (spettacoli) e scripts/incontri_auto.py
(incontri, solo le schede col nome da incontro). Scrive dati/mentelocale_indice.json.

Uso: python3 scripts/mentelocale_indice.py [--giorni 150]    Prova: scripts/prova_mentelocale_indice.py"""
import datetime, json, os, re, sys, time, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Mozilla/5.0 (compatible; AchEventsBot/1.0; +https://achevents.com)"
GIORNI = 150
SCHEDA = re.compile(r"<loc>https://www\.mentelocale\.it/([a-z0-9-]+)/(\d+)-[^<]*?\.htm</loc>\s*(?:<lastmod>([0-9-]{10})[^<]*</lastmod>)?")
NON_PROVINCE = {"magazine", "italia", "news"}


def prendi(u, tent=3):
    for i in range(tent):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            time.sleep(5 * (i + 1))
    return ""


def mappe(robots):
    """Le mappe del sito elencate in robots.txt, solo quelle numerate (le schede), dalla più nuova."""
    m = re.findall(r"(?im)^sitemap:\s*(https://www\.mentelocale\.it/sitemap/(\d+)\.xml)", robots or "")
    return [u for u, n in sorted(m, key=lambda x: -int(x[1])) if int(n) > 0]


def schede(xml, oggi, giorni=GIORNI):
    """{provincia: [(numero, indirizzo, data)]} delle schede aggiornate da non più di «giorni» giorni."""
    da = (oggi - datetime.timedelta(days=giorni)).isoformat()
    out = {}
    for m in SCHEDA.finditer(xml or ""):
        prov, num, quando = m.group(1), int(m.group(2)), m.group(3) or ""
        if prov in NON_PROVINCE or not quando or quando < da: continue
        u = m.group(0)[5:m.group(0).index("</loc>")]
        out.setdefault(prov, []).append((num, u, quando))
    return out


def leggi(oggi=None, giorni=GIORNI, prendi=prendi, quante=2):
    oggi = oggi or datetime.date.today()
    rob = prendi("https://www.mentelocale.it/robots.txt")
    import urllib.robotparser
    rp = urllib.robotparser.RobotFileParser(); rp.parse((rob or "").splitlines())
    if not rob or not rp.can_fetch(UA, "https://www.mentelocale.it/sitemap/2.xml") or not rp.can_fetch(UA, "https://www.mentelocale.it/campobasso/1-x.htm"):
        return {"aggiornato": oggi.isoformat(), "errore": "robots.txt non letto o non permette", "province": {}}
    tutte = {}
    lette = 0
    for u in mappe(rob)[:quante]:   # le schede nuove sono nelle ultime mappe (numeri più alti)
        x = prendi(u)
        if not x: continue
        lette += 1
        for p, v in schede(x, oggi, giorni).items():
            tutte.setdefault(p, []).extend(v)
    prov = {p: [u for _, u, _ in sorted(set(v), key=lambda t: -t[0])] for p, v in tutte.items()}
    return {"aggiornato": oggi.isoformat(), "giorni": giorni, "mappe_lette": lette, "province": prov}


# 17/12/2026: i nomi di provincia che Mentelocale usa negli indirizzi, letti dalle sue mappe (sonda «trova» su sitemap/2.xml).
# Cinque nostre fonti avevano il nome sbagliato (massa, l-aquila, pesaro-e-urbino, monza-e-brianza, verbano): leggevano
# pagine vuote. Crotone non c'è. La prova controlla che ogni fonte Mentelocale di dati/locali_sito.json usi uno di questi.
PROVINCE_ML = set("""agrigento alessandria ancona aosta arezzo ascoli-piceno asti avellino bari barletta-andria-trani belluno
benevento bergamo biella bologna bolzano brescia brindisi cagliari caltanissetta campobasso caserta catania catanzaro chieti
como cosenza cremona cuneo enna fermo ferrara firenze foggia forli-cesena frosinone genova gorizia grosseto imperia isernia
la-spezia laquila latina lecce lecco livorno lodi lucca macerata mantova massa-carrara matera messina milano modena
monza-brianza napoli novara nuoro oristano padova palermo parma pavia perugia pesaro-urbino pescara piacenza pisa pistoia
pordenone potenza prato ragusa ravenna reggio-calabria reggio-emilia rieti rimini roma rovigo salerno sassari savona siena
siracusa sondrio sud-sardegna taranto teramo terni torino trapani trento treviso trieste udine varese venezia
verbano-cusio-ossola vercelli verona vibo-valentia vicenza viterbo""".split())

SLUG_INCONTRO = re.compile(r"presentazion|-libro|-libri-|incontr|conferenz|dialog|lectio|convegn|tavola-rotonda|intervist|"
                           r"firmacopie|reading|-talk|seminari|scrittor|autore|autrice|romanzo|saggio|giornalist", re.I)


def di_provincia(indice, slug, solo_incontri=False, quante=100):
    """Le schede di una provincia di Mentelocale (le più nuove prima); con solo_incontri quelle col nome da incontro."""
    v = (indice or {}).get("province", {}).get(slug, [])
    if solo_incontri: v = [u for u in v if SLUG_INCONTRO.search(u.rsplit("/", 1)[-1])]
    return v[:quante]


def carica():
    try: return json.load(open(os.path.join(R, "dati", "mentelocale_indice.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}


if __name__ == "__main__":
    g = int(sys.argv[sys.argv.index("--giorni") + 1]) if "--giorni" in sys.argv else GIORNI
    r = leggi(giorni=g)
    os.makedirs(os.path.join(R, "dati"), exist_ok=True)
    json.dump(r, open(os.path.join(R, "dati", "mentelocale_indice.json"), "w", encoding="utf-8"), ensure_ascii=False)
    n = sum(len(v) for v in r["province"].values())
    print(f"Mentelocale: {r.get('mappe_lette', 0)} mappe, {len(r['province'])} province, {n} schede degli ultimi {g} giorni"
          + (f" — {r['errore']}" if r.get("errore") else ""))
