"""Regole pure (senza rete) usate da eventi_auto.py e locali_sito.py, provate in prova_verifica.py.

23/11/2026, Stefano: «sistema tutto e fai in modo che non accada più». Tre errori del giro automatico:
  1. arte.it: da novembre non era mai entrata una mostra (53 lette, 0 aggiunte). Il riquadro «occhiello»
     ha dentro un altro <span class="citta">: la vecchia lettura si fermava al primo </span> e trovava solo
     «Milano», senza la sede. Ora si legge tutto fino al titolo (arte_blocchi).
  2. Siti con più sale (TCBO: Comunale, Auditorium Manzoni, Foyer Rossini, Persiceto; ERT: Arena del Sole,
     Moline): tutto finiva nella sala di base e diventava un doppione della scheda giusta. Ora la sala si
     riconosce dal testo della pagina (sala_da_testo) e, se non basta, un evento con lo stesso titolo,
     date che si toccano e la fonte sullo stesso sito è considerato già in guida (stesso_organizzatore).
"""
import datetime, html, json, os, re, unicodedata, urllib.parse

MESI = {m: i for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(), 1)}


def _pulito(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("\xa0", " ").split())


def data_it(s):
    m = re.match(r"(\d{1,2})\s+([A-Za-zÀ-ÿ]+)\s+(\d{4})", (s or "").strip())
    return f"{int(m.group(3)):04d}-{MESI[m.group(2).lower()]:02d}-{int(m.group(1)):02d}" if m and m.group(2).lower() in MESI else ""


def arte_blocchi(pagina):
    """Mostre di una pagina del calendario di arte.it: [{href, titolo, citta, sede, inizio, fine, sommario}]
    più un dizionario dei motivi per cui un riquadro non si è potuto leggere (per il riepilogo)."""
    out, motivi = [], {}
    for href, b in re.findall(r'<a href="(/calendario-arte/[^"]+)" class="link_mostre_list">(.*?)</a>', pagina or "", re.S):
        def campo(c, fino=None):
            if fino:   # riquadri con altri <span> dentro: si legge fino all'inizio del riquadro seguente
                x = re.search(r'<span class="%s">(.*?)<span class="%s"' % (c, fino), b, re.S)
            else:
                x = re.search(r'<span class="%s">(.*?)</span>' % c, b, re.S)
            return _pulito(x.group(1)) if x else ""
        tit = _pulito((re.search(r"<h[1-4][^>]*>(.*?)</h[1-4]>", b, re.S) or [None, ""])[1])
        dd = re.match(r"Dal (.+?) al (.+)$", campo("data"))
        occ = campo("occhiello", fino="title") or campo("occhiello")
        parti = [p.strip() for p in occ.split("|")]
        if not tit: motivi["senza titolo"] = motivi.get("senza titolo", 0) + 1; continue
        if not dd: motivi["senza date"] = motivi.get("senza date", 0) + 1; continue
        if len(parti) < 2 or not parti[1]: motivi["senza sede"] = motivi.get("senza sede", 0) + 1; continue
        ini, fin = data_it(dd.group(1)), data_it(dd.group(2))
        if not (ini and fin): motivi["date illeggibili"] = motivi.get("date illeggibili", 0) + 1; continue
        out.append({"href": href, "titolo": tit, "citta": parti[0], "sede": parti[1], "inizio": ini, "fine": fin,
                    "sommario": campo("sommario")})
    return out, motivi


def dominio(u):
    d = urllib.parse.urlparse(u or "").netloc.lower()
    d = re.sub(r"^www\.", "", d)
    # biglietterie dei teatri sullo stesso sito (tcbo.vivaticket.it ↔ tcbo.it)
    return d


GENERALI = r"ticketone|vivaticket|dice\.fm|songkick|feverup|ticketmaster|eventbrite|arte\.it|teatro\.it|bolognatoday|bolognawelcome|connessiallopera|operapertutti|liveticket|google|facebook|instagram"


def base(u):
    """Dominio registrato: stagione2027.tcbo.it → tcbo.it"""
    return ".".join(dominio(u).split(".")[-2:])


def stesso_organizzatore(f1, f2):
    """Le due fonti sono pagine dello stesso sito di teatro? (biglietterie generali e giornali non contano)"""
    a, b = base(f1), base(f2)
    if not a or not b or a != b: return False
    return not re.search(GENERALI, a)


def stesso_biglietto(b1, b2):
    """Stessa pagina d'acquisto di un singolo evento (non la pagina di un luogo o di una biglietteria)."""
    def n(u):
        u = re.sub(r"[?#].*$", "", (u or "").strip().lower()).rstrip("/")
        return re.sub(r"^https?://(www\.)?", "", u)
    x, y = n(b1), n(b2)
    if not x or x != y: return False
    percorso = x.split("/", 1)[1] if "/" in x else ""
    return percorso.count("/") >= 1 and not re.search(r"/(venue|city|cityd|luogo|location)/|^(biglietti|tickets?|shop)$", percorso)


def sala_da_testo(testo, sedi, base):
    """Sala di un sito con più sale: tra le espressioni di `sedi` ({espressione: luogo} o {espressione: [luogo, comune]})
    vince quella che compare prima nel testo della pagina dell'evento (dopo il titolo). Restituisce (luogo, comune o None); senza riscontro (base, None)."""
    meglio, pos = None, None
    for rx, v in (sedi or {}).items():
        m = re.search(rx, testo or "", re.I)
        if m and (pos is None or m.start() < pos): meglio, pos = v, m.start()
    if meglio is None: return (base, None)
    return tuple(meglio) if isinstance(meglio, list) else (meglio, None)


def permanente(inizio, fine, oggi):
    """Allestimenti di anni (2013→2030, 2023→2028): non sono mostre temporanee per la guida."""
    import datetime as _d
    try:
        i, f, o = (_d.date.fromisoformat(x) for x in (inizio, fine, oggi))
    except ValueError:
        return False
    # 15/12/2026 (Armani Privé a Milano, aperta da maggio 2025, chiude il 20 dicembre): una mostra lunga che chiude entro sei
    # mesi è una mostra vera da vedere adesso, non un allestimento stabile: resta in Events
    if 0 <= (f - o).days <= 182: return False
    return (f - i).days > 540 or (o - i).days > 365


# ---------------------------------------------------------------- descrizioni lette dai siti (23/11/2026)
# Stefano alla chat di Events: «usa cobra per cercare descrizioni, link sbagliati da correggere ed ogni azione necessaria
# per migliorare il sito». Nelle schede c'erano testi presi così come stavano sulle pagine: il menu dell'Ecoteatro
# («THE GALLERY THE FRAME LO STAFF … CONTATTI HOME»), intestazioni come «SANTI FRANCESI | MAGAZZINI GEENRALI | 01 APRILE
# 2027 | ORE 20.00 |», telefoni ed email del Bravo Caffè, indirizzi del teatro, frasi tagliate a metà. pulisci_descrizione
# tiene solo una frase vera sull'evento; se non resta niente di buono torna "" e chi chiama mette la frase generica.
_MESE = r"(?:gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)[a-z]*\.?"
_GIORNO = r"(?:luned[iì]|marted[iì]|mercoled[iì]|gioved[iì]|venerd[iì]|sabato|domenica|lun|mar|mer|gio|ven|sab|dom)\.?"
_DATA = rf"(?:{_GIORNO}\s+)?\d{{1,2}}(?:\s+|/|\.)(?:{_MESE}|\d{{1,2}})(?:(?:\s+|/|\.)\d{{2,4}})?"
_ORA = r"(?:(?:dalle\s+)?ore\s+|h\.?\s*|@\s*)?\d{1,2}[:.]\d{2}(?:\s*[–-]\s*\d{1,2}[:.]\d{2})?"
_MENU = re.compile(r"\b(home|contatti|chi siamo|lo staff|abbonamenti|affitta il teatro|corsi di teatro|per le scuole|newsletter|"
                   r"cookie|privacy|area riservata|login|carrello)\b", re.I)
_CONTATTI = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?:\+39\s*)?\b0\d{1,3}[\s./-]?\d{5,8}\b|\b3\d{2}[\s./-]?\d{6,7}\b|"
                       r"(?:info\s*(?:&|e)\s*)?prenotazioni\s*:?|prenota qui[^.!?]*|https?://\S+|www\.\S+", re.I)
_VUOTE_FINE = {"e", "ed", "o", "di", "a", "da", "in", "con", "su", "per", "tra", "fra", "il", "lo", "la", "i", "gli", "le",
               "un", "uno", "una", "che", "del", "della", "dei", "al", "alla", "nel", "nella", "the", "and", "of", "a"}


def _maiuscole(t):
    lettere = [c for c in t if c.isalpha()]
    return sum(c.isupper() for c in lettere) / len(lettere) if lettere else 0


def sporca(t):
    """La descrizione è un pezzo di pagina preso così com'era (menu, intestazione, contatti, frase tagliata)?"""
    t = _pulito(t)
    if not t or re.match(r"Serata nel club\s|(Concerto[\w ]* dal vivo|Comicità|Spettacolo|Prosa|Concerto)\s+(al|all'|alla|allo|ai|nel|nella)\b", t):
        return False                                                # la frase generica scritta dal giro automatico
    # 19/12/2026: nomi delle icone della pagina presi come testo (Club Modà: «clock-o facebook-square phone location-arrow…»)
    if len(re.findall(r"\b(?:clock-o|facebook-square|location-arrow|calendar-o|map-marker|envelope-o|instagram|tiktok|dollar)\b", t)) >= 3: return True
    return bool(len(_MENU.findall(t)) >= 2 or _CONTATTI.search(t) or re.match(r"(?i)\s*(dettagli a breve|informazioni\b|indirizzo\b)", t)
                or re.search(r"\|[^|]{0,40}(\d{4}|\bore\b)", t[:200], re.I) or (len(t) > 25 and _maiuscole(t) > 0.5)
                or re.match(r"\s*(?:[A-ZÀ-Ü0-9][A-ZÀ-Ü0-9'’&.®!\-]+\s+){2,}", t)
                or (len(t) > 60 and t.split()[-1].lower().strip(",;:") in _VUOTE_FINE))


