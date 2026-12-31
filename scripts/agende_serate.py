"""Agende e biglietterie NAZIONALI di serate, club, concerti nei locali e balli (31/12/2026, Stefano: «usa l'orchestra
potenziato per cercare e consolidare le fonti, soprattutto dove ne abbiamo meno… quanti più eventi, club, spettacoli
possibile… aggiornato in modo efficace, veloce e gratuito»).

Il 31/12 59 province su 107 non avevano una sola serata nei 30 giorni dopo: technoairlines e Xceed coprono le città grandi.
Queste fonti sono una pagina (o poche) per tutta Italia: si leggono UNA volta per giro (scripts/agende_nazionali.py) e ogni
provincia tiene i suoi comuni (lettore «nazionale»). Sono lettori di scripts/locali_sito.py, tabella METODI:
  - rivieradisco: rivieradisco.it, 350 serate in 190 locali; il comune sta nella scheda della serata («Discoteche Udine»):
    si apre una scheda per LOCALE nuovo e lo si ricorda (dati/locali_nazionali.json e la memoria del giro);
  - faitango: agenda di FAItango (milonghe e feste di tango, 30 giorni); locale, via e ora dalla scheda dell'evento;
  - ticketnation, mailticket: biglietterie; comune e ora nell'elenco, per Mailticket il locale nella scheda;
  - ciaotickets, iticket: biglietterie forti al Centro-Sud, concerti, teatro e discoteche.
Robots.txt rispettato, una pagina ogni 1,5 secondi per sito, schede già lette dalla memoria: un evento senza locale o senza
comune certo resta fuori e si conta nel registro. Fonti provate
e scartate, col perché: dati/catalogo_fonti.json, voce «scartate». Prova: scripts/prova_agende_serate.py (senza rete)."""
import collections, datetime, html, json, os, re, sys, urllib.parse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
LUOGHI = os.path.join(R, "dati", "locali_nazionali.json")
CLUB, MUSICA = ("Serate e club", "Serata"), ("Pop e altra musica", "Pop")
# un concerto in un club è uno spettacolo (regola del 7/12: si giudica la serata, non il locale)
CONCERTO = re.compile(r"(?i)\blive\b(?! set)|\btour\b|in concerto|\bconcerto\b|\bunplugged\b|dal vivo|tribute|\bband\b")
BALLO = re.compile(r"(?i)dj[ -]?set|\bdj\b|discotec|\bparty\b|dance|hip ?hop|reggaeton|techno|house|revival|commerciale|serata|festa|\bballo\b|\bafro\b|\bnotte\b|resident|capodanno|new year|\bnye\b|night")
MESI3 = {m: i + 1 for i, m in enumerate("gen feb mar apr mag giu lug ago set ott nov dic".split())}


def _LS():
    import locali_sito as LS
    return LS


UNITI = {}
def _carica_uniti():
    try: return json.load(open(os.path.join(R, "dati", "luoghi_uniti.json"), encoding="utf-8"))["comuni"]
    except (OSError, ValueError, KeyError): return {}   # muto: senza l'elenco restano i nomi della fonte


def evento(titolo, data, sede, fonte, ora="", biglietti="", descrizione="", genere=None, artisti=()):
    """Una serata finisce il giorno in cui comincia: la fine «domattina alle 5» della biglietteria non è un secondo giorno."""
    luogo, *resto = sede.split(", ")
    if len(luogo) > 5 and luogo.isupper(): sede = ", ".join([_LS().senza_maiuscolo(luogo)] + resto)   # «TEATRO DEI MARSI»
    # lo stesso locale ha un nome solo già adesso, prima del confronto coi doppioni («Fabrique Milano» = «Fabrique»)
    if not UNITI: UNITI.update({"_": 1, **_carica_uniti()})
    nome, *resto = sede.split(", ")
    if resto: sede = ", ".join([UNITI.get(resto[-1], {}).get(nome, nome)] + resto)
    # «2027 – NEW YEAR | VISION CLUB» al Vision Club, «… | PRIMO SPETTACOLO»: il locale e il turno non sono nel titolo
    titolo = re.sub(r"(?i)\s*\|\s*(?:%s|(?:primo|secondo) spettacolo)\s*$" % re.escape(luogo.strip()), "", titolo)
    e = {"titolo": html.unescape(re.sub(r"\s+", " ", titolo)).strip(" |–-"), "data": data, "fino": data, "ora": ora, "fonte": fonte, "biglietti": biglietti,
         "descrizione": descrizione, "stato": "", "sede": html.unescape(re.sub(r"\s+", " ", sede)).strip(" ,"), "artisti": list(artisti)}
    if genere: e["genere"], e["tipo_genere"] = genere
    return e


