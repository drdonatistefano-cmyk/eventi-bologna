#!/usr/bin/env python3
"""Programmi completi dei locali, letti dal loro sito (dal 14/11/2026, richiesta di Stefano:
«i programmi devono essere completi o perdiamo di credibilità»).

Configurazione: dati/locali_sito.json → {"bo": [ {...}, ... ], "mi": [...]}, ogni voce:
  nome     nome del luogo come scritto nella guida
  comune   comune ufficiale
  metodo   tribe | ics | jsonld | elenco
  url      tribe/ics: indirizzo del sito; jsonld/elenco: pagina del calendario (anche più pagine: lista)
  genere   genere di base (Rock, Jazz, Classica, Pop e altra musica, Teatro, Serate e club) — opzionale
  tipo     tipo di base (es. Prosa) — opzionale
  max      quante pagine evento aprire al massimo (elenco, predefinito 60)
  sedi     siti con più sale: {"espressione": "luogo"} o {"espressione": ["luogo", "comune"]}; vince la sala nominata
           per prima nella pagina dell'evento, altrimenti «nome» (23/11/2026, doppioni TCBO ed ERT)
Metodi:
  tribe   API The Events Calendar (WordPress): /wp-json/tribe/events/v1/events
  ics     calendario ICS (?ical=1)
  jsonld  pagine del calendario con dati schema.org Event
  elenco  pagina del calendario → link delle pagine evento → data/ora/titolo/biglietti da ogni pagina
           (JSON-LD, microdata, <time datetime>, altrimenti la prima data scritta in italiano dopo il titolo)
Rispetta robots.txt, una pagina ogni 1,5 secondi per sito.

Prova senza toccare i dati:  python3 scripts/locali_sito.py --prova bo|mi [nome]
"""
import datetime, html, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request, urllib.robotparser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)

UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
OGGI = datetime.date.today().isoformat()
LIMITE = (datetime.date.today() + datetime.timedelta(days=366)).isoformat()
MESI = {m: i for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(), 1)}
MESI.update({m[:3]: i for m, i in list(MESI.items())})
MESI.update({"sett": 9})
MRX = "|".join(sorted(MESI, key=len, reverse=True))
BIGL = r"ticketone\.it|vivaticket\.|dice\.fm|link\.dice\.fm|ticketsms\.it|mailticket\.it|liveticket\.it|boxerticket\.it|musicglue\.com|eventbrite\.|18tickets\.it|webtic\.it|ticketmaster\.it|go2\.it|bigliettoveloce\.it|crowdticket|ticketgate|clappit|showtime\.|happyticket|diyticket\.it|xceed\.me|ticketlandia|feverup\.com|ticketing|biglietteria|shop\.|/tickets?/|/biglietti/"
EVLINK = r"/(?:event|events|evento|eventi|spettacolo|spettacoli|concerto|concerti|show|shows|calendario|programma|stagione|produzioni|opere|appuntamenti|in-scena|evento-dettaglio)/[a-z0-9%][^\"'#?\s]{2,}"
_ult, _rp = {}, {}


import threading  # noqa: E402
_CHIAVI = {}


def get(u, n=1_500_000):
    host = urllib.parse.urlparse(u).netloc
    # 8/12/2026: con più fonti lette insieme (anche di città diverse sullo stesso sito, es. Mentelocale) la pausa di 1,5 s
    # per sito resta vera: il turno si prende sotto chiave, una richiesta per volta per ogni sito
    with _CHIAVI.setdefault(host, threading.Lock()):
        att = 1.5 - (time.time() - _ult.get(host, 0))
        if att > 0: time.sleep(att)
        _ult[host] = time.time()
    try:
        r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
        with urllib.request.urlopen(r, timeout=20) as x:
            return x.geturl(), decodifica(x.read(n), x.headers.get_content_charset())
    except Exception:
        return u, ""


def decodifica(b, dichiarata=None):
    """Il testo di una pagina con la sua codifica vera. 25/12/2026 (Comune di Prato: «mercoled\ufffd 6 gennaio», «M\ufffd Leonardo
    Gabuzzini»): si leggeva tutto come UTF-8 e nei siti vecchi (Latin-1) le lettere accentate si perdevano."""
    m = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", b[:4000], re.I)
    for cod in ("utf-8", dichiarata, m.group(1).decode("ascii", "ignore") if m else None, "cp1252"):
        try: return b.decode(cod) if cod else (_ for _ in ()).throw(LookupError())
        except UnicodeDecodeError as ex:
            # una pagina UTF-8 tagliata a metà lettera o con un solo byte rotto resta UTF-8
            if cod == "utf-8" and (ex.start >= len(b) - 4 or b.decode("utf-8", "ignore").count("\u00e0") + b.decode("utf-8", "ignore").count("\u00e8") > 5): return b.decode("utf-8", "replace")
        except LookupError: pass   # muto: codifica non scritta o sconosciuta, si prova la prossima
    return b.decode("utf-8", "replace")


# ---------- 22/12/2026: memoria delle pagine degli eventi ----------
# Stefano 11:43: «lavora anche sull'ottimizzazione del meccanismo di rilevazione ed aggiornamento». Misura del 22/12: di
# 11,4 ore-macchina spese in un giro per i siti, più di 9 servono a riaprire una per una le pagine degli stessi eventi già
# letti al giro prima (elenchi dei siti, giornali Citynews, Mentelocale, Xceed). La pagina di un evento già letto non cambia
# quasi mai: la si ricorda da 6 a 11 giorni (scaglionati, così non scadono tutte insieme) e a ogni giro si aprono solo
# l'elenco, sempre fresco (un evento nuovo o tolto si vede subito), e le pagine nuove o scadute. Un evento dei prossimi 3
# giorni si rilegge comunque ogni giorno e mezzo (annullamenti, tutto esaurito). Se il sito non risponde vale la pagina
# ricordata (fino a 30 giorni): un sito giù per un giorno non svuota più la guida. La memoria sta in una cartella fuori
# dall'archivio (variabile ACH_RICORDO, conservata dalla cache gratuita di GitHub fra un giro e l'altro); senza quella
# cartella tutto funziona come prima.
import atexit, gzip, hashlib, zlib  # noqa: E402
RICORDO = os.environ.get("ACH_RICORDO", "")
RICORDO_GIORNI, RICORDO_VICINO, RICORDO_MAX = 6, 1.5, 30
CONTI = {"rete": 0, "memoria": 0, "salvagente": 0}
_IND = {}


def _chiave(u):
    return hashlib.sha1(u.encode("utf-8")).hexdigest()


def _file_ricordo(k):
    return os.path.join(RICORDO, k[:2], k + ".gz")


def _indice():
    """{chiave: [quando letta (secondi), data dell'evento]}: una volta sola, dal file della cartella."""
    if "v" not in _IND:
        try: _IND["v"] = json.load(open(os.path.join(RICORDO, "indice.json"), encoding="utf-8"))
        except (OSError, ValueError): _IND["v"] = {}   # muto: prima volta o file rovinato = memoria vuota, si rilegge dai siti
        atexit.register(salva_ricordo)
    return _IND["v"]


def salva_ricordo(adesso=None):
    """Scrive l'indice e toglie le pagine non più rilette da RICORDO_MAX giorni (eventi passati o tolti dai siti)."""
    if not RICORDO or "v" not in _IND: return 0
    adesso = adesso or time.time(); tolte = 0
    for k, v in list(_IND["v"].items()):
        if adesso - v[0] > RICORDO_MAX * 86400:
            del _IND["v"][k]; tolte += 1
            try: os.remove(_file_ricordo(k))
            except OSError: pass   # muto: file già assente
    os.makedirs(RICORDO, exist_ok=True)
    with open(os.path.join(RICORDO, "indice.json.tmp"), "w", encoding="utf-8") as f: json.dump(_IND["v"], f)
    os.replace(os.path.join(RICORDO, "indice.json.tmp"), os.path.join(RICORDO, "indice.json"))
    return tolte


def _ricordata(k):
    try:
        with gzip.open(_file_ricordo(k), "rt", encoding="utf-8") as f: d = json.load(f)
        return d["f"], d["h"]
    except (OSError, ValueError, KeyError, EOFError):
        return None   # muto: copia assente o rovinata = si rilegge dal sito


def pagina_evento(u, adesso=None):
    """Come get(), ma per la pagina di UN evento: se è stata letta da poco la prende dalla memoria (vedi sopra)."""
    if not RICORDO:
        CONTI["rete"] += 1
        return get(u)
    adesso = adesso or time.time()
    ind, k = _indice(), _chiave(u)
    v = ind.get(k)
    if v:
        eta = (adesso - v[0]) / 86400
        fra3 = (datetime.date.fromtimestamp(adesso) + datetime.timedelta(days=3)).isoformat()
        vicino = bool(v[1]) and datetime.date.fromtimestamp(adesso).isoformat() <= v[1] <= fra3
        if eta < (RICORDO_VICINO if vicino else RICORDO_GIORNI + zlib.crc32(u.encode("utf-8")) % RICORDO_GIORNI):
            r = _ricordata(k)
            if r and "\ufffd" not in r[1]:   # 25/12/2026: una pagina ricordata con le lettere accentate perse si rilegge
                CONTI["memoria"] += 1
                return r
    CONTI["rete"] += 1
    f, h = get(u)
    if h:
        os.makedirs(os.path.dirname(_file_ricordo(k)), exist_ok=True)
        with gzip.open(_file_ricordo(k) + ".tmp", "wt", encoding="utf-8") as x: json.dump({"u": u, "f": f, "h": h}, x)
        os.replace(_file_ricordo(k) + ".tmp", _file_ricordo(k))
        ind[k] = [adesso, (v or [0, ""])[1]]
        return f, h
    if v and (adesso - v[0]) / 86400 < RICORDO_MAX:   # il sito non risponde: vale la copia ricordata
        r = _ricordata(k)
        if r:
            CONTI["salvagente"] += 1
            return r
    return f, h


def ricorda_data(u, data):
    """Segna la data dell'evento letto in quella pagina: serve a rileggere più spesso gli eventi vicini."""
    if RICORDO and data:
        v = _indice().get(_chiave(u))
        if v: v[1] = str(data)[:10]


def permesso(u):
    p = urllib.parse.urlparse(u); base = f"{p.scheme}://{p.netloc}"
    if base not in _rp:
        rp = urllib.robotparser.RobotFileParser()
        _, t = get(base + "/robots.txt", 100_000); rp.parse(t.splitlines()); _rp[base] = rp
    return _rp[base].can_fetch("*", u)


def testo(h):
    h = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def senza_entita(t):
    """Entità HTML scritte due volte («Teatro&amp;#x20;Pirandello», Balarm e Mentelocale, 12/12/2026) tolte fino in fondo."""
    t = t or ""
    for _ in range(4):
        u = html.unescape(t)
        if u == t: break
        t = u
    # 12/12/2026: i codici dei costruttori di pagine WordPress (Divi: «[et_pb_section fb_built="1" …]», Teatro Alfieri di Asti)
    t = re.sub(r"\[/?(?:et_pb|vc|fusion|av)_[^\]]*(?:\]|$)", " ", t)   # anche un codice tagliato a metà
    return re.sub(r"\s+", " ", t).strip()


def senza_maiuscolo(t):
    """Nome di luogo scritto tutto in maiuscolo («TEATRO ZANCANARO», Mentelocale, 12/12/2026) con le sole iniziali
    maiuscole («Teatro Zancanaro»); sigle corte (CPA, TAU) e parole con punti (C.C.) restano come sono."""
    t = t or ""
    if len(t) < 5 or t != t.upper() or not re.search(r"[A-Z]{3}", t): return t
    piccole = {"di", "del", "della", "dei", "degli", "delle", "da", "dal", "e", "in", "la", "il", "lo", "al", "alla", "sul", "per", "con"}
    out = []
    for i, w in enumerate(t.split()):
        if "." in w or (len(w) <= 3 and w.isalpha() and w.lower() not in piccole): out.append(w)
        elif i and w.lower() in piccole: out.append(w.lower())
        else: out.append("-".join(x[:1] + x[1:].lower() for x in w.split("-")))
    return " ".join(out)


_COMUNI = None
def _comuni():
    global _COMUNI
    if _COMUNI is None:
        try: _COMUNI = {c.lower() for c in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]}
        except Exception: _COMUNI = set()
    return _COMUNI


def senza_rassegna(t):
    """27/12/2026: «Rassegna teatrale 26/27: Terzo Tempo» → «Terzo Tempo» (anche in aggiorna.py, per i titoli già in memoria)."""
    return re.sub(r"(?i)^\s*(?:rassegna teatrale|stagione teatrale|spettacolo teatrale(?: per ragazzi)?|domeniche a teatro|teatro per bambin\w+ e bambin\w+)(?:\s+\d\d(?:\d\d)?/\d\d(?:\d\d)?)?\s*:\s*(?=\S{3})", "", t)