_TESTA = re.compile(rf"^\s*(?:{_DATA}|{_ORA}|\d{{4}}|[–\-:,+&]|ore\b|(?:sala|main|club)\s+(?:room\s+)?[A-ZÀ-Ü][\w'’]*|"
                    rf"presenta(?:no)?:|present:|anni:\s*\d+\+?|durata:\s*in definizione)\s*", re.I)
_MAIU = re.compile(r"^\s*(?:[A-ZÀ-Ü0-9][A-ZÀ-Ü0-9'’&.®!\-]*\s+)+[A-ZÀ-Ü0-9][A-ZÀ-Ü0-9'’&.®!\-]+(?=\s|$)\s*")    # «MACY GRAY», non «I»


CASSA = re.compile(r"(?i)(la )?(biglietteria|segreteria|cassa)\b.{0,60}\b(orari|apert|funzione|chius)")


def pulisci_descrizione(t, titolo="", luogo=""):
    """Solo per le descrizioni sporche: toglie menu, contatti, intestazioni (titolo in maiuscolo, date, ore, sala) e taglia
    alla fine di una frase. Una descrizione pulita torna com'è; se non resta una frase vera torna ""."""
    if re.search(r"(?i)seleziona un.opzione|poltronissima\s+gold\s+poltronissima|aggiungi al carrello", t or ""): return ""   # 27/12/2026: il menu dei biglietti (Brancaccio)
    t = _pulito(t)
    if CASSA.match(t): return ""   # 25/12/2026: 21 schede dell'Abeliano di Bari con gli orari della cassa
    if not sporca(t):
        return t
    if len(_MENU.findall(t)) >= 2:
        return ""                                                   # è il menu del sito
    t = _CONTATTI.sub(" ", t)
    t = re.sub(r"(?i)^\s*(dettagli a breve…?|informazioni)\s*", "", t)
    t = re.sub(r"_{2,}|•|·", " ", t)
    if "|" in t[:200]:                                              # «TITOLO | LOCALE | DATA | ORE 21.00 | LOCALE Testo…»
        t = t[t.rindex("|", 0, 200) + 1:]
    for _ in range(40):
        n = _TESTA.sub("", t, count=1)
        if n == t:
            m = _MAIU.match(t)
            n = t[m.end():] if m and len(m.group(0).split()) >= 2 and re.search(r"[a-zà-ù]{3,}", t[m.end():m.end() + 40]) else t
        if n == t:
            break
        t = n
    t = re.sub(rf"(?i)\b{_DATA}\s+{_ORA}(?:\s+sala\s+[A-ZÀ-Ü][\w'’]*)?(?:\s+[A-ZÀ-Ü]{{2,}}(?:\s+[A-ZÀ-Ü]{{2,}})*)?", " ", t)
    t = re.sub(r"\s+", " ", t).strip(" -–:,;|")
    if luogo and t.lower().startswith(luogo.lower()):
        t = t[len(luogo):].strip(" -–:,;")
    if re.match(r"(?i)(indirizzo|da\s+\w+\s+\d|repliche?\b)", t) or len(t) < 25 or _maiuscole(t) > 0.5:
        return ""
    if not re.search(r"[a-zà-ù]{3,}\s+[a-zà-ù]{2,}\s+[a-zà-ù]{3,}", t):   # nessuna frase vera, solo nomi
        return ""
    t = t[0].upper() + t[1:]
    if len(t) > 260:
        fine = max(t.rfind(x, 0, 260) for x in (". ", "! ", "? "))
        t = t[:fine + 1] if fine > 60 else t[:260]
    if not t.endswith((".", "!", "?", "…", "»", '"', ")")):
        parole = t.rstrip(" ,;:–-").split()
        if len(t) >= 255:
            parole = parole[:-1]                                   # l'ultima parola può essere tagliata a metà
        while parole and parole[-1].lower().strip(",;:") in _VUOTE_FINE:
            parole.pop()
        t = " ".join(parole).rstrip(",;:–-") + "…"
    return t if len(t) >= 25 else ""


# 11/12/2026 (Stefano 19:48: «verifica che tutti i link dei biglietti portano effettivamente agli operatori che vendono»).
# La verifica di tutti i 5.182 link ha trovato link che non vendono niente (Songkick, il profilo TikTok di Xceed, il
# calendario Google dei programmi di Verona, pagine del Comune e delle agende) e link che portano alla biglietteria in
# generale invece che allo spettacolo (pagina iniziale del sito, elenco della stagione, pagina del teatro su TicketOne).
NON_VENDE = re.compile(r"(?i)^https?://(?:[a-z0-9-]+\.)*(?:songkick\.com|tiktok\.com|instagram\.com|facebook\.com|fb\.me|"
                       r"youtube\.com|youtu\.be|linkedin\.com|twitter\.com|x\.com|wikipedia\.org|calendar\.google\.com|"
                       r"google\.[a-z.]+|maps\.app\.goo\.gl|wa\.me|whatsapp\.com|t\.me|"
                       r"culturabologna\.it|bolognateatro\.it|bolognawelcome\.com|bolognatoday\.it|cittametropolitana\.[a-z.]+|"
                       r"comune\.[a-z0-9.-]+)(?:[/?#:]|$)")
BIGLIETTERIA_GENERICA = re.compile(r"(?i)listaEventiPub\.do|ticketone\.it/city/[^/]+/venue/|/il-calendario[^/]*/?$|/calendario-eventi/?$")


def tipo_link_biglietti(u):
    """«no» = la pagina non vende biglietti (il link si toglie); «generico» = vende, ma non porta allo spettacolo (pagina
    iniziale, elenco della stagione, pagina del teatro): si mostra come «Biglietteria»; «vende» = pagina dello spettacolo;
    «» = nessun link."""
    u = (u or "").strip()
    if not u: return ""
    if NON_VENDE.search(u): return "no"
    if BIGLIETTERIA_GENERICA.search(u): return "generico"
    pr = urllib.parse.urlparse(u)
    percorso = re.sub(r"^/(?:it|en|ita|eng)(?=/|$)", "", pr.path).strip("/")
    if not percorso and not pr.query: return "generico"
    return "vende"


# 14/12/2026: mostre di cosedicasa.com (usata da eventi_auto.cosedicasa_mostre, provata in prova_cosedicasa.py)
def cosedicasa_scheda(h):
    """Dati schema.org (ExhibitionEvent) di una scheda di cosedicasa.com/mostre/: titolo, inizio, fine, sede, comune."""
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        for e in (x if isinstance(x, list) else [x]):
            if not isinstance(e, dict) or e.get("@type") != "ExhibitionEvent": continue
            ini, fin = (e.get("startDate") or "")[:10], (e.get("endDate") or "")[:10]
            loc = e.get("location") or {}
            adr = (loc.get("address") or {}) if isinstance(loc, dict) else {}
            com = re.sub(r"\s*\(.*$", "", adr.get("addressLocality") or "").strip()
            sede = re.split(r",", html.unescape(loc.get("name") or ""))[0].strip() if isinstance(loc, dict) else ""
            tit = re.sub(r"(?i)^mostra\s+", "", html.unescape(e.get("name") or "")).strip()
            if com: tit = re.sub(r"\s+-\s+%s$" % re.escape(com), "", tit)
            if tit and sede and com and re.match(r"\d{4}-\d{2}-\d{2}$", ini) and re.match(r"\d{4}-\d{2}-\d{2}$", fin):
                return {"titolo": tit, "inizio": ini, "fine": fin, "sede": sede, "comune": com}
    return None


def artribune_scheda(h):
    """15/12/2026 (Stefano: «non esiste una singola mostra a Matera?»): dati schema.org di una scheda delle mostre di
    artribune.com (blocco @graph con un «Event»): titolo, inizio, fine, sede, comune. La sede arriva in maiuscolo: si rimette
    in forma normale (CASA DI ORTEGA → Casa di Ortega)."""
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]   # Artribune: «@graph» con un solo evento, non un elenco
        for e in el if isinstance(el, list) else []:
            if not isinstance(e, dict) or e.get("@type") not in ("Event", "ExhibitionEvent"): continue
            ini, fin = (e.get("startDate") or "")[:10], (e.get("endDate") or "")[:10]
            loc = e.get("location") or {}
            if isinstance(loc, list): loc = loc[0] if loc else {}
            adr = (loc.get("address") or {}) if isinstance(loc, dict) else {}
            com = (adr.get("addressLocality") or "").strip() if isinstance(adr, dict) else ""
            sede = html.unescape(loc.get("name") or "").strip() if isinstance(loc, dict) else ""
            if sede.isupper():
                piccole = {"di", "del", "della", "dei", "delle", "e", "a", "in", "da", "la", "il", "lo", "per", "con"}
                sede = " ".join(w if (i and w in piccole) else w.capitalize() for i, w in enumerate(sede.lower().split()))
                sede = re.sub(r"(?i)\b(Musma|Tam|Maxxi|Mart|Mambo|Macro|Mudec|Gam|Mann|Apt)\b", lambda m: m.group(1).upper(), sede)
            tit = html.unescape(e.get("name") or "").strip()
            if tit and sede and com and re.match(r"\d{4}-\d{2}-\d{2}$", ini) and re.match(r"\d{4}-\d{2}-\d{2}$", fin):
                return {"titolo": tit, "inizio": ini, "fine": fin, "sede": sede, "comune": com,
                        "testo": html.unescape(re.sub(r"<[^>]+>", " ", e.get("description") or "")).strip()[:400]}
    return None


