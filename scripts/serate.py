"""Serate nei club (Bologna, Milano, Firenze, riviera di Ravenna) dai calendari mensili di technoairlines.com.

Uso: python3 scripts/serate.py            (scarica e scrive serate.js e milano/serate.js)
     python3 scripts/serate.py --file X.html bo   (prova su una pagina già scaricata)

Fonte: https://www.technoairlines.com/events/<bologna|milan>/AAAA-MM (permesse dal robots.txt,
che consente esplicitamente anche ClaudeBot/Claude-User). Ogni pagina ha l'elenco completo in HTML
(titolo, locale, ora; la data è in fondo all'indirizzo della serata) e i dati strutturati
(schema.org MusicEvent) per una parte delle serate: da questi prendiamo artisti e link ai biglietti
(Resident Advisor). Si leggono il mese in corso e i due successivi, una pagina ogni 2 secondi.

Scrive window.SERATE_DATA={"aggiornato","fonte","serate":[...]} con lo stesso formato degli
eventi (genere "Serate e club"): la pagina le unisce agli spettacoli e salta quelle già presenti
(stesso giorno e stesso locale). Non tocca eventi.js.
"""
import datetime, os, html, json, re, sys, time, urllib.request

UA = "AchEventsGuide/1.0 (+https://achevents.com)"
CITTA = {"bo": ("bologna", "Bologna", "serate.js"), "mi": ("milan", "Milano", "milano/serate.js"),
         # 30/11/2026 (Stefano: «per Bologna Milano Faenza Firenze cerca quanti più locali modello club possibile»):
         # anche Firenze e la riviera di Ravenna (pagina «Milano Marittima» del sito: Cervia, Ravenna e lidi)
         "fi": ("florence", "Firenze", "firenze/serate.js"), "ra": ("milano-marittima", "Cervia", "ravenna/serate.js")}
# 6/12/2026: le altre città prendono la pagina dal codice «techno» in citta_cfg.py (la sonda di nuova_provincia lo prova),
# così una provincia nuova ha le serate senza toccare questo file. Le città piccole: pagina vuota = normale.
try:
    import os as _os
    sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    import citta_cfg as _CC
    for _k, _v in _CC.CITTA.items():
        if _v.get("techno") and _k not in CITTA:
            CITTA[_k] = (_v["techno"], _v["nome"], f"{_v['cartella']}/serate.js")
except ImportError:
    _CC = None
# comuni accettati per la pagina di una città (il resto di quella pagina è fuori dalla nostra provincia); vuoto = tutti
COMUNI_OK = {"ra": {"cervia", "milano marittima", "pinarella", "ravenna", "marina di ravenna", "lido di classe", "lido adriano",
                    "punta marina", "faenza", "lugo", "russi", "bagnacavallo"}}
if _CC:
    for _k in _CC.CITTA:
        if _k not in COMUNI_OK:   # 14/12/2026: per tutte, servono anche alle pagine di zona
            COMUNI_OK[_k] = {c.lower() for c in _CC.comuni(_k)} | set(_CC.CITTA[_k].get("alias", {}))
NOMI_CITTA = {"": None, "Bologna": None, "Milan": None, "Milano": None, "Florence": None, "Firenze": None,
              "Milano Marittima": "Cervia", "Pinarella": "Cervia", "Marina di Ravenna": "Ravenna", "Lido di Classe": "Ravenna",
              "Lido Adriano": "Ravenna", "Punta Marina": "Ravenna"}
# frazioni e località delle province di citta_cfg → comune (es. «Lido degli Estensi» → Comacchio)
ALIAS = {a: c for v in (_CC.CITTA.values() if _CC else []) for a, c in v.get("alias", {}).items()}
# città piccole: una pagina senza serate è normale, non un allarme
PICCOLE = {"fi", "ra"} | ({k for k in (_CC.CITTA if _CC else {}) if k not in ("fi", "ra")})
SCARTA_LUOGHI = re.compile(r"^(tba|secret location.*|unnamed.*|location segreta.*)$", re.I)
# nomi dei locali come li scriviamo già nel sito
RINOMINA = {"Dumbo": "DumBO", "DURO": "Duro", "Apollo Club": "Apollo Milano", "BIKO": "Biko", "Tunnel": "Tunnel Club",
            "Kindergarten": "Kindergarten Club", "Alcatraz Milano": "Alcatraz", "Circolo Masada + Circolo Amelia": "Masada"}