def pulisci_titolo(t, sito=""):
    # 8/12/2026 (Xceed Torino: «💛𝐁𝐀𝐃𝐁𝐑𝐀𝐙𝐈𝗟💚»): lettere «decorate» riportate a normali, emoji e simboli via
    import unicodedata
    t = unicodedata.normalize("NFKC", html.unescape(t or ""))
    t = re.sub("[\u00ad\u200b-\u200f\u2060\ufeff]", "", t)   # 25/12/2026: i segni invisibili di «a capo» («Un Gioco da Ragaz-zi») rompevano ricerca e doppioni
    t = "".join(ch for ch in t if not (unicodedata.category(ch) in ("So", "Cs", "Co") or 0x1F000 <= ord(ch) <= 0x1FAFF or 0x2600 <= ord(ch) <= 0x27BF or ch == "\ufe0f") or ch == "°")   # 15/12: «50°» resta
    # 14/12/2026: prima si decodifica e poi si tolgono i tag (Pistoia: «&lt;BR/&gt;» diventava «<BR/>» nel titolo)
    t = re.sub(r"<[^>]+>", " ", html.unescape(html.unescape(re.sub(r"<[^>]+>", " ", t or "")))); t = re.sub(r"\s+", " ", t).strip()   # 8/12: Balarm codifica due volte (&amp;#x20;)
    parti = re.split(r"\s+[|–—-]\s+", t)
    if len(parti) > 1:
        dom = re.sub(r"^www\.|\.[a-z]+$", "", sito).replace("-", " ").lower()
        parti = [p for p in parti if not (dom and (dom.split(".")[0][:6] in p.lower().replace(" ", "")))] or parti[:1]
        # 14/12/2026 (Artegna: «Vita – Diego Longhin» diventava «Vita», che è anche un comune): se la prima parte da sola è il nome
        # di un comune, si tiene anche la seconda
        t = parti[0] + (" – " + parti[1] if len(parti) > 1 and parti[0].strip().lower() in _comuni() else "")
    esaurito = bool(re.match(r"(?i)\s*sold\s*-?\s*out\s*[/:|-]*\s*", t))
    # 15/12/2026 (Planetario di Aielli: «… POSTI ESAURITI» in fondo al titolo): via dal titolo, resta come «esaurito»
    if re.search(r"(?i)\S[\s\-–|(]+(posti esauriti|sold\s*-?\s*out|tutto esaurito)\s*\)?\s*$", t):
        esaurito = True; t = re.sub(r"(?i)[\s\-–|(]*(posti esauriti|sold\s*-?\s*out|tutto esaurito)\s*\)?\s*$", "", t)
    t = re.sub(r"(?i)^\s*(sold\s*-?\s*out|annullato|rinviato|nuova data)\s*[/:|–-]+\s*", "", t).strip()
    # 27/12/2026 (agende dei Comuni): «Rassegna teatrale 26/27: Terzo Tempo» → «Terzo Tempo»
    t = senza_rassegna(t)
    sig = {"DJ", "MC", "CCCP", "AC/DC", "USA", "UK", "EP", "LP", "BJF", "TCBO", "ERT", "OCM"}
    parole = t.split()
    if sum(1 for w in parole if w.isupper() and len(w) > 2) >= max(1, len(parole) // 2):
        corte = {"IL", "LA", "LO", "LE", "DI", "DA", "IN", "CON", "PER", "AL", "DEL", "DELLA", "E", "A", "O", "UN", "UNA", "GLI", "I", "DE", "AI", "NEL", "SU", "TRA", "FRA",
                 # 22/12/2026 (Teatro delle Muse: «FISICAMENTE MI PIACCIONO TUTTI!» diventava «Fisicamente MI Piacciono Tutti!»): le
                 # paroline di due o tre lettere dell'italiano non sono sigle
                 "MI", "TI", "SI", "CI", "VI", "NE", "SE", "ME", "TE", "MA", "ED", "AD", "HA", "HO", "NO", "IO", "TU", "CHE", "NON", "PIÙ", "DAL", "SUL", "COL",
                 "DEI", "DEGLI", "DELLE", "DELLO", "NELLA", "NELLE", "ALLA", "ALLE", "ALLO", "SULLA", "DALLA"}
        t = " ".join((w.lower() if (w in corte and i > 0) else w.capitalize()) if w.isupper() and w not in sig and not re.fullmatch(r"[IVXL]{2,5}\W*", w) and (len(re.sub(r"\W", "", w)) > 2 or w in corte) else w
                     for i, w in enumerate(parole))
    return t.strip(" -–|"), esaurito


def sede_ld(loc):
    """7/12/2026: luogo di un evento schema.org come «Nome, Via, Comune» (per le agende con luoghi diversi)."""
    if isinstance(loc, list): loc = loc[0] if loc else {}
    if isinstance(loc, str): return loc
    if not isinstance(loc, dict): return ""
    ad = loc.get("address") or {}
    if isinstance(ad, list): ad = ad[0] if ad else {}   # 26/12/2026: Vigliano Biellese e Minerbio scrivono una lista di indirizzi
    if isinstance(ad, str): return ", ".join(x for x in (str(loc.get("name") or ""), ad) if x)
    return ", ".join(x for x in (str(loc.get("name") or "").strip(), str(ad.get("streetAddress") or "").strip(),
                                 str(ad.get("addressLocality") or "").strip()) if x)


def altra_data(testo, data, fino=""):
    """15/12/2026 (Cineteatro Don Bosco di Potenza: «Laura Morante» del 15 gennaio con il testo «Il 16 dicembre, a Officina
    Pasolini, Laura Morante presenta…»): se l'inizio della descrizione parla di un giorno che non è quello dell'evento (né la
    sua fine), il testo racconta un'altra occasione e non si usa."""
    m = re.search(r"\b(\d{1,2})\s+(%s)\b" % MRX, (testo or "")[:160], re.I)
    if not m: return False
    # non contano «dal 18 gennaio», «rinviato dal…», «data recuperata dal…», «biglietti in vendita dalle ore 14 dell'1…»,
    # «previsto per il…», «fino al…», «anche il…», le date di un tour
    prima = (testo or "")[max(0, m.start() - 40):m.start()].lower()
    if re.search(r"\b(dal|dall'|dalle|al|fino|rinviat\w*|recuperat\w*|spostat\w*|posticipat\w*|vendita|previst\w*|programmat\w*|anche|tour|annunci\w*|oltre|tra|e il|e|repliche|recite|esce|uscit\w*|pubblicat\w*|dopo|nel|morte|avvenut\w*)\b[^.]{0,25}$", prima): return False
    try: g, mm = int(m.group(1)), MESI.get(m.group(2).lower().rstrip("."))
    except Exception: return False
    giorni = {(int(x[8:10]), int(x[5:7])) for x in (data, fino) if x and len(x) >= 10}
    return bool(mm) and (g, mm) not in giorni


def data_vecchia(testo, data):
    """Il testo cita lo stesso giorno e mese dell'evento ma di un anno precedente («10 dicembre 2025» per il 10/12/2026):
    pagina della stagione passata. 8/12/2026 (Teatro Massimo, Teatro Apollo di Lecce, Ravenna)."""
    try: a, m, g = int(data[:4]), int(data[5:7]), int(data[8:10])
    except Exception: return False
    for gg, mm, aa in re.findall(r"\b(\d{1,2})\s+(%s)\.?\s+(20\d\d)\b" % MRX, (testo or "")[:600], re.I):
        if int(gg) == g and MESI.get(mm.lower().rstrip(".")) == m and int(aa) < a: return True
    return False


def nomi_ld(p):
    """Nomi dei performer schema.org (dict, lista di dict o di stringhe)."""
    p = p if isinstance(p, list) else [p] if p else []
    return [str(x.get("name") if isinstance(x, dict) else x).strip() for x in p if (x.get("name") if isinstance(x, dict) else x)]


def nomi_xceed(d):
    """8/12/2026: Xceed scrive «Una serata tech house con i migliori artisti: Frank Storm, Alexia.» → («tech house», [nomi])."""
    m = re.search(r"Una serata (?:([\w &/-]{2,30}?) )?con i migliori artisti:\s*([^.]+)", d or "")
    if not m: return "", []
    return (m.group(1) or "").strip().lower(), [x.strip() for x in m.group(2).split(",") if x.strip()]


def jsonld(h):
    out = []
    for b in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h, re.S):
        try: d = json.loads(b.strip())
        except Exception:
            try: d = json.loads(html.unescape(b.strip()))
            except Exception: continue
        st = [d]
        while st:
            x = st.pop()
            if isinstance(x, list): st += x; continue
            if not isinstance(x, dict): continue
            t = x.get("@type"); t = " ".join(t) if isinstance(t, list) else str(t or "")
            if re.search(r"Event", t) and x.get("startDate"):
                off = x.get("offers") or {}
                off = off[0] if isinstance(off, list) and off else off
                out.append({"titolo": str(x.get("name") or ""), "inizio": str(x.get("startDate")), "fine": str(x.get("endDate") or ""),
                            "url": str(x.get("url") or ""), "biglietti": str((off or {}).get("url") or "") if isinstance(off, dict) else "",
                            "stato": str(x.get("eventStatus") or "") + " " + str((off or {}).get("availability") or "" if isinstance(off, dict) else ""),
                            "descrizione": testo(html.unescape(str(x.get("description") or ""))), "sede": sede_ld(x.get("location")),
                            "artisti": nomi_ld(x.get("performer"))})   # 8/12/2026: nomi in cartellone (Xceed, Tacco)
            for v in x.values():
                if isinstance(v, (dict, list)): st.append(v)
    return out


def data_iso(s):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?", s or "")
    if not m: return "", ""
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}", (f"{m.group(4)}:{m.group(5)}" if m.group(4) and m.group(4) + m.group(5) != "0000" else "")


def date_testo(t):
    """Prima data (o intervallo) scritta in italiano nel testo: ritorna (inizio, fine, ora)."""
    anno_oggi = int(OGGI[:4])
    def mese(x): return MESI.get(x.lower().rstrip("."))
    m = re.search(r"(?i)\bdal?\s+(\d{1,2})(?:\s+(%s)\.?)?(?:\s+(20\d\d))?\s+al?\s+(\d{1,2})\s+(%s)\.?\s+(20\d\d)" % (MRX, MRX), t)
    if m and mese(m.group(5)):
        y2, m2 = int(m.group(6)), mese(m.group(5)); m1 = mese(m.group(2)) if m.group(2) else m2
        y1 = int(m.group(3)) if m.group(3) else (y2 - 1 if m1 > m2 else y2)
        ini, fin = f"{y1:04d}-{m1:02d}-{int(m.group(1)):02d}", f"{y2:04d}-{m2:02d}-{int(m.group(4)):02d}"
        resto = t[m.end():m.end() + 160]
    else:
        m = re.search(r"(?i)\b(\d{1,2})\s+(%s)\.?\s*,?\s*(20\d\d)?\b" % MRX, t) or re.search(r"\b(\d{1,2})[/.](\d{1,2})[/.](20\d\d)\b", t)
        if not m: return "", "", ""
        if m.group(2).isdigit(): g, mm, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        else:
            g, mm = int(m.group(1)), mese(m.group(2)); y = int(m.group(3)) if m.group(3) else anno_oggi
            # 25/12/2026 (Capannina di Jesolo: «venerdì 9 maggio» è del 2025, era in guida nel 2027): senza l'anno decide il
            # giorno della settimana scritto davanti; un anno già passato resta passato e la scheda non entra
            gs = re.search(r"(?i)\b(lun|mar|mer|gio|ven|sab|dom)[a-zì]*\.?\s*,?\s*$", t[max(0, m.start() - 14):m.start()])
            if gs and not m.group(3):
                q = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"].index(gs.group(1).lower())
                for a in (anno_oggi, anno_oggi + 1, anno_oggi - 1, anno_oggi - 2):
                    try: d = datetime.date(a, mm, g)
                    except ValueError: continue
                    if d.weekday() == q and not (a == anno_oggi and d.isoformat() < OGGI and datetime.date(a + 1, mm, g).weekday() == q):
                        return (d.isoformat(),) * 2 + (_ora_dopo(t[m.end():m.end() + 160]),)
            if not m.group(3) and f"{y:04d}-{mm:02d}-{g:02d}" < OGGI:
                try: passati = (datetime.date.fromisoformat(OGGI) - datetime.date(y, mm, g)).days
                except ValueError: return "", "", ""
                if passati > 120: y += 1      # gennaio scritto a novembre = anno dopo; un giorno appena passato resta passato
        if not (1 <= mm <= 12 and 1 <= g <= 31): return "", "", ""
        ini = fin = f"{y:04d}-{mm:02d}-{g:02d}"
        resto = t[m.end():m.end() + 160]
    return ini, fin, _ora_dopo(resto)


def _ora_dopo(resto):
    o = re.search(r"(?i)(?:\bore|\bh\.?|\balle|inizio(?: ore)?|apertura porte[^0-9]{0,15}?inizio)\s*(\d{1,2})[:.,](\d{2})", resto) or \
        re.search(r"\b(\d{1,2})[:.](\d{2})\b", resto[:60]) or re.search(r"(?i)\bore\s*(\d{1,2})()(?![\d:.,])", resto)
    return f"{int(o.group(1)):02d}:{o.group(2) or '00'}" if o and int(o.group(1)) < 24 else ""


def link_biglietti(h, sito):
    for u in re.findall(r'href="(https?://[^"]+)"', h):
        u = html.unescape(u)
        if urllib.parse.urlparse(u).netloc.endswith(sito.replace("www.", "")) and not re.search(r"/(?:biglietti|tickets?|shop)/", u): continue
        if re.search(r"/wp-json/|/api/|\.(?:css|js|json|xml|ico)(?:\?|$)", u): continue   # 25/12/2026 (Demodè Club: 19 «Acquista» portavano a un indirizzo tecnico)
        if re.search(r"awin1\.com|facebook|instagram|twitter|whatsapp|mailto|tesser|preadesione|newsletter|tiktok\.com|calendar\.google|google\.[a-z]+/|youtube|linkedin", u): continue   # 11/12/2026: tiktok di Xceed, calendario Google di Verona
        if re.search(r"search\?|/b2b\.htm|^https?://(www\.)?(dice\.fm|happyticket\.it|vivaticket\.com|ticketone\.it|webtic\.it)/?(#.*)?$|/biglietti/?$", u, re.I): continue
        if re.search(BIGL, u, re.I):
            return re.sub(r"[?&](fbclid|utm_[a-z]+|gclid)=[^&]*", "", u).rstrip("?&")
    return ""