NON_SERATA = re.compile(r"(?i)\bincontro\b|conferenza|presentazione|\bcalcio\b|\bmostra\b|\bfiera\b|commedia|dialettal|runway|sfilata|spettacolo teatrale|abbonament")
CLUB_NOME = re.compile(r"(?i)\bclub|disco|dancing|\blive\b|magazzini generali|fabrique|tenax|cocoric|rock planet|\bhall\b")


def genere_serata(testo, locale=""):
    """Club se è una serata da ballare; un concerto in un club è musica; per il resto decide la regola di tutti
    (regole_auto.genere_evento), che in un'agenda mista lascia fuori ciò che non si riconosce."""
    testo = testo or ""
    if NON_SERATA.search(testo): return None
    if CONCERTO.search(testo) and not re.search(r"(?i)dj[ -]?set|\bdj\b", testo): return MUSICA if CLUB_NOME.search(locale) else None
    return CLUB if BALLO.search(testo) else MUSICA if CLUB_NOME.search(locale) else None


COMUNI = {}
def comune_vero(n):
    """Il nome scritto come nell'elenco ISTAT («TORINO», «Cortina D'Ampezzo» → «Torino», «Cortina d'Ampezzo»)."""
    if not COMUNI: COMUNI.update({k.lower(): k for k in json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]})
    n = re.sub(r"\s+", " ", n or "").strip(); n = ALIAS.get(n.lower(), n)
    return COMUNI.get(n.lower().replace("’", "'"), "")


# ---------- comune dei locali: imparato una volta, ricordato ----------
def _ricordo():
    d = os.environ.get("ACH_RICORDO")
    return os.path.join(d, "locali_nazionali.json") if d else ""


def luoghi_noti():
    out = {}
    for p in (LUOGHI, _ricordo()):
        try: out.update(json.load(open(p, encoding="utf-8"))["locali"])
        except (OSError, ValueError, KeyError): pass   # muto: al primo giro il file non c'è, si impara dalle schede
    return out