# locali fuori città che conosciamo (il resto della pagina "milan" è Milano città)
COMUNE = {"Circolo Magnolia": "Segrate", "Bagno Mundial": "Bologna"}


def scarica(url):
    r = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace")


def dati_strutturati(t):
    """url della serata -> MusicEvent dei dati schema.org della pagina."""
    out = {}
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("@type") == "ItemList":
            for x in d.get("itemListElement", []):
                it = x.get("item") or {}
                if it.get("url"): out[it["url"]] = it
    return out


def nomi_dal_titolo(titolo):
    """5/12/2026: chi suona, preso dal titolo quando le schede di technoairlines non lo dicono a parte (nel titolo c'è quasi
    sempre: «Maze pres. Grem, Hugo, Nico», «ORGIA TAPES with EROB, Fera», «Eclettica Xmas: DJ Rou, Ugo Leone»,
    «Prieste5s - Gilles Barberis - Araukana»). Senza nomi la scheda diceva solo «Serata di musica elettronica.»."""
    t = re.sub(r"\s+", " ", titolo or "").strip()
    m = re.search(r"\b(?:pres\.?|presents|with|w/|feat\.?|ft\.?|b2b)\s+(.+)$", t, re.I) or re.search(r"^[^:]{2,40}:\s*(.+)$", t)
    if m:
        coda = m.group(1)
    elif t.count(" - ") >= 2 or re.search(r",\s", t):
        coda = t
    else:
        return []
    pezzi = [x.strip(" .") for x in re.split(r",|\s[-–]\s|\s+&\s+|\s+b2b\s+|\s+x\s+|\s+\+\s+|\s+e\s+", coda) if x.strip(" .")]
    vieta = re.compile(r"^(tba|tbc|special guests?|guests?|more|and more|altri|xmas|nye|party|night|club|day|warm ?up|closing)$", re.I)
    return [x for x in pezzi if 1 < len(x) <= 40 and not vieta.match(x)][:5]


def lineup_pagina(h):
    """8/12/2026 (schede vuote di Roma e Napoli): la pagina della singola serata dice «Lineup: DE:MA, Ireen Amnes, David
    August.» nella sua descrizione anche quando il calendario del mese non dà i nomi. Restituisce i nomi (al massimo 5)."""
    m = re.search(r'name=["\']description["\'][^>]*content=["\']([^"\']*)', h or "", re.I) or \
        re.search(r'property=["\']og:description["\'][^>]*content=["\']([^"\']*)', h or "", re.I)
    if not m: return []
    l = re.search(r"Lineup:\s*(.+?)(?:\.\s|\.$|\s\d+ going)", html.unescape(m.group(1)))
    if not l: return []
    vieta = re.compile(r"^(tba|tbc|special guests?|guests?|more|and more|resident djs?)$", re.I)
    nomi = [re.sub(r"\s*\((?:[A-Z]{2,3})\)$", "", x).strip(" .") for x in l.group(1).split(",")]
    return [x for x in nomi if 1 < len(x) <= 40 and not vieta.match(x)][:5]


MAX_PAGINE_SERATA = 80   # pagine di singole serate aperte a ogni giro (solo quelle senza nomi), con una pausa


def completa_nomi(righe, scarica_, pausa=1.0):
    """per le serate senza nomi (descrizione «Serata di musica elettronica al …») apre la loro pagina e prende la lineup"""
    aperte = 0
    for r in righe:
        if " con " in r["descrizione"] or "technoairlines.com/event/" not in r["fonte"] or aperte >= MAX_PAGINE_SERATA:
            continue
        aperte += 1
        try:
            nomi = lineup_pagina(scarica_(r["fonte"]))
        except Exception:
            continue
        if nomi:
            r["descrizione"] = descrizione_serata(r["artista"], r["luogo"], nomi, r["ora"])
        if pausa: time.sleep(pausa)
    return aperte