# ---------- metodi ----------
def sede_tribe(v):
    """22/12/2026: «Teatro Sperimentale, Ancona» (prima solo il nome): un calendario con più luoghi dice anche il comune."""
    if not isinstance(v, dict): return ""
    return ", ".join(html.unescape(str(v.get(k) or "")).strip() for k in ("venue", "city") if str(v.get(k) or "").strip())


def m_tribe(c):
    base = c["url"].rstrip("/"); out = []; pag = 1
    while pag <= 10:
        u = f"{base}/wp-json/tribe/events/v1/events?per_page=50&page={pag}&start_date={OGGI}&end_date={LIMITE}"
        if not permesso(u): break
        _, j = get(u)
        try: d = json.loads(j)
        except Exception: break
        for e in d.get("events", []):
            ini, ora = data_iso(e.get("start_date", "")); fin, _ = data_iso(e.get("end_date", ""))
            if e.get("all_day"): ora = ""
            out.append({"titolo": e.get("title", ""), "data": ini, "fino": fin or ini, "ora": ora, "fonte": e.get("url", ""),
                        "biglietti": e.get("website") if re.search(BIGL, e.get("website") or "", re.I) else "",
                        "descrizione": testo(e.get("excerpt") or e.get("description") or "")[:300],
                        "categorie": " ".join(x.get("name", "") for x in e.get("categories", [])),
                        "sede": sede_tribe(e.get("venue"))})
        if pag >= int(d.get("total_pages") or 1): break
        pag += 1
    return out


def m_ics(c):
    base = c["url"].rstrip("/"); out = []
    u = base if "ical" in base or base.endswith(".ics") else base + "/?ical=1"
    if not permesso(u): return out
    _, t = get(u, 5_000_000)
    t = re.sub(r"\r?\n[ \t]", "", t)
    for b in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", t, re.S):
        f = lambda k: (re.search(r"^%s[^:\n]*:(.*)$" % k, b, re.M) or [None, ""])[1].strip()
        ds, de = f("DTSTART"), f("DTEND")
        if not re.match(r"\d{8}", ds): continue
        if re.match(r"\d{8}T\d{6}Z$", ds):   # 7/12/2026: ora in UTC («…Z», vivipiacenza.it): si passa all'ora italiana
            import zoneinfo
            u = datetime.datetime.strptime(ds, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc).astimezone(zoneinfo.ZoneInfo("Europe/Rome"))
            ds = u.strftime("%Y%m%dT%H%M%S")
        ini = f"{ds[:4]}-{ds[4:6]}-{ds[6:8]}"; ora = f"{ds[9:11]}:{ds[11:13]}" if len(ds) >= 13 else ""
        fin = f"{de[:4]}-{de[4:6]}-{de[6:8]}" if re.match(r"\d{8}", de) else ini
        if not ora and fin > ini: fin = (datetime.date.fromisoformat(fin) - datetime.timedelta(days=1)).isoformat()
        un = lambda s: s.replace("\\,", ",").replace("\\;", ";").replace("\\n", " ").strip()
        out.append({"titolo": un(f("SUMMARY")), "data": ini, "fino": max(fin, ini), "ora": ora, "fonte": f("URL"), "biglietti": "",
                    "descrizione": un(f("DESCRIPTION"))[:300], "categorie": un(f("CATEGORIES")), "sede": un(f("LOCATION"))})
    return out


def m_ics_pagine(c):
    """7/12/2026 (Stefano: «fai una ricerca più accurata su Piacenza»): siti-agenda come vivipiacenza.it, dove ogni evento ha il
    suo calendario «<pagina evento>.ics». url: pagine elenco (lista); link: espressione delle pagine evento; max: quante."""
    out, visti = [], []
    for pg in (c["url"] if isinstance(c["url"], list) else [c["url"]]):
        if not permesso(pg): continue
        f, h = get(pg)
        for a in re.findall(r'href="([^"#?]+)"', h or ""):
            a = urllib.parse.urljoin(f, html.unescape(a))
            if re.search(c.get("link", r"/eventi/[a-z0-9-]+$"), a) and a not in visti: visti.append(a)
    for a in visti[:c.get("max", 150)]:
        for e in m_ics({"url": a.rstrip("/") + ".ics"}):
            e["fonte"] = e.get("fonte") or a
            out.append(e)
    return out


def scopri(base, rx):
    """Pagina del calendario: tra prima pagina e link «eventi/calendario/programma…» quella con più link a pagine evento."""
    f, h = get(base)
    if not h: return base
    p = urllib.parse.urlparse(f)
    cand = [f]
    for a in re.findall(r'href="([^"#]+)"', h):
        a = urllib.parse.urljoin(f, html.unescape(a)); pa = urllib.parse.urlparse(a)
        if pa.netloc == p.netloc and re.search(r"/(event|eventi|calendar|calendario|programma|program|concerti|stagione|spettacoli|agenda|cartellone|live|shows?|in-scena|prossimi|eventi-in-programma)[^/]*/?$", pa.path.lower()) and a not in cand and len(pa.path) < 70:
            cand.append(a)
    best, bn = f, -1
    for u in cand[:8]:
        if not permesso(u): continue
        _, hh = (f, h) if u == f else get(u)
        n = len({x for x in re.findall(r'href="([^"]+)"', hh) if rx.search(urllib.parse.urlparse(urllib.parse.urljoin(u, x)).path)})
        if n > bn: best, bn = u, n
    return best


def pagine_calendario(c):
    urls = c["url"] if isinstance(c["url"], list) else [c["url"]]
    if c.get("scopri"):
        urls = [scopri(urls[0], re.compile(c.get("link") or EVLINK, re.I))]; c["url_trovato"] = urls[0]
    viste, mute = [], 0
    for u in urls:
        if mute >= 3: break   # 22/12/2026: tre schede di fila senza risposta = sito giù, non si insiste
        for p in range(1, 1 + int(c.get("pagine", 1))):
            uu = u if p == 1 else (u.rstrip("/") + f"/page/{p}/" if "{p}" not in u else u.replace("{p}", str(p)))
            if "{p}" in u and p == 1: uu = u.replace("{p}", "1")
            if not permesso(uu): continue
            if c.get("schede"): f, h = pagina_evento(uu)   # 22/12/2026: «schede» = ogni indirizzo è la pagina di un evento
            elif c.get("peso"): f, h = get(uu, int(c["peso"]))   # pagina molto grande (Visit Lazio: 3 milioni di caratteri)
            else: f, h = get(uu)
            if not h:
                mute += 1
                if c.get("schede"): continue   # una scheda che non risponde non ferma le altre
                break
            mute = 0
            viste.append((f, h))
    return viste


def m_jsonld(c):
    out = []
    for f, h in pagine_calendario(c):
        for e in jsonld(h):
            tm = tipo_dalla_pagina(f, h, e["titolo"]) if c.get("schede") else ""   # solo se la pagina è di UN evento
            ini, ora = data_iso(e["inizio"]); fin, _ = data_iso(e["fine"])
            out.append({"titolo": e["titolo"], "data": ini, "fino": fin or ini, "ora": ora, "fonte": e["url"] or f,
                        "biglietti": e["biglietti"] if re.search(BIGL, e["biglietti"], re.I) else "", "descrizione": testo(e["descrizione"])[:300],
                        "stato": e["stato"], "sede": e.get("sede", ""), "artisti": e.get("artisti", []), **({"tipo_fonte": tm} if tm else {})})
    return out


def tipo_dalla_pagina(u, h, titolo):
    """26/12/2026: il tipo scritto nella pagina dell'evento, per i siti che lo scrivono (Mentelocale)."""
    if "mentelocale.it/" not in (u or ""): return ""
    import regole_auto as RA
    return RA.tipo_mentelocale(h, titolo)


_DATA_SCRITTA = re.compile(r"(?i)\b\d{1,2}(?:\s*[-–/]\s*\d{1,2})?\s+(?:%s)\b\.?(?:\s*,?\s*20\d\d)?|\b\d{1,2}[/.]\d{1,2}[/.]20\d\d\b" % MRX)


def date_del_modello(scelte, minimo=3, quota=0.2):
    """25/12/2026 (Stefano: «cerca ogni errore possibile»). `scelte`: la data letta in ogni pagina di evento di un sito. La stessa
    data scelta in almeno `minimo` pagine diverse (e nel 20%) è del modello del sito (il riquadro «in evidenza», il banner),
    non dell'evento: all'Auditorium Conciliazione sei spettacoli avevano tutti «16 dicembre – 10 gennaio», al Ponchielli di
    Cremona quattro «14 gennaio 10:30», al Camploy di Verona nove «26 giugno 2027». Non basta che una data COMPAIA in tante
    pagine: il giorno vero di uno spettacolo sta anche nel riquadro delle altre (Casa del Jazz, giro di prova del 25/12)."""
    # vale anche sotto il 20% se quattro pagine hanno lo stesso giorno E la stessa ora (Ponchielli); San Silvestro e Capodanno
    # no: quella sera un teatro con più sale ha davvero tre spettacoli (Franco Parenti, giro di prova)
    n, ore = {}, {}
    for x in scelte:
        if x and x[0] and x[0][5:] not in ("12-31", "01-01"):
            k = tuple(x[:2]); n[k] = n.get(k, 0) + 1
            if len(x) > 2 and x[2]: ore[(k, x[2])] = ore.get((k, x[2]), 0) + 1
    return {x for x, k in n.items() if k >= minimo and k >= quota * len(scelte)} | {k for (k, _), v in ore.items() if v >= 4}


def giorni_scritti(t):
    """I giorni (mese, giorno) scritti in un testo: serve a sapere se la pagina parla ancora del giorno che è in guida."""
    out = set()
    for m in re.finditer(r"(?i)\b(\d{1,2})(?:\s*(?:[-–/,e]|al)\s*(\d{1,2}))?\s+(%s)\b" % MRX, t or ""):
        mm = MESI.get(m.group(3).lower().rstrip("."))
        if mm: out |= {(mm, int(x)) for x in (m.group(1), m.group(2)) if x}
    return out | {(int(m), int(g)) for g, m in re.findall(r"\b(\d{1,2})[/.](\d{1,2})(?:[/.](?:20)?\d\d)?\b", t or "") if int(m) <= 12}


def data_indirizzo(u):
    """La data scritta in fondo all'indirizzo della pagina («…/fuck-moda-sabato-26-12-26/», Club Modà) o ""."""
    s = [x for x in urllib.parse.urlparse(u).path.split("/") if x]
    m = re.search(r"(?:^|[-_])(\d{1,2})[-_.](\d{1,2})[-_.](20\d\d|\d\d)$", s[-1] if s else "") 
    if not m: return ""
    y = int(m.group(3)); y += 2000 if y < 100 else 0
    try: d = datetime.date(y, int(m.group(2)), int(m.group(1)))
    except ValueError: return ""
    return d.isoformat() if abs((d - datetime.date.fromisoformat(OGGI)).days) < 550 else ""