def scrivi_luoghi(d, dove=None):
    p = dove or _ricordo()
    if not p: return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({"_nota": "Comune dei locali letti dalle agende nazionali (scripts/agende_serate.py): «locale in minuscolo» → comune; "
                        "vuoto = la scheda non lo dice. Si può correggere a mano.", "locali": dict(sorted(d.items()))},
              open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


ALIAS = {"m. marittima": "Cervia", "milano marittima": "Cervia", "marina di ravenna": "Ravenna", "lido di jesolo": "Jesolo", "jesolo lido": "Jesolo", "pinarella di cervia": "Cervia", "reggio emilia": "Reggio nell'Emilia"}


def comune_da_etichette(h):
    """«Discoteche Udine» fra le etichette della scheda (non nel menu, che elenca le città della riviera) → «Udine»."""
    for t in re.findall(r'rel="tag">\s*([^<]+?)\s*</a>', h):
        m = re.match(r"(?i)discotec(?:he|a)\s+(?:(?:a|ad|di|in)\s+)?(.+)$", html.unescape(t))
        if not m: continue
        n = comune_vero(m.group(1))
        if n: return n
    return ""


def rivieradisco(c):
    LS = _LS(); u = c["url"]
    if not LS.permesso(u): return []
    _, h = LS.get(u, int(c.get("peso") or 3_000_000))
    noti, out, aperte, senza = luoghi_noti(), [], 0, collections.Counter()
    for e in LS.jsonld(h):
        d, ora = LS.data_iso(e["inizio"]); locale = re.sub(r"\s+", " ", html.unescape(e.get("sede") or "")).strip(" .®")
        if not d or d < LS.OGGI or not locale: continue
        k = locale.lower(); scheda = e.get("biglietti") or e.get("url") or ""
        if k not in noti and scheda and aperte < int(c.get("max", 250)) and LS.permesso(scheda):
            aperte += 1; _, p = LS.pagina_evento(scheda)
            if p: noti[k] = comune_da_etichette(p)
        com = noti.get(k) or ""
        if not com: senza[locale] += 1; continue
        t = re.sub(r"\s*\|\s*[^|]+$", "", e["titolo"])   # «Arya di San Silvestro | ARYA CLUB»: il locale non è nel titolo
        out.append(evento(t, d, f"{locale}, {com}", scheda or u, ora, scheda, e["descrizione"][:300], genere_serata(t + " " + e["descrizione"], locale)))
    scrivi_luoghi(noti)
    print(f"   rivieradisco: {len(out)} serate, {aperte} locali cercati, senza comune {sum(senza.values())}: " + ", ".join(list(senza)[:25]), flush=True)
    return out


# ---------- FAItango ----------
def elenco_faitango(h):
    """[(tipo, indirizzo della scheda, titolo)] dell'agenda, una riga per evento."""
    out, visti = [], set()
    for b in re.split(r'<a name="evento-', h)[1:]:
        m = re.search(r'icon-event (\w+)', b); a = re.search(r'<a href="(https://www\.faitango\.it/scheda-evento-[^"?]+)[^"]*">\s*(.*?)\s*</a>', b, re.S)
        if m and a and a.group(1) not in visti: visti.add(a.group(1)); out.append((m.group(1), a.group(1), html.unescape(re.sub(r"<[^>]+>|\s+", " ", a.group(2))).strip()))
    return out


PROVINCE = {}
QUARTIERI = {("novoli", "fi"): "Firenze"}   # a Firenze Novoli è un quartiere, il comune omonimo è in provincia di Lecce


def comune_faitango(localita, provincia):
    """«Villorba», «Treviso» → Villorba; «Mestre», «Venezia» → Venezia (frazione nota); «Novoli», «Firenze» → Firenze, non il
    comune omonimo di un'altra provincia. Una località che non si riconosce resta fuori: mai il capoluogo per buono."""
    LS = _LS(); import citta_cfg as CC
    if not PROVINCE:
        PROVINCE.update({v[0].lower(): k for k, v in CC.TUTTE.items()})
        PROVINCE.update({"reggio nell'emilia": "re", "monza e della brianza": "mb", "forlì": "fc", "cesena": "fc", "pesaro": "pu", "urbino": "pu", "massa": "ms", "carrara": "ms", "monza": "mb", "bolzano/bozen": "bz", "aosta": "ao", "reggio di calabria": "rc"})
    s = PROVINCE.get(provincia.lower().strip())
    if not s: return ""
    c = comune_vero(localita)
    return QUARTIERI.get((localita.lower().strip(), s)) or (c if c and CC_sigla(c) == s else "") or comune_vero(LS.comune_perimetro(localita, s) or "")


def CC_sigla(comune):
    if "_s" not in COMUNI: COMUNI["_s"] = json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]
    return str(COMUNI["_s"].get(comune) or "").lower()


GENERICO = re.compile(r"(?i)(?:(?:asd|a\.s\.d\.?|ssd|aps|associazione|sportiva|dilettantistica|culturale|scuola|sala|di|da|del|ballo|danza|circolo|palestra|locale|centro|sociale|club|ristorante|bar|tango|argentino|vedi|locandina|privata|sede|tbd|tba|da definire)[\s.,]*)+")
_GG = r"(?:luned[iì]|marted[iì]|mercoled[iì]|gioved[iì]|venerd[iì]|sabato|domenica)"
_DATA_TIT = re.compile(r"(?i)\s*%s?\s*\d{1,2}°?\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)(?:\s+20\d\d)?\s*[·:,|–-]*\s*" % _GG)


def titolo_faitango(t, locale):
    """Via la data scritta nel titolo («Venerdì 1° gennaio 2027 · Primo Abrazo»); se non resta altro: «Milonga – Buena Onda»."""
    t = re.sub(r"\b(?:[A-Z] ){4,}[A-Z]\b", lambda m: m.group().replace(" ", "").capitalize(), t)   # «D O M E N I C A»
    t = _DATA_TIT.sub(" ", t).strip(" ·:,|–-.")
    if len(t) < 4 or re.fullmatch(r"(?i)(?:evento|serata|milonga|tango)", t): t = f"Milonga – {locale}"
    return t if re.search(r"(?i)tango|milong", t) else t + " – serata di tango"