def mic_risultati(h):
    """15/12/2026 (mostre di Matera): le schede dei risultati della ricerca eventi di cultura.gov.it (Ministero della Cultura):
    categoria, titolo, indirizzo della scheda, sede, comune e sigla della provincia («Matera (MT)»)."""
    out = []
    for b in re.split(r'<span class="category text-muted line-1">', h or "")[1:]:
        cat = b.split("<", 1)[0].strip()
        m = re.search(r'card-title[^>]*>\s*<a[^>]+href="(https://cultura\.gov\.it/evento/[^"]+)"[^>]*>(.*?)</a>', b, re.S)
        sede = re.search(r'<strong class="small d-block[^>]*>\s*(.*?)\s*</strong>', b, re.S)
        luogo = re.search(r'<small class="neutral-2-color-b4[^>]*>\s*(.*?)\s*\((\w\w)\)\s*</small>', b, re.S)
        if not (m and luogo): continue
        out.append({"categoria": html.unescape(cat), "url": m.group(1), "titolo": html.unescape(re.sub(r"\s+", " ", m.group(2))).strip(),
                    "sede": html.unescape(re.sub(r"\s+", " ", sede.group(1))).strip() if sede else "",
                    "comune": html.unescape(luogo.group(1)).strip(), "sigla": luogo.group(2).lower()})
    return out


def mic_date(h):
    """Inizio e fine di una scheda evento di cultura.gov.it (le due date marcate «Inizio evento» e «Fine evento»)."""
    d = {}
    for data, cosa in re.findall(r'<time datetime="(\d{4}-\d{2}-\d{2})[^"]*"(?:(?!<time ).){0,1500}?(Inizio evento|Fine evento)', h or "", re.S):
        d.setdefault(cosa, data)
    return d.get("Inizio evento", ""), d.get("Fine evento", "")


def ics_mostre(testo, oggi):
    """15/12/2026 (mostre di Matera, siti dei musei): dal calendario ICS di un museo, gli eventi che sono mostre: durano
    almeno tre giorni oppure il titolo dice «mostra»/«esposizione». Restano solo quelli non ancora chiusi. Date AAAA-MM-GG."""
    out = []
    t = re.sub(r"\r?\n[ \t]", "", testo or "")   # righe piegate dell'ICS
    for b in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", t, re.S):
        def campo(k):
            m = re.search(r"^%s(?:;[^:\n]*)?:(.*)$" % k, b, re.M)
            return m.group(1).strip() if m else ""
        tit = re.sub(r"\\([,;])", r"\1", campo("SUMMARY")).replace("\\n", " ").strip()
        ini, fin = campo("DTSTART")[:8], campo("DTEND")[:8]
        if not (tit and re.match(r"\d{8}$", ini)): continue
        ini = f"{ini[:4]}-{ini[4:6]}-{ini[6:]}"
        fin = f"{fin[:4]}-{fin[4:6]}-{fin[6:]}" if re.match(r"\d{8}$", fin) else ini
        if "VALUE=DATE" in b and fin > ini:   # nei giorni interi DTEND è il giorno dopo l'ultimo
            import datetime as _d
            fin = (_d.date.fromisoformat(fin) - _d.timedelta(days=1)).isoformat()
        import datetime as _d
        lunga = (_d.date.fromisoformat(fin) - _d.date.fromisoformat(ini)).days >= 2
        if re.search(r"(?i)inaugurazion|finissage|vernissage|incontro|presentazione|conferenza", tit): continue   # un giorno solo, non la mostra
        if not (lunga or re.search(r"(?i)\bmostra\b|esposizion|\bexhibition", tit)) or fin < oggi: continue
        out.append({"titolo": html.unescape(tit), "inizio": ini, "fine": fin})
    return out

def _mostra_si(tit, ini, fin, oggi):
    """Regola comune dei calendari dei musei: è una mostra se dura almeno tre giorni o se il titolo dice «mostra»; non le
    inaugurazioni, gli incontri, le presentazioni (un giorno solo); non già chiusa."""
    import datetime as _d
    if not tit or not re.match(r"\d{4}-\d{2}-\d{2}$", ini or "") or not re.match(r"\d{4}-\d{2}-\d{2}$", fin or ""): return False
    if re.search(r"(?i)inaugurazion|finissage|vernissage|incontro|presentazione|conferenza", tit): return False
    lunga = (_d.date.fromisoformat(fin) - _d.date.fromisoformat(ini)).days >= 2
    return (lunga or bool(re.search(r"(?i)\bmostra\b|esposizion|\bexhibition", tit))) and fin >= oggi


def tribe_mostre(testo, oggi):
    """15/12/2026 (percorso inverso): le mostre dall'elenco eventi WordPress di un museo (/wp-json/tribe/events/v1/events)."""
    try: j = json.loads(testo or "")
    except ValueError: return []
    out = []
    for e in (j.get("events") or []) if isinstance(j, dict) else []:
        tit = html.unescape(re.sub(r"<[^>]+>", " ", e.get("title") or "")).strip()
        ini, fin = (e.get("start_date") or "")[:10], (e.get("end_date") or "")[:10]
        if _mostra_si(tit, ini, fin, oggi): out.append({"titolo": re.sub(r"\s+", " ", tit), "inizio": ini, "fine": fin, "url": e.get("url", "")})
    return out


def jsonld_mostre(h, oggi):
    """15/12/2026 (percorso inverso): le mostre dai dati schema.org «Event» di una pagina di museo (anche più di una)."""
    out = []
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if not isinstance(e, dict) or "Event" not in str(e.get("@type", "")): continue
            tit = html.unescape(e.get("name") or "").strip()
            ini, fin = str(e.get("startDate") or "")[:10], str(e.get("endDate") or e.get("startDate") or "")[:10]
            if _mostra_si(tit, ini, fin, oggi) and not any(o["titolo"] == tit for o in out):
                out.append({"titolo": tit, "inizio": ini, "fine": fin, "url": e.get("url", "")})
    return out


def titolo_mostra(t):
    """15/12/2026 (Domodossola: «Proroga della mostra "Ornamenta. …"»): il titolo di una mostra senza «mostra», «proroga» e virgolette."""
    t = re.sub(r"\s+", " ", html.unescape(t or "")).strip()
    t2 = re.sub(r"(?i)^(proroga( della)?|prorogata|nuova|la|inaugura( la)?)?\s*mostra\s*[:\-–]?\s*", "", t)
    t2 = re.sub(r'^[«"“]\s*(.+?)\s*[»"”]$', r"\1", t2.strip())
    t2 = t2 if len(t2) >= 4 else t
    return t2[0] + t2[1:].lower() if t2.isupper() and len(t2) > 4 else t2   # «LA FORMA DEL PENSIERO» → «La forma del pensiero»


# 16/12/2026 (Stefano 12:48: «vedi bene la classificazione tra spettacoli mostre club ed incontri, fai un supplemento di
# verifiche»): nei calendari dei luoghi trovati col percorso inverso ci sono anche cose che non sono spettacoli né mostre:
# luci di Natale (Montecassino «si illumina»), campi per bambini, gite, laboratori, corsi, turni di ingresso al museo,
# giorni di chiusura, biglietti in vendita, escursioni, sfilate di carnevale. Non entrano negli Spettacoli.
# 16/12/2026 (lettura di prova): «cena» da sola toglieva due commedie dell'ATCL («Indovina chi viene a cena», «Cena con
# sorpresa»): restano solo «cena di gala» e «cena a buffet»; «corso» solo se è un corso di qualcosa.
NON_SPETTACOLO = re.compile(
    r"(?i)\bsi illumin|\billuminazion|luminari[ae]|luci d.artista|natale di luce|presep[ei]|villaggio di babbo|mercatin|"
    r"mostra[- ]mercato|\bcamp(?:us|i|o) (?:natalizi|estiv|invernal)|campi natalizi|\bgita\b|gita scolastica|laborator|"
    r"\bcors[oi] (?:di|base|avanzat|intensiv|online)\b|\bcorso mascherato|prenotazione ingresso|\bè chius[oa]\b|museo chiuso|acquista (?:il )?bigliett|\bescursion|\btrek\b|"
    r"glacier tour|degustazion|cena di gala|cena a buffet|colazione al museo|visit[ae] guidat|\bmessa\b|assemblea|riunione")


def non_spettacolo(titolo, descrizione=""):
    """Vero se il titolo dice che non è uno spettacolo (concerto, teatro, danza, serata)."""
    t = titolo or ""
    if re.search(r"(?i)\bconcert|\bspettacol|\bteatr|\bdanza\b|\bballetto|\bmusical\b|\bgospel\b", t):
        return False   # «Concerto di Natale», «Spettacolo per le scuole» restano spettacoli
    return bool(NON_SPETTACOLO.search(t))