def m_elenco(c):
    sito = urllib.parse.urlparse(c["url"] if isinstance(c["url"], str) else c["url"][0]).netloc
    rx = re.compile(c.get("link") or EVLINK, re.I)
    links = []
    for f, h in pagine_calendario(c):
        for a in re.findall(r'href="([^"]+)"', h):
            a = urllib.parse.urljoin(f, html.unescape(a)).split("#")[0]
            pa = urllib.parse.urlparse(a)
            if pa.netloc != urllib.parse.urlparse(f).netloc or not rx.search(pa.path + ("?" + pa.query if pa.query else "")): continue
            if re.search(r"/(?:category|categoria|tag|feed|page|author)/|\.(?:jpe?g|png|pdf|webp)$", a, re.I): continue
            if a.rstrip("/") in (f.rstrip("/"),) or a in links: continue
            links.append(a)
    out = []; pagine = []
    for u in links[:int(c.get("max", 60))]:
        if not permesso(u): continue
        f, h = pagina_evento(u)   # 22/12/2026: dalla memoria se letta da poco
        if h: pagine.append((u, f, h))
    dal_titolo = lambda h: testo(h[max(h.find("<h1"), 0):])
    c["_senza_data"] = []   # (pagina, data del modello): chi è già in guida con quella data l'ha presa dal riquadro del sito
    rx_md = r'itemprop="startDate"[^>]*content="([^"]+)"', r'<time[^>]+datetime="(20\d\d-\d\d-\d\d[^"]*)"'

    def scelta(h, t, salta=()):
        """(inizio, fine, ora, sicura) della pagina, saltando le date del modello già riconosciute."""
        for r in rx_md:
            for m in re.finditer(r, h):
                ini, ora = data_iso(m.group(1))
                if ini and (ini, ini) not in salta: return ini, ini, ora or date_testo(t)[2], True
        t = t[:3000]
        for _ in range(6):
            ini, fin, ora = date_testo(t)
            if not ini or (ini, fin) not in salta: return ini, fin, ora, False
            m = list(_DATA_SCRITTA.finditer(t))[:2]
            if not m: break
            t = t[m[-1].end() if fin != ini else m[0].end():]   # un periodo («dal… al…») sono due date
        return "", "", "", False
    senza_ld = [(u, h, dal_titolo(h)) for u, f, h in pagine if not any(data_iso(e["inizio"])[0] for e in jsonld(h))]
    prime = {u: scelta(h, t) for u, h, t in senza_ld}
    modello = date_del_modello([x[:3] for x in prime.values()])
    if modello:   # seconda lettura per chi aveva la data del modello; anche questa vale solo se è di una pagina sola
        seconde = {u: scelta(h, t, modello) if prime[u][:2] in modello else prime[u] for u, h, t in senza_ld}
        for u in prime:
            if prime[u][:2] in modello:
                x = seconde[u]
                if not x[0] or sum(1 for y in seconde.values() if y[:2] == x[:2]) > 1: seconde[u] = ("", "", "", False)
        prima_di = {u: x[:2] for u, x in prime.items()}; prime = seconde
    for u, f, h in pagine:
        jl = [e for e in jsonld(h) if data_iso(e["inizio"])[0]]
        tit = ""
        if c.get("titolo_url"):   # sito senza titolo leggibile (es. Estragon): il titolo è nell'indirizzo della pagina
            slug = [x for x in urllib.parse.urlparse(f).path.split("/") if x][-1]
            slug = re.sub(r"[-_]+\d{3,}$|^\d{3,}[-_]+|\.\w+$", "", urllib.parse.unquote(slug))
            parti = [w for w in re.split(r"[-_]+", slug) if w and w.lower() not in ("ndash", "mdash", "quot", "039", "rsquo", "lsquo")]
            tit = " ".join("&" if w.lower() == "amp" else (w.capitalize() if not w.isupper() else w) for w in parti)
        for rx_t in (() if tit else (r'<meta property="og:title" content="([^"]*)"', r"<h1[^>]*>(.*?)</h1>", r"<h2[^>]*>(.*?)</h2>", r"<title>(.*?)</title>")):
            mt = re.search(rx_t, h, re.S)
            if not mt: continue
            cand, _ = pulisci_titolo(mt.group(1), sito)
            nucleo = re.sub(r"^www\.|\..*$", "", sito)[:7].lower()
            if cand and not GENERICI.match(cand) and not (nucleo and nucleo in cand.lower().replace(" ", "") and len(cand.split()) <= 4) and re.search(r"[A-Za-zÀ-ÿ]{2}", cand):
                tit = cand; break
        i1 = h.find("<h1")
        dopo_titolo = testo(h[i1:] if i1 > 0 else h)[:1500]   # per riconoscere la sala nei siti con più sale (opzione «sedi»)
        if jl:
            e = jl[0]; ini, ora = data_iso(e["inizio"]); fin, _ = data_iso(e["fine"])
            ricorda_data(u, ini)
            tm = tipo_dalla_pagina(u, h, e["titolo"] or tit)
            out.append({"titolo": e["titolo"] or tit, "data": ini, "fino": fin or ini, "ora": ora, "fonte": f,
                        "biglietti": e["biglietti"] if re.search(BIGL, e["biglietti"], re.I) else link_biglietti(h, sito), "descrizione": testo(e["descrizione"])[:300], "stato": e["stato"], "testo_sala": dopo_titolo, "sede": e.get("sede", ""), "artisti": e.get("artisti", []),
                        "meta": html.unescape((re.search(r'<meta[^>]+(?:property|name)="(?:og:)?description"[^>]+content="([^"]*)"', h) or [None, ""])[1]), **({"tipo_fonte": tm} if tm else {})})
            continue
        corpo = h
        i1 = h.find("<h1")
        if i1 > 0: corpo = h[i1:]
        t = testo(corpo)
        ini, fin, ora, certa = prime[u]
        di = data_indirizzo(u)
        if di: 
            if di != ini and not (ini and ini <= di <= (fin or ini)): ini, fin = di, di
            certa = True
        if not ini:
            if modello and prima_di[u] in modello: c["_senza_data"].append((f, prima_di[u][0]))
            continue
        ricorda_data(u, ini)
        dett = ""
        for p in re.findall(r"<p[^>]*>(.*?)</p>", corpo, re.S):
            p = testo(p)
            if len(p) > 60 and not re.search(r"cookie|privacy|newsletter|©", p, re.I): dett = p; break
        out.append({"titolo": tit, "data": ini, "fino": fin or ini, "ora": ora, "fonte": f, "biglietti": link_biglietti(h, sito), "descrizione": dett[:300], "testo_sala": dopo_titolo,
                    "certa": certa, "giorni": sorted(giorni_scritti(tit + " " + t))})
    return out


GENERICI = re.compile(r"(?i)^\s*(\d{1,2}[/.]\d{1,2}[/.]\d{2,4}|\d{1,2}\s+\w+\s+20\d\d|spettacoli|eventi|evento|programma|calendario|stagione.*|home|homepage|prosa|family|extra|altri eventi|note d'autore|ridere alla grande|teatro \w+|biglietti|news|concerti|prossimi spettacoli|tutti gli spettacoli|art ?bonus|sostienici|dona(zioni)?|abbonamenti|abbonati|newsletter|contatti|chi siamo|calendario eventi|sold ?out|esaurito|(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre) 20\d\d)\s*$")



def date_senza_anno(testo, oggi=None):
    """«05 Settembre - 13 Dicembre» o «13 Dicembre» senza anno (Sardegna Turismo) → (inizio, fine). L'anno è quello di oggi;
    un inizio di più di 4 mesi fa diventa l'anno dopo, una fine con mese prima dell'inizio passa all'anno dopo."""
    oggi = datetime.date.fromisoformat(oggi or OGGI)
    m = re.search(r"(?i)\b(\d{1,2})\s+(%s)\.?(?:\s*[-–]\s*(\d{1,2})\s+(%s)\.?)?" % (MRX, MRX), testo or "")
    if not m: return "", ""
    g1, m1 = int(m.group(1)), MESI.get(m.group(2).lower())
    g2, m2 = (int(m.group(3)), MESI.get(m.group(4).lower())) if m.group(3) else (g1, m1)
    try:
        y1 = oggi.year
        ini = datetime.date(y1, m1, g1)
        fine = datetime.date(y1 + (1 if (m2, g2) < (m1, g1) else 0), m2, g2)
        if fine < oggi and (oggi - ini).days > 120:
            ini = datetime.date(y1 + 1, m1, g1); fine = datetime.date(ini.year + (1 if (m2, g2) < (m1, g1) else 0), m2, g2)
    except (ValueError, TypeError):
        return "", ""
    return ini.isoformat(), fine.isoformat()


def m_sardegna_turismo(c, pagine=None):
    """13/12/2026 (regola del cambio di metodo, province sarde nuove): l'elenco eventi di sardegnaturismo.it, a pagine
    (?page=N). Ogni evento: link alla scheda /it/eventi/<nome>, date senza anno, luogo (comune o «Diverse località»), titolo.
    pagine: dizionario {indirizzo: html} per le prove senza rete."""
    base = c["url"].split("?")[0]; out, visti = [], set()
    for i in range(c.get("pagine", 6)):
        u = base if i == 0 else f"{base}?page={i}"
        if pagine is not None: h = pagine.get(u, "")
        else:
            if not permesso(u): break
            _, h = get(u)
        if not h: break
        # ogni evento comincia dal primo link alla sua scheda (immagine o titolo, con o senza <img> subito dentro)
        link = [(m.start(), m.group(1)) for m in re.finditer(r'href="(/it/eventi/[a-z0-9-]+)"', h)]
        inizi, gia = [], set()
        for pos, a in link:
            if a not in gia: gia.add(a); inizi.append((pos, a))
        nuovi = 0
        for j, (pos, a) in enumerate(inizi):
            if a in visti: continue
            pz = h[h.rfind("<", 0, pos):(inizi[j + 1][0] if j + 1 < len(inizi) else len(h))]
            titoli = [testo(x).strip() for x in re.findall(r'<a[^>]+href="%s"[^>]*>(.*?)</a>' % re.escape(a), pz, re.S)]
            tit = next((x for x in titoli if x), "")
            if not tit: continue
            tutto = testo(pz)
            ini, fin = date_senza_anno(tutto, c.get("_oggi"))
            if not ini: continue
            md = re.search(r"(?i)\b\d{1,2}\s+(?:%s)\.?(?:\s*[-–]\s*\d{1,2}\s+(?:%s)\.?)?" % (MRX, MRX), tutto)
            dopo = tutto[md.end():]
            k = dopo.find(tit)
            sede = re.sub(r"\s+", " ", dopo[:k] if k > 0 else "").strip(" -–|")
            if re.search(r"(?i)diverse\s+localit", sede) or len(sede) > 60: sede = ""
            visti.add(a); nuovi += 1
            out.append({"titolo": tit, "data": ini, "fino": fin, "ora": "", "fonte": urllib.parse.urljoin(base, a),
                        "biglietti": "", "descrizione": "", "categorie": "", "sede": sede, "solo_comune": True})
        if not nuovi: break
    return out

def m_citynews(c):
    """14/12/2026 (Stefano: «cerca guide cittadine, giornali cittadini… guarda ovunque»): agenda dei giornali della rete
    Citynews (PisaToday, PadovaOggi, TriestePrima… una cinquantina di città, pagine fatte allo stesso modo). L'elenco per
    date «/eventi/dal/OGGI/al/FINE/» con le pagine «/pag/N/» porta ai singoli eventi «/eventi/<nome>.html»: ognuno ha
    l'evento schema.org (titolo, giorno, luogo) e il suo tipo («/eventi/tipo/concerti/», «teatri», «disco-feste»…).
    Si tengono SOLO concerti, teatro e serate (mostre e incontri dagli stessi giornali li legge scripts/citynews.py,
    altra chat, 14/12/2026); il genere viene dal tipo, l'ora dal testo («alle 21:00», «ore 21.30»).
    Opzioni: «giorni» (120), «pagine_max» (8), «max» (150)."""
    base = (c["url"] if isinstance(c["url"], str) else c["url"][0]).split("/eventi")[0].rstrip("/") + "/eventi"
    oggi = datetime.date.today(); fine = oggi + datetime.timedelta(days=int(c.get("giorni", 120)))
    elenco = f"{base}/dal/{oggi.isoformat()}/al/{fine.isoformat()}/"
    links = []
    for p in range(1, 1 + int(c.get("pagine_max", 8))):
        u = elenco if p == 1 else f"{elenco}pag/{p}/"
        if not permesso(u): break
        f, h = get(u)
        if not h: break
        nuovi = [urllib.parse.urljoin(f, a) for a in re.findall(r'href="((?:https?:)?(?://[^/"]+)?/eventi/[a-z0-9-]+\.html)"', h)]
        nuovi = [a for a in nuovi if urllib.parse.urlparse(a).netloc == urllib.parse.urlparse(f).netloc and a not in links]
        if not nuovi: break   # pagina oltre l'ultima: stessi eventi o nessuno
        links += nuovi
    out = []
    for u in links[:int(c.get("max", 150))]:
        if not permesso(u): continue
        f, h = pagina_evento(u)   # 22/12/2026: dalla memoria se letta da poco
        if not h: continue
        tipo = CITYNEWS_TIPI.get((re.search(r"/eventi/tipo/([a-z-]+)/", h) or [None, ""])[1])
        if not tipo: continue   # incontri, mostre, escursioni, mercatini, cinema… o tipo non scritto: non è uno spettacolo
        jl = [e for e in jsonld(h) if data_iso(e["inizio"])[0]]
        if not jl: continue
        e = jl[0]; ini, ora = data_iso(e["inizio"]); fin, _ = data_iso(e["fine"])
        ricorda_data(u, ini)
        if not ora:
            i1 = h.find("<h1"); t = testo(h[i1:] if i1 > 0 else h)[:2500]
            mo = re.search(r"\b(?:alle|ore)\s+(?:ore\s+)?([01]?\d|2[0-3])[.:]([0-5]\d)\b", t)
            if mo: ora = f"{int(mo.group(1)):02d}:{mo.group(2)}"
        out.append({"titolo": e["titolo"], "data": ini, "fino": fin or ini, "ora": ora, "fonte": f, "genere": tipo[0], "tipo_genere": tipo[1],
                    "biglietti": e["biglietti"] if re.search(BIGL, e["biglietti"], re.I) else link_biglietti(h, urllib.parse.urlparse(f).netloc),
                    "descrizione": testo(e["descrizione"])[:300], "stato": e["stato"], "sede": e.get("sede", ""), "artisti": e.get("artisti", [])})
    return out


# tipo della scheda Citynews → (genere di Events, tipo); «» = genere scelto dal titolo (classica, rock, pop…)
CITYNEWS_TIPI = {"concerti": ("", ""), "teatri": ("Teatro", ""), "teatro": ("Teatro", ""), "disco-feste": ("Serate e club", "Serata"),
                 "serate": ("Serate e club", "Serata")}