def scheda_faitango(h):
    """Data, ora, locale, via e comune dalla scheda: «Localita: Via Roma 5, Villorba , Treviso» e «Locale: Circolo Alma»."""
    campo = lambda n: (lambda m: html.unescape(re.sub(r"\s+", " ", m.group(1))).strip(" ,.-") if m else "")(re.search(r"<b>\s*" + n + r"\s*:\s*</b>([^<]*)", h))
    d = re.search(r"(\d\d)/(\d\d)/(20\d\d)", campo("Data evento")); o = re.search(r"\d\d?:\d\d", campo("Ora evento")); locale = campo("Locale")
    parti = [x.strip() for x in campo("Localit[aà]").split(",") if x.strip()]
    if not d or len(locale) < 3 or len(parti) < 2: return None
    locale = locale.replace("*", "").strip()
    if GENERICO.fullmatch(locale): return None   # «Associazione Sportiva Dilettantistica», «Sala da ballo»: non dice dove si va
    com = comune_faitango(parti[-2] if len(parti) > 2 or not re.search(r"\d|(?i:\bvia\b|\bpiazza\b)", parti[-2]) else parti[-1], parti[-1])
    if not com: return None
    via = parti[0] if re.match(r"(?i)(via|viale|v\.le|piazza|piazzale|corso|largo|strada|vicolo|contrada|lungo)", parti[0]) else ""
    return f"{d.group(3)}-{d.group(2)}-{d.group(1)}", (o.group(0) if o else ""), ", ".join(x for x in (re.sub(r"\s*,\s*", " ", locale), via, com) if x)


def faitango(c):
    LS = _LS(); voci, out, saltati = [], [], 0
    for p in range(1, 1 + int(c.get("pagine", 6))):
        u = c["url"] + (f"?page={p}" if p > 1 else "")
        if not LS.permesso(u): return []
        _, h = LS.get(u, 3_000_000); nuove = [v for v in elenco_faitango(h) if v not in voci]
        if not nuove: break
        voci += nuove
    for tipo, u, titolo in [v for v in voci if v[0] in ("milonga", "festa")][:int(c.get("max", 700))]:
        _, h = LS.pagina_evento(u); s = scheda_faitango(h) if h else None
        if not s: saltati += 1; continue
        titolo = titolo_faitango(titolo, s[2].split(",")[0])
        out.append(evento(titolo, s[0], s[2], u, s[1], genere=CLUB))
    print(f"   faitango: {len(voci)} voci in agenda, {len(out)} serate col locale, {saltati} senza locale o comune", flush=True)
    return out


# ---------- biglietterie ----------
def elenco_ticketnation(h, base="https://www.ticketnation.it"):
    out, visti = [], set()
    for b in re.split(r'<div class="item item-autoload">|<div class="banner-slider-item">', h)[1:]:
        a = re.search(r'href="/([a-z0-9-]+)/([a-z0-9-]+\.\d+)"', b)
        lo = re.search(r'(?:item-location">|banner-slider-info-locale">)\s*(?:<svg.*?</svg>)?\s*(?:<span>)?\s*([^<]+?)\s*<', b, re.S)
        d = re.search(r"\b(\d\d) (Gen|Feb|Mar|Apr|Mag|Giu|Lug|Ago|Set|Ott|Nov|Dic) (20\d\d)", b)
        t = re.search(r'(?:item-buy-name">|banner-slider-info-nome">)\s*([^<]+?)\s*<', b, re.S); o = re.search(r"\b([012]\d:[0-5]\d)\b", re.sub(r"<svg.*?</svg>", "", b, flags=re.S))
        if not (a and lo and d and t) or a.group(2) in visti: continue
        visti.add(a.group(2))
        out.append({"citta": a.group(1), "url": f"{base}/{a.group(1)}/{a.group(2)}", "locale": html.unescape(lo.group(1)), "ora": o.group(1) if o else "",
                    "data": f"{d.group(3)}-{MESI3[d.group(2).lower()]:02d}-{d.group(1)}", "titolo": html.unescape(t.group(1)).rsplit(" | ", 1)[0]})
    return out