def descrizione_serata(titolo, luogo, artisti, ora):
    """Descrizione della serata: chi suona (dai dati della pagina o dal titolo) e dove; mai solo «Serata di musica elettronica.»."""
    nomi = artisti or nomi_dal_titolo(titolo)
    diurno = ora != "n.d." and "05:00" <= ora < "17:00"
    testa = "Evento diurno di musica elettronica" if diurno else "Serata di musica elettronica"
    if nomi:
        return f"{testa} con {', '.join(nomi[:-1]) + ' e ' + nomi[-1] if len(nomi) > 1 else nomi[0]}."
    prep = "all'" if re.match(r"^[AEIOUaeiouÈÉ]", luogo or "") else "al "
    return f"{testa} {prep}{luogo}."   # senza nomi: schede_vuote.py la conta come vuota, da completare a mano


def leggi_pagina(t, chiave, severo=False):
    _, capo, _ = CITTA[chiave]
    ld = dati_strutturati(t)
    righe = []
    for url, titolo, small in re.findall(r'<a class="tev-tt" href="(https://www\.technoairlines\.com/event/[^"]+)">(.*?)</a><small>(.*?)</small>', t):
        m = re.search(r"(\d{4}-\d{2}-\d{2})/?$", url)
        if not m: continue
        data = m.group(1)
        small = html.unescape(re.sub(r"<[^>]+>", "", small)).strip()
        mo = re.match(r"^(.*?)(?: · (\d{2}:\d{2}))?$", small)
        luogo, ora = (mo.group(1).strip(), mo.group(2) or "n.d.") if mo else (small, "n.d.")
        if not luogo or SCARTA_LUOGHI.match(luogo): continue
        titolo = html.unescape(re.sub(r"<[^>]+>", "", titolo)).strip()
        if not titolo or SCARTA_LUOGHI.match(titolo): continue  # titolo ancora "TBA"
        luogo = RINOMINA.get(luogo, luogo)
        e = ld.get(url, {})
        tutti = [p.get("name", "").strip() for p in (e.get("performer") or []) if isinstance(p, dict) and p.get("name")]
        artisti = [a for a in tutti if a.lower() not in titolo.lower()][:4]
        bigl = (e.get("offers") or {}).get("url", "") if isinstance(e.get("offers"), dict) else ""
        if "awin1.com/" in bigl or re.match(r"^https?://[^/]+/?$", bigl):   # link affiliato di altri o pagina iniziale: non porta alla serata
            bigl = ""
        loc = ((e.get("location") or {}).get("address") or {}).get("addressLocality", "")
        loc = NOMI_EN.get(loc.strip().lower(), loc.strip()).title() if loc.strip().lower() in NOMI_EN else loc
        if severo and (not loc or chiave not in COMUNI_OK or loc.lower() not in COMUNI_OK[chiave]):
            continue   # 14/12/2026: pagina di zona: solo serate col comune scritto e della provincia
        if chiave in COMUNI_OK and loc and loc.lower() not in COMUNI_OK[chiave]:
            continue
        citta = COMUNE.get(luogo) or (NOMI_CITTA.get(loc) or capo if loc in NOMI_CITTA else ALIAS.get(loc.lower(), loc))
        desc = descrizione_serata(titolo, luogo, tutti[:5], ora)   # 5/12: tutti i nomi, anche quelli già nel titolo
        righe.append({"id": "", "data": data, "fino": data, "ora": ora, "artista": titolo, "luogo": luogo, "citta": citta,
                      "genere": "Serate e club", "tipo": "", "rassegna": "", "descrizione": desc,
                      "fonte": url, "biglietti": bigl or url, "biglietti_tipo": "Acquista" if bigl else "Info",
                      "disp": "da verificare", "disp_nota": "", "disp_verificata": "", "sito_luogo": ""})
    return righe