def m_atcl(c, pagine=None):
    """14/12/2026 (province spente del Lazio: Rieti, Latina, Frosinone): la pagina di una città nella stagione del circuito
    regionale ATCL (atcllazio.it/stagione-teatrale-AAAA-AAAA/<città>/). Ogni spettacolo è una scheda «card» con la data
    («19 FEB 2027»), il teatro, il titolo, il tipo (Prosa, Danza, Teatro ragazzi…) e il link alla scheda; l'ora non c'è.
    pagine: dizionario {indirizzo: html} per le prove senza rete."""
    u = c["url"]
    if pagine is not None: h = pagine.get(u, "")
    else:
        if not permesso(u): return []
        _, h = get(u)
    mesi = {m: i for i, m in enumerate("GEN FEB MAR APR MAG GIU LUG AGO SET OTT NOV DIC".split(), 1)}
    out = []
    if '<article class="card"' not in (h or "") and c.get("tutte_le_citta"):
        # 14/12/2026: pagina della stagione intera: si leggono le pagine di tutte le città (il comune entra nella sede e
        # locali_sito tiene solo quelle della provincia)
        for cu in sorted(set(re.findall(r'href="(https://www\.atcllazio\.it/stagione-teatrale-\d{4}-\d{4}/[a-z0-9-]+/)"', h or "")))[:80]:
            if cu == u: continue
            for e in m_atcl(dict(c, url=cu, tutte_le_citta=False), pagine):
                out.append(e)
        return out
    citta_pag = re.sub(r"\s*\|.*$", "", testo((re.search(r"(?s)<title>(.*?)</title>", h or "") or [None, ""])[1])).strip()
    for card in re.findall(r'(?s)<article class="card".*?</article>', h or ""):
        d = re.search(r'class="data">\s*(\d{1,2})\s+([A-Z]{3})\s+(\d{4})', card)
        tit = re.search(r"(?s)<h3>(.*?)</h3>", card); a = re.search(r'href="([^"]+)"', card)
        if not (d and tit and a and d.group(2) in mesi): continue
        try: g = datetime.date(int(d.group(3)), mesi[d.group(2)], int(d.group(1)))
        except ValueError: continue
        tipo = testo((re.search(r'class="gtag">(.*?)<', card) or [None, ""])[1]).strip()
        sede = testo((re.search(r'class="teatro">(.*?)<', card) or [None, ""])[1]).strip()
        out.append({"titolo": testo(tit.group(1)).strip(), "data": g.isoformat(), "fino": g.isoformat(), "ora": "", "fonte": a.group(1),
                    "biglietti": "", "descrizione": "", "categorie": tipo,
                    "sede": f"{sede}, {citta_pag}" if c.get("con_citta") and citta_pag and sede else sede})
    return out


_CIRCUITI, _CHIAVE_CIRCUITI = {}, threading.Lock()


def m_circuito(c, prendi=None):
    """26/12/2026: il calendario di un circuito teatrale regionale (scripts/circuiti.py; voce «circuito»). La stessa fonte serve
    tutte le province della regione: in un giro si legge una volta sola."""
    import circuiti as CI
    def dal_sito(u, dati=None):
        if not permesso(u): return ""
        if not dati: return get(u, 15_000_000)[1] or ""
        for giro in range(3):   # 27/12/2026: l'Umbria ha risposto a Perugia e non a Terni nello stesso giro: si riprova
            try:
                r = urllib.request.Request(u, data=urllib.parse.urlencode(dati).encode(), headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
                with urllib.request.urlopen(r, timeout=40) as x: return decodifica(x.read(15_000_000), x.headers.get_content_charset())
            except Exception as ex:
                if giro == 2: raise RuntimeError(f"circuito {c['circuito']}: {ex}")
                time.sleep(20 * (giro + 1))
    if prendi: return CI.leggi(c["circuito"], c["url"], prendi)
    with _CHIAVE_CIRCUITI:
        if c["circuito"] not in _CIRCUITI: _CIRCUITI[c["circuito"]] = CI.leggi(c["circuito"], c["url"], dal_sito)
    return [dict(e) for e in _CIRCUITI[c["circuito"]]]


def m_modello(c, pagine=None):
    """26/12/2026: la stagione di un teatro da una pagina qualunque, con l'espressione scritta nella voce (circuiti.modello).
    «url» può essere un elenco di pagine; una che non risponde non ferma le altre."""
    import circuiti as CI
    out = []
    for u in [c["url"]] if isinstance(c["url"], str) else c["url"]:
        h = pagine.get(u, "") if pagine is not None else (get(u, 6_000_000)[1] or "") if permesso(u) else ""
        out += CI.modello(dict(c, url=u), h)
    return out


def m_ertfvg(c, pagine=None):
    """14/12/2026 (Gorizia, ultime province spente): il calendario del circuito regionale ERT FVG (ertfvg.it/calendario/).
    Ogni spettacolo è un riquadro con titolo, genere e le prossime date «18/12 — Lestizza». Il luogo è il comune (solo_comune: deve essere della provincia); l'anno è quello che mette la data
    nei 12 mesi da oggi. pagine: dizionario {indirizzo: html} per le prove senza rete."""
    def leggi_url(u):
        if pagine is not None: return pagine.get(u, "")
        if not permesso(u): return ""
        return get(u)[1] or ""
    oggi = c.get("_oggi") or datetime.date.today()
    if isinstance(oggi, str): oggi = datetime.date.fromisoformat(oggi)
    h = leggi_url(c["url"]); out, visti = [], set()
    for art in re.findall(r'(?s)<article class="item--wrapper.*?</article>', h):
        tit = re.search(r"(?s)<h2[^>]*>(.*?)</h2>", art); a = re.search(r'href="(https://ertfvg\.it/spettacoli/[^"]+)"', art)
        if not tit or not a: continue
        gen = testo((re.search(r'class="item--catbadge[^"]*"[^>]*>(.*?)<', art, re.S) or [None, ""])[1]).strip()
        # 26/12/2026: genere e interpreti li scrive il riquadro (la prosa risultava «Pop · Concerto» perché il titolo non lo dice)
        cat = testo((re.search(r'data-categoria="([^"]*)"', art) or ["", ""])[1]).lower(); par = testo((re.search(r'data-keywords="([^"]*)"', art) or ["", ""])[1])
        t1 = testo(tit.group(1)).strip(); chi = par[len(t1):].strip(" ,;–-") if par.lower().startswith(t1.lower()) else ""
        # le parole chiave danno anche l'autore, il regista o il sottotitolo («Molière», «Questo terribile amore per la guerra»): in scena si scrive solo chi è in più d'uno
        chi = html.unescape(chi) if re.fullmatch(r"(?:[A-ZÀ-Ý][\w'’č-]+ ?){2,4}(?:(?:, | e )(?:[A-ZÀ-Ý][\w'’č-]+ ?){2,4})+", html.unescape(chi)) else ""
        certo = (("Teatro", "Danza") if "danza" in cat else ("Jazz", "Concerto jazz") if "jazz" in cat else ("Classica", "Concerto di musica classica") if "mozart" in cat
                 else ("Teatro", "Prosa") if re.search(r"teatro|piccolipalchi|in-scena|circo|lenghis|carnia", cat) else ("Pop e altra musica", "Concerto") if "musica" in cat else None)
        # le date si leggono nel riquadro del calendario (la scheda dello spettacolo le scrive in un altro modo, teatro per teatro)
        for g, m, com in re.findall(r"<li>\s*(\d{1,2})/(\d{1,2})\s*(?:&mdash;|—|-)\s*([^<]+?)\s*</li>", art):
            try:
                d = datetime.date(oggi.year, int(m), int(g))
                if d < oggi - datetime.timedelta(days=15): d = datetime.date(oggi.year + 1, int(m), int(g))
            except ValueError: continue
            k = (a.group(1), d, com.strip())
            if k in visti: continue
            visti.add(k)
            out.append({"titolo": testo(tit.group(1)).strip(),   # i titoli in maiuscolo li sistema chi legge, come per ATCL
                        "data": d.isoformat(), "fino": d.isoformat(), "ora": "", "fonte": a.group(1), "biglietti": "", "descrizione": "",
                        "categorie": gen, "sede": html.unescape(com.strip()), "solo_comune": True, "chi": chi, "genere_certo": certo})
    return out


def _it(v):
    """Il nome in italiano di un oggetto OpenCity ({"name": {"ita-IT": …}}), o il testo così com'è."""
    if isinstance(v, list): v = v[0] if v else ""
    if isinstance(v, dict): v = (v.get("name") or {}).get("ita-IT") or ""
    return re.sub(r"\s+", " ", str(v or "")).strip()


def get_due_volte(u, n=1_500_000, pausa=4):
    """Per le API pubbliche (una richiesta sola porta cento eventi): se non risponde si riprova una volta dopo qualche
    secondo. 22/12/2026: nella seconda prova Trentino Cultura non ha risposto e l'agenda risultava vuota (411 eventi nella prima)."""
    f, t = get(u, n)
    if not t:
        time.sleep(pausa)
        f, t = get(u, n)
    return f, t


def m_opencity(c):
    """22/12/2026 (sonda del 22/12): agende sulla piattaforma OpenCity/OpenContent, con l'API pubblica
    «…/api/opendata/v2/content/search/<domanda>». La prima è Trentino Cultura (cultura.trentino.it, l'agenda culturale di
    tutta la provincia di Trento: 454 eventi nei tre mesi dopo il 22/12). Ogni evento ha titolo, tipo («Mostra», «Incontri
    e convegni»…), inizio e fine, luogo della cultura, comune. «calendar[] = [da,a]» prende anche ciò che è già in corso
    (le mostre). Opzioni: «giorni» (120), «pagine_max» (8, cento eventi a pagina)."""
    base = (c["url"] if isinstance(c["url"], str) else c["url"][0]).rstrip("/")
    import regole_auto as RA
    fine = (datetime.date.today() + datetime.timedelta(days=int(c.get("giorni", 120)))).isoformat()
    u = base + "/api/opendata/v2/content/search/" + urllib.parse.quote(f"classes [event] and calendar[] = [{OGGI},{fine}] sort [from_time=>asc] limit 100")
    out = []
    for _ in range(int(c.get("pagine_max", 8))):
        if not u or not permesso(u): break
        _, j = get_due_volte(u, 8_000_000, int(c.get("pausa", 4)))
        try: d = json.loads(j)
        except ValueError: break
        for hit in d.get("searchHits", []) if isinstance(d, dict) else []:
            x = (hit.get("data") or {}).get("ita-IT") or {}
            ini, fin = str(x.get("from_time") or ""), str(x.get("to_time") or "")
            if not x.get("titolo") or not re.match(r"\d{4}-\d{2}-\d{2}", ini): continue
            if str(x.get("rassegna") or "0") not in ("0", "False", ""): continue   # la fonte la segna come rassegna (contenitore di più eventi)
            ora = ini[11:16] if ini[11:16] not in ("", "00:00") else ""
            if not ora:   # l'ora sta nel testo «ore 17.00»
                mo = re.search(r"\bore\s+([01]?\d|2[0-3])[.:]([0-5]\d)", testo(x.get("orario_svolgimento") or ""))
                if mo: ora = f"{int(mo.group(1)):02d}:{mo.group(2)}"
            tipi = ", ".join(t for t in (_it(t) for t in (x.get("tipo_evento") or [])) if t)
            luogo = _it(x.get("luogo_della_cultura")) or re.sub(r"\s+", " ", testo(x.get("luogo_svolgimento") or "")).strip()
            com = _it(x.get("comune"))
            nodo = (hit.get("metadata") or {}).get("mainNodeId")
            costi = testo(x.get("costi") or "").lower()
            out.append({"titolo": re.sub(r"\s+", " ", str(x["titolo"])).strip(), "data": ini[:10], "fino": max(fin[:10], ini[:10]) if re.match(r"\d{4}-\d{2}-\d{2}", fin) else ini[:10],
                        "ora": ora, "fonte": f"{base}/content/view/full/{nodo}" if nodo else base, "biglietti": "",
                        "descrizione": testo(x.get("abstract") or x.get("informazioni") or "")[:300], "categorie": tipi, "tipo_fonte": RA.tipo_fonte(tipi),
                        "sede": ", ".join(p for p in (luogo, com) if p),
                        "ingresso": "gratuito" if re.search(r"ingresso (?:libero|gratuito)|\bgratuit", costi) else ""})
        u = str((d.get("nextPageQuery") if isinstance(d, dict) else "") or "").replace("http://", "https://")
    return out


# ---------- 22/12/2026: i siti dei comuni (Stefano 11:22: «fonti stabilizzate per ogni provincia e comune») ----------
# I comuni italiani hanno rifatto i siti con lo stesso modello nazionale (PNRR, «Vivere il comune → Eventi»): la scheda di un
# evento ha ovunque le stesse sezioni (Luogo, Date e orari, Costi), qualunque sia il fornitore. Un lettore solo, «comune»,
# legge l'elenco e le schede (sonde del 22/12 su Sondrio, Biella, Chieti, Benevento: tema WordPress nazionale; Monza,
# Savona: Municipium). I comuni sulla piattaforma io-Comune (Plone: Reggio Emilia, Imola…) hanno un'API pubblica: lettore
# «plone». Chi li trova e li accende: scripts/percorso_inverso.py --comuni.
# indirizzo della scheda di un evento: …/eventi/<nome>, …/evento/<nome>/, …/Eventi/<NOME> (OpenCity), …/appuntamenti/<nome>-<numero>,
# …/eventi/<numero>/<nome>; mai le pagine-filtro dell'elenco («storico», «oggi», «eventi-principali»)
EV_COMUNE = r"(?i)/(?:eventi|events|evento|appuntamenti|manifestazioni)/(?:\d+/)?(?!(?:storico|oggi|domani|passati|prossimi|eventi-principali|settimana|mese|archivio|calendario)/?$)[^/?#]{3,}/?$"
_MESI3 = {m: i + 1 for i, m in enumerate("gen feb mar apr mag giu lug ago set ott nov dic".split())}


def date_punti(h, oggi=None):
    """Le date dai «punti» della sezione «Date e orari» del modello nazionale (giorno, mese abbreviato, a volte l'anno):
    (inizio, fine). Senza l'anno vale l'anno in cui la pagina è stata pubblicata (se la pagina lo dice): un evento di
    agosto letto a dicembre NON diventa dell'agosto dopo. Vuote se non si può sapere l'anno."""
    punti = []
    for blk in re.findall(r"(?is)point-list-aside[^>]*>(.*?)</h\d>", _sezione(h, "date-e-orari") or h):
        g = re.search(r"point-date[^>]*>\s*(\d{1,2})\s*<", blk); me = re.search(r">\s*([A-Za-zà]{3})[A-Za-zà]*\.?\s*<", blk); an = re.search(r">\s*(20\d\d)\s*<", blk)
        if g and me and me.group(1).lower() in _MESI3: punti.append((int(an.group(1)) if an else 0, _MESI3[me.group(1).lower()], int(g.group(1))))
    if not punti: return "", ""
    pub = re.search(r'(?:article:published_time"\s+content="|"datePublished"\s*:\s*")(20\d\d)-(\d\d)-(\d\d)', h)
    out = []
    for an, me, gi in (punti[0], punti[-1]):
        try:
            if an: d = datetime.date(an, me, gi)
            elif pub:
                p0 = datetime.date(int(pub.group(1)), int(pub.group(2)), int(pub.group(3)))
                d = datetime.date(p0.year, me, gi)
                if (p0 - d).days > 45: d = datetime.date(p0.year + 1, me, gi)   # pubblicato a novembre per gennaio
            else: return "", ""
        except ValueError: return "", ""
        out.append(d.isoformat())
    return out[0], max(out)
_SEZIONI = r'id="(?:luogo|date-e-orari|costi|contatti|punti-di-contatto|ulteriori-informazioni|contenuti-correlati|a-chi-rivolto|destinatari|cos-e|descrizione)"'


def _sezione(h, ident):
    """Il pezzo di pagina da id="<ident>" alla sezione dopo."""
    i = h.find(f'id="{ident}"')
    if i < 0: return ""
    j = re.search(_SEZIONI, h[i + 12:])
    if not j: return h[i: i + 6000]
    fine = h.rfind("<", i, i + 12 + j.start())   # fino all'inizio del marcatore che apre la sezione dopo
    return h[i: fine if fine > i else i + 12 + j.start()]


def scheda_comune(h):
    """Titolo, date, ora, luogo, indirizzo, descrizione e ingresso dalla scheda di un evento del modello nazionale dei
    comuni. Le date dal collegamento «aggiungi al calendario» (certe) o dalla riga sotto il titolo («dal 8 Dicembre 2026
    al 6 Gennaio 2027»); il luogo dalla sezione «Luogo» (nome e via). Campi vuoti se la pagina non li ha."""
    out = {"titolo": "", "data": "", "fino": "", "ora": "", "luogo": "", "indirizzo": "", "descrizione": "", "ingresso": "", "corpo": ""}
    m = re.search(r'(?is)<h1[^>]*data-element="event-title"[^>]*>(.*?)</h1>', h)
    if not m:
        for mm in re.finditer(r"(?is)<h1([^>]*)>(.*?)</h1>", h):
            if re.search(r"card-title|header-separator", mm.group(1)): continue
            tx = re.sub(r"\s+", " ", testo(mm.group(2))).strip()
            if re.match(r"(?i)(?:comune|citt[àa]|municipio) d(?:i|ell[ao']|el)\b", tx): continue   # il nome del sito in testa alla pagina (Crotone, 22/12), non il titolo
            if len(re.sub(r"\W", "", tx)) >= 3:
                m = mm; break
    if not m: return out
    out["titolo"] = re.sub(r"\s+", " ", testo(m.group(m.lastindex))).strip()
    g = re.search(r"calendar\.google\.com/calendar/r/eventedit\?[^\"'<>]*?dates=(\d{8})(?:T(\d{2})(\d{2})\d{2}(Z?))?(?:/|%2F)(\d{8})", h)
    if g:
        ini = datetime.datetime.strptime(g.group(1) + (g.group(2) or "00") + (g.group(3) or "00"), "%Y%m%d%H%M")
        if g.group(4):   # ora in UTC: si passa all'ora italiana
            import zoneinfo
            ini = ini.replace(tzinfo=datetime.timezone.utc).astimezone(zoneinfo.ZoneInfo("Europe/Rome"))
        out["data"] = ini.strftime("%Y-%m-%d"); out["fino"] = f"{g.group(5)[:4]}-{g.group(5)[4:6]}-{g.group(5)[6:]}"
        if g.group(2) and ini.strftime("%H:%M") != "00:00": out["ora"] = ini.strftime("%H:%M")
    else:
        r = re.search(r"(?is)<h2[^>]*>(.*?)</h2>", h[m.end(): m.end() + 700])
        if r: out["data"], out["fino"], _ = date_testo(testo(r.group(1)))
        if not out["data"]: out["data"], out["fino"] = date_punti(h)   # 22/12/2026 (Grosio): scheda senza la riga della data sotto il titolo
    if out["fino"] and out["fino"] < out["data"]: out["fino"] = out["data"]
    if not out["ora"]:
        mo = re.search(r"\b([01]?\d|2[0-3])[:.]([0-5]\d)\s*-\s*Inizio evento", h)
        if mo and (mo.group(1), mo.group(2)) not in (("0", "00"), ("00", "00")): out["ora"] = f"{int(mo.group(1)):02d}:{mo.group(2)}"
    sez = _sezione(h, "luogo")
    ml = re.search(r'(?is)class="[^"]*card-title[^"]*"[^>]*>(.*?)</h\d>', sez)
    if ml: out["luogo"] = senza_entita(re.sub(r"\s+", " ", testo(ml.group(1))).strip())
    ma = re.search(r'(?is)class="[^"]*card-text[^"]*"[^>]*>\s*<p[^>]*>(.*?)</p>', sez)
    if ma: out["indirizzo"] = re.sub(r"\s+", " ", testo(ma.group(1))).strip()
    md = re.search(r'(?is)<p[^>]*data-element="event-description"[^>]*>(.*?)</p>', h) or re.search(r"(?is)<p[^>]*>(.*?)</p>", h[m.end(): m.end() + 1500])
    if md: out["descrizione"] = re.sub(r"\s+", " ", testo(md.group(1))).strip().replace("[…]", "…")
    for ident in ("cos-e", "descrizione"):   # il testo lungo, solo per capire il tipo (regole_auto.tipo_agenda)
        corpo = re.sub(r"\s+", " ", testo(re.sub(r"(?is)^.*?</h2>", "", _sezione(h, ident), count=1))).strip()
        if corpo:
            out["corpo"] = corpo[:500]; break
    costi = testo(_sezione(h, "costi"))[:500].lower()
    if re.search(r"\bgratuit|\bgratis\b|ingresso libero", costi): out["ingresso"] = "gratuito"
    return out


def elenco_comune(f, h):
    """Le schede degli eventi nell'elenco di un comune: {indirizzo: {"cat": tipo scritto nella carta, "date": (inizio, fine)}}.
    Sui siti Municipium la carta dell'elenco ha già il tipo («Mostra») e le date con l'anno («Da 12 dicembre 2026 a 23…»)."""
    host, out = urllib.parse.urlparse(f).netloc, {}
    for m in re.finditer(r'href="([^"#]+)"', h or ""):
        a = urllib.parse.urljoin(f, html.unescape(m.group(1))); pa = urllib.parse.urlparse(a)
        if pa.netloc != host or not re.search(EV_COMUNE, pa.path) or a.rstrip("/") == f.rstrip("/") or a in out: continue
        if re.search(r"/(?:page|pagina|category|categoria|tag|argoment[oi]|topics?|tipologi[ae])/|old-events|\.(?:jpe?g|png|pdf|ics)$", a, re.I): continue
        prima = h[max(0, m.start() - 600): m.start()]
        cat = (re.findall(r'(?is)class="category[^"]*"[^>]*>\s*([^<]{2,60}?)\s*</', prima) or [""])[-1]
        dd = re.findall(r"(?is)\bDa\s+(\d{1,2}\s+[a-zà]+\s+\d{4})\s*(?:<br\s*/?>)?\s*a\s+(\d{1,2}\s+[a-zà]+\s+\d{4})", prima)
        ini, fin = ("", "")
        if dd: ini, fin = date_testo(f"dal {dd[-1][0]} al {dd[-1][1]}")[:2]
        out[a] = {"cat": re.sub(r"\s+", " ", testo(cat)).strip(), "date": (ini, fin)}
    return out


def m_comune(c):
    """Agenda di un comune col modello nazionale: elenco (sempre fresco) e schede (dalla memoria se lette da poco).
    Opzioni: «max» schede (30). Il luogo è quello scritto nella scheda, il comune è quello del sito."""
    import regole_auto as RA
    com, voci, out = c.get("comune", ""), {}, []
    for f, h in pagine_calendario(c):
        for u, v in elenco_comune(f, h).items(): voci.setdefault(u, v)
    for u, v in list(voci.items())[:int(c.get("max", 30))]:
        if not permesso(u): continue
        f, h = pagina_evento(u)
        if not h: continue
        s = scheda_comune(h)
        ini, fin = (s["data"], s["fino"]) if s["data"] else v["date"]
        if not s["titolo"] or not ini: continue
        ricorda_data(u, ini)
        tf = RA.tipo_fonte(v["cat"]) or RA.tipo_agenda(s["titolo"], s["descrizione"], s["corpo"])   # tipo scritto nell'elenco, o dalle parole
        cat = v["cat"]
        if not tf and re.match(r"(?i)(?:cine[- ]?)?teatro\b", s["luogo"]) and s["ora"] >= "16:00":
            tf, cat = "spettacolo", "Teatro"   # 22/12/2026 (Biella, Teatro Odeon alle 20:45): di sera in un teatro è uno spettacolo
        e = {"titolo": s["titolo"], "data": ini, "fino": fin or ini, "ora": s["ora"], "fonte": f, "biglietti": "", "descrizione": s["descrizione"][:300],
             "categorie": cat, "tipo_fonte": tf, "sede": ", ".join(x for x in (s["luogo"], com) if x), "ingresso": s["ingresso"]}
        if com and (not s["luogo"] or s["luogo"].strip().lower() == com.strip().lower()):   # «Luogo: Sondrio», o nessun luogo scritto (Sorgono): il comune fa da luogo
            e["sede"], e["solo_comune"] = com, True
        out.append(e)
    return out


def _ora_it(iso):
    """«2026-12-18T20:00:00+00:00» → (giorno, ora) nell'ora italiana; ("", "") se non è una data."""
    try: d = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError): return "", ""
    if d.tzinfo:
        import zoneinfo
        d = d.astimezone(zoneinfo.ZoneInfo("Europe/Rome"))
    return d.strftime("%Y-%m-%d"), d.strftime("%H:%M")


