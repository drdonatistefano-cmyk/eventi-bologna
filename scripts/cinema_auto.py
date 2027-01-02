#!/usr/bin/env python3
"""Aggiornamento automatico della scheda Cinema (gira su GitHub Actions, senza Claude).

Legge ogni giorno:
  - le pagine delle singole sale su movieplayer.it (campo `fonte` di dati/cinema.json): film e orari di oggi;
  - cinemap.it (campo `cinemap` delle sale): programma dei prossimi giorni con link d'acquisto;
  - cinetecadibologna.it/programmazione/: proiezioni di oggi di Lumière, Modernissimo e Sala Cervi.
Il lunedì (o con --scopri) cerca anche sale nuove nelle pagine dei comuni della provincia su movieplayer.

Scrive dati/cinema.json, cinema.js (tramite scripts/cinema.py) e dati/cinema_stato.json.
Esce con codice 1 se la lettura non è riuscita abbastanza: il flusso GitHub lo segnala e
Claude interviene come riserva (vedi PROCEDURA.md, sezione Cinema).
Rispetta robots.txt: niente pagine di ricerca né filtri con parametri; una pagina al secondo.
"""
import datetime, html, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# --citta mi: Milano (dati in milano/dati/, pagina in milano/cinema.js); senza opzione: Bologna
CITTA = sys.argv[sys.argv.index("--citta") + 1] if "--citta" in sys.argv else "bo"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC   # Ravenna e Ferrara (dal 15/11/2026)
import sale_cinema as SC   # 21/12/2026: una sala = una scheda, con indirizzo
CART = os.path.join(RADICE, "milano") if CITTA == "mi" else os.path.join(RADICE, CC.CITTA[CITTA]["cartella"]) if CITTA in CC.CITTA else RADICE
DATI = os.path.join(CART, "dati", "cinema.json")
STATO = os.path.join(CART, "dati", "cinema_stato.json")
CACHE = os.path.join(RADICE, "dati", "film_info.json")   # schede dei film già lette: ogni film si legge una volta sola
UA = "Mozilla/5.0 (compatible; EventiBolognaBot/1.0; +https://achevents.com/)"
CINETECA = "https://cinetecadibologna.it/programmazione/film-in-programma/"  # tutta la settimana
CT_SALE = {"lumi": "Cinema Lumière", "modernissimo": "Cinema Modernissimo", "cervi": "Sala Cervi"}
# comuni della Città metropolitana come li chiama movieplayer → nome ufficiale
COMUNI_MP = {"bazzano": "Valsamoggia", "porretta-terme": "Alto Reno Terme"}
UFFICIALI = ["Casalecchio di Reno", "Zola Predosa", "Sasso Marconi", "Valsamoggia", "Monte San Pietro",
    "San Giovanni in Persiceto", "Anzola dell'Emilia", "Calderara di Reno", "Crevalcore", "Sala Bolognese",
    "Sant'Agata Bolognese", "Castel Maggiore", "Argelato", "Bentivoglio", "Castello d'Argile", "Galliera",
    "Pieve di Cento", "San Giorgio di Piano", "San Pietro in Casale", "Budrio", "Baricella",
    "Granarolo dell'Emilia", "Malalbergo", "Minerbio", "Molinella", "Castenaso", "San Lazzaro di Savena",
    "Ozzano dell'Emilia", "Pianoro", "Loiano", "Monghidoro", "Monterenzio", "Imola", "Castel San Pietro Terme",
    "Medicina", "Dozza", "Castel Guelfo di Bologna", "Mordano", "Borgo Tossignano", "Casalfiumanese",
    "Fontanelice", "Castel del Rio", "Alto Reno Terme", "Camugnano", "Castel d'Aiano", "Castel di Casio",
    "Castiglione dei Pepoli", "Gaggio Montano", "Grizzana Morandi", "Lizzano in Belvedere", "Marzabotto",
    "Monzuno", "San Benedetto Val di Sambro", "Vergato"]
MP_CITTA, MM_CITTA = "bologna", "bologna"     # pagine città su movieplayer e mymovies
if CITTA == "mi":
    MP_CITTA, MM_CITTA = "milano", "milano"
    COMUNI_MP = {}
    UFFICIALI = ["Milano", "Rho", "Pero", "Arese", "Bollate", "Sesto San Giovanni", "Cinisello Balsamo", "Cologno Monzese",
        "Legnano", "Assago", "Rozzano", "San Donato Milanese", "San Giuliano Milanese", "Segrate", "Peschiera Borromeo",
        "Pioltello", "Cernusco sul Naviglio"]
if CITTA in CC.CITTA:
    MP_CITTA, MM_CITTA = CC.CITTA[CITTA]["movieplayer"], CC.CITTA[CITTA]["mymovies"]
    COMUNI_MP = {}
    UFFICIALI = CC.comuni(CITTA)    # il capoluogo per primo


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


UFF = {slug(c): c for c in UFFICIALI}


def scarica(url):
    time.sleep(1.0)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def scarica_con_riprove(url, volte=3, scarica=None):
    """24/12/2026 (Stefano: «ricontrolla che tutto sia in ordine per un'ottima gestione degli aggiornamenti»): la pagina della
    Cineteca dal 21 al 23/12 non ha risposto in tempo 4 volte, e un solo tentativo bastava a far fallire tutto il giro.
    Ora si riprova (dopo 20 e 40 secondi) prima di arrendersi."""
    scarica = scarica or globals()["scarica"]
    for k in range(volte):
        try: return scarica(url)
        except Exception:
            if k == volte - 1: raise
            time.sleep(20 * (k + 1))


def tieni_futuri(film, oggi):
    """24/12/2026: se una fonte che dà tutta la settimana (la Cineteca) oggi non risponde, le sue sale non si svuotano:
    resta il programma già letto, da oggi in poi (i giorni passati no). Restituisce i film tenuti."""
    o = oggi.isoformat(); tenuti = []
    for f in film or []:
        g = {k: x for k, x in (f.get("giorni") or {}).items() if k >= o and x}
        if g: tenuti.append(dict(f, giorni=g, orari=g.get(o, [])))
    return tenuti


