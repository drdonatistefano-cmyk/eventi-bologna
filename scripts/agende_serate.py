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
  - altoadige: dati aperti (CC0) di Open Data Hub, musica e teatro di Bolzano e provincia.
Robots.txt rispettato, una pagina ogni 1,5 secondi per sito, schede già lette dalla memoria: un evento senza locale o senza
comune certo resta fuori e si conta nel registro. Scartata: salsavida.com (date «ogni martedì» ripetute in automatico, non
confermate una per una; dati/catalogo_fonti.json). Prova: scripts/prova_agende_serate.py (senza rete)."""
import collections, datetime, html, json, os, re, sys, urllib.parse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
LUOGHI = os.path.join(R, "dati", "locali_nazionali.json")
CLUB = ("Serate e club", "Serata")
# un concerto in un club è uno spettacolo (regola del 7/12: si giudica la serata, non il locale)
CONCERTO = re.compile(r"(?i)\blive\b(?! set)|\btour\b|in concerto|\bconcerto\b|\bunplugged\b|dal vivo|tribute|\bband\b")
BALLO = re.compile(r"(?i)dj[ -]?set|\bdj\b|discotec|\bparty\b|dance|hip ?hop|reggaeton|techno|house|revival|commerciale|serata|festa|capodanno|\bnye\b|night")
MESI3 = {m: i + 1 for i, m in enumerate("gen feb mar apr mag giu lug ago set ott nov dic".split())}


def _LS():
    import locali_sito as LS
    return LS


def evento(titolo, data, sede, fonte, ora="", biglietti="", descrizione="", genere=None, artisti=()):
    """Una serata finisce il giorno in cui comincia: la fine «domattina alle 5» della biglietteria non è un secondo giorno."""
    e = {"titolo": html.unescape(re.sub(r"\s+", " ", titolo)).strip(" |–-"), "data": data, "fino": data, "ora": ora, "fonte": fonte, "biglietti": biglietti,
         "descrizione": descrizione, "stato": "", "sede": html.unescape(re.sub(r"\s+", " ", sede)).strip(" ,"), "artisti": list(artisti)}
    if genere: e["genere"], e["tipo_genere"] = genere
    return e


def genere_serata(testo):
    """Club se è una serata da ballare; per un concerto niente: decide la regola di tutti (regole_auto.genere_evento)."""
    return None if CONCERTO.search(testo or "") and not re.search(r"(?i)dj[ -]?set|\bdj\b", testo) else CLUB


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


ALIAS = {"m. marittima": "Cervia", "milano marittima": "Cervia", "marina di ravenna": "Ravenna", "lido di jesolo": "Jesolo", "jesolo lido": "Jesolo"}


def comune_da_etichette(h):
    """«Discoteche Udine» fra le etichette della scheda (non nel menu, che elenca le città della riviera) → «Udine»."""
    for t in re.findall(r'rel="tag">\s*([^<]+?)\s*</a>', h):
        m = re.match(r"(?i)discotec(?:he|a)\s+(?:(?:a|ad|di|in)\s+)?(.+)$", html.unescape(t))
        if not m: continue
        n = m.group(1).strip(); n = ALIAS.get(n.lower(), n)
        if n.lower() in _LS().comuni_italia(): return n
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
        out.append(evento(t, d, f"{locale}, {com}", scheda or u, ora, scheda, e["descrizione"][:300], genere_serata(t + " " + e["descrizione"])))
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


def scheda_faitango(h, t=None):
    """Data, ora, locale, via e comune dalla scheda: «Localita: Piazza Robilant 16, Torino , Torino Locale: Centro Robilant»."""
    LS = _LS(); t = LS.testo(h)
    d = re.search(r"Data evento\s*:\s*\S*\s*(\d\d)/(\d\d)/(20\d\d)", t); o = re.search(r"Ora evento\s*:\s*(\d\d?:\d\d)", t)
    lo = re.search(r"Localit[aà]\s*:\s*(.+?)\s+Locale\s*:\s*(.+)", t)
    if not d or not lo: return None
    # il nome del locale arriva fino al testo libero: nell'HTML sta nella sua riga
    m = re.search(r"Locale\s*:\s*(?:</?\w+[^>]*>|\s)*([^<]{2,80})", h)
    locale = html.unescape(m.group(1)).strip(" ,.-\n\t") if m else ""
    parti = [x.strip() for x in lo.group(1).split(",") if x.strip()]
    com = next((x for x in reversed(parti[:-1] or parti) if x.lower() in LS.comuni_italia()), "")
    if not com and parti and parti[-1].lower() in LS.comuni_italia() and len(parti) == 1: com = parti[-1]
    if not com or len(locale) < 3: return None
    via = parti[0] if re.match(r"(?i)(via|viale|piazza|piazzale|corso|largo|strada|vicolo|contrada|localit|lungo)", parti[0]) else ""
    return f"{d.group(3)}-{d.group(2)}-{d.group(1)}", (o.group(1) if o else ""), ", ".join(x for x in (locale, via, com) if x)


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
        if "tango" not in titolo.lower() and "milong" not in titolo.lower(): titolo += " – serata di tango"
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
    for sez in c.get("sezioni") or ("", "discoteche", "concerti", "teatro"):
        for s in range(0, 200, 20 if sez else 15):
            u = c["url"].rstrip("/") + "/" + sez + (f"?start={s}" if s else "")
            if not LS.permesso(u): break
            _, h = LS.get(u, 2_000_000); nuovi = [v for v in elenco_ticketnation(h) if v["url"] not in visti]
            if not nuovi: break
            for v in nuovi:
                visti.add(v["url"])
                nome = com.get(v["citta"])
                if not nome or v["data"] < LS.OGGI or re.search(r"(?i)calcio|abbonament|fiera|mostra", v["titolo"]): continue
                g = (("Teatro", "Prosa") if sez == "teatro" else None if sez == "concerti" else CLUB if BALLO.search(v["titolo"]) and not CONCERTO.search(v["titolo"]) or sez == "discoteche" and not CONCERTO.search(v["titolo"]) else None)
                out.append(evento(v["titolo"], v["data"], f"{v['locale']}, {nome.title() if nome == nome.lower() else nome}", v["url"], v["ora"], v["url"], genere=g))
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
    return html.unescape(m.group(2)).split(" - ")[-1].strip(), m.group(3) or ""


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
        if not lo: muti += 1; continue
        g = CLUB if re.search(r"night|club|disco", v["tipo"]) else ("Teatro", "Prosa") if "teatr" in v["tipo"] else None
        out.append(evento(v["titolo"], v["data"], f"{lo}, {v['comune']}", v["url"], v["ora"] or ora, v["url"], genere=g or ("Pop e altra musica", "Pop")))
    print(f"   mailticket: {len(voci)} schede, {len(out)} col locale, {muti} senza", flush=True)
    return out


# ---------- dati aperti dell'Alto Adige ----------
def voci_altoadige(d, oggi, limite):
    """Musica (128) e teatro (32) dai dati aperti: il luogo e il comune in italiano, una scheda per data (al massimo 12 repliche)."""
    LS = _LS(); out = []
    for x in d.get("Items") or []:
        temi = {str(t.get("TopicInfo") or t.get("Name") or "").lower() for t in x.get("Topics") or []}
        testo = " ".join(temi)
        mus, tea = re.search(r"musi", testo), re.search(r"theat|teatr", testo)
        det = x.get("Detail") or {}; t = ((det.get("it") or {}).get("Title") or "").strip()
        info = x.get("EventAdditionalInfos") or {}; cont = x.get("ContactInfos") or {}
        luogo = ((info.get("it") or {}).get("Location") or (info.get("de") or {}).get("Location") or "").strip()
        com = ((((x.get("LocationInfo") or {}).get("MunicipalityInfo") or {}).get("Name") or {}).get("it") or "").strip()
        if not (mus or tea) or not t or not com or len(luogo) < 4: continue
        if re.search(r"(?i)\bcorso\b|\bkurs\b|cinema|\bkino\b|\bfilm\b|laborator|mercatin|prove aperte|lezion", t): continue
        luogo = re.split(r"\s*[,;(]\s*", luogo)[0]
        for g in (x.get("EventDate") or [])[:12]:
            a, b = str(g.get("From") or "")[:10], str(g.get("To") or "")[:10]
            if a != b or not oggi <= a <= limite or str(g.get("Cancelled") or "0") not in ("0", "", "None", "False"): continue
            ora = str(g.get("Begin") or "")[:5]
            out.append(evento(t, a, f"{luogo}, {com}", (cont.get("it") or {}).get("Url") or f"https://www.suedtirol.info/it/it/eventi", "" if ora == "00:00" else ora,
                              genere=("Teatro", "Prosa") if tea and not mus else ("Pop e altra musica", "Pop")))
    return out


def altoadige(c):
    LS = _LS(); out = []
    for p in range(1, 1 + int(c.get("pagine", 12))):
        u = c["url"].replace("{p}", str(p)).replace("{oggi}", LS.OGGI)
        if not LS.permesso(u): break
        _, h = LS.get(u, 60_000_000)
        try: d = json.loads(h)
        except ValueError: print("   altoadige: risposta non leggibile a pagina", p, h[:80]); break
        out += voci_altoadige(d, LS.OGGI, LS.LIMITE)
        if p >= int(d.get("TotalPages") or 1): break
    print(f"   altoadige: {len(out)} date di musica e teatro", flush=True)
    return out


METODI = {"rivieradisco": rivieradisco, "faitango": faitango, "ticketnation": ticketnation, "mailticket": mailticket, "altoadige": altoadige}