def m_plone(c):
    """Agenda di un comune sulla piattaforma io-Comune (Plone), dall'API pubblica «++api++/@search?portal_type=Event»
    (sonde del 22/12: Reggio Emilia 108 eventi, Imola). Ogni evento ha inizio e fine (in UTC), il tipo del vocabolario
    nazionale («Evento culturale » Manifestazione artistica » Spettacolo teatrale»), il luogo collegato (nome, via, città).
    Gli appuntamenti che si ripetono (corsi, sportelli) si saltano: la data scritta è solo la prima."""
    import regole_auto as RA
    base = (c["url"] if isinstance(c["url"], str) else c["url"][0]).rstrip("/")
    com, out, inizio = c.get("comune", ""), [], 0
    for _ in range(int(c.get("pagine_max", 6))):
        u = f"{base}/++api++/@search?portal_type=Event&end.query={OGGI}&end.range=min&sort_on=start&sort_order=descending&b_size=25&b_start={inizio}&fullobjects=1"
        if not permesso(u): break
        _, j = get_due_volte(u, 12_000_000, int(c.get("pausa", 4)))
        try: d = json.loads(j)
        except ValueError: break
        voci = d.get("items") or [] if isinstance(d, dict) else []
        for x in voci:
            if not isinstance(x, dict) or x.get("recurrence") or not x.get("title"): continue
            (ini, ora), (fin, _) = _ora_it(x.get("start")), _ora_it(x.get("end"))
            if not ini: continue
            tp = x.get("tipologia_evento") or []
            tipi = ", ".join(str(t.get("title") or "") for t in (tp if isinstance(tp, list) else [tp]) if isinstance(t, dict))
            lc = x.get("luoghi_correlati") or []
            lc = lc[0] if isinstance(lc, list) and lc and isinstance(lc[0], dict) else {}
            luogo = str(lc.get("title") or x.get("nome_sede") or "").strip()
            citta = str(lc.get("city") or x.get("city") or com).strip()
            prezzo = " ".join(str(b.get("plaintext") or "") for b in ((x.get("prezzo") or {}).get("blocks") or {}).values() if isinstance(b, dict)).lower()
            out.append({"titolo": str(x["title"]).strip(), "data": ini, "fino": max(fin or ini, ini), "ora": "" if x.get("whole_day") or ora == "00:00" else ora,
                        "fonte": str(x.get("@id") or base).replace("/++api++", ""), "biglietti": "", "descrizione": str(x.get("description") or "")[:300],
                        "categorie": tipi, "tipo_fonte": RA.tipo_fonte(tipi.split("»")[-1]) or RA.tipo_fonte(tipi),
                        "sede": ", ".join(p for p in (luogo, citta) if p), "ingresso": "gratuito" if re.search(r"gratuit|gratis|ingresso libero", prezzo) else ""})
        inizio += 25
        if not voci or inizio >= int((d.get("items_total") if isinstance(d, dict) else 0) or 0): break
    return out


def righe_di(h):
    """Il testo di una pagina riga per riga (una riga per blocco HTML), senza righe vuote."""
    h = re.sub(r"(?s)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>", " ", h or "")
    h = re.sub(r"(?i)<br\s*/?>|</(?:p|div|h[1-6]|li|span|a|td|tr|strong|em|b)>", "\n", h)
    return [x for x in (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r))).strip() for r in h.split("\n")) if x]