# 19/12/2026 (Stefano: «riverifica tutta la guida e sistema»; poi «sì, sposta mostre e visite, ma verifica accurata e fai in modo
# che non accada più»): in Tutta Italia, Spettacoli, c'erano mostre, visite guidate, mercatini e laboratori segnati «Pop · Concerto»
# (agende miste: Eppen, zero.eu, il Tacco di Bacco, Visit Pistoia, Museo della Musica…). Ognuno va nella sua sezione: le mostre in
# Mostre (eventi_auto.come_mostra), le visite in Visite guidate (campo «sezione»: "v", lo leggono la pagina e scripts/visite.py),
# mercatini e laboratori fuori (la guida non li raccoglie).
NON_SP_VISITA = re.compile(r"(?i)visit[ae] guidat|percorso tematico")
NON_SP_MOSTRA = re.compile(r"(?i)\b(?:una|la|questa|nuova|grande) mostra\b(?! mercato)|\bmostra (?:fotografica|personale|collettiva|itinerante|culturale)|"
    r"\bin mostra (?:un|una|le|i|gli|opere)\b|\besposizione (?:natalizia|di|del|della|dei|delle)\b|^l.esposizione\b|\bcollettiva di natale")
NON_SP_ALTRO = re.compile(r"(?i)\blaboratorio (?:per bambini|di (?:scoperta|magia|decorazion)|permanente|creativo)|\blettura e laboratorio|"
    r"\bmercatin|\bmarket\b")
SI_SP = re.compile(r"(?i)\bconcert|\bspettacol|\bcommedi|\bmonolog|\bregia\b|\bdanza\b|\bballett|\bmusical\b|\brecital|\borchestr|\bcoro\b|"
    r"\bdal vivo\b|\blive\b|\bin scena\b|\blirica\b|\bdj\b|\bband\b|\bcantautor|drammatizzat|\bteatral|\bshow\b|comedy|stand[- ]?up|"
    r"\bsaggio\b|\bpianist|\bumorismo|quadri di un|\bsinfoni|\bquartett|\btrio\b")


# 25/12/2026 (Stefano: «cerca ogni errore possibile»): voci di un sito che non sono un evento: posti auto, abbonamenti, pagine di
# servizio, giorni di chiusura (trovati in guida: «Parcheggio AC/DC Imola», «Abbonamento 6 spettacoli», «Biglietti Stagione
# 26/27», «Documenti allegati», «Capodanno Chiuso», «Ticket Mattina»). «Fuori abbonamento» è uno spettacolo e resta.
NON_EVENTO = re.compile(r"(?i)^\W*(?:language switcher|cookie policy|privacy policy|parcheggio|official parking|navetta|shuttle|carnet|abbonament[oi]|gift card|buono regalo|biglietti stagione|"
    r"documenti allegati|campagna abbonamenti|visite guidate)\b|^\W*eventi ospitati\W*$|\bparcheggio\b(?=.*\b(?:anfiteatro|arena|stadio|ufficiale)\b)|"
    r"[-–:]\s*abbonament[oi](?:\s+20\d\d.*)?$|\b(?:morning ticket|ticket mattina)\b|^\W*(?:\w+\s+)?chiuso\W*$")


_GS = {"lun": 0, "mar": 1, "mer": 2, "gio": 3, "ven": 4, "sab": 5, "dom": 6}
_GSM = re.compile(r"(lunedi|martedi|mercoledi|giovedi|venerdi|sabato|domenica)-(\d{1,2})-(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)(?![a-z])")


def anno_vecchio(e):
    """28/12/2026: spettacoli del 2014-2018 rimessi nel 2027 (Foggia, Teatro Giordano: 23 schede da «/stagione/2016-2017/…»; Bari,
    Verona, Roma). La pagina dà giorno e mese senza anno e il lettore prende il prossimo. Vero se l'indirizzo della pagina dice una
    stagione o un anno già finiti, o un giorno della settimana che quell'anno non torna («sabato-28-marzo» e il 28 è domenica).
    Un numero all'inizio del nome («/2013-r-osa», Bolzano) è un codice; se titolo o testo scrivono l'anno giusto la scheda resta."""
    d = e.get("data") or e.get("inizio") or ""
    p = re.sub(r"^https?://[^/]+", "", e.get("fonte") or "").split("?")[0].lower()
    if not re.match(r"20\d\d-\d\d-\d\d", d) or not p: return False
    m = _GSM.search(p)
    if m and int(m.group(2)) == int(d[8:10]) and datetime.date.fromisoformat(d[:10]).weekday() != _GS[m.group(1)[:3]]: return True
    if d[:4] in f"{e.get('artista') or e.get('titolo') or ''} {e.get('descrizione') or ''}": return False
    s = re.findall(r"(?:^|[/_-])(20[1-4]\d)[-_/](20[1-4]\d|[1-4]\d)(?=[/._-]|$)", p)
    if s:
        a, b = int(s[-1][0]), int(s[-1][1][-2:]) + 2000
        # la Scala chiude la stagione a dicembre; «/2025-2026-dioggene/» è la pagina di uno spettacolo che può tornare l'anno dopo
        if b == a + 1: return d[:10] > (f"{b}-12-31" if "stagion" in p else f"{b + 1}-12-31")
    y = [int(x) for x in re.findall(r"(?:[a-z][a-z0-9]*)-(20[1-4]\d)(?=[/.]|-\d+(?:[/.]|$)|$)", p)]
    return bool(y) and max(y) < int(d[:4]) - (1 if d[5:7] <= "08" else 0)


def tipo_non_spettacolo(titolo, descr=""):
    """«mostra», «visita», «altro» (mercatini, laboratori) o "" se è uno spettacolo. Guarda il titolo e l'inizio della descrizione;
    una parola da spettacolo (concerto, commedia, show, regia…) lo lascia sempre negli Spettacoli."""
    t = titolo or ""; d = (descr or "")[:220]
    if NON_EVENTO.search(t): return "altro"
    if SI_SP.search(t) or SI_SP.search(d): return ""
    for rx, k in ((NON_SP_ALTRO, "altro"), (NON_SP_VISITA, "visita"), (NON_SP_MOSTRA, "mostra")):
        if rx.search(t) or rx.search(d): return k
    return ""


# 26/12/2026 (Stefano «Sì»: «correzione per le visite a musei e palazzi che compaiono come Concerto»): la fonte dice già che cosa è.
# Mentelocale scrive la categoria sopra il titolo («Mostre», «Itinerari») e il Centro Pecci nell'indirizzo («/programma/mostre/»):
# prima non si leggevano e ingressi a musei, rocche e duomi restavano «Pop · Concerto» per mesi. «Mostre» di Mentelocale vale anche
# per l'ingresso a un monumento: se il titolo è quello del luogo è una visita, altrimenti una mostra.
LUOGO_DA_VISITARE = re.compile(r"(?i)\b(?:visita|visite|ingresso|percorso|complesso|muse[oi]|fortezza|rocca|castello|duomo|cattedrale|abbazia|"
    r"palazzo|villa|torre|torri|cripta|pass|parco archeologico|area archeologica)\b")


def tipo_mentelocale(pagina, titolo):
    """«mostra», «visita» o "" dalla categoria scritta sopra il titolo di una scheda di Mentelocale. Le altre categorie (Musica,
    Teatro…) non cambiano niente: per quelle decidono le regole di sempre."""
    h = pagina or ""; i = h.find("<h1")
    if i < 0: return ""
    prima = h[max(h.rfind("<article", 0, i), 0):i]
    prima = re.sub(r"(?s)<(script|style|svg)\b.*?</\1>", " ", prima)
    cat = [x for x in (re.sub(r"\s+", " ", x).strip().lower() for x in re.sub(r"<[^>]+>", "\n", prima).split("\n")) if x]
    cat = cat[-1] if cat else ""
    if cat == "itinerari": return "visita"
    if cat == "mostre": return "visita" if LUOGO_DA_VISITARE.search(titolo or "") else "mostra"
    return ""


def _sezioni_verificate():
    import json, os
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "sezioni_verificate.json")
    try: return json.load(open(p, encoding="utf-8")).get("schede", {})
    except (OSError, ValueError): return {}   # muto: senza il file valgono le regole delle parole


SEZIONI_VERIFICATE = _sezioni_verificate()


def tipo_scheda(e):
    """Come tipo_non_spettacolo, ma per una scheda intera: prima le schede controllate alla fonte (dati/sezioni_verificate.json,
    per indirizzo), poi l'indirizzo della pagina («/mostre/», «/mostra-di-…»), poi le parole."""
    f = e.get("fonte") or ""
    v = SEZIONI_VERIFICATE.get(f)
    if v: return v["tipo"]
    if re.search(r"(?i)/mostre/[^/]|/mostra-(?:di|fotografica|collettiva|personale)-", f): return "mostra"
    return tipo_non_spettacolo(e.get("artista", ""), e.get("descrizione", ""))


# 25/12/2026: un concerto, un workshop o un corso non è una mostra («Concerto di Natale dei giovani della parrocchia»,
# «Workshop di Litografia», «Lezioni introduttive al corso di fotografia»). «Nel corso dei secoli» è una mostra.
NON_MOSTRA = re.compile(r"(?i)^\W*(?:concerto|workshop|laboratorio|corso|lezion[ei]|conferenza|mercatino|visita guidata|presentazione del (?:libro|volume))\b|[-–]\s*workshop\b")


def non_mostra(titolo):
    t = titolo or ""
    return bool(NON_MOSTRA.search(t)) and not re.search(r"(?i)\bmostra\b|\besposizione\b", t)