# 14/12/2026 (Stefano: «Pisa non ha serate … verifica minuziosa delle serate in tutte le province»): technoairlines ha anche le
# pagine di macro-zona (north-italy, central-italy, south-italy, sicily, sardinia) e di alcune località balneari. Ogni provincia
# legge anche la pagina della sua zona, ma ne tiene SOLO le serate col comune scritto nei dati schema.org e dentro la provincia.
ZONA_TECHNO = {"Piemonte": ["north-italy"], "Valle d'Aosta": ["north-italy"], "Lombardia": ["north-italy"],
               "Trentino-Alto Adige": ["north-italy"], "Veneto": ["north-italy"], "Friuli-Venezia Giulia": ["north-italy"],
               "Liguria": ["north-italy"], "Emilia-Romagna": ["north-italy"], "Toscana": ["central-italy"], "Umbria": ["central-italy"],
               "Marche": ["central-italy"], "Lazio": ["central-italy"], "Abruzzo": ["central-italy", "south-italy"],
               "Molise": ["south-italy"], "Campania": ["south-italy"], "Puglia": ["south-italy"], "Basilicata": ["south-italy"],
               "Calabria": ["south-italy"], "Sicilia": ["sicily"], "Sardegna": ["sardinia"]}
LOCALITA_TECHNO = {"lu": ["lucca", "forte-dei-marmi"], "ct": ["catania"], "ss": ["porto-cervo", "baja-sardinia"], "le": ["gallipoli"],
                   "sa": ["positano"], "an": ["senigallia"], "pu": ["gabicce-mare", "marotta"], "ve": ["jesolo", "musile-di-piave"],
                   "rn": ["riccione", "misano-adriatico"]}
NOMI_EN = {"naples": "napoli", "rome": "roma", "turin": "torino", "venice": "venezia", "milan": "milano", "florence": "firenze",
           "genoa": "genova", "padua": "padova", "syracuse": "siracusa", "mantua": "mantova", "leghorn": "livorno"}


def pagine_extra(ch):
    """Pagine di zona e di località che la provincia ch legge in modo severo (solo comuni della provincia)."""
    if not _CC or ch not in _CC.CITTA: return []
    try: reg = _CC.regione(ch)
    except Exception: reg = ""
    own = CITTA.get(ch, ("",))[0]
    return [s for s in LOCALITA_TECHNO.get(ch, []) + ZONA_TECHNO.get(reg, []) if s and s != own]


_CACHE = {}


def scarica_una_volta(url):
    """La stessa pagina di zona serve a molte province: si scarica una volta sola per giro."""
    if url not in _CACHE: _CACHE[url] = scarica(url)
    return _CACHE[url]


def mesi(n=3):
    d = datetime.date.today().replace(day=1)
    for _ in range(n):
        yield d.strftime("%Y-%m")
        d = (d + datetime.timedelta(days=32)).replace(day=1)


SERATE_A_MANO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "serate_a_mano.json")


def a_mano(righe, tabella=None):
    """8/12/2026, Stefano: «Devi completare le schede vuote.» serate.js si riscrive a ogni giro, quindi le descrizioni
    verificate a mano stanno in dati/serate_a_mano.json (chiave: l'indirizzo «fonte» della serata) e si rimettono qui.
    Restituisce quante serate ha completato."""
    if tabella is None:
        try: tabella = json.load(open(SERATE_A_MANO, encoding="utf-8"))
        except FileNotFoundError: tabella = {}
    n = 0
    for r in righe:
        d = tabella.get(r.get("fonte") or "")
        if d and r.get("descrizione") != d: r["descrizione"] = d; n += 1
    return n


def scrivi(chiave, righe):
    _, capo, file = CITTA[chiave]
    oggi = datetime.date.today().isoformat()
    vis, out = set(), []
    for r in sorted(righe, key=lambda r: (r["data"], r["ora"], r["luogo"])):
        k = r["fonte"]
        k2 = (r["data"], r["luogo"].lower())   # 7/12/2026: la stessa serata da technoairlines e da Clubbel
        if k in vis or k2 in vis or r["data"] < oggi: continue
        vis.add(k); vis.add(k2); out.append(r)
    pref = "s" + chiave
    for i, r in enumerate(out, 1): r["id"] = f"{pref}{i:03d}"
    a_mano(out)
    import descrizioni_gemelle as _GM   # 8/12/2026: anche le descrizioni a mano per titolo (dati/spettacoli_a_mano.json)
    _GM.applica_sezione(out, "Club", "artista")
    d = {"aggiornato": oggi, "fonte": "technoairlines.com, clubbel.com", "serate": out}
    open(file, "w", encoding="utf-8").write("window.SERATE_DATA=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")
    luoghi = len({r["luogo"] for r in out})
    print(f"{capo}: {len(out)} serate in {luoghi} locali -> {file}")
    return out