def m_righe(c, pagine=None):
    """14/12/2026 (Teramo, ultime province spente): pagine di stagione scritte a righe, senza dati strutturati:
    «Titolo / Interpreti / martedì 19 gennaio 2027 ore 20:30 / Luogo» (primoriccitelli.it). Si cerca ogni riga con la data
    completa; il titolo è «prima» righe sopra (2), gli interpreti la riga sopra se «prima» è 2, il luogo la riga sotto.
    pagine: dizionario {indirizzo: html} per le prove senza rete."""
    u = c["url"]
    if pagine is not None: h = pagine.get(u, "")
    else:
        if not permesso(u): return []
        _, h = get(u)
    r = righe_di(h); out = []
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    prima = int(c.get("prima", 2))
    for i, x in enumerate(r):
        m = re.fullmatch(r"(?i)(?:luned[iì]|marted[iì]|mercoled[iì]|gioved[iì]|venerd[iì]|sabato|domenica)\s+(\d{1,2})\s+(%s)\s+(\d{4})(?:\s*(?:ore|alle)\s*(\d{1,2})[:.](\d{2}))?" % "|".join(mesi), x)
        if not m or i < prima: continue
        try: g = datetime.date(int(m.group(3)), mesi.index(m.group(2).lower()) + 1, int(m.group(1)))
        except ValueError: continue
        ora = f"{int(m.group(4)):02d}:{m.group(5)}" if m.group(4) else ""
        tit = r[i - prima]; artisti = r[i - 1] if prima == 2 else ""
        sede = r[i + 1] if i + 1 < len(r) else ""
        out.append({"titolo": tit + (f" – {artisti}" if artisti else ""), "data": g.isoformat(), "fino": g.isoformat(), "ora": ora,
                    "fonte": u, "biglietti": "", "descrizione": "", "categorie": "", "sede": sede})
    return out


def m_nazionale(c, file=None):
    """24/12/2026: una biglietteria o agenda NAZIONALE (oooh.events…) letta una volta sola per giro da
    scripts/agende_nazionali.py (dati/agende_nazionali.json): ogni provincia prende gli eventi dal file, e chi legge tiene
    solo quelli coi comuni della provincia (comune_obbligatorio). Se il file di oggi o di ieri non c'è (un altro flusso, la
    prova dei lettori) la fonte si legge direttamente, col metodo scritto in «leggi_come»: così non resta mai muta."""
    file = file or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "agende_nazionali.json")
    try:
        d = json.load(open(file, encoding="utf-8"))
        fresco = str(d.get("_letto") or "") >= (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        ev = (d.get("fonti") or {}).get(c["nome"]) if fresco else None
    except (OSError, ValueError):
        ev = None   # muto: senza il file del giro si legge la fonte qui sotto
    # 31/12/2026: le agende che aprono centinaia di schede (FAItango) si leggono SOLO nel passo comune: 107 province che le
    # rileggono da sole sarebbero decine di migliaia di richieste allo stesso sito. Quel giorno restano le serate già in guida.
    if ev is None and c.get("solo_nel_giro"): return []
    if ev is None: ev = METODI[c.get("leggi_come") or "jsonld"](c)
    return [dict(e) for e in ev]


def _serate(nome):
    """31/12/2026: lettori delle agende nazionali di serate e balli (scripts/agende_serate.py), caricati solo se servono."""
    def leggi_agenda(c):
        import agende_serate as AS
        return AS.METODI[nome](c)
    return leggi_agenda


METODI = {**{n: _serate(n) for n in ("rivieradisco", "faitango", "ticketnation", "mailticket", "ciaotickets", "iticket")}, "comune": m_comune, "plone": m_plone, "opencity": m_opencity, "tribe": m_tribe, "ics": m_ics, "jsonld": m_jsonld, "elenco": m_elenco, "ics_pagine": m_ics_pagine, "sardegna_turismo": m_sardegna_turismo, "citynews": m_citynews, "atcl": m_atcl, "ertfvg": m_ertfvg, "righe": m_righe, "nazionale": m_nazionale, "circuito": m_circuito, "modello": m_modello}


def leggi(c):
    """Eventi futuri (entro 12 mesi) di un locale, con titoli puliti; deduplicati per data+titolo."""
    sito = urllib.parse.urlparse(c["url"] if isinstance(c["url"], str) else c["url"][0]).netloc
    try: grezzi = METODI[c["metodo"]](c)
    except Exception as ex:
        return [], f"errore: {ex}"[:120]
    visti, out = set(), []
    for e in grezzi:
        if e.get("data") and e.get("fonte") and (e.get("fino") or e["data"]) < OGGI: c.setdefault("_passati", []).append((e["fonte"], e.get("fino") or e["data"]))
        if not e.get("data") or e["data"] > LIMITE or (e.get("fino") or e["data"]) < OGGI: continue
        if c.get("escludi") and re.search(c["escludi"], e["titolo"] + " " + e.get("categorie", ""), re.I): continue
        if c.get("solo") and not re.search(c["solo"], e["titolo"] + " " + e.get("categorie", ""), re.I): continue
        # 27/12/2026: un organizzatore con più teatri scrive la sala nell'indirizzo della pagina (zedlive.com: «teatro-clerici-bs-…»):
        # undici spettacoli di Brescia erano finiti al Geox di Padova
        if c.get("solo_pagina") and not re.search(c["solo_pagina"], e.get("fonte") or "", re.I): continue
        if c.get("sede") and e.get("sede") and not re.search(c["sede"], e["sede"], re.I): continue      # evento del locale ma in un'altra sede
        if c.get("sede") and re.search(r"(?i)\b(al|a|presso)\s+(planetario|villa|casa|museo|palazzo|chiesa|basilica)\b", e["titolo"]): continue
        if c.get("citta") and fuori_regione_tacco(e.get("fonte") or "", c["citta"]): continue   # 8/12: dintorni di un'altra regione
        citta_barra = ""
        if c.get("titolo_dopo_barra") and " | " in e["titolo"]:   # 7/12/2026 Il Tacco di Bacco: «Piacenza | Vincenzo Schettini - …»
            citta_barra = e["titolo"].split(" | ", 1)[0].strip()
            e = dict(e, titolo=e["titolo"].split(" | ", 1)[1])
        tit, esaurito = pulisci_titolo(e["titolo"], sito)
        if not tit or len(tit) < 2: continue
        st = (e.get("stato") or "").lower()
        if "cancel" in st or re.search(r"(?i)^\W*(annullat|cancellat)[oaie]\b|\b(annullat|cancellat)[oaie]\W*$", e["titolo"].strip()):
            c.setdefault("_annullati", []).append((e.get("fonte") or "", e["data"]))   # 25/12/2026: chi è già in guida si toglie (eventi_auto.riconcilia)
        if "cancel" in st or "postpon" in st or "reschedul" in st or re.search(r"(?i)\bannullat", e["titolo"]): continue   # 16/12/2026: anche rinviati (schema.org EventPostponed)
        if "soldout" in st.replace(" ", "") or "sold out" in st: esaurito = True
        # 26/12/2026: un circuito porta lo stesso titolo in due comuni la stessa sera, o la stessa recita alle 16 e alle 21
        k = (e["data"], tit.lower()) + ((e.get("sede") or "",) if c["metodo"] == "circuito" else ())
        if k in visti: continue
        visti.add(k)
        d = re.sub(r"\s+", " ", e.get("descrizione") or "").strip()
        # 8/12/2026 (Teatro Massimo: pagine della stagione passata lette con l'anno nuovo): se il testo cita solo anni
        # precedenti a quello dell'evento la pagina è vecchia; e un titolo «Cancellato», «Posticipato» non è uno spettacolo
        if data_vecchia(d, e["data"]): continue
        if re.match(r"(?i)(cancellat|annullat|posticipat|rinviat)[oa]?\b", e["titolo"].strip()): continue
        if d and altra_data(d, e["data"], e.get("fino", "")): d = ""
        if d and c.get("citta") and testo_di_altro_posto(d, c["citta"]):
            d = ""   # 9/12/2026 (Cagliari, Ale e Franz al Teatro Massimo col testo del Teatro Cavour di Imperia): niente testo
        frase = re.split(r"(?<=[.!?])\s", d)[0] if d else ""
        frase = " ".join(frase.split()[:25]).rstrip(",;:") if 25 <= len(frase) else ""
        luogo, com = (None, None)
        if c.get("luogo_da_evento") and not e.get("sede"): continue
        if c.get("luogo_da_evento") and e.get("sede"):   # 7/12/2026: agende con eventi in luoghi diversi (vivipiacenza.it)
            e["sede"] = senza_entita(e["sede"])   # 12/12/2026: Balarm e Mentelocale scrivono «Teatro&amp;#x20;Pirandello»
            if c.get("solo_comune"):   # 22/12/2026 (Visit Lazio: il luogo scritto è «Corchiano (VT)»): vale il comune
                e = dict(e, solo_comune=True, sede=e["sede"].split(",")[0].strip())
            if e.get("solo_comune"):   # 13/12/2026 (Sardegna Turismo): la fonte scrive solo il comune; deve essere della provincia
                com = comune_perimetro(e["sede"], c["citta"]) if c.get("citta") else e["sede"]
                if not com: continue
                luogo = com
            else:
                luogo, com = luogo_comune(e["sede"], c)
            if not luogo or com == "FUORI": continue   # senza il nome del luogo, o in un'altra provincia: si salta
            if not com and c.get("citta"):
                # 8/12/2026: il Tacco mette nella pagina di una città anche i dintorni di altre regioni (Rovigo per Ferrara,
                # Viadana per Parma, Pesaro e San Marino per Rimini): il comune davanti alla barra deve essere della provincia
                if citta_barra:
                    com = comune_perimetro(citta_barra, c["citta"])
                    if not com: continue
                else: com = comune_perimetro(e["sede"].split(",")[-1], c["citta"]) or None
                # 24/12/2026: la fonte non scrive il comune e il luogo sta in un'altra provincia (dati/luoghi_di_casa.json,
                # scritto da scripts/unisci_auto.py: il Teatro Corso di Mestre non è a Treviso)
                if not com and casa_del_luogo(luogo) not in ("", c["citta"]): continue
            # 10/12/2026 (AllEvents: serate di Pittsburgh e di Firenze finite a Venezia e a Siena): per le agende di tutta
            # Italia o del mondo il comune deve essere scritto e della provincia, mai preso per buono il capoluogo
            if c.get("comune_obbligatorio") and not com: continue
        elif c.get("sedi"):   # 23/11/2026: siti con più sale (TCBO, ERT): la sala si legge dalla pagina dell'evento
            import regole_auto as RA
            luogo, com = RA.sala_da_testo(e.get("testo_sala") or e.get("sede") or "", c["sedi"], None)
        if c.get("titolo_taglia"):   # 12/12/2026 (Mentelocale: «Le serve, spettacolo con Fioretta Mari, …»): via la coda
            tit = re.sub(c["titolo_taglia"], "", tit).strip(" ,:;–-") or tit
        if not frase and c.get("dai_fatti") and (luogo or c.get("nome")):
            # 12/12/2026 (ViviBO non scrive descrizioni): una frase dai soli fatti della serata, mai inventata
            import datetime as _dt
            try:
                g = _dt.date.fromisoformat(str(e["data"])[:10])
                gg = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"][g.weekday()]
                mm = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"][g.month - 1]
                ora = e.get("ora") or ""
                _l, _c = luogo or c.get("nome"), com or c.get("comune") or ""   # un locale solo: il suo nome e comune
                frase = f"«{tit}», serata {al_luogo(_l)}{' (' + _c + ')' if _c else ''}, {gg} {g.day} {mm}" + (f" dalle {ora}" if re.match(r"\d{1,2}[:.]\d{2}$", ora) else "") + f". {c.get('dai_fatti')}"
            except Exception:
                pass
        out.append({"certa": e.get("certa", True), "giorni": e.get("giorni") or [], "luogo": luogo, "comune": com, "titolo": tit, "data": e["data"], "fino": max(e.get("fino") or e["data"], e["data"]), "ora": e.get("ora") or "",
                    "fonte": e.get("fonte") or "", "biglietti": e.get("biglietti") or "", "esaurito": esaurito,
                    "descrizione": frase, "categorie": e.get("categorie", ""), "artisti": e.get("artisti") or nomi_xceed((e.get("meta") or "") + " " + d)[1],
                    "stile": nomi_xceed((e.get("meta") or "") + " " + d)[0], "genere": e.get("genere", ""), "tipo_genere": e.get("tipo_genere", ""),
                    # 22/12/2026: il tipo scritto dalla fonte (regole_auto.tipo_fonte) e l'ingresso, per le agende pubbliche
                    **({"chi": e.get("chi") or "", "genere_certo": e.get("genere_certo")} if c["metodo"] in ("circuito", "modello", "ertfvg") else {}), **({"tipo_fonte": e["tipo_fonte"]} if e.get("tipo_fonte") else {}), **({"ingresso": e["ingresso"]} if e.get("ingresso") else {})})
    out.sort(key=lambda e: (e["titolo"].lower(), e["comune"] or "", e["data"]))
    unite = []
    for e in out:
        u = unite[-1] if unite else None
        # 26/12/2026: due comuni diversi non sono repliche («Basta poco» a Carbonia il 15 e a San Gavino il 17)
        if u and u["titolo"].lower() == e["titolo"].lower() and (not u["comune"] or not e["comune"] or u["comune"] == e["comune"]) and e["data"] <= (datetime.date.fromisoformat(u["fino"]) + datetime.timedelta(days=3)).isoformat():
            u["fino"] = max(u["fino"], e["fino"]); u["repliche"] = u.get("repliche", 1) + 1
            if not u["biglietti"]: u["biglietti"] = e["biglietti"]
            continue
        unite.append(dict(e))
    unite = [e for e in unite if not GENERICI.match(e["titolo"])]
    if c["metodo"] == "elenco": unite = data_del_sito(unite)
    link_del_modello(unite)
    unite.sort(key=lambda e: (e["data"], e["ora"]))
    return unite, "ok"


def al_luogo(l):
    """31/12/2026: «al Circolo Alma», «alla Sala Polivalente», «all'Associazione…», «allo Storya Club» (prima sempre «al»)."""
    p = (l or "").split(" ")[0].lower()
    if p[:1] in tuple("aeiouàèéìòù"): return "all'" + l
    if p in ("sala", "villa", "casa", "palestra", "discoteca", "fondazione", "cascina", "scuola", "taverna", "pista", "trattoria", "locanda", "casetta", "piscina", "birreria", "cantina", "bocciofila", "polisportiva", "palazzina"): return "alla " + l
    return ("allo " if re.match(r"z|s[bcdfgklmnpqrtvz]|ps|gn", p) else "al ") + l


def data_del_sito(eventi, minimo=3):
    """26/12/2026 (Ponchielli e Garibaldi di Figline: cinque spettacoli tutti il 2 gennaio alle 17): se tre o più titoli DIVERSI
    dello stesso luogo hanno la stessa data e la stessa ora prima delle 22, quella è la data del «prossimo spettacolo» scritta
    in ogni pagina del sito, non quella dello spettacolo. Meglio nessuna data che una sbagliata: si scartano tutti."""
    gruppi = {}
    for e in eventi:
        if e.get("ora") and re.match(r"(?:0[6-9]|1\d|2[01])[:.]", e["ora"]):
            gruppi.setdefault((e["data"], e["ora"], e.get("luogo") or "", e.get("comune") or ""), set()).add(e["titolo"].lower().strip())
    falsi = {k for k, v in gruppi.items() if len(v) >= minimo}
    return [e for e in eventi if (e["data"], e.get("ora"), e.get("luogo") or "", e.get("comune") or "") not in falsi]


def link_del_modello(eventi, minimo=3):
    """22/12/2026 (verifica dei link: Ravenna Teatro, 11 spettacoli con lo stesso link Eventbrite di uno spettacolo di aprile):
    lo stesso link dei biglietti su tre o più spettacoli DIVERSI dello stesso sito non è il link dello spettacolo, è un
    link fisso della pagina (un abbonamento, una promozione). Si toglie subito, senza aspettare il controllo della domenica.
    Le biglietterie generali del teatro («/biglietti», «shop.») restano: le riconosce già regole_auto.tipo_link_biglietti."""
    titoli = {}
    for e in eventi:
        if e.get("biglietti"): titoli.setdefault(e["biglietti"], set()).add(e["titolo"].lower())
    fissi = {b for b, t in titoli.items() if len(t) >= minimo and not re.search(r"/venue/|/biglietti/?$|/biglietteria/?$|shop\.|/tickets?/?$", b)}
    for e in eventi:
        if e.get("biglietti") in fissi: e["biglietti"] = ""
    return len(fissi)


_PERIM = {}
def comuni_di(sigla):
    """Comuni del perimetro. 8/12/2026: Bologna e Milano non stanno in citta_cfg.CITTA (zone in scripts/aggiorna.py): prima
    tutto il Tacco di Bologna finiva «fuori provincia» perché «bologna» risultava comune di un'altra città."""
    if sigla in _PERIM: return _PERIM[sigla]
    try: v = list(_CC.comuni(sigla))
    except Exception:
        v = []
        if sigla in ("bo", "mi"):
            import ast
            src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aggiorna.py"), encoding="utf-8").read()
            nome = "ZONE" if sigla == "bo" else "ZONE_MI"
            m = re.search(r"^%s = (\{.*?\n\})" % nome, src, re.S | re.M)
            if m: v = [x for cs in ast.literal_eval(m.group(1)).values() for x in cs]
    _PERIM[sigla] = v
    return v


# 8/12/2026: regione di ogni provincia, come la scrive il Tacco di Bacco nell'indirizzo dell'evento (iltaccodibacco.it/<regione>/eventi/…)
REGIONE_TACCO = {p: r for r, ps in {   # 27/12/2026: tutte le province (mancavano 88: due feste di Gambarie finite a Messina)
    "emiliaromagna": "bo ra fe mo fc rn pr re pc",
    "lombardia": "mi mn va co bs bg cr lo pv lc so mb",
    "toscana": "fi pi li si ar pt po lu gr ms",
    "piemonte": "to al at bi vb cn no vc",
    "lazio": "rm vt fr lt ri",
    "veneto": "vr ve pd tv vi ro bl",
    "campania": "na bn av ce sa",
    "puglia": "ba le br fg bt ta",
    "liguria": "ge im sp sv",
    "sicilia": "pa ag cl en ct rg sr tp me",
    "sardegna": "ca ss nu or su",
    "trentino": "bz tn",
    "friuliveneziagiulia": "ts pn ud go",
    "umbria": "pg tr",
    "basilicata": "mt pz",
    "molise": "cb is",
    "calabria": "rc cs kr cz vv",
    "abruzzo": "ch aq pe te",
    "marche": "pu an mc ap fm",
    "valdaosta": "ao",
}.items() for p in ps.split()}


def fuori_regione_tacco(url, sigla):
    m = re.search(r"iltaccodibacco\.it/([a-z]+)/eventi/", url or "")
    return bool(m and sigla in REGIONE_TACCO and m.group(1) != REGIONE_TACCO[sigla])


def comune_perimetro(nome, sigla):
    """Il comune del perimetro della provincia per un nome di città (anche frazione nota, alias in citta_cfg); "" se fuori."""
    k = re.sub(r"^\d{5}\s*|\s*\(\w\w\)$", "", (nome or "")).strip().lower()
    if not k: return ""
    cs = {x.lower(): x for x in comuni_di(sigla)}
    if k in cs: return cs[k]
    al = (getattr(_CC, "CITTA", {}).get(sigla) or {}).get("alias") or {}
    return al.get(k, "")


_CASA = {}


def casa_del_luogo(luogo, file=None):
    """La sigla della provincia in cui sta un luogo che le agende regionali scrivono senza comune, o "" se non si sa."""
    if file or not _CASA:
        try: d = json.load(open(file or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "luoghi_di_casa.json"), encoding="utf-8")).get("luoghi") or {}
        except (OSError, ValueError): d = {}   # muto: senza memoria nessun luogo è escluso
        if file: return d.get(_chiave_luogo(luogo), "")
        _CASA.update(d); _CASA.setdefault("", "")
    return _CASA.get(_chiave_luogo(luogo), "")