# categorie delle mostre dalle parole del titolo e della descrizione (prima in eventi_auto.py)
# 20/12/2026 (Stefano 12:32: «Il mare d'inverno», «gli scatti di Giampiero Corelli», era «Pittura»; «rivedi i criteri»):
# parole con i confini (prima «tele» prendeva «telefono», «carta» e «storia» quasi tutto, «moda» «comoda»), le parole della
# fotografia che mancavano (scatti, gigantografie, reportage, photo), il fumetto col disegno come in aggiorna.CAT_ALIAS.
# L'ordine conta solo a parità di indizi: categoria_mostra conta gli indizi (il titolo vale tre volte la descrizione).
CAT_MOSTRE = [
    (r"fotograf|\bfoto\b|\bfotogramm|\bscatt[oi]\b|\bscattat[ei]\b|gigantograf|reportage|fotogiornal|\bpolaroid|"
     r"\bistantane|camera oscura|\bphoto|\bpress photo|wildlife photographer|\bbianco e nero\b|\bobiettivo fotograf|"
     r"\bpellicol|\banalogic|\bimmagini fotografiche", "Fotografia"),
    (r"scultur|scultor|\bstatu[ae]\b|\bbronzi\b|\bterrecotte\b|\bceramic|\bmaiolic|\bporcellan|\bmarmo\b|\bmarmi\b|"
     r"\blegno scolpit|\bpresepi|presepial", "Scultura"),
    (r"\bdesign|\bmoda\b|fashion|\babiti\b|tessil|architett|\bgioiell|\bcostumi di scena|\babiti di scena|\bmaglieri|"
     r"\btessut|\bricam|\bmerletti|\barredi|\boggetti d'uso|\bvetri\b|\bvetro\b", "Design e moda"),
    (r"\bcinema\b|\bfilm\b|cinematograf|\bregist[ai] cinem|\bset\b", "Cinema e spettacolo"),
    (r"archeolog|\begizi|etrusc|(?:età|epoca|villa|antica) romana|antica roma|\bantichi romani|medioev|normann|bizant|\breperti|"
     r"risorgiment|preistor|necropol|grande guerra|\b(?:prima|seconda|ii|i) guerra|guerra mondiale|partigian|"
     r"\bmostra (?:storica|documentaria)|colosso|costantino|imperator|\bcartograf|\bmappe antiche|manoscritt|\bdocumenti\b|"
     r"\bcimeli|\barchivio storico|\bebraism|\bebraic|\btradizion[ei] popolar|\bmonete\b|\bnumismat|\bantiaere", "Storia e archeologia"),
    (r"immersiv|\bexperience\b|multimedial|realtà virtuale", "Esperienze immersive"),
    (r"\bscienz|\btecnolog|\bdinosaur|\bfossil|planetari|astronom|invenzion|\bminerali\b|\bnaturalist|\bbotanic|\binsetti|"
     r"\bfarfalle|\bmacchin[ae]\b|\bmotori\b|\bautomobil", "Scienza e tecnica"),
    (r"\bdisegn[oi]\b|\bgrafic|illustr|\bstamp[ae]\b|incision|acquafort|xilograf|litograf|fumett|\bmanifesti\b|\bcartoon|"
     r"\bsu carta\b|\blibr[oi] d'artista|\btavole\b|\bcalligraf|\bcartoline|\bex libris", "Disegno, grafica e illustrazione"),
    (r"contemporane|installazion|videoart|\bvideo\b|\bneon\b|\bperformance|site.specific|street art|\bmurales|\bgraffit|"
     r"\bregistrazioni sonore|\bsound art|\bdigitale\b|\bmateriali di recupero|\bconcettual", "Arte contemporanea e installazioni"),
    (r"pittur|pittor|dipint|\btele\b|\btela\b|\bolio su|acquerell|affresc|\bquadri\b|\bacrilic|\ba olio\b|\btempera\b|"
     r"\bsmalt[oi]\b|\bpigment|\bsu tavola\b|\bsu lino\b|\bpala d'altare|\bannunciazion|\bnature morte|\bpittric|"
     r"\bcaravagg|\bgentileschi|\bmacchiaiol|\bimpressionis|\bfuturis|\bmetafisic|\bastratt", "Pittura")]
_CAT_RX = [(re.compile(rx), k) for rx, k in CAT_MOSTRE]
# 20/12/2026 (Stefano: «guarda altre parole deducenti»): il nome della sede dice qualcosa solo con poche parole chiare
# (museo archeologico, archivio di Stato, galleria della fotografia…); vale 1, come una parola della descrizione
_SEDE_RX = [(re.compile(rx), k) for rx, k in [
    (r"\bfoto|\bphoto|fotograf", "Fotografia"),
    (r"archeolog|archivio di stato|archivio storico|museo storico|risorgimento|etrusc|ebraismo|museo della guerra", "Storia e archeologia"),
    (r"scultur|gipsoteca|\bceramic", "Scultura"), (r"\bdesign\b|\bmoda\b|tessil|\bvetro\b", "Design e moda"),
    (r"\bscienz|storia naturale|\bnatural[ei]\b|museo della tecnica|planetario", "Scienza e tecnica"),
    (r"\bfumetto|illustrazion|museo della stampa|grafica", "Disegno, grafica e illustrazione"),
    (r"arte contemporanea|\bcontemporary|\bmacro\b|\bpac\b|\bmaxxi\b|\bmart\b", "Arte contemporanea e installazioni"),
    (r"pinacoteca|quadreria|galleria nazionale d'arte antica", "Pittura")]]


def indizi_categoria(titolo, descr="", sede=""):
    """{categoria: punti}: ogni parola guida del titolo vale 3, della descrizione 1."""
    t, d, p = (titolo or "").lower(), (descr or "").lower(), {}
    if sede: d = d.replace(sede.lower(), " ")   # «Mostra a Cinema Capitol»: il nome della sede non dice la categoria…
    for rx, k in _SEDE_RX:   # …salvo le parole chiare di _SEDE_RX
        if rx.search((sede or "").lower()): p[k] = p.get(k, 0) + 1
    for rx, k in _CAT_RX:
        n = 3 * len(rx.findall(t)) + len(rx.findall(d))
        if n: p[k] = p.get(k, 0) + n
    return p


def categoria_mostra(titolo, descr="", attuale="", sede=""):
    """La categoria di una mostra dai fatti scritti. Se la categoria attuale (della fonte o di un giro di prima) non ha
    nessun indizio nel testo e un'altra sì, vince quella con più indizi; se l'attuale ha indizi resta (la fonte sa di più).
    Senza nessun indizio resta l'attuale; se non c'è, "" (chi chiama decide)."""
    p = indizi_categoria(titolo, descr, sede)
    if attuale and p.get(attuale): return attuale
    if not p: return attuale or ""
    ordine = [k for _, k in CAT_MOSTRE]
    meglio = max(p, key=lambda k: (p[k], -ordine.index(k)))
    # una categoria precisa data dalla fonte (Fotografia, Scultura…) cede solo a indizi chiari: una parola nel titolo o due
    # nella descrizione; «Pittura» e «Arte contemporanea» erano spesso solo il ripiego dei programmi e cedono a un indizio
    if attuale and attuale not in CAT_RIPIEGO and p[meglio] < 2: return attuale
    return meglio


CAT_RIPIEGO = {"Pittura", "Arte contemporanea e installazioni"}

# 20/12/2026 (Stefano: «crea i presupposti perché d'ora innanzi tutto sia ben catalogato»): per le mostre senza nessuna
# parola guida nella scheda, scripts/categorie_fonti.py legge una volta la pagina della fonte e, se non basta, l'artista su
# Wikidata; il risultato resta qui e vale a ogni giro di aggiorna.py.
CAT_FONTI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "categorie_fonti.json")
_MEM_FONTI = None


def chiave_fonti(m):
    t = re.sub(r"[^a-z0-9]+", " ", (m.get("titolo") or "").lower()).strip()[:80]
    return f"{(m.get('fonte') or '').strip()}#{t}"


def categoria_da_fonti(m):
    """la categoria trovata da categorie_fonti.py per questa mostra, o "" """
    global _MEM_FONTI
    if _MEM_FONTI is None:
        try: _MEM_FONTI = json.load(open(CAT_FONTI, encoding="utf-8"))
        except (OSError, ValueError): _MEM_FONTI = {}
    return (_MEM_FONTI.get(chiave_fonti(m)) or {}).get("categoria", "")


def come_mostra(e, CAT=None):
    """Una scheda degli Spettacoli che è una mostra, nel formato di mostre.js (19/12/2026)."""
    testo = ((e.get("artista") or "") + " " + (e.get("descrizione") or "")).lower()
    cat = categoria_mostra(e.get("artista"), e.get("descrizione"), "", e.get("luogo")) or "Pittura" if CAT is None else \
        next((k for rx, k in CAT if re.search(rx, testo)), "Pittura")
    return {"id": "", "titolo": e.get("artista", ""), "sede": e.get("luogo", ""), "citta": e.get("citta", ""), "inizio": e.get("data", ""),
            "fine": e.get("fino") or e.get("data", ""), "categoria": cat, "descrizione": e.get("descrizione", ""), "ingresso": "da verificare",
            "orari": "", "fonte": e.get("fonte", ""), "sito": e.get("sito_luogo", ""), "biglietti": e.get("biglietti", ""),
            "biglietti_tipo": e.get("biglietti_tipo", ""), **({"indirizzo": e["indirizzo"]} if e.get("indirizzo") else {})}


SI_INCONTRO = re.compile(r"(?i)\bincontr[oi]\b|\bconferenz|\bpresentazion|\btalk\b|\bdialog|\bconversazion|\blezion|\bconvegn|\bseminari|"
    r"\bciclo di\b|tavola rotonda|\breading\b|presentazione del libro|\bautor[ei]\b|\bintervist|\bdibattit|\bpublic program")