def testo(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def ora(s):
    m = re.match(r"^(\d{1,2})[.:](\d{2})$", s.strip())
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m else None


def leggi_movieplayer(h):
    """Film e orari di oggi da una pagina sala di movieplayer."""
    i = h.find("list--film-cinema")
    if i < 0:
        raise ValueError("struttura della pagina cambiata (manca list--film-cinema)")
    blocco = h[i:]
    out = []
    for item in re.split(r'<div class="grid-item d-grid', blocco)[1:]:
        t = re.search(r'grid-item__title[^>]*>(.*?)</h2>', item, re.S)
        if not t:
            continue
        titolo = testo(t.group(1))
        orari, vo_ore = [], []
        for cella in re.findall(r'<div class="flex-fill[^"]*">(.*?)</div>', item, re.S):
            o = ora(re.sub(r"<span.*", "", cella, flags=re.S).strip())
            if not o:
                continue
            orari.append(o)
            if "originale" in cella.lower():
                vo_ore.append(o)
        generi = re.search(r"Generi:(.*?)</p>", item, re.S)
        generi = ", ".join(x.strip() for x in testo(generi.group(1)).split(",") if x.strip()) if generi else ""
        cast = re.search(r'media__cast[^>]*>(.*?)</p>', item, re.S)
        cast = testo(cast.group(1)) if cast else ""
        regia = re.search(r"film di (.+?)(?: con |$)", cast)
        regia = regia.group(1).strip() if regia else ""
        inter = re.search(r"\bcon (.+)$", cast)
        inter = inter.group(1).strip() if inter else ""
        inter = re.sub(r"\s+,", ",", inter)
        if not regia:   # ripiego: il titolo del link alla recensione («… del film di Nome Cognome»)
            rr = re.search(r'title="[^"]*\bfilm di ([A-ZÀ-Ý][^"<>]{2,60}?)(?: con [^"]*)?"', item)
            regia = html.unescape(rr.group(1)).strip() if rr else ""
        date = re.search(r'media__dates[^>]*>(.*?)</p>', item, re.S)
        date = testo(date.group(1)) if date else ""
        durata = re.search(r"(\d{2,3}) min", date)
        anno = re.match(r"\s*(\d{4})", date)
        versione = ""
        if vo_ore:
            versione = "Versione originale" + ("" if len(vo_ore) == len(orari) else " (solo ore " + ", ".join(vo_ore) + ")")
        if titolo:
            out.append({"titolo": titolo, "orari": sorted(set(orari)), "versione": versione, "genere": generi, "regia": regia,
                        "interpreti": inter, "durata": int(durata.group(1)) if durata else None, "anno": int(anno.group(1)) if anno else None})
    return out


def leggi_cineteca(h, oggi):
    """Proiezioni di oggi nelle sale della Cineteca."""
    if "c-repeat-loop" not in h:
        raise ValueError("struttura della pagina della Cineteca cambiata")
    per_sala = {}
    for b in re.split(r'class="c-repeat-loop__content-container"', h)[1:]:
        dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})', b)
        if not dt or dt.group(1) != oggi:
            continue
        tit = re.search(r'c-repeat-loop__title[^>]*>(.*?)</h6>', b, re.S)
        dove = re.search(r'c-repeat-loop__where">(.*?)</div>', b, re.S)
        if not tit or not dove:
            continue
        dove = testo(dove.group(1)).lower()
        sala = next((v for k, v in CT_SALE.items() if k in dove), None)
        if not sala:
            continue
        info = re.search(r'c-repeat-loop__title-info">(.*?)</p>', b, re.S)
        info = testo(info.group(1)) if info else ""
        regia = re.search(r"\bdi (.+?) \(\d+", info)
        pa = re.match(r"\((?:[^,()]*, )?([^/()]+)/(\d{4})\)", info)
        du = re.search(r"\((\d+)′\)", info)
        ver = re.search(r'audio-info.*?info-item-text">(.*?)</div>', b, re.S)
        titolo = testo(tit.group(1))
        link = re.search(r'href="(https://cinetecadibologna\.it/programmazione/proiezione/[^"?]+/)', b)
        f = per_sala.setdefault(sala, {}).setdefault(titolo.lower(), {"titolo": titolo, "orari": [], "versione": testo(ver.group(1)) if ver else "", "genere": "", "regia": regia.group(1) if regia else "", "paese": pa.group(1).strip() if pa else "", "anno": int(pa.group(2)) if pa else None, "durata": int(du.group(1)) if du else None, "_scheda": link.group(1) if link else ""})
        f["orari"].append(dt.group(2))
    for films in per_sala.values():
        for f in films.values():
            f["orari"] = sorted(set(f["orari"]))
    return {k: list(v.values()) for k, v in per_sala.items()}