def programmi(ch):
    """Programmi mandati dai locali per posta (dati/programmi_inviati.json), per i prossimi 3 mesi."""
    try:
        d = json.load(open("dati/programmi_inviati.json", encoding="utf-8"))
    except Exception:
        return []
    oggi = datetime.date.today()
    fine = (oggi.replace(day=1) + datetime.timedelta(days=95)).replace(day=1)
    out = []
    for L in d.get("locali", []):
        if L.get("chiave") != ch: continue
        spec = {x["data"]: x for x in L.get("speciali", [])}
        g = oggi
        while g < fine:
            ds = g.isoformat()
            x = spec.get(ds)
            if not x and str(g.weekday()) in L.get("settimana", {}):
                t, dsc = L["settimana"][str(g.weekday())]
                x = {"artista": t, "descrizione": dsc, "ora": L.get("ora", "n.d.")}
            if x:
                out.append({"id": "", "data": ds, "fino": ds, "ora": x.get("ora") or L.get("ora", "n.d."), "artista": x["artista"],
                            "luogo": L["luogo"], "citta": L["citta"], "genere": "Serate e club", "tipo": "", "rassegna": "",
                            "descrizione": x["descrizione"], "fonte": L["sito"] + "#" + ds, "biglietti": L["sito"],
                            "biglietti_tipo": "Info", "disp": "da verificare", "disp_nota": "Programma inviato dal locale",
                            "disp_verificata": "", "sito_luogo": L["sito"], "inviato": True})
            g += datetime.timedelta(days=1)
    return out


# ---------- Clubbel (7/12/2026, Stefano: «perché su Ravenna non ci sono le Cupole?… cerca discoteche, ex discoteche, sale da ballo»)
# clubbel.com elenca le serate dei locali di Romagna (Ravenna, Forlì-Cesena, Rimini) anche delle discoteche multisala e del liscio
# che technoairlines non ha (Le Cupole di Castel Bolognese). Ogni pagina evento ha i dati schema.org (nome, inizio, luogo, comune).
# Le serate da ballare vanno nei Clubs; i concerti (band dal vivo, «concerto», «live») restano con genere musicale: la pagina li
# mette fra gli spettacoli se il luogo non è un club.
CLUBBEL = {"ra": "ravenna", "fc": "forli-cesena", "rn": "rimini"}
# 9/12/2026 (Mantova, Padova, Trento senza serate): Clubbel si prova per ogni provincia col suo nome
# (clubbel.com/eventi/<provincia>); una pagina che non esiste dà zero serate e basta.
if _CC:
    import unicodedata as _ud
    for _k, _v in _CC.CITTA.items():
        _s = re.sub(r"[^a-z0-9]+", "-", _ud.normalize("NFKD", _v["nome"]).encode("ascii", "ignore").decode().lower()).strip("-")
        CLUBBEL.setdefault(_k, _s)
if _CC:   # le province di Clubbel senza pagina technoairlines (Forlì-Cesena) hanno le serate solo da Clubbel
    for _k in list(CLUBBEL):
        if _k not in CITTA and _k in _CC.CITTA:
            CITTA[_k] = ("", _CC.CITTA[_k]["nome"], f"{_CC.CITTA[_k]['cartella']}/serate.js")
INVISIBILI = re.compile("[\u200b-\u200f\u2060-\u2064\ufeff\u00ad]")   # Clubbel mette caratteri invisibili nei testi: si tolgono
NON_SERATA = re.compile(r"(?i)\b(aperitivo|apericena|aperi-?cena|brunch|tapas|degustazion|cena(?! (e|&) ballo)|pranzo|mercatin|corso di|lezione)\b")
SIGLE_CB = {"DJ", "MC", "B2B", "LIVE", "ANNI", "80", "90", "VS", "NYE"}