def _chiave_luogo(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(ch for ch in s if not unicodedata.combining(ch))).strip()


def testo_di_altro_posto(d, sigla):
    """Vero se la descrizione parla di un teatro, una stagione o un festival di un comune fuori provincia
    («La Stagione del Teatro Cavour di Imperia…» per uno spettacolo a Cagliari): la fonte ha incollato il testo di un'altra data."""
    nostri = {x.lower() for x in comuni_di(sigla)}
    for m in re.finditer(r"(?i)\b(?:teatro|stagione|festival|rassegna|auditorium|palazzetto|cartellone)\b[^.]{0,60}?\b(?:di|a)\s+([A-ZÀ-Ý][\w'’-]+(?:\s[A-ZÀ-Ý][\w'’-]+)?)", d):
        nome = m.group(1).strip().lower()
        if nome in comuni_italia() and nome not in nostri:
            return True
    return False


_ITALIA = []


def comuni_italia():
    """Tutti i comuni italiani (dati/comuni_italia.json, elenco ISTAT), in minuscolo."""
    if not _ITALIA:
        try:
            p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "comuni_italia.json")
            _ITALIA.append({k.lower() for k in json.load(open(p, encoding="utf-8"))["comuni"]})
        except Exception:
            _ITALIA.append(set())
    return _ITALIA[0]


def luogo_comune(sede, c):
    """«Teatro Politeama, Via Manfredi 41, Piacenza» → («Teatro Politeama», «Piacenza»); il comune solo se è della provincia."""
    parti = [x.strip() for x in re.split(r"\s*[,·|]\s*|\s+[-–]\s+", sede) if x.strip()]
    if not parti: return None, None
    luogo = parti[0]
    com = None
    comuni = {x.lower(): x for x in comuni_di(c["citta"])} if c.get("citta") else {}
    for x in reversed(parti):
        k = re.sub(r"^\d{5}\s*|\s*\(\w\w\)$", "", x).strip().lower()
        if k in comuni: com = comuni[k]; break
    if not com and c.get("citta"):   # 9/12/2026: frazione nota (Montale, Valverde, Montecchio) prima del controllo «fuori»
        for x in reversed(parti[1:]):
            com = comune_perimetro(x, c["citta"]) or None
            if com: break
    if not com:   # 7/12/2026: un comune di un'altra provincia (Ravenna nella pagina di Cesena del Tacco di Bacco) → fuori
        altri = set()
        for k in list(getattr(_CC, "CITTA", {})) + ["bo", "mi"]:
            if k != c.get("citta"): altri |= {x.lower() for x in comuni_di(k)}
        altri |= comuni_italia()   # 9/12/2026: anche le province non nostre (Treviso nella pagina Veneto del Tacco di Bacco)
        altri -= set(comuni)
        if any(re.sub(r"^\d{5}\s*|\s*\(\w\w\)$", "", x).strip().lower() in altri for x in parti[1:] or parti):
            return None, "FUORI"
    if re.match(r"(?i)(via|viale|piazza|piazzale|corso|largo|strada|vicolo)\b", luogo) or luogo.lower() in comuni:
        luogo = None   # senza nome del luogo: resta il nome della fonte
    return luogo, com


def leggi_tutti(conf, lavori=8):
    """7/12/2026 (Stefano: «più veloce, ma senza perdere in qualità»): legge i siti di più luoghi INSIEME (fino a 8 alla volta).
    Ogni sito resta letto con le sue pause e il suo robots.txt; si sovrappongono solo siti diversi. Stesso ordine di conf."""
    import concurrent.futures as cf
    def uno(c):
        t0 = time.time()
        try: ev, esito = leggi(c)
        except Exception as ex: ev, esito = [], f"errore: {str(ex)[:80]}"
        return ev, esito, time.time() - t0
    with cf.ThreadPoolExecutor(max_workers=lavori) as ex:
        return list(ex.map(uno, conf))


def config(citta, tutte=False):
    """Fonti della città. 8/12/2026: salta quelle in dati/fonti_in_pausa.json (0 eventi negli ultimi 3 giri, vedi
    scripts/resa_fonti.py), tranne nella prima settimana del mese, con TUTTE_LE_FONTI=1 o tutte=True (prove)."""
    r = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(r, "dati", "locali_sito.json")
    conf = json.load(open(p)).get(citta, []) if os.path.exists(p) else []
    conf = [c for c in conf if not c.get("ferma")]   # 25/12/2026: portale o sito di un altro luogo, il perché è in «ferma»
    if tutte or os.environ.get("TUTTE_LE_FONTI") == "1": return conf
    try:   # 22/12/2026: una fonte smentita dalla biglietteria (date sbagliate) resta ferma finché non è sistemata
        import verifica_link as _VL
        _dec = _VL.carica()
        conf = [c for c in conf if not _VL.in_quarantena(c.get("url"), citta, _dec)]
    except ImportError: pass   # muto: senza il modulo la quarantena non c'è
    # 30/12/2026: col giro di ogni giorno la rilettura di tutte resta due volte (lunedì e giovedì), come prima, non sette
    if datetime.date.today().day <= 7 and datetime.date.today().weekday() in (0, 3): return conf
    try: pausa = set(json.load(open(os.path.join(r, "dati", "fonti_in_pausa.json"))).get(citta, []))
    except Exception: pausa = set()
    # 26/12/2026: il Teatro Sette, passato da «elenco» a «modello» con lo stesso nome, restava in pausa coi vecchi zeri e non si leggeva
    return [c for c in conf if c["nome"] not in pausa or c.get("metodo") in ("circuito", "atcl", "ertfvg", "modello")]


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--prova":
        citta = sys.argv[2]; solo = sys.argv[3].lower() if len(sys.argv) > 3 else ""
        rad = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        f = os.path.join(rad, _CC.file_di(citta, "eventi.js"))
        s = open(f).read(); G = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
        conf = [c for c in config(citta, tutte=True) if not solo or solo in c["nome"].lower()]
        for c, (ev, esito, dt) in zip(conf, leggi_tutti(conf)):
            t0 = time.time() - dt
            nostri = [e for e in G if e["luogo"] == c["nome"] and (e.get("fino") or e["data"]) >= OGGI]
            print(f"\n== {c['nome']} [{c['metodo']}] sito {len(ev)} · guida {len(nostri)} · {esito} · {time.time()-t0:.0f}s · {c.get('url_trovato') or c['url']}")
            # 22/12/2026: per le agende (luogo scritto nell'evento, tipo scritto dalla fonte) si vedono anche luogo, comune e tipo, e più righe
            agenda = c.get("luogo_da_evento") or c.get("tipi")
            if agenda:
                import collections
                print("    tipi:", dict(collections.Counter(e.get("tipo_fonte") or "(non scritto)" for e in ev)))
            for e in ev[:14 if agenda else 6]:
                print("   ", e["data"], e["ora"] or "--:--", e["titolo"][:55], "|", (e["biglietti"] or "-")[:50],
                      *(["|", (e.get("luogo") or "?")[:32], "·", e.get("comune") or "?", "·", e.get("tipo_fonte") or "-"] if agenda else []))