def tipo_non_incontro(titolo, descr=""):
    """19/12/2026: negli Incontri c'erano mostre e visite guidate (Musica da vedere, «la mostra fotografica…»). «mostra», «visita»,
    «altro» o "" se è un incontro; una parola da incontro (incontro, conferenza, presentazione, lezione, libro…) lo lascia lì."""
    t = titolo or ""; d = (descr or "")[:220]
    if SI_INCONTRO.search(t) or SI_INCONTRO.search(d): return ""
    return tipo_non_spettacolo(titolo, descr)


def _parole(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z0-9]+", s) if len(w) > 3 and w not in ("mostra", "della", "delle", "dello", "nella", "nelle", "museo")}


def mostra_gia(m, elenco):
    """La mostra m (formato mostre.js) c'è già nell'elenco? Stesso criterio di stessa_mostra, più: stessa sede (inizio del nome)
    e almeno tre parole del titolo in comune («Klimt, Schiele, Kokoschka e il corpo…» al Muvec = «Klimt, Schiele e Kokoschka:
    il corpo diventa protagonista…» al MUVEC – Casa delle Contemporaneità)."""
    a = _parole(m.get("titolo"))
    sa = _parole(m.get("sede"))
    for x in elenco:
        b = _parole(x.get("titolo"))
        if stessa_mostra(a, b, (m.get("sede"), m.get("inizio"), m.get("fine")), (x.get("sede"), x.get("inizio"), x.get("fine"))): return True
        if len(a & b) >= 3 and (sa & _parole(x.get("sede"))): return True
    return False


def fuori_spettacoli(titolo, descr=""):
    return bool(tipo_non_spettacolo(titolo, descr))


# 22/12/2026 (Stefano 11:22: «fonti stabilizzate per ogni provincia e comune… quanti più eventi possibili»): le agende
# pubbliche con il TIPO scritto dalla fonte (Trentino Cultura «Mostra», «Incontri e convegni»; comuni «Spettacolo teatrale»;
# Alto Adige «Musica/Danza»). Il tipo della fonte vale più delle parole del titolo: una mostra va nelle Mostre anche se nel
# titolo non c'è scritto «mostra», un incontro negli Incontri, un mercatino da nessuna parte. L'ordine conta.
_SP_TIPO = r"teatr|concert|music|danza|ballett|spettacol|\bopera\b|liric|cabaret|comic|circo|musical"
TIPI_FONTE = [
    (r"mostr[ae]|esposizion|exhibition|\barte\b", "mostra"),
    (r"visit[ae]|escursion|passeggiat|itinerar|trekking", "visita"),
    (_SP_TIPO, "spettacolo"),
    (r"incontr|convegn|conferenz|presentazion|\blibr|letteratur|letterar|dibattit|seminar|lettur|\btalk", "incontro"),
    (r"cinema|\bfilm|proiezion|laborator|\bcors[oi]\b|mercat|sagr[ae]|fier[ae]|sport|gastronom|degustazion|formazione|workshop|religio|"
     r"politic|istituzional|social|commercial|tradizion|folclor|folklor|\bfest[ae]\b|benessere|natura", "altro"),
]


def tipo_fonte(categorie):
    """«spettacolo», «mostra», «visita», «incontro», «altro» dal tipo scritto dalla fonte; "" se non lo dice o non si
    capisce. «Teatro/Cinema» insieme (Alto Adige) non dice se è uno spettacolo o un film: resta "" e decide il titolo."""
    t = (categorie or "").lower()
    if re.search(r"cinema|\bfilm|proiezion", t) and re.search(_SP_TIPO, t): return ""
    for rx, k in TIPI_FONTE:
        if re.search(rx, t): return k
    return ""


def tipo_agenda(titolo, descr="", corpo=""):
    """Per le agende pubbliche che NON scrivono il tipo (siti dei comuni col tema nazionale): il tipo dalle parole. Oltre
    alle regole prudenti di tipo_non_spettacolo, qui è «mostra» anche se il titolo dice mostra o esposizione, o se la
    descrizione COMINCIA così («Mostra antologica dedicata al pittore», «Reportage fotografico…»), o se il testo lungo
    della scheda («corpo») lo dice chiaramente («la mostra…», «in esposizione»); «incontro» se il titolo ha una parola da incontro. Una parola da spettacolo (concerto, commedia…) lo lascia agli Spettacoli."""
    k = tipo_non_spettacolo(titolo, descr)
    if k: return k
    t, d = titolo or "", descr or ""
    if SI_SP.search(t) or SI_SP.search(d[:220]): return ""
    if re.search(r"(?i)\bmostra\b|\besposizione\b", t) or re.match(r"(?i)\W*(?:mostra|esposizione|reportage fotografico|rassegna fotografica|personale di|collettiva)\b", d):
        return "mostra"
    # il testo lungo della scheda («Cos'è»): solo frasi che dicono chiaramente che è una mostra
    if re.search(r"(?i)\b(?:la|una|questa) mostra\b|\bmostra (?:antologica|fotografica|personale|collettiva|dedicata|di pittura|d'arte)\b|\binaugurazione della mostra\b|\bin esposizione\b", (corpo or "")[:500]) \
            and not SI_SP.search((corpo or "")[:220]):
        return "mostra"
    if SI_INCONTRO.search(t): return "incontro"
    return ""


COMUNE_NO = re.compile(r"(?i)\bpasseggiat|\bcamminat|\bmarcia\b|lettur[ae] animat|legge ?re\b|kamishibai|aperte le porte|\bpresepe\b|casa (?:di babbo|degli elfi)|"
    r"in museo\b|vacanze in famiglia|^(?:il )?natale a [A-Z]|^festività 20|tutti gli eventi|meditazione|incontra l.autor|presentazione del libro|visita guidata|"
    r"\bpremio\b|karaoke|\btombola|\bcenone\b")


def genere_con_tipo(c, e, TIPO_G, genere_mb):
    """Come genere_evento, ma tiene conto del tipo scritto dalla fonte (campo «tipo_fonte» dell'evento). Mercatini, corsi,
    film e incontri non sono spettacoli (gli incontri li prende scripts/incontri_auto.py dalla stessa agenda); mostre e
    visite ricevono un genere di passaggio perché vanno nella loro sezione; per gli spettacoli il genere viene dal titolo
    e, se dal titolo non si riconosce, dal tipo."""
    tf = e.get("tipo_fonte") or ""
    if tf in ("altro", "incontro"): return f"{tf}, tipo scritto dalla fonte"
    if tf in ("mostra", "visita"):
        if c.get("metodo") == "comune" and re.search(r"(?i)casa (?:di babbo|degli elfi)|tutti gli eventi|^lago di garda lombardia$", e["titolo"]): return "non è una visita (agenda del Comune)"
        return "Pop e altra musica", ""
    if c.get("metodo") == "comune" or "turismo" in str(c.get("url") or ""):
        # 27/12/2026 (prova generale): nelle agende dei Comuni 23 voci su 23 lunghe 6 giorni o più erano pagine-contenitore
        # («Natale a Peschiera 2026», «Tutti gli eventi di Marsala», «Corsi teatrali»), mai uno spettacolo con la sua data
        import datetime as _dt
        try: lunga = (_dt.date.fromisoformat(str(e.get("fino") or e["data"])[:10]) - _dt.date.fromisoformat(str(e["data"])[:10])).days >= 6
        except (KeyError, ValueError): lunga = False   # muto: senza date leggibili decide il resto della catena
        if lunga: return "pagina che raccoglie più eventi, non uno spettacolo con la sua data"
        if COMUNE_NO.search(e["titolo"]): return "non è uno spettacolo (agenda del Comune)"
    if tf == "spettacolo":
        # una «stagione» o una rassegna di mesi (Trentino Cultura: «Teatro comunale di Pergine», da settembre a maggio) non è
        # uno spettacolo con la sua data: fuori. Uno spettacolo dura una sera o pochi giorni di repliche.
        try:
            import datetime as _dt
            if (_dt.date.fromisoformat(str(e.get("fino") or e["data"])[:10]) - _dt.date.fromisoformat(str(e["data"])[:10])).days > 14:
                return "rassegna o stagione intera, non uno spettacolo con la sua data"
        except (KeyError, ValueError): pass   # muto: senza date leggibili decide il resto della catena
        gt = genere_evento(c, dict(e, categorie=""), TIPO_G, genere_mb)
        if gt == "genere non riconoscibile": gt = genere_da_tipo(e.get("categorie", ""), e["titolo"], TIPO_G, genere_mb) or gt
        return gt
    return genere_evento(c, e, TIPO_G, genere_mb)


def genere_da_tipo(categorie, titolo, TIPO_G, genere_mb):
    """Genere e tipo di uno spettacolo quando lo dice solo il tipo della fonte («Teatro», «Concerti», «Danza»): si usa
    dopo genere_evento, per ciò che dal titolo non si riconosce. None se il tipo non parla di spettacoli."""
    t = (categorie or "").lower()
    if re.search(r"danza|ballett", t): return "Teatro", "Danza"
    if re.search(r"\bopera\b|liric", t): return "Teatro", "Opera"
    if re.search(r"musical", t): return "Teatro", "Musical"
    if re.search(r"cabaret|comic", t): return "Teatro", "Comicità"
    if re.search(r"teatr|spettacol|circo", t): return "Teatro", "Prosa"
    if re.search(r"concert|music", t):
        g = genere_mb(titolo) or "Pop e altra musica"
        return g, TIPO_G.get(g, "")
    return None


_MUSICISTI = {}


def chiave_nome(t):
    return re.sub(r"\W+", " ", (t or "").lower()).strip()