def titolo_cb(t):
    """MAIUSCOLE → maiuscole solo all'inizio delle parole (le sigle restano)."""
    t = INVISIBILI.sub("", t).strip()
    if t.upper() != t: return t
    PIC = {"CON", "E", "DI", "DA", "IN", "PER", "IL", "LA", "LE", "LO", "GLI", "AL", "ALLA", "DEL", "DELLA", "DEI", "A", "ED", "SU", "TRA", "FRA"}
    p = t.split()
    return " ".join(w if w in SIGLE_CB else (w.lower() if (w in PIC and i) else w.capitalize()) for i, w in enumerate(p))


CONCERTO = re.compile(r"(?i)\b(concerto|in concerto|live band|tour \d{4}|tribute band|unplugged|orchestra sinfonica)\b")


TIPI_CB = [(r"liscio|orchestra|filuzzi|folk romagnol", "serata di ballo liscio con l'orchestra dal vivo"),
           (r"milonga|tango", "milonga, serata di tango argentino"),
           (r"bachata|salsa|kizomba|latin|reggaeton|merengue", "serata di balli latini"),
           (r"karaoke", "serata karaoke"),
           (r"balli di gruppo|boogie|swing|rock ?(and|&|n) ?roll|country", "serata di ballo (balli di gruppo, boogie, swing)"),
           (r"anni ?'?(60|70|80|90)|revival|remember|disco ?music|vintage", "serata revival con la musica degli anni passati"),
           (r"techno|house|tech|elettronic|electro|drum|bass|trance", "serata di musica elettronica con dj"),
           (r"hip ?hop|rap|trap|r&b|urban", "serata hip hop e urban"),
           (r"multisala|piste", "serata in più sale, ognuna con un genere diverso"),
           (r"\bdj\b|dj ?set", "dj set"),
           (r"live|band|concerto|unplugged|acustic", "musica dal vivo"),
           (r"party|festa|fest|capodanno|veglione|carnevale", "festa con musica e ballo")]


def descrizione_cb(titolo, luogo, citta):
    """Descrizione nostra, dai fatti: che serata è (dalle parole del titolo) e dove."""
    tipo = next((d for r, d in TIPI_CB if re.search(r, titolo, re.I)), "serata con musica e ballo")
    dove = luogo + (f", {citta}" if citta and citta.lower() not in luogo.lower() else "")
    return f"{dove}: {tipo}."


def clubbel_eventi(t):
    """Link alle pagine evento di una pagina elenco di Clubbel."""
    return list(dict.fromkeys(re.findall(r'href="((?:https://www\.clubbel\.com)?/events/[a-z0-9][a-z0-9-]+)"', t)))


def clubbel_scheda(t, url, ch):
    """Una serata dalla pagina evento (JSON-LD), o None se fuori provincia o senza data."""
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', t, re.S):
        try: d = json.loads(m.group(1))
        except Exception: continue
        for e in (d if isinstance(d, list) else [d]):
            if not isinstance(e, dict) or not str(e.get("@type", "")).endswith("Event") or not e.get("startDate"): continue
            data, ora = e["startDate"][:10], (e["startDate"][11:16] or "n.d.")
            loc = e.get("location") or {}
            luogo = html.unescape((loc.get("name") or "").split("|")[0]).strip()
            com = html.unescape(((loc.get("address") or {}).get("addressLocality") or "").strip())
            if not luogo or SCARTA_LUOGHI.match(luogo): return None
            ok = ({c.lower() for c in _CC.comuni(ch)} | set(_CC.CITTA[ch].get("alias", {}))) if _CC and ch in _CC.CITTA else COMUNI_OK.get(ch, set())
            if ok and com and com.lower() not in ok and com.lower() not in {k.lower() for k in NOMI_CITTA if k}: return None   # tutta la provincia
            titolo = titolo_cb(html.unescape(re.sub(r"\s+", " ", e.get("name") or "")))
            luogo = INVISIBILI.sub("", luogo); com = INVISIBILI.sub("", com)
            if not titolo or NON_SERATA.search(titolo): return None          # aperitivi, cene, brunch: non sono serate
            if ora != "n.d." and ora < "19:00" and not re.search(r"(?i)party|fest|dj|disco|ballo|liscio", titolo): return None
            frase = ""   # 7/12: la descrizione la scriviamo noi dai fatti (titolo, locale, ora), non si copia il testo di Clubbel
            citta = NOMI_CITTA.get(com) or ALIAS.get(com.lower(), com) or CITTA[ch][1]
            conc = bool(CONCERTO.search(titolo + " " + frase))
            return {"id": "", "data": data, "fino": data, "ora": ora, "artista": titolo, "luogo": RINOMINA.get(luogo, luogo),
                    "citta": citta, "genere": "Pop e altra musica" if conc else "Serate e club", "tipo": "Concerto" if conc else "",
                    "rassegna": "", "descrizione": descrizione_cb(titolo, RINOMINA.get(luogo, luogo), citta), "fonte": url,
                    "biglietti": url, "biglietti_tipo": "Info", "disp": "da verificare", "disp_nota": "", "disp_verificata": "",
                    "sito_luogo": ""}
    return None