def ticketnation(c):
    LS = _LS(); com = {re.sub(r"[^a-z0-9]+", "-", LS_piano(x)).strip("-"): x for x in LS.comuni_italia()}; out, visti = [], set()
    for sez in c.get("sezioni") or ("discoteche", "concerti", "teatro", ""):
        for s in range(0, 200, 20 if sez else 15):
            u = c["url"].rstrip("/") + "/" + sez + (f"?start={s}" if s else "")
            if not LS.permesso(u): break
            _, h = LS.get(u, 2_000_000); nuovi = [v for v in elenco_ticketnation(h) if v["url"] not in visti]
            if not nuovi: break
            for v in nuovi:
                visti.add(v["url"])
                nome = com.get(v["citta"])
                if not nome or v["data"] < LS.OGGI or re.search(r"(?i)calcio|abbonament|fiera|mostra", v["titolo"]): continue
                if NON_SERATA.search(v["titolo"]) and sez != "teatro": continue
                g = ("Teatro", "Prosa") if sez == "teatro" else MUSICA if sez == "concerti" else CLUB if sez == "discoteche" and not CONCERTO.search(v["titolo"]) else genere_serata(v["titolo"], v["locale"])
                out.append(evento(v["titolo"], v["data"], f"{v['locale']}, {comune_vero(nome)}", v["url"], v["ora"], v["url"], genere=g))
    print(f"   ticketnation: {len(visti)} schede, {len(out)} con comune e data", flush=True)
    return out


def LS_piano(s):
    import unicodedata
    return "".join(x for x in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(x)).replace("'", "-")


def elenco_mailticket(h):
    """Ricerca («TITOLO<span>Ranica (BG)</span><span>sabato 02/01/2027 - 21:30») e prima pagina (giorno, mese, «Bologna - BO»)."""
    out = []
    for b in re.split(r'<li (?=[^>]*data-type=")', h)[1:]:
        t = re.search(r"<p>\s*([^<]+?)\s*<span>", b); co = re.search(r'data-place="([^"(]+?)\s*\((\w\w)\)"', b.split(">", 1)[0] + ">" if 'data-place' in b.split(">", 1)[0] else b)
        d = re.search(r"<span>\s*\w+[ì]?\s+(\d\d)/(\d\d)/(20\d\d)(?:\s*-\s*(\d\d:\d\d))?", b); a = re.search(r'href="(/evento/\d+/[^"]+)"', b); ty = re.search(r'data-type-label="([^"]+)"', "data-type=" + b)
        if t and co and d and a: out.append({"titolo": html.unescape(t.group(1)), "comune": html.unescape(co.group(1)), "data": f"{d.group(3)}-{d.group(2)}-{d.group(1)}", "ora": d.group(4) or "", "url": "https://www.mailticket.it" + a.group(1), "tipo": (ty.group(1) if ty else "").lower()})
    for b in re.split(r'<div (?=data-type="\w+"[^>]*class="eventStandardContainer")', h)[1:]:
        ty = re.match(r'data-type="(\w+)"', b); g = re.search(r'class="day">(\d+)</span>\s*<span class="month">(\w{3})</span>\s*<span class="year">(\d{4})', b)
        a = re.search(r'<a href="(/evento/\d+/[^"]+)" class="eventName">\s*([^<]+?)\s*</a>', b); co = re.search(r'class="eventLocation">\s*(.+?)\s*-\s*\w\w\s*</a>', b)
        if ty and g and a and co and g.group(2).lower() in MESI3:
            out.append({"titolo": html.unescape(a.group(2)), "comune": html.unescape(co.group(1)), "data": f"{g.group(3)}-{MESI3[g.group(2).lower()]:02d}-{int(g.group(1)):02d}", "ora": "", "url": "https://www.mailticket.it" + a.group(1), "tipo": ty.group(1).lower()})
    return out


def locale_mailticket(h, titolo=""):
    """«…le prevendite per TITOLO - Capodoglio Murazzi - giovedì 14/01/2027 - 21:00» → («Capodoglio Murazzi», «21:00»)."""
    m = re.search(r'name="description" content="[^"]*? per (.+?) - ([^"]+?) - \w+[ìi]?\s+\d\d/\d\d/20\d\d(?:\s*-\s*(\d\d:\d\d))?', h)
    if not m: return "", ""
    return re.split(r"\s*\|\s*", html.unescape(m.group(2)).split(" - ")[-1])[0].strip(), m.group(3) or ""   # «Hiroshima mon Amour | Ballo»