def chiave(s):
    s = unicodedata.normalize("NFD", html.unescape(s).lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def leggi_mymovies(h):
    """Scheda breve di ogni film in programmazione a Bologna (genere, paese, anno, durata, regia, interpreti)."""
    if "schedine-titolo" not in h:
        raise ValueError("struttura della pagina mymovies cambiata")
    out = {}
    for b in h.split('class="schedine-titolo"')[1:]:
        b = b[:6000]
        tt = re.search(r'<a href="(https://www\.mymovies\.it/film/\d{4}/[^"]+)" title="([^"]+)"', b)
        if not tt:
            continue
        lancio = re.search(r'schedine-lancio">(.*?)</div>', b, re.S)
        lancio = lancio.group(1) if lancio else ""
        gen = [html.unescape(g) for g in re.findall(r'title="Film [^"]+" href="https://www\.mymovies\.it/film/[a-z-]+/">([^<]+)</a>', lancio)]
        pa = re.search(r'\?country=[^"]+">([^<]+)</a>', lancio)
        du = re.search(r"Durata (\d+) Minuti", lancio)
        an = re.search(r'/film/(\d{4})/">\d{4}</a>', lancio)
        reg = re.search(r"Un film di (.*?)\.\s*(?:<span|<strong|</div>)", b, re.S)
        con = re.search(r"<span>Con (.*?)</span>", b, re.S)
        nomi = lambda s: [html.unescape(x).strip() for x in re.findall(r">([^<]+)</a>", s)]
        r_ = nomi(reg.group(1)) if reg else []
        c_ = nomi(con.group(1))[:4] if con else []
        info = {"genere": ", ".join(gen), "paese": html.unescape(pa.group(1)).strip() if pa else "",
                "durata": int(du.group(1)) if du else None, "anno": int(an.group(1)) if an else None,
                "regia": " e ".join(r_), "interpreti": (", ".join(c_[:-1]) + " e " + c_[-1]) if len(c_) > 1 else "".join(c_),
                "scheda": tt.group(1)}
        titolo = html.unescape(tt.group(2))
        for k in {chiave(titolo), chiave(titolo.split(" - ")[0])}:
            out.setdefault(k, info)
    return out


def leggi_mymovies_sala(h):
    """Film e orari di oggi dalla pagina di una sala su mymovies (robots.txt di mymovies.it permette tutto).
    6/12/2026 (censimento dei luoghi): è la fonte che copre tutte le province, anche le sale che movieplayer e CineMap non
    hanno (Palazzo Vecchio di Bagnacavallo). Ogni film: blocco «schedine-titolo», orari fra «OGGI AL CINEMA» e «In provincia»."""
    if "<h1>" not in h:
        raise ValueError("struttura della pagina mymovies cambiata (manca h1)")
    b = h[h.find("<h1>"):]
    if re.search(r"Non sono presenti film in programmazione", b, re.I):
        return []
    out = []
    for p in b.split('class="schedine-titolo"')[1:]:
        tt = re.search(r'<a href="(https://www\.mymovies\.it/film/\d{4}/[^"]+)" title="([^"]+)"', p[:3000])
        if not tt:
            continue
        piano = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", p[:60000], flags=re.S)))
        i = piano.find("OGGI AL CINEMA")
        if i < 0:
            continue
        fine = min([j for j in (piano.find("In provincia", i), piano.find("oppure cerca", i), piano.find("Recensione |", i)) if j > 0] or [i + 600])
        orari = sorted({o for o in (ora(x) for x in re.findall(r"\b\d{1,2}[:.]\d{2}\b", piano[i:fine])) if o})
        if not orari:
            continue
        lancio = re.search(r'schedine-lancio">(.*?)</div>', p, re.S)
        lancio = lancio.group(1) if lancio else ""
        gen = [html.unescape(g) for g in re.findall(r'title="Film [^"]+" href="https://www\.mymovies\.it/film/[a-z-]+/">([^<]+)</a>', lancio)]
        du = re.search(r"Durata (\d+) Minuti", lancio)
        an = re.search(r'/film/(\d{4})/">\d{4}</a>', lancio)
        reg = re.search(r"Un film di (.*?)\.\s*(?:<span|<strong|</div>|Con )", p, re.S)
        con = re.search(r"Con (.*?)(?:Uscita|</span>)", p[max(0, p.find("Un film di")):], re.S) if "Un film di" in p else None
        nomi = lambda s: [html.unescape(x).strip() for x in re.findall(r">([^<]+)</a>", s)]
        r_ = nomi(reg.group(1)) if reg else []
        c_ = nomi(con.group(1))[:4] if con else []
        out.append({"titolo": html.unescape(tt.group(2)), "orari": orari, "versione": "", "genere": ", ".join(gen),
                    "regia": " e ".join(r_), "interpreti": (", ".join(c_[:-1]) + " e " + c_[-1]) if len(c_) > 1 else "".join(c_),
                    "durata": int(du.group(1)) if du else None, "anno": int(an.group(1)) if an else None, "scheda": tt.group(1)})
    return out


WFILE = os.path.join(RADICE, "dati", "film_wiki.json")


NON_FILM = re.compile(r"\b(prenotazion[ie]|biglietteria|acquista (i )?biglietti|programmazione settimanale)\b", re.I)


def ripara(t):
    """Testo letto con la codifica sbagliata («26Â° River to River», «Ã¨»): lo rimette in UTF-8 (5/12/2026)."""
    if t and re.search(r"[ÃÂ][\x80-\xbf°±²³´µ¶·¸¹º»¼½¾¿]", t):
        try:
            return t.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return t.replace("Â°", "°").replace("Â", "")
    return t


def rassegna_di(t):
    """Nome della rassegna o della serata speciale nel titolo (5/12/2026), o "":
    «26° River to River - 52 Blue» → «26° River to River»; «Starlet - Rassegna Sean Baker» → «Rassegna Sean Baker»."""
    t = ripara(t or "").strip()
    m = re.match(r"^(\d+\s*[°ªº]\s*[^-–]{2,40}?)\s+[-–]\s+", t) or re.match(r"^((?:rassegna|festival|cineforum)[^-–]{0,40}?)\s[-–]\s", t, re.I)
    if m: return m.group(1).strip()
    m = re.search(r"\s[-–]\s((?:rassegna|festival|cineforum)\b.*)$", t, re.I)
    return m.group(1).strip() if m else ""


def titolo_pulito(t):
    """Titolo del film senza rassegna, avvisi e serate speciali, per cercarlo su Wikipedia (5/12/2026):
    «26° River to River - 52 Blue» → «52 Blue»; «Starlet - Rassegna Sean Baker» → «Starlet»;
    «Gli Uccelli del Monte Qaf - Domenica 6/12 alla Presenza dei Registi» → «Gli Uccelli del Monte Qaf»;
    «Il Gruffalò + la Strega Autism Friendly» → «Il Gruffalò»."""
    t = ripara(t or "").strip()
    t = re.sub(r"^\d+\s*[°ªº]?\s*[^-–]{2,40}?\s+[-–]\s+", "", t) if re.match(r"^\d+\s*[°ªº]", t) else t
    t = re.sub(r"^(rassegna|festival|cineforum|cinema ragazzi)[^-–]{0,40}\s[-–]\s", "", t, flags=re.I)
    t = re.sub(r"\s[-–]\s(rassegna|festival|cineforum|evento|anteprima|ingresso|domenica|lunedì|martedì|mercoledì|giovedì|venerdì|sabato|alla presenza|incontro|proiezione|v\.?o\.?|versione|in lingua)\b.*$", "", t, flags=re.I)
    t = re.sub(r"\s*\((v\.?o\.?|vos|versione originale|in lingua originale|sottotitolato|4k|restaurato)[^)]*\)\s*$", "", t, flags=re.I)
    t = re.sub(r"\s+(autism friendly|in lingua originale|v\.?o\.?s?\.?)\s*$", "", t, flags=re.I)
    t = re.sub(r"\s+(in|in versione|in lingua)\s*$", "", t, flags=re.I)   # 8/12/2026: resto di «… in versione originale»
    t = re.sub(r"\s*\+\s.*$", "", t)
    return t.strip(" -–") or (t or "")


def wiki_cerca(titolo, anno):
    """URL della voce di it.wikipedia sul film, o "" se non c'è (API di ricerca, una richiesta)."""
    q = urllib.parse.urlencode({"action": "query", "list": "search", "format": "json", "srlimit": 5,
                                "srsearch": f"{titolo} film {anno or ''}".strip()})
    d = json.loads(scarica("https://it.wikipedia.org/w/api.php?" + q))
    k = chiave(titolo)
    for r in d.get("query", {}).get("search", []):
        t = r["title"]; base = re.sub(r"\s*\(.*?\)\s*$", "", t)
        par = (re.search(r"\((.*?)\)\s*$", t) or [None, ""])[1].lower()
        sn = re.sub(r"<[^>]+>", "", r.get("snippet", "")).lower()
        if chiave(base) != k: continue
        if par and "film" not in par: continue
        if not par and "film" not in sn: continue
        if anno and par and re.search(r"\d{4}", par) and str(anno) not in par: continue
        if anno and not re.search(r"\d{4}", par):   # «Mustang» del 2026 non è il «Mustang» del 2015
            anni = {int(a) for a in re.findall(r"\bfilm (?:\w+ )?del (\d{4})", sn)}
            if anni and not any(abs(a - int(anno)) <= 1 for a in anni): continue
        return "https://it.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
    return ""


def wiki_schede(d, log):
    cache = json.load(open(WFILE)) if os.path.exists(WFILE) else {}
    oggi = datetime.date.today().isoformat()
    nuovi = trovati = 0
    for s in d["sale"]:
        for f in s["film"]:
            k = chiave(titolo_pulito(f["titolo"]))
            c = cache.get(k)
            # chi non ha ancora la pagina si ricerca dopo 7 giorni (le voci dei film nuovi arrivano dopo l'uscita)
            if c is None or (not c.get("url") and (datetime.date.fromisoformat(c["visto"]) + datetime.timedelta(days=7)).isoformat() <= oggi):
                if nuovi >= 80: continue
                nuovi += 1
                try: c = {"url": wiki_cerca(titolo_pulito(f["titolo"]), f.get("anno")), "visto": oggi}
                except Exception: continue
                cache[k] = c
                time.sleep(1)
            if c and c.get("url"):
                f["scheda"] = c["url"]; trovati += 1
            else:
                f.pop("scheda", None)
    json.dump(cache, open(WFILE, "w"), ensure_ascii=False, indent=1, sort_keys=True)
    log.append(f"wikipedia: {trovati} film con la voce, {nuovi} ricerche nuove")


def leggi_18tickets(h):
    """Biglietterie 18tickets: {chiave(titolo): link alla pagina d'acquisto del film}."""
    out = {}
    for b in re.split(r"<li[^>]*class=['\"]splide__slide", h)[1:]:
        u = re.search(r"href=['\"](https://[^'\"]+/film/\d+)", b)
        t = re.search(r"<p[^>]*page-heading[^>]*>(.*?)</p>", b, re.S) or re.search(r"<h\d[^>]*>(.*?)</h\d>", b, re.S)
        if u and t and testo(t.group(1)):
            tt, link = testo(t.group(1)), u.group(1).replace("://www.", "://")
            out.setdefault(chiave(tt), link)
            out.setdefault(chiave(re.sub(r"\s*[(\[].*?[)\]]", "", tt)), link)  # senza titolo originale tra parentesi
    return out


def cerca_link(tk, titolo):
    for k in (chiave(titolo), chiave(titolo.split(" - ")[0]), chiave(re.split(r"\s[–-]\s", titolo)[0])):
        if k and k in tk:
            return tk[k]
    k = chiave(titolo)
    return next((v for c, v in tk.items() if len(k) > 5 and (c.startswith(k + " ") or k.startswith(c + " "))), None)


def leggi_cinemap(h, pagina, oggi):
    """Proiezioni dei prossimi giorni da una pagina sala di cinemap.it (dati schema.org ScreeningEvent).
    Restituisce i film con `giorni` {data: [orari]}, `orari` di oggi e il link d'acquisto."""
    u = h.replace('\\"', '"')
    film = {}
    for m in re.finditer(r'"@type":"ScreeningEvent","name":"(.*?)","startDate":"([^"]+)"', u):
        coda = u[m.end():m.end() + 900]
        loc = re.search(r'"location":\{"@type":"MovieTheater","@id":"([^"]+)"', coda)
        if loc and not loc.group(1).rstrip("/").endswith(pagina.rstrip("/").split("/")[-1]):
            continue  # proiezione di un'altra sala citata nella pagina
        nome = html.unescape(m.group(1).encode().decode("unicode_escape", "ignore") if "\\u" in m.group(1) else m.group(1)).strip()
        try:
            t = datetime.datetime.fromisoformat(m.group(2).replace("Z", "+00:00")).astimezone(ZoneInfo("Europe/Rome"))
        except ValueError:
            continue
        g = t.date()
        if g < oggi or g > oggi + datetime.timedelta(days=7):
            continue
        vo = bool(re.search(r"(?i)\b(original version|versione originale|v\.o\.|sottotitol|subtitled)\b", nome))
        titolo = re.sub(r"(?i)\s*[-–(]?\s*(in\s+)?(original version|versione originale|lingua originale|v\.o\.?s?|sottotitolato|subtitled)\)?\s*$", "", nome).strip() or nome   # 8/12/2026: anche «in versione originale» (Firenze: restava «Rocky in»)
        lingua = re.search(r'"inLanguage":"([a-z]{2})"', coda)
        offerta = re.search(r'"offers":\{"@type":"Offer","url":"([^"]+)"', coda)
        f = film.setdefault(chiave(titolo), {"titolo": titolo, "orari": [], "giorni": {}, "versione": "", "genere": "", "regia": "", "_vo": set(), "_tutti": set()})
        hm = t.strftime("%H:%M")
        f["giorni"].setdefault(g.isoformat(), [])
        if hm not in f["giorni"][g.isoformat()]:
            f["giorni"][g.isoformat()].append(hm)
        f["_tutti"].add(hm)
        if vo or (lingua and lingua.group(1) != "it"):
            f["_vo"].add(hm)
        if offerta and not f.get("biglietti"):
            lk = offerta.group(1).replace("\\u0026", "&").replace("\\/", "/").replace("&amp;", "&")  # nel JSON della pagina «&» è scritto \u0026
            f["biglietti"] = re.sub(r"/[0-9a-f-]{36}(#.*)?$", "", lk)  # pagina del film, non della singola proiezione
    out = []
    for f in film.values():
        for k in f["giorni"]:
            f["giorni"][k] = sorted(f["giorni"][k])
        f["orari"] = f["giorni"].get(oggi.isoformat(), [])
        vo, tutti = f.pop("_vo"), f.pop("_tutti")
        if vo:
            f["versione"] = "Versione originale" + ("" if vo == tutti else " (solo ore " + ", ".join(sorted(vo)) + ")")
        if not f.get("biglietti", "").startswith("https://"):
            f.pop("biglietti", None)
        out.append(f)
    return out


def unisci_oggi(vecchie, sale, oggi):
    """20/12/2026 (Stefano: «a Bologna domani solo 3 film?… cambia la regola in modo che sia sempre aggiornato»): CineMap e
    MyMovies, letti la sera, danno solo le proiezioni che devono ancora cominciare, e il giro della sera cancellava quelle
    del pomeriggio lette la mattina. Ora un giro dello stesso giorno AGGIUNGE: le proiezioni di oggi (e dei giorni dopo) già
    lette restano, quelle nuove si aggiungono; i giorni passati non restano mai. `vecchie`: le sale del giro prima, con
    giorno_orari == oggi (altrimenti niente da unire). Restituisce quante proiezioni sono state tenute."""
    o = oggi.isoformat(); tenute = 0
    prima = {s["nome"]: s for s in vecchie}
    for s in sale:
        v = prima.get(s["nome"])
        if not v: continue
        nuovi = {chiave(f["titolo"]): f for f in s["film"]}
        for fv in v.get("film", []):
            gv = {k: x for k, x in (fv.get("giorni") or {}).items() if k >= o}
            if not gv: continue
            f = nuovi.get(chiave(fv["titolo"]))
            if not f:   # film letto prima oggi, che il giro di ora non vede più (spettacoli già cominciati)
                f = dict(fv, giorni={}); f["orari"] = []; s["film"].append(f); nuovi[chiave(fv["titolo"])] = f
            g = f.setdefault("giorni", {})
            for k, x in gv.items():
                prima_n = len(g.get(k, []))
                g[k] = sorted(set(g.get(k, [])) | set(x), key=lambda h: (int(h.split(":")[0]), h))
                tenute += len(g[k]) - prima_n
            f["orari"] = g.get(o, [])
    return tenute


def permesso(url):
    import urllib.robotparser
    from urllib.parse import urlsplit
    r = urllib.robotparser.RobotFileParser()
    p = urlsplit(url)
    try:
        r.parse(scarica(f"{p.scheme}://{p.netloc}/robots.txt").splitlines())
    except Exception:
        return True  # robots.txt assente: lettura permessa
    return r.can_fetch(UA, url)


def tipo_da_nome(n):
    n = n.lower()
    if re.search(r"uci|space|multisala|multiplex|cinemacity|cinedream|giometti|starplex|medusa|cineci|century|cinecomfort|notorious|filmcenter|colosseo|odeon|plinius|orfeo|ducale", n): return "Multisala"
    if "arena" in n: return "Arena"
    if re.search(r"essai|anteo|arlecchino|mexico|beltrade|centrale", n): return "D'essai"
    return "Sala di comunità"


def cinemap_mancanti(d, log, oggi, scarica=None, massimo=80):
    """21/12/2026 (Stefano: «sei sicuro che domani non ci sia Dune a Bologna?… riverifica tutte le sale e fai in modo che
    questo errore non accada mai più»): CineMap dà il programma di tutta la settimana, MoviePlayer e MyMovies solo quello di
    oggi. Le sale senza la loro pagina di CineMap (UCI Meridiana, Century, Astra/Star e molte dei comuni: la scoperta
    guardava solo il capoluogo di Bologna) avevano quindi solo oggi. Ora a ogni giro, per le sale che non l'hanno, si apre la
    pagina dei cinema del loro comune su CineMap e si abbina la sala con le regole di sale_cinema (nome e indirizzo); un
    comune senza abbinamenti si riprova dopo 14 giorni (d["cinemap_cercati"]). Restituisce le sale abbinate."""
    scarica = scarica or globals()["scarica"]
    cercati = d.setdefault("cinemap_cercati", {})
    limite = (oggi - datetime.timedelta(days=14)).isoformat()
    note = {s.get("cinemap") for s in d["sale"] if s.get("cinemap")}
    fatti, aperti = [], 0
    for comune in sorted({s.get("citta") for s in d["sale"] if not s.get("cinemap") and s.get("citta")}):
        if cercati.get(comune, "") > limite or aperti >= massimo: continue
        cs = slug(comune); aperti += 1
        try:
            hc = scarica(f"https://www.cinemap.it/{cs}/cinema")
        except Exception:
            cercati[comune] = oggi.isoformat(); continue
        for sl in sorted(set(re.findall(rf'/{re.escape(cs)}/cinema/([a-z0-9-]+)', hc))):
            url = f"https://www.cinemap.it/{cs}/cinema/{sl}"
            if url in note: continue
            finto = {"nome": sl.replace("-", " "), "citta": comune, "indirizzo": ""}
            s = next((x for x in d["sale"] if not x.get("cinemap") and SC.stessa_sala(x, finto)), None)
            if s:
                s["cinemap"] = url; note.add(url); fatti.append(s["nome"])
        cercati[comune] = oggi.isoformat()
    for n in fatti: log.append(f"pagina CineMap trovata: {n}")
    return fatti


def scopri(d, log):
    """Cerca sale nuove nelle pagine dei comuni della provincia su movieplayer."""
    h = scarica(f"https://movieplayer.it/cinema/{MP_CITTA}/")
    note = {u for s in d["sale"] for u in [s.get("fonte")] + (s.get("fonti_altre") or [])}   # 2/1/2027: anche le pagine delle schede unite, se no il doppione torna il lunedì
    nuove = 0
    # le sale del capoluogo stanno sulla pagina della provincia (Bologna le ha già, censite a mano)
    pagine = [] if CITTA == "bo" else [(UFFICIALI[0], h)]
    for cslug in sorted(set(re.findall(rf'href="/cinema/{MP_CITTA}/([a-z0-9-]+)/"', h))):
        comune = COMUNI_MP.get(cslug) or UFF.get(cslug)
        if not comune:
            continue
        try:
            pagine.append((comune, scarica(f"https://movieplayer.it/cinema/{MP_CITTA}/{cslug}/")))
        except Exception as e:
            log.append(f"scoperta {cslug}: {e}")
    # sale nuove su cinemap.it: pagina elenco del capoluogo e (Ravenna, Ferrara, Milano) di ogni comune della provincia.
    # Se la sala c'è già (stesso nome o stesso comune e nome simile) si aggiunge solo il campo `cinemap` (17/11/2026: a Ravenna
    # CinemaCity, Mariani e Rocca Brancaleone erano finite due volte).
    STOP = {"cinema", "cinemas", "multisala", "multiplex", "teatro", "cineteatro", "arena", "sala", "nuovo", "comunale"}
    def parole(x):
        return {w for w in chiave(x).split() if len(w) >= 4 and w not in STOP and w not in {chiave(c) for c in UFFICIALI}}
    def simile(a, b):     # «Uci Cinemas Milanofiori» = «UCI Cinemas Milano Fiori»; «…Peppino Impastato di via Volta» = «Via Volta - Peppino Impastato»
        pa, pb = parole(a), parole(b)
        ja, jb = "".join(sorted(pa)), "".join(sorted(pb))
        return bool(pa and pb) and (bool(pa & pb) or ja.replace(" ", "") == jb.replace(" ", "")
                                    or "".join(chiave(a).split()).find("".join(sorted(pb))) >= 0)
    # 22/11/2026: per Bologna UFFICIALI sono i comuni della provincia (il primo è Casalecchio), quindi le sale del capoluogo
    # lette da cinemap non trovavano la loro gemella e finivano due volte (Lumière, Modernissimo, Sala Cervi).
    capo = "Bologna" if CITTA == "bo" else UFFICIALI[0]
    # 21/12/2026: anche i comuni della provincia di Bologna (UCI Meridiana a Casalecchio non aveva mai la sua pagina): i
    # doppioni ora li unisce sale_cinema.unisci_doppioni
    comuni_cm = [(capo, MP_CITTA)] + [(c, slug(c)) for c in UFFICIALI[1:] if c != capo]
    cm_note = {s.get("cinemap") for s in d["sale"]}
    for comune, cs in comuni_cm:
        try:
            hc = scarica(f"https://www.cinemap.it/{cs}/cinema")
        except Exception:
            continue      # comune senza pagina su cinemap
        try:
            for slug_ in sorted(set(re.findall(rf'href="/{cs}/cinema/([a-z0-9-]+)"', hc))):
                url = f"https://www.cinemap.it/{cs}/cinema/{slug_}"
                if url in cm_note:
                    continue
                pg = scarica(url)
                th = next((j for j in (json.loads(b) for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', pg, re.S) if b.strip().startswith("{"))
                           if j.get("@type") == "MovieTheater"), None)
                if not th:
                    continue
                nome = th.get("name", slug_)
                gia = next((x for x in d["sale"] if x["citta"] == comune and not x.get("cinemap") and simile(x["nome"], nome)), None)
                cm_note.add(url)
                if gia:
                    gia["cinemap"] = url
                    log.append(f"cinemap abbinato a {gia['nome']}")
                    continue
                a = th.get("address") or {}
                nid = "c%03d" % (1 + max([int(x["id"][1:]) for x in d["sale"]] or [0]))
                d["sale"].append({"id": nid, "nome": nome, "citta": comune,
                                  "indirizzo": ", ".join(x for x in (a.get("streetAddress"), a.get("addressLocality")) if x),
                                  "tipo": tipo_da_nome(nome), "sito": th.get("url", "") if str(th.get("url", "")).startswith("https://") else "",
                                  "fonte": url, "cinemap": url, "film": [], "auto": True})
                nuove += 1
                log.append(f"sala nuova da cinemap: {nome} ({comune})")
        except Exception as e:
            log.append(f"scoperta cinemap {cs}: {e}")
    for comune, p in pagine:
        sel = p[p.find("Seleziona il cinema"):] if "Seleziona il cinema" in p else ""
        for href, nome in re.findall(r'href="(/cinema/[a-z0-9-]+_\d+/)"[^>]*>([^<]+)</a>', sel[:20000]):
            url = "https://movieplayer.it" + href
            if url in note:
                continue
            note.add(url)
            nome = html.unescape(nome).strip()
            # 21/12/2026 (Stefano, sale Pop Up): la sala c'è già con un altro nome o da un'altra fonte («Pop Up Cinema Bristol»
            # = «Cinema Bristol»): niente scheda nuova, la pagina va fra le sue fonti
            gia = next((x for x in d["sale"] if SC.stessa_sala(x, {"nome": nome, "citta": comune, "indirizzo": ""})), None)
            if gia:
                if "movieplayer.it" not in (gia.get("fonte") or ""):
                    gia.setdefault("fonti_altre", []).append(gia.get("fonte")); gia["fonte"] = url
                elif url != gia.get("fonte"):
                    gia.setdefault("fonti_altre", []).append(url)
                gia["fonti_altre"] = sorted(set(x for x in gia["fonti_altre"] if x and x != gia["fonte"]))
                continue
            nid = "c%03d" % (1 + max([int(s["id"][1:]) for s in d["sale"]] or [0]))
            d["sale"].append({"id": nid, "nome": nome if nome.lower().startswith("cinema") or "uci" in nome.lower() else "Cinema " + nome,
                              "citta": comune, "indirizzo": "", "tipo": tipo_da_nome(nome), "sito": "", "fonte": url, "film": [], "auto": True})
            nuove += 1
    return nuove


def main():
    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    d = json.load(open(DATI, encoding="utf-8"))
    log, lette, fallite = [], [], []
    # 21/12/2026: le schede doppie della stessa sala diventano una (sale_cinema.py); l'indirizzo che manca dal censimento
    for n in SC.completa_citta(d["sale"]):
        log.append(f"comune preso dall'indirizzo: {n}")
    for tenuta, unite in SC.unisci_doppioni(d["sale"], set(CT_SALE.values())):
        log.append(f"schede unite: {tenuta} ← {', '.join(unite)}")
    for n in SC.indirizzi_a_mano(d["sale"]):   # 27/12/2026: dati/sale_note.json
        log.append(f"indirizzo a mano: {n}")
    try:
        cens = json.load(open(os.path.join(RADICE, "dati", "censimento_luoghi", f"{CITTA}.json"), encoding="utf-8"))
        for n in SC.indirizzi_dal_censimento(d["sale"], cens.get("luoghi", [])):
            log.append(f"indirizzo dal censimento: {n}")
    except (OSError, ValueError):
        pass
    try:   # l'indirizzo dal punto sulla mappa (OpenStreetMap), per le schede che hanno il punto ma non l'indirizzo
        punti = {}
        for f in ("coordinate_luoghi.json", "coordinate_manuali.json"):
            punti.update({k.lower(): v for k, v in json.load(open(os.path.join(RADICE, "dati", f), encoding="utf-8")).items()})
        # solo nel giro lento del lunedì pomeriggio (quello della scoperta), per non allungare quello del mattino
        lento = "--scopri" in sys.argv or (oggi.weekday() == 0 and datetime.datetime.now(ZoneInfo("Europe/Rome")).hour >= 14)
        for n in SC.indirizzi_dal_punto(d["sale"], punti, scarica, massimo=40 if lento else 0):
            log.append(f"indirizzo dal punto: {n}")
    except (OSError, ValueError):
        pass
    try:
        cinemap_mancanti(d, log, oggi)
    except Exception as e:
        log.append(f"pagine CineMap mancanti non cercate: {e}")
    vecchie = json.loads(json.dumps(d["sale"])) if d.get("giorno_orari") == oggi.isoformat() else []   # per unisci_oggi
    # 21/12/2026: la scoperta delle sale nuove il lunedì faceva durare il giro del mattino più di 4 ore (orari di ieri
    # in guida fino al pomeriggio): ora la fa solo il giro del lunedì dopo le 14
    ora_it = datetime.datetime.now(ZoneInfo("Europe/Rome")).hour
    if "--scopri" in sys.argv or (oggi.weekday() == 0 and ora_it >= 14) or not d["sale"]:
        try:
            n = scopri(d, log)
            log.append(f"sale nuove trovate: {n}")
        except Exception as e:
            log.append(f"scoperta non riuscita: {e}")
    # movieplayer, sala per sala
    for s in d["sale"]:
        u = s.get("fonte", "")
        if not re.match(r"^https://movieplayer\.it/cinema/[a-z0-9-]+_\d+/$", u):
            continue
        try:
            s["film"] = leggi_movieplayer(scarica(u))
            for f in s["film"]:
                f["giorni"] = {oggi.isoformat(): f["orari"]}
            lette.append(s["nome"])
        except Exception as e:
            s["film"] = []          # mai orari vecchi
            fallite.append(f"{s['nome']}: {e}")
    # cinemap.it (permesso dal suo robots.txt): programma di più giorni con link d'acquisto,
    # per le sale che hanno il campo `cinemap`; vale più di movieplayer, che spesso è vuoto o ha solo oggi
    for s in d["sale"]:
        u = s.get("cinemap", "")
        if not u.startswith("https://www.cinemap.it/") or s["nome"] in CT_SALE.values():
            continue
        try:
            cm = leggi_cinemap(scarica(u), u, oggi)
            if cm:
                vecchi = {chiave(f["titolo"]): f for f in s["film"]}
                for f in cm:   # tiene genere, regia e interpreti già letti da movieplayer
                    v = vecchi.get(chiave(f["titolo"]))
                    if v:
                        for k in ("genere", "regia", "interpreti", "durata", "anno"):
                            if v.get(k) and not f.get(k):
                                f[k] = v[k]
                s["film"], s["_cm"] = cm, True
            if s["nome"] not in lette:
                lette.append(s["nome"])
        except Exception as e:
            fallite.append(f"{s['nome']} (cinemap): {e}")
    # mymovies (6/12/2026): per le sale che hanno il campo `mymovies` e che movieplayer e CineMap non hanno letto
    for s in d["sale"]:
        u = s.get("mymovies", "") or (s.get("fonte", "") if "mymovies.it/cinema/" in s.get("fonte", "") else "")
        if not u.startswith("https://www.mymovies.it/cinema/") or s.get("film") or s["nome"] in CT_SALE.values():
            continue
        try:
            s["film"] = leggi_mymovies_sala(scarica(u))
            for f in s["film"]:
                f["giorni"] = {oggi.isoformat(): f["orari"]}
            if s["nome"] not in lette:
                lette.append(s["nome"])
        except Exception as e:
            s["film"] = []
            fallite.append(f"{s['nome']} (mymovies): {e}")
    # Cineteca
    ct_ok = True
    try:
        if CITTA != "bo":
            raise LookupError("salta")   # la Cineteca è solo a Bologna
        hct = scarica_con_riprove(CINETECA)
        ct = {}
        for k in range(8):   # oggi e i 7 giorni seguenti
            g = (oggi + datetime.timedelta(days=k)).isoformat()
            for sala, films in leggi_cineteca(hct, g).items():
                acc = ct.setdefault(sala, {})
                for f in films:
                    x = acc.setdefault(f["titolo"].lower(), {**f, "orari": [], "giorni": {}})
                    x["giorni"][g] = f["orari"]
                    if k == 0:
                        x["orari"] = f["orari"]
        cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
        nuove = 0
        for films in ct.values():
            for f in films.values():
                u = f.pop("_scheda", "")
                if u and u not in cache and nuove < 40:
                    try:
                        h = scarica(u)
                        m = re.search(r'Con: ([^<"\n]+)', h)
                        cache[u] = {"interpreti": html.unescape(m.group(1)).strip() if m else ""}
                        nuove += 1
                    except Exception as e:
                        log.append(f"scheda film {u}: {e}")
                if u in cache and cache[u].get("interpreti") and not f.get("interpreti"):
                    f["interpreti"] = cache[u]["interpreti"]
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for s in d["sale"]:
            if s["nome"] in CT_SALE.values():
                s["film"] = list(ct.get(s["nome"], {}).values())
        lette.append("Cineteca")
        if not ct:
            log.append("Cineteca: nessuna proiezione oggi trovata")
    except LookupError:
        pass
    except Exception as e:
        tenuti = 0
        for s in d["sale"]:
            if s["nome"] in CT_SALE.values():
                s["film"] = tieni_futuri(s.get("film"), oggi); tenuti += len(s["film"])
        ct_ok = tenuti > 0   # col programma già letto in guida il giro non è fallito: resta l'avviso nelle note
        if ct_ok: log.append(f"Cineteca non letta dopo 3 tentativi ({e}): tenuto il programma già letto, {tenuti} film da oggi in poi")
        else: fallite.append(f"Cineteca: {e}")
    for s in d["sale"]:   # 5/12/2026: titoli letti con la codifica sbagliata («26Â° River to River») rimessi a posto
        for f in s["film"]:
            f["titolo"] = ripara(f["titolo"])
            # «Spider-Man: (Brand New) Brand New Day» (The Space, UCI): la parte fra parentesi ripetuta subito dopo
            f["titolo"] = re.sub(r"\(([^()]{2,40})\)\s*(?=\1)", "", f["titolo"]).strip()
        # voci del sito della sala che non sono film («Galliera Prenotazioni», «Biglietteria»)
        s["film"] = [f for f in s["film"] if not NON_FILM.search(f["titolo"])]
    # schede dei film da mymovies (una sola pagina): genere uniforme, regia e interpreti mancanti
    try:
        mm = leggi_mymovies(scarica(f"https://www.mymovies.it/cinema/{MM_CITTA}/"))
        trovati = 0
        for s in d["sale"]:
            for f in s["film"]:
                info = mm.get(chiave(f["titolo"])) or mm.get(chiave(f["titolo"].split(" - ")[0]))
                if not info:
                    continue
                trovati += 1
                if info["genere"]:
                    f["genere"] = info["genere"]
                for k in ("regia", "interpreti", "paese", "durata", "anno"):
                    if info.get(k) and not f.get(k):
                        f[k] = info[k]
        log.append(f"mymovies: {len(mm)} schede, {trovati} film abbinati")
    except Exception as e:
        log.append(f"mymovies non letto: {e}")
    # pulsante «Scheda» dei film: pagina di Wikipedia in italiano (senza pubblicità), cercata una volta e ricordata
    try:
        wiki_schede(d, log)
    except Exception as e:
        log.append(f"wikipedia non letta: {e}")
    # 5/12/2026: i film senza genere o regia che hanno la voce di Wikipedia si completano da Wikidata (film_wikidata.py)
    try:
        import film_wikidata
        film_wikidata.arricchisci(d, log, scarica)
    except Exception as e:
        log.append(f"wikidata non letta: {e}")
    # 8/12/2026 (Stefano: «devi completare le schede vuote»): film che nessuna fonte riconosce, completati a mano
    try:
        import film_a_mano
        log.append(f"film a mano: {film_a_mano.applica(d)} campi completati")
        # 8/12/2026 22:58 (Stefano: «se le hai riempite nelle altre province…»): lo stesso film già completo nelle altre
        # città (i loro cinema.js) dà i campi che qui mancano
        import glob as _g
        altri = []
        for _p in _g.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "*", "cinema.js")) + \
                  [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cinema.js")]:
            try: altri.append(film_a_mano._leggi_js(_p)[2])
            except Exception: pass
        log.append(f"film gemelli delle altre città: {film_a_mano.gemelli([d] + altri)} campi completati")
    except Exception as e:
        log.append(f"film a mano non applicati: {e}")
    # 5/12/2026: un film di rassegna che resta senza genere e regia dice almeno di quale rassegna fa parte
    for s in d["sale"]:
        for f in s["film"]:
            r = rassegna_di(f["titolo"])
            if r and not (f.get("genere") or f.get("regia")) and not f.get("descrizione"):
                f["descrizione"] = f"Proiezione della rassegna «{r}» al {s['nome']}."
    # link d'acquisto dei singoli film dalle biglietterie 18tickets (una pagina per biglietteria)
    pagine = {}
    for s in d["sale"]:
        b = s.get("biglietti", "")
        if "18tickets.it" in b and s["film"] and not s.get("_cm"):
            pagine.setdefault(b, []).append(s)
    for b, sale in pagine.items():
        try:
            if not permesso(b):
                log.append(f"biglietteria {b}: vietata da robots.txt")
                continue
            tk = leggi_18tickets(scarica(b))
            n = 0
            for s in sale:
                for f in s["film"]:
                    u = cerca_link(tk, f["titolo"])
                    if u:
                        f["biglietti"] = u
                        n += 1
                    else:
                        f.pop("biglietti", None)
            log.append(f"biglietteria {b}: {len(tk)} film in vendita, {n} abbinati")
        except Exception as e:
            log.append(f"biglietteria {b} non letta: {e}")
    if vecchie:
        log.append(f"proiezioni di oggi già lette e tenute: {unisci_oggi(vecchie, d['sale'], oggi)}")
    try:   # 28/12/2026: i programmi mandati dai cinema per posta valgono più di quelli letti in rete, nei loro giorni
        import cinema_posta
        log.append(f"programmi dei cinema dalla posta: {cinema_posta.applica(d, 'bologna' if CART == RADICE else os.path.basename(CART), oggi)}")
    except Exception as e:
        log.append(f"programmi dalla posta non applicati: {e}")
    nmp = len(lette) - (1 if "Cineteca" in lette else 0)
    tot_mp = nmp + sum(1 for f in fallite if not f.startswith("Cineteca"))
    film = {f["titolo"].lower() for s in d["sale"] for f in s["film"]}
    ok = ct_ok and tot_mp > 0 and nmp / tot_mp >= 0.6 and len(film) >= 8
    stato = {"quando": datetime.datetime.now(ZoneInfo("Europe/Rome")).isoformat(timespec="minutes"),
             "giorno": oggi.isoformat(), "ok": ok, "film": len(film),
             "sale_con_film": sum(1 for s in d["sale"] if s["film"]), "pagine_lette": len(lette),
             "pagine_fallite": fallite, "note": log,
             # 21/12/2026: le sale con film ma solo per oggi (senza la settimana di CineMap): da tenere a zero
             "sale_solo_oggi": sorted(s["nome"] for s in d["sale"] if s["film"] and not s.get("cinemap")
                                      and not any(k > oggi.isoformat() for f in s["film"] for k in (f.get("giorni") or {})))}
    for s in d["sale"]:
        s.pop("_cm", None)
    if len(film) > 0:
        d["aggiornato"] = d["giorno_orari"] = oggi.isoformat()
        d["fonte_aggiornamento"] = "automatico (GitHub)"
        json.dump(d, open(DATI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = subprocess.run([sys.executable, os.path.join(RADICE, "scripts", "cinema.py"), DATI, os.path.join(CART, "cinema.js")])
        if r.returncode:
            stato["ok"] = False
            stato["note"].append("cinema.py ha segnalato errori: cinema.js non aggiornato")
    else:
        stato["note"].append("nessun film letto: dati lasciati come erano")
    json.dump(stato, open(STATO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(stato, ensure_ascii=False, indent=1))
    sys.exit(0 if stato["ok"] else 1)


if __name__ == "__main__":
    main()