def clubbel(ch, massimo=450):
    if ch not in CLUBBEL: return []
    righe, base = [], f"https://www.clubbel.com/eventi/{CLUBBEL[ch]}"
    link = []
    for pag in range(1, 21):
        try: t = scarica(base + ("" if pag == 1 else f"?page={pag}"))
        except Exception as ex: print("clubbel", ch, "errore", ex); break
        nuovi = [u for u in clubbel_eventi(t) if u not in link]
        if not nuovi: break
        link += nuovi; time.sleep(2)
    for u in link[:massimo]:
        u = u if u.startswith("http") else "https://www.clubbel.com" + u
        try: r = clubbel_scheda(scarica(u), u, ch)
        except Exception: r = None
        if r and r["data"] >= datetime.date.today().isoformat(): righe.append(r)
        time.sleep(1.5)
    print(f"Clubbel {ch}: {len(link)} pagine, {len(righe)} serate")
    return righe


def main():
    if "--file" in sys.argv:
        i = sys.argv.index("--file"); t = open(sys.argv[i + 1], encoding="utf-8").read(); ch = sys.argv[i + 2]
        for r in leggi_pagina(t, ch)[:5]: print(r)
        print(len(leggi_pagina(t, ch)), "serate"); return
    if "--solo-programmi" in sys.argv:   # rimette i programmi inviati senza riscaricare le serate
        for ch, (slug, capo, file) in CITTA.items():
            t = open(file, encoding="utf-8").read()
            vecchie = [r for r in json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["serate"] if not r.get("inviato")]
            scrivi(ch, vecchie + programmi(ch))
        return
    errori = 0
    for ch, (slug, capo, file) in CITTA.items():
        righe, lette = [], 0
        for m in (mesi() if slug else []):   # senza pagina technoairlines solo Clubbel
            url = f"https://www.technoairlines.com/events/{slug}/{m}"
            try:
                righe += leggi_pagina(scarica(url), ch); lette += 1
            except Exception as ex:
                print("errore", url, ex); errori += 1
            time.sleep(2)
        for zona in pagine_extra(ch):   # 14/12/2026: pagine di zona e località, solo comuni della provincia
            for m in mesi():
                url = f"https://www.technoairlines.com/events/{zona}/{m}"
                nuovo = url not in _CACHE
                try:
                    righe += leggi_pagina(scarica_una_volta(url), ch, severo=True); lette += 1
                except Exception as ex:
                    print("errore", url, ex); _CACHE[url] = ""
                if nuovo: time.sleep(2)
        try: completa_nomi(righe, scarica)   # 8/12/2026: lineup dalla pagina della serata quando il calendario non la dà
        except Exception as ex: print("lineup", ch, ex)
        try: righe += clubbel(ch, 450 if ch in ("ra", "fc", "rn") else 120)   # 7/12/2026: Romagna; 9/12: le altre fino a 120
        except Exception as ex: print("clubbel", ch, ex)
        if lette == 0 and not righe:
            print(f"{capo}: nessuna pagina letta, lascio il file com'è"); continue
        if not righe:
            print(f"{capo}: zero serate (pagina cambiata?), lascio il file com'è"); errori += ch not in PICCOLE; continue
        scrivi(ch, righe + programmi(ch))
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