def mailticket(c):
    LS = _LS(); voci = {}
    for u in c["url"] if isinstance(c["url"], list) else [c["url"]]:
        if not LS.permesso(u): continue
        _, h = LS.get(u, 2_000_000)
        for v in elenco_mailticket(h):
            if v["url"] not in voci or v["ora"]: voci[v["url"]] = {**v, "tipo": v["tipo"] or voci.get(v["url"], {}).get("tipo", "")}
    out, muti = [], 0
    for v in sorted(voci.values(), key=lambda v: v["data"])[:int(c.get("max", 300))]:
        if v["data"] < LS.OGGI or re.search(r"fier|mostr|sport|experience|cinema", v["tipo"]): continue
        _, h = LS.pagina_evento(v["url"]); lo, ora = locale_mailticket(h or "")
        com = comune_vero(v["comune"])
        if not lo or not com: muti += 1; continue
        ora = v["ora"] or ora; ora = "" if "05:00" < ora < "13:00" else ora   # le 11 del mattino sono l'apertura della vendita, non il concerto
        g = CLUB if re.search(r"night|club|disco", v["tipo"]) else ("Teatro", "Prosa") if "teatr" in v["tipo"] else None
        out.append(evento(v["titolo"], v["data"], f"{lo}, {com}", v["url"], ora, v["url"], genere=g or MUSICA))
    print(f"   mailticket: {len(voci)} schede, {len(out)} col locale, {muti} senza", flush=True)
    return out


# ---------- Ciaotickets (forte in Abruzzo, Molise, Puglia, Sicilia) ----------
TIPI_CIAO = {"concerti": MUSICA, "teatro": ("Teatro", "Prosa"), "disco": CLUB, "danza-0": ("Teatro", "Danza"), "cabaret": ("Teatro", "Comicità"), "musical": ("Teatro", "Musical"),
             "lirica": ("Teatro", "Opera"), "classica": ("Classica", ""), "jazz": ("Jazz", ""), "rock": ("Rock", "")}


def elenco_ciaotickets(h):
    """[(indirizzo, titolo, prima data, ora, «Teatro Massimo - Pescara»)] di una pagina di categoria."""
    out = []
    for b in re.split(r'<div class="views-row ', h)[1:]:
        a = re.search(r'<h3[^>]*>\s*<a href="(/it/biglietti/[^"?#]+)">\s*([^<]+?)\s*</a>', b); d = re.search(r'content="(20\d\d-\d\d-\d\d)T(\d\d:\d\d)', b)
        l = re.search(r'field-luogo">\s*<div class="field-content">\s*([^<]+?)\s*</div>', b)
        if a and d and l: out.append((a.group(1), html.unescape(a.group(2)), d.group(1), d.group(2), html.unescape(l.group(1))))
    return out


def date_ciaotickets(h):
    """Tutte le date e ore dello spettacolo, dal calendario scritto nella pagina."""
    m = re.search(r'"ct_calendar":\{.*?"eventi":(\[.*?\}\])\s*,\s*"prima_data', h, re.S)
    try: return [(x["data"], (x.get("info") or [{}])[0].get("orario") or "") for x in json.loads(m.group(1))] if m else []
    except (ValueError, KeyError, TypeError): return []   # muto: senza calendario leggibile vale la data dell'elenco