def musicista_noto(titolo, schede=None):
    """27/12/2026 (Teatro Galleria di Legnano: De Gregori, Nomadi e Masini usciti come «Prosa»): chi nelle altre schede della
    guida suona, suona anche qui. Vale con almeno tre concerti (Pop, Rock, Jazz) e più del doppio delle volte che è teatro."""
    if schede is None:
        if not _MUSICISTI:
            import glob
            casa = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            for f in [os.path.join(casa, "eventi.js")] + glob.glob(os.path.join(casa, "*", "eventi.js")):
                try:
                    t = open(f, encoding="utf-8").read(); _conta_musica(json.JSONDecoder().raw_decode(t[t.index("{"):])[0].get("eventi", []), _MUSICISTI)
                except (ValueError, AttributeError): pass   # muto: un file che non è un elenco di eventi
            _MUSICISTI.setdefault("", {})
        conti = _MUSICISTI
    else: conti = _conta_musica(schede, {})
    n = conti.get(chiave_nome(titolo)) or {}
    suona = {g: v for g, v in n.items() if g != "Teatro"}
    return max(suona, key=suona.get) if sum(suona.values()) >= 3 and sum(suona.values()) > 2 * n.get("Teatro", 0) else ""


def _conta_musica(schede, conti):
    for x in schede:
        g = x.get("genere") if x.get("genere") in ("Teatro", "Pop e altra musica", "Rock", "Jazz") else ""
        if g and len(chiave_nome(x.get("artista"))) > 3:
            n = conti.setdefault(chiave_nome(x["artista"]), {}); n[g] = n.get(g, 0) + 1
    return conti


_PAROLE_CLUB = {"club", "disco", "discoteca", "dinner", "live", "the", "di", "del", "della", "la", "il", "le", "lo", "hotel", "bar"}


def stesso_club(x, y):
    """31/12/2026: «Rock Planet» e «Rock Planet Club», «AMNESIA Milano» e «Amnesia» nello stesso comune sono lo stesso locale:
    le parole che contano dell'uno stanno tutte nell'altro."""
    if (x.get("citta") or "") != (y.get("citta") or ""): return False
    via = _PAROLE_CLUB | set(re.findall(r"\w+", (x.get("citta") or "").lower())) | {"rome", "milan"}
    a, b = ({w for w in re.findall(r"\w+", (e.get("luogo") or "").lower())} for e in (x, y))
    if a == b: return True
    a, b = a - via, b - via
    return bool(a and b) and (a <= b or b <= a)


def genere_evento(c, e, TIPO_G, genere_mb):
    """16/12/2026 (Stefano 12:48: «vedi bene la classificazione»): genere e tipo di uno spettacolo letto dal calendario di un
    luogo (dati/locali_sito.json, scripts/locali_sito.py). Restituisce (genere, tipo), oppure una stringa col motivo se non è
    uno spettacolo. Un teatro che ospita concerti li mette nella musica (prima: «Teatro»); un'agenda mista non indovina il
    genere di ciò che non si riconosce (prima: «Pop e altra musica» per le luci di Montecassino)."""
    mus = c.get("misto") or c.get("genere") == "Teatro"
    low = (e["titolo"] + " " + e.get("categorie", "")).lower()
    d200 = low + " " + (e.get("descrizione") or "")[:200].lower()
    dlow = low + " " + (e.get("descrizione") or "")[:300].lower()
    if non_spettacolo(e["titolo"], e.get("descrizione") or ""): return "non è uno spettacolo"
    if re.search(r"stand[- ]?up|comedy|(?<!cos)(?<!os)comic|cabaret", low): return "Teatro", "Comicità"
    if re.search(r"\bdj\b|dj set|party|clubbing|\bnight\b|serata", low) and c.get("genere") != "Teatro": return "Serate e club", "Serata"
    if re.search(r"danza|balletto|dance company", low) and c.get("genere") == "Teatro": return "Teatro", "Danza"
    if re.search(r"\bopera\b|lirica", low) and c.get("genere") in ("Teatro", "Classica"): return "Teatro", "Opera"
    if mus and re.search(r"musical", low): return "Teatro", "Musical"
    if mus and re.search(r"gospel|tribut|cover band|zampogn", low): return "Pop e altra musica", TIPO_G.get("Pop e altra musica", "")   # 7/12: non è classica
    if mus and re.search(r"pianofort|violin|violoncell|orchestra|filarmonic|quartet|\bcoro\b|polifonic|\btrio\b|ensemble|sinfoni|concerto|musicisti|academy|conservatorio", low): return "Classica", TIPO_G.get("Classica", "")
    if c.get("misto") and re.search(r"\bballett|schiaccianoci", d200): return "Teatro", "Danza"   # 14/12/2026: agende miste (mentelocale)
    if c.get("misto") and re.search(r"\bspettacol|commedi|monolog|\bregia\b|\bprosa\b|teatral", d200): return "Teatro", "Prosa"   # 14/12/2026: le commedie non sono «musica»
    if mus and re.search(r"pink floyd|tribute|queen|beatles|rock", low): return "Rock", TIPO_G.get("Rock", "")
    if mus and re.search(r"\bjazz\b|\bblues\b|\bsoul\b|\bfunk\b|swing", low): return "Jazz", TIPO_G.get("Jazz", "")
    if e.get("genere"): return e["genere"], e.get("tipo_genere") or TIPO_G.get(e["genere"], "")   # 14/12/2026: genere scritto dalla fonte (Citynews)
    if c.get("misto") and not re.search(r"\blive\b|dal vivo|in concerto|\bband\b|cantautor|cantant|musica|music\b|\bdj\b|serata|tour\b|recital", dlow):
        return "genere non riconoscibile"   # 16/12/2026: agenda mista, nessun segno di spettacolo: fuori, e si scrive
    if mus:
        g = musicista_noto(e["titolo"])
        if g: return g, TIPO_G.get(g, "")
    if c.get("genere"): return c["genere"], c.get("tipo") or TIPO_G.get(c["genere"], "")
    if (e.get("ora") or "") >= "23:00": return "Serate e club", "Serata"
    g = genere_mb(e["titolo"]) or "Pop e altra musica"
    return g, TIPO_G[g]


# --- teatri dei circuiti regionali (26/12/2026) ---
def stessa_serata(titolo_in_guida, chi, tok):
    """Stesso teatro e stessa sera: la guida ha il nome dell'artista («Nuzzo e Di Biase»), il circuito il titolo dello spettacolo
    e il nome fra gli interpreti. È la stessa serata: niente seconda scheda."""
    a, b = tok(titolo_in_guida), tok(chi or "")
    return bool(a and b) and (a <= b or b <= a)


def stessa_sala_e_ora(e, x):
    """26/12/2026 (Lyrick di Assisi: «Titizé» e «Compagnia Finzi Pasca»; Velletri: «Bodies and Notes» e «Corpi e note»): stesso
    luogo, stesso giorno, stessa ora scritta da due siti diversi è lo stesso spettacolo, anche se il titolo non somiglia. Dello
    stesso sito no: un teatro con due sale. Vale anche il titolo attaccato («Cortocircuito» / «Corto circuito»)."""
    if (e.get("luogo"), e.get("citta"), e.get("data")) != (x.get("luogo"), x.get("citta"), x.get("data")): return False
    sito = lambda f: re.sub(r"^https?://(?:www\.)?([^/]*).*$", r"\1", f or "")  # noqa: E731
    corto = lambda s: "".join(_parole_luogo(s))  # noqa: E731
    a, b = sorted((corto(e.get("artista")), corto(x.get("artista"))), key=len)
    if len(a) >= 8 and a in b: return True
    return e.get("ora") == x.get("ora") and bool(re.match(r"\d", x.get("ora") or "")) and sito(e.get("fonte")) != sito(x.get("fonte"))


LUOGO_VUOTE = set("teatro teatri cinema cine cineteatro il lo la le i gli di del dello della dei degli delle de d l a al citta e".split())
LUOGO_COMUNI = set("comunale civico sociale nuovo piccolo auditorium sala biblioteca centro civica municipale parrocchiale palazzetto sport".split())


def _parole_luogo(t):
    import unicodedata
    t = "".join(ch for ch in unicodedata.normalize("NFD", (t or "").lower()) if not unicodedata.combining(ch))
    return [w for w in re.findall(r"[a-z0-9]+", t) if len(w) > 1]


def nucleo_luogo(nome, comune):
    """Le parole che distinguono un teatro: «Teatro Civico Schio» a Schio → {civico}; «Teatro R. Pascutto» → {pascutto}."""
    return set(_parole_luogo(nome)) - LUOGO_VUOTE - set(_parole_luogo(comune))


def stesso_teatro(a, b, comune):
    """Due nomi dello stesso teatro nello stesso comune: uguali le parole che contano, o in comune una parola propria."""
    if (" al " in a.lower()) != (" al " in b.lower()) and nucleo_luogo(a, comune) == nucleo_luogo(b, comune): return False   # a Palermo «Teatro Al Massimo» non è il «Teatro Massimo»
    ca, cb = set(re.findall(r"\b\d+\b", a)), set(re.findall(r"\b\d+\b", b))
    if ca and cb and ca != cb: return False   # 26/12/2026: il «Teatro 7» di Roma non è il «Teatro 1» di Cinecittà World
    dentro = r"(?i)\b(?:sale|sala|ridotto|foyer)\b.*\bd(?:i|el|ello|ella)\b.*\bteatro\b"
    if bool(re.search(dentro, a)) != bool(re.search(dentro, b)): return False   # 27/12/2026: le «Sale Apollinee del Teatro La Fenice» non sono il «Teatro La Fenice»
    na, nb = nucleo_luogo(a, comune), nucleo_luogo(b, comune)
    if na == nb: return bool(na) or _parole_luogo(a) == _parole_luogo(b)
    return bool((na & nb) - LUOGO_COMUNI) and (na <= nb or nb <= na or (na - LUOGO_COMUNI) == (nb - LUOGO_COMUNI))


def luogo_del_circuito(nome, comune, in_guida):
    """Il nome del teatro da scrivere: quello già in guida per lo stesso teatro di quel comune (in_guida: {(luogo, comune):
    quante schede}); altrimenti il suo, col comune se da solo non dice quale («Teatro Comunale» → «Teatro Comunale di Thiene»)."""
    if any(l.lower() == nome.lower() and k == comune for l, k in in_guida): return next(l for l, k in in_guida if l.lower() == nome.lower() and k == comune)
    c = [(n, l) for (l, k), n in in_guida.items() if k == comune and stesso_teatro(nome, l, comune)]
    if c: return max(c, key=lambda x: (x[0], -len(x[1])))[1]
    if not re.search(r"\d", nome) and nucleo_luogo(nome, comune) <= LUOGO_COMUNI and not (set(_parole_luogo(comune)) - LUOGO_VUOTE) & set(_parole_luogo(nome)): return f"{nome} di {comune}"
    return nome


def comune_vero(e, x, capoluogo):
    """26/12/2026 (Marche: il Teatro Feronia di San Severino e il Persiani di Recanati erano «a Macerata»): una scheda messa nel
    capoluogo da un'agenda che non scrive il comune prende teatro e comune dal circuito, se è lo stesso teatro. Vero se cambia."""
    if e.get("citta") != capoluogo or x.get("citta") in ("", None, capoluogo): return False
    a, b = nucleo_luogo(e["luogo"], x["citta"]), nucleo_luogo(x["luogo"], x["citta"])
    if not (((a & b) - LUOGO_COMUNI) or a == b): return False
    e["luogo"], e["citta"] = x["luogo"], x["citta"]
    return True


# nomi che hanno tanti teatri d'Italia: da soli non dicono il comune (il Teatro Astra è a Schio e anche a Vicenza)
LUOGO_DIFFUSI = set("astra italia verdi giuseppe rossini gioachino concordia politeama eliseo ariston apollo goldoni carlo garibaldi puccini giacomo manzoni alfieri dante excelsior don bosco fenice moderno odeon corso splendor metropolitan massimo umberto margherita regina europa impero centrale parco popolo accademia arena stabile storico san santa".split())


def comune_dal_luogo(nome, comune, capoluogo, in_guida):
    """Il comune di una scheda nuova arrivata «nel capoluogo»: se in guida lo stesso teatro, col suo nome proprio, sta solo in un
    altro comune della provincia, vale quello (Teatro Vaccaj → Tolentino, non Macerata)."""
    if comune != capoluogo or not re.match(r"(?i)(cinema |cine)?teatro\b", nome or ""): return comune
    if any(k == capoluogo and stesso_teatro(nome, l, capoluogo) for (l, k) in in_guida): return comune
    altri = {k for (l, k) in in_guida if k and k != capoluogo and nucleo_luogo(nome, k) - LUOGO_COMUNI - LUOGO_DIFFUSI and stesso_teatro(nome, l, k)}
    return altri.pop() if len(altri) == 1 else comune


def al_luogo(luogo):
    """«al Teatro Garau», «all'Auditorium Comunale», «alla Rocca», «alle Sale Apollinee»."""
    p = (luogo or "").split(" ")[0].lower()
    if p[:1] in "aeiouàèéìòù": return f"all'{luogo}"
    if p in ("biblioteca", "sala", "rocca", "chiesa", "villa", "tecnogas", "casa", "corte", "palestra", "fondazione"): return (f"al {luogo}" if p == "tecnogas" else f"alla {luogo}")
    if p == "sale": return f"alle {luogo}"
    return f"al {luogo}"


def frase_circuito(e, luogo, comune, coda):
    """La descrizione di uno spettacolo di circuito, dai soli fatti: chi c'è in scena, dove e quando."""
    import datetime
    G = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
    M = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
    a, b = datetime.date.fromisoformat(e["data"]), datetime.date.fromisoformat(e.get("fino") or e["data"])
    if a == b: q = f"{G[a.weekday()]} {a.day}{'°' if a.day == 1 else ''} {M[a.month - 1]}" + (f" alle {e['ora']}" if e.get("ora") else "")
    elif a.month == b.month: q = f"dal{'l’' if a.day in (8, 11) else ' '}{a.day} al{'l’' if b.day in (8, 11) else ' '}{b.day} {M[a.month - 1]}"
    else: q = f"dal{'l’' if a.day in (8, 11) else ' '}{a.day} {M[a.month - 1]} al{'l’' if b.day in (8, 11) else ' '}{b.day} {M[b.month - 1]}"
    chi = re.sub(r"\s+", " ", e.get("chi") or "").strip(" ,;.")
    if chi.isupper(): chi = chi.title()
    if not (3 <= len(chi) <= 140) or re.search(r"(?i)\b(regia|testo|drammaturgia|scritto|coreografi|produzione|ideazione|tratto da|di e con|con|musiche)\b", chi) or chi.lower() in e["titolo"].lower(): chi = ""
    if _parole_luogo(luogo) == _parole_luogo(comune): dove = f"{'ad' if comune[:1] in 'AÀ' else 'a'} {comune}"   # 26/12/2026: la fonte dà solo il paese («serata al Tolmezzo (Tolmezzo)»)
    else: dove = al_luogo(luogo) + ("" if set(_parole_luogo(comune)) <= set(_parole_luogo(luogo)) else f", {'ad' if comune[:1] in 'AÀ' else 'a'} {comune},")
    return (f"In scena {chi}, {dove} {q}. {coda}" if chi else f"Appuntamento {dove} {q}. {coda}").replace(",,", ",")


def stessa_mostra(t1, t2, dove1, dove2):
    """Due mostre sono la stessa se i titoli (insiemi di parole) coincidono per il 60%, oppure, nella stessa sede con le
    stesse date, per il 40%. 17/12/2026: arte.it ha due schede per il MAXXI, «Il Villaggio Olimpico di Roma. Il mondo in
    300.000 mq» e «… in trecentomila metri quadri» (57%), entrate due volte nella prova del giro."""
    if not t1 or not t2:
        return False
    q = len(t1 & t2) / max(1, min(len(t1), len(t2)))
    if q >= 0.6:
        return True
    norm = lambda d: tuple((x or "").strip().lower() for x in d)
    return q >= 0.4 and norm(dove1) == norm(dove2) and all(dove1)


def ora_dal_testo(t):
    """L'ora dello spettacolo scritta nella descrizione («… ore 21», una sola), o "": non l'apertura porte, la cassa, un periodo."""
    t = t or ""
    if re.search(r"(?i)\bporte\b|biglietter|\bcassa\b|prevendit|\bdalle\b|\bfino\b|aperitiv|\bcena\b|\bprove\b|\brepliche?\b", t): return ""
    o = {(int(h), m or "00") for h, m in re.findall(r"(?i)\bore\s+(\d{1,2})(?:[:.](\d\d))?(?![\d])", t)}
    h, m = next(iter(o)) if len(o) == 1 else (0, "")
    return f"{h:02d}:{m}" if 10 <= h < 24 and m < "60" else ""


def arte_da_controllare(letti, aggiunti, scarti, nazionali):
    """24/12/2026: l'allarme «arte.it: N mostre lette e nessuna aggiunta né riconosciuta» scattava a ogni giro in 43 province
    piccole, dove è normale: le mostre lette sono quasi tutte quelle delle pagine nazionali (tutta Italia) e nessuna è della
    provincia. È da controllare solo se la pagina della provincia ha dato mostre sue (più di 3 oltre le nazionali) oppure se
    gli scarti hanno un motivo diverso da «fuori perimetro»."""
    if not letti or aggiunti or scarti.get("già in guida"): return False
    return (letti - nazionali) > 3 or any(k != "fuori perimetro" for k in scarti)


def cosedicasa_link(h):
    """Gli indirizzi delle schede delle mostre in una pagina di cosedicasa.com (provincia o regione), nell'ordine della pagina.
    24/12/2026: nelle pagine per regione i link «/mostre/regione/lombardia» venivano tagliati a «/mostre/regione» e presi per
    una scheda (un 404 a ogni giro): una scheda è un nome solo dopo /mostre/, non «provincia», «regione» o «mese»."""
    out = []
    for l in re.findall(r'href="?(https://www\.cosedicasa\.com/mostre/(?!(?:provincia|regione|mese)\b)[a-z0-9][a-z0-9-]+)/?(?=["\s>?#])', h or ""):
        if l not in out: out.append(l)
    return out


def comune_di_un_luogo_noto(luogo, eventi, comuni):
    """Il comune di un luogo dalle altre schede della provincia («Teatro G. Rossini» come «Teatro Rossini», Pesaro) o "" se
    non si sa o se le schede dicono due comuni diversi."""
    import unicodedata
    def parole(s):
        s = "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if not unicodedata.combining(c))
        return {w for w in re.sub(r"[^a-z0-9]+", " ", s).split() if len(w) > 3} - {"teatro", "comunale", "auditorium", "cinema", "sala", "piazza", "chiesa", "palazzo", "museo", "centro", "della", "delle", "degli"}
    p = parole(luogo)
    trovati = {e["citta"] for e in eventi if e.get("citta") in comuni and p and parole(e.get("luogo")) and (p <= parole(e["luogo"]) or parole(e["luogo"]) <= p)}
    return trovati.pop() if len(trovati) == 1 else ""