def ciaotickets(c):
    LS = _LS(); voci, pagine = {}, 0
    # le categorie precise per ultime: «Concerti» le contiene tutte, la più precisa decide il genere
    for cat in ("concerti", "teatro", "disco", "classica", "jazz", "rock", "danza-0", "cabaret", "musical", "lirica"):
        for p in range(0, int(c.get("pagine", 20))):
            u = f"{c['url'].rstrip('/')}/it/categoria/{cat}" + (f"?page={p}" if p else "")
            if not LS.permesso(u): break
            _, h = LS.get(u, 1_000_000); righe = elenco_ciaotickets(h); pagine += 1
            if not righe: break
            for r in righe: voci[r[0]] = (r, TIPI_CIAO[cat])
            if f"page={p + 1}" not in h: break
    out, senza = [], 0
    for r, g in sorted(voci.values(), key=lambda x: x[0][2])[:int(c.get("max", 700))]:
        luogo, _, com = r[4].rpartition(" - "); com = comune_vero(re.sub(r"\s*\(\w\w\)$", "", com)); u = c["url"].rstrip("/") + r[0]
        if not luogo or not com or NON_SERATA.search(r[1]) and g == CLUB: senza += 1; continue
        _, h = LS.pagina_evento(u); m = re.search(r'"nome_evento":("(?:[^"\\]|\\.)*")', h or ""); titolo = r[1]
        if m: titolo = html.unescape(json.loads(m.group(1))).strip() or titolo   # nell'elenco i titoli lunghi finiscono con «...»
        if titolo.endswith(("...", "…")): titolo = titolo.rstrip(".… ").rstrip("|-– ")
        for d, ora in (date_ciaotickets(h or "") or [(r[2], r[3])])[:20]:
            if d >= LS.OGGI: out.append(evento(titolo, d, f"{luogo.strip()}, {com}", u, "" if ora in ("00:00", "00:01") else ora, u, genere=g if g[1] else (g[0], None)))
    print(f"   ciaotickets: {pagine} pagine, {len(voci)} spettacoli, {len(out)} date, {senza} senza comune", flush=True)
    return out


# ---------- i-Ticket (Lazio, Abruzzo, Campania) ----------
def scheda_iticket(h):
    """(titolo, data, ora, locale, comune) dalla pagina di un evento."""
    LS = _LS(); d = re.search(r'class="event-date[^"]*">\s*<strong>\s*([^<]+?)\s*</strong>\s*(?:/\s*(\d\d:\d\d))?', h)
    t = re.search(r'class="event-title[^"]*">\s*<h1>\s*(.+?)\s*</h1>', h, re.S); l = re.search(r'class="event-location[^"]*">(.+?)</div>', h, re.S)
    if not (d and t and l): return None
    data = LS.date_testo(d.group(1))[0]; luogo = re.sub(r"\s+", " ", LS.testo(l.group(1))).strip()
    m = re.match(r"(.+?)\s+-\s+([^-]+?)\s*\((\w\w)\)", luogo)
    if not data or not m or not comune_vero(m.group(2)): return None
    return LS.testo(t.group(1)), data, d.group(2) or "", m.group(1), comune_vero(m.group(2))


def iticket(c):
    LS = _LS(); base = c["url"].rstrip("/"); link, gruppi = [], []
    def prendi(u):
        if not LS.permesso(u): return
        _, h = LS.get(u, 1_000_000)
        for a in re.findall(r'href="(' + re.escape(base) + r'/(?:eventi|groups)/[^"?#]+)"', h):
            (link if "/eventi/" in a else gruppi).append(a) if a not in link and a not in gruppi else None
    for s in ("", "/eventi", "/tags/musica", "/tags/arte-teatro", "/tags/festival"): prendi(base + s)
    for u in gruppi[:25]: prendi(u)
    out, muti = [], 0
    for u in link[:int(c.get("max", 250))]:
        if re.search(r"open-biglietti|farfalle|abbonament|parco|museo|natale-delle-favole", u): continue
        _, h = LS.pagina_evento(u); s = scheda_iticket(h or "")
        if not s: muti += 1; continue
        if s[1] < LS.OGGI: continue
        out.append(evento(s[0], s[1], f"{s[3]}, {s[4]}", u, s[2], u, genere=("Teatro", "Prosa") if re.search(r"prosa|teatr", u + " " + s[3], re.I) and not CONCERTO.search(s[0]) else genere_serata(s[0], s[3]) or (MUSICA if re.search(r"(?i)filarmonica|auditorium", s[3]) or CONCERTO.search(s[0]) else None)))
    print(f"   iticket: {len(link)} schede, {len(out)} con luogo e data, {muti} non leggibili", flush=True)
    return out


METODI = {"rivieradisco": rivieradisco, "faitango": faitango, "ticketnation": ticketnation, "mailticket": mailticket, "ciaotickets": ciaotickets, "iticket": iticket}
