#!/usr/bin/env python3
"""I calendari dei circuiti teatrali regionali (26/12/2026, Stefano: «trovali anche in tutte le altre province»).
Un circuito porta gli spettacoli nei teatri di tanti comuni: una fonte sola riempie un'intera regione. Ogni lettore riceve le
pagine del circuito e restituisce una serata per riga, col teatro e il comune («Teatro Garau, Oristano»): locali_sito.leggi
tiene solo i comuni della provincia (comune_obbligatorio). Si usa dal metodo «circuito» di locali_sito (voce «circuito»).

  cedac     Sardegna       cedacsardegna.it      riga «♦ Comune, Teatro – 17 gennaio ore 20.30» in ogni scheda
  puglia    Puglia         pugliaculture.it      riquadri delle rassegne (data, ora, compagnia, titolo, teatro, comune)
  umbria    Umbria         teatrostabile.umbria.it/calendario/   «Gio 7 Gen 2027 - 21:00 - Teatro - Comune»
  ater      Emilia-Romagna ater.emr.it           pagine delle stagioni «Comune (RE), Teatro … Venerdì 13 Novembre 2026 Ore 20:30»
  arteven   Veneto         myarteven.it          elenco completo dentro la pagina iniziale (data, ora, teatro, comune, biglietti)
  claps     Lombardia      claps.lombardia.it    una pagina per spettacolo (dati strutturati; il comune è nel nome del teatro)
  bolzano   Alto Adige     teatro-bolzano.it     calendario a mesi, col comune (Bolzano, Merano, Bressanone, Brunico, Vipiteno)
  letti     tutta Italia   dati/stagioni_lette.txt   stagioni scritte a frasi o in siti che GitHub non apre: lette in chat, coi soli fatti

Per un teatro solo non serve un lettore: basta il metodo «modello» (una riga in dati/locali_sito.json, funzione modello).

Le serate del mattino nei giorni di scuola (matinée per le classi) non sono per il pubblico: non entrano."""
import datetime, html, json, os, re

MESI = {m: i for i, m in enumerate("gen feb mar apr mag giu lug ago set ott nov dic".split(), 1)}
MRX = r"(gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)[a-z]*\.?"


def testo(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or "")).replace("\u200b", "")).strip()


def data_it(g, m, a):
    try: return datetime.date(int(a), MESI[m[:3].lower()], int(g))
    except (ValueError, KeyError): return None


def ora_it(t):
    m = re.search(r"\b(\d{1,2})(?:[.:,](\d{2}))?\b", t or "")
    return f"{int(m.group(1)):02d}:{m.group(2) or '00'}" if m and int(m.group(1)) < 24 else ""


def per_le_scuole(d, ora):
    """Mattina di un giorno di scuola (lunedì-venerdì prima delle 14, non a Natale): recita per le classi."""
    if not ora or ora >= "14:00" or d.weekday() > 4: return False
    return not ((d.month == 12 and d.day >= 23) or (d.month == 1 and d.day <= 6))


def nome_luogo(t):
    """«TEATRO VILLA DEI LEONI» → «Teatro Villa dei Leoni»; via la sala fra parentesi («(SALA MAGGIORE)»)."""
    t = re.sub(r"\s+", " ", re.sub(r"\([^)]*\)", " ", t or "")).strip(" -–,").replace("ELIOS ALDO'", "ELIOS ALDÒ")
    if not t.isupper(): return t
    t = re.sub(r"[^\W\d_]+", lambda m: m.group(0).capitalize(), t.lower())
    return re.sub(r"(?<=\s)(Di|Del|Dei|Degli|Delle|Della|Dell|Dello|De|Da|Al|Alla|E|La|Le|Il|In)(?=[\s’'])", lambda m: m.group(0).lower(), t)


PICCOLE = set("il lo la i gli le l un uno una di del dello della dei degli delle d da dal dallo dalla dai dagli dalle a al allo alla ai agli alle in nel nello nella nei negli nelle con su sul sullo sulla sui sugli sulle per tra fra dell all dall nell sull du des e ed o ma se che chi non ne ci vi si mi ti c ho ha è né nè come the of and an on to for".split())


ROMANI = re.compile(r"(?=.)X{0,3}(?:IX|IV|V?I{0,3})")


def titolo(t):
    """26/12/2026: «VE NE DICO QUATTRO» → «Ve ne Dico Quattro», «IL RITRATTO DI DORIAN GRAY» → «Il Ritratto di Dorian Gray»;
    «MOLIÈRE. L’arte della beffa» → «Molière. L’arte della beffa»; il trattino attaccato («imperatore– Il») si stacca."""
    t = re.sub(r"\s+", " ", re.sub(r"_(?=[A-Z])", ". ", t or "")).strip()
    t = re.sub(r"(?<![\w'’])([eE])['’](?=\s)", lambda m: "È" if m.group(1) == "E" else "è", t)   # «Non e' Vero», «E' da ieri»
    t = re.sub(r"\b(Finch|Perch|Poich|Affinch|Cosicch)è\b", lambda m: m.group(1) + ("É" if m.group(1).isupper() else "é"), t, flags=re.I)
    t = re.sub(r"\b([A-ZÀ-Ù])([A-ZÀ-Ù])(?=[a-zà-ù]{3,}\b)", lambda m: m.group(1) + m.group(2).lower(), t)   # «Michele SParacino»: refuso della fonte
    t = re.sub(r"(?<=\w)\s+([!?])(?=\s|$)", r"\1", t)   # «VIVA LA MAMMA !»
    t = re.sub(r"(?<=[a-zà-ùA-Z])\s*[–-]\s+(?=[A-Z])", " – ", t)
    if " – " in t and len(t.split(" – ")[0]) < 12: t = re.sub(r" – (.)", lambda m: ". " + m.group(1).upper(), t, count=1)   # «Napoleon. Il fantasma dell’imperatore»
    def parola(w, inizio):
        if len(w) > 1 and w != "VI" and ROMANI.fullmatch(w): return w   # Riccardo III
        if w.lower() in PICCOLE and not inizio: return w.lower()
        return w[:1].upper() + w[1:].lower()
    def gridato(t):
        out, inizio = [], True
        for x in re.findall(r"[^\W\d_]+|[\W\d_]+", t):
            if x[0].isalpha():
                inglese = out and out[-1] in ("'", "’") and x in ("M", "S", "T", "RE", "LL", "VE")   # I'm, don't
                out.append(x.lower() if inglese else parola(x, inizio)); inizio = False
            else:
                out.append(x)
                if re.search(r"[.!?:/]\s|[–(«“\"]", x): inizio = True
        return "".join(out)
    if t.replace("è", "È").isupper(): return gridato(t)
    # titolo misto: i tratti gridati di più parole («ALESSANDRO HABER in LA COSCIENZA DI ZENO») o di una parola lunga, non le sigle
    def tratto(m):
        x = m.group(0); w = re.findall(r"[^\W\d_]+", x)
        return x if len(w) == 1 and (len(x) < 4 or x in ("FORM",)) or all(ROMANI.fullmatch(y) for y in w) else gridato(x)
    return re.sub(r"\b[A-ZÀ-Ý]+(?:[ ’'&]+[A-ZÀ-Ý]+)*\b(?![’'][a-z])", tratto, t)


def genere_certo(cat):
    """Genere e tipo quando la fonte li scrive («Prosa», «Danza», «opera», «concerto classica»): valgono più dell'indovinare dal
    titolo (26/12/2026: Mentelocale dava «Ridi, piangi, ti ecciti» per rock e «Anna dei miracoli» per pop)."""
    c = (cat or "").lower()
    for r, g in ((r"danza|ballett", ("Teatro", "Danza")), (r"musical", ("Teatro", "Musical")), (r"cabaret|comic", ("Teatro", "Comicità")),
                 (r"prosa|variet|commedia|tragedia|teatro|bambini", ("Teatro", "Prosa")), (r"\bjazz", ("Jazz", "Concerto jazz")), (r"classica|sinfon", ("Classica", "Concerto di musica classica")),
                 (r"concert|music|aper\w*tiv", ("Pop e altra musica", "Concerto")), (r"oper[ae]\b|melodramma|liric|operett", ("Teatro", "Opera"))):
        if re.search(r, c): return g
    return None


def serata(tit, d, ora, fonte, teatro, comune, categorie="", artisti="", biglietti="", **altro):
    return {"titolo": titolo(tit), "data": d.isoformat(), "fino": d.isoformat(), "ora": ora, "fonte": fonte, "biglietti": biglietti,
            "descrizione": "", "categorie": f"{categorie} {artisti}".strip(), "chi": artisti, "sede": f"{teatro}, {comune}", **altro}


# --- Sardegna ---------------------------------------------------------------------------------------------------------
def cedac(pagine):
    """pagine: elenchi di schede dalla porta dati di WordPress (link, date, title, content). Senza anno vale il primo giorno
    dopo la pubblicazione della scheda (le stagioni si presentano fra l'estate e l'autunno)."""
    out, visti = [], set()
    for p in pagine:
        try: schede = json.loads(p)
        except ValueError: continue
        for s in schede if isinstance(schede, list) else []:
            tit = testo(s["title"]["rendered"]); t = testo(re.sub(r"\[/?et_pb[^\]]*\]", " ♦♦ ", s["content"]["rendered"]))
            uscita = datetime.date.fromisoformat((s.get("date") or "")[:10])
            for r in re.findall(r"♦\s*([^♦]{8,160})", t):
                m = re.match(r"\s*([^,]+?)(?:,\s*|\s+(?=Cine ?Teatro))(.+?)\s*(?:,|–|—|-)\s*((?:\d{1,2}\s*(?:,|e|-|–)?\s*)+)" + MRX +
                             r"\s*(20\d\d)?\s*(?:,?\s*ore\s*(\d{1,2}(?:[.:]\d{2})?))?", r, re.I)
                if not m: continue
                com, tea = m.group(1).strip(), re.sub(r"\s*\([^)]*\)", "", m.group(2)).strip()
                for g in re.findall(r"\d{1,2}", m.group(3)):
                    if m.group(5): d = data_it(g, m.group(4), m.group(5))
                    else:
                        d = data_it(g, m.group(4), uscita.year)
                        if d and d < uscita - datetime.timedelta(days=20): d = data_it(g, m.group(4), uscita.year + 1)
                    k = (d, tea.lower(), com.lower())
                    if not d or k in visti: continue
                    visti.add(k); out.append(serata(tit, d, ora_it(m.group(6)), s["link"], tea, com))
    return out


# --- Puglia -----------------------------------------------------------------------------------------------------------
def puglia_rassegne(p):
    """Gli indirizzi delle rassegne, dalla porta dati (una per comune e stagione)."""
    try: return [x["link"] for x in json.loads(p)]
    except (ValueError, TypeError, KeyError): return []


def puglia(pagine):
    out, visti = [], set()
    for h in pagine:
        for b in re.split(r'<div class="event-dates">', h or "")[1:]:
            b = b.split('class="event-details"')[0]
            a = re.search(r'(?s)<a class="title_event[^"]*" href="([^"]+)">(.*?)</a>', b)
            tea = re.search(r'(?s)<strong>Teatro:</strong>\s*<a[^>]*>(.*?)</a>\s*(?:-\s*<a[^>]*>(.*?)</a>)?', b)
            if not a or not tea or not tea.group(2): continue
            chi = testo((re.search(r'(?s)class="sottosezione"[^>]*><em>(.*?)</em>', b) or [None, ""])[1])
            cat = testo((re.search(r'(?s)href="https://www\.pugliaculture\.it/categoria/[^"]*">(.*?)</a>', b) or [None, ""])[1])
            for g, m, y, resto in re.findall(r'(?s)class="data_event_single"[^>]*>\s*[a-zì]+ (\d{1,2}) ' + MRX + r' (20\d\d)(.*?)</div>', b):
                d = data_it(g, m, y); ora = ora_it((re.search(r"H:\s*([\d:.]+)", resto) or [None, ""])[1])
                if not d or per_le_scuole(d, ora): continue
                k = (a.group(1), d, ora)
                if k in visti: continue
                visti.add(k); out.append(serata(testo(a.group(2)), d, ora, a.group(1), testo(tea.group(1)), testo(tea.group(2)), cat, chi,
                                                          **({"genere": "Pop e altra musica"} if cat == "Musica" else {})))
    return out


# --- Umbria -----------------------------------------------------------------------------------------------------------
def umbria(pagine):
    out, visti = [], set()
    for h in pagine:
        for u, tit, riga in re.findall(r'(?s)<h4 class="date-card__title[^>]*><a href="([^"]+)">(.*?)</a></h4>\s*<p class="date-card__infos[^>]*>(.*?)</p>', h or ""):
            m = re.match(r"\w+ (\d{1,2}) " + MRX + r" (20\d\d) - (\d{1,2}:\d{2}) - (.+) - ([^-]+)$", testo(riga), re.I)
            if not m: continue
            d = data_it(m.group(1), m.group(2), m.group(3)); k = (u, d, m.group(4), m.group(6))
            if not d or k in visti or per_le_scuole(d, m.group(4)): continue
            visti.add(k); out.append(serata(testo(tit), d, ora_it(m.group(4)), u, m.group(5).strip(), m.group(6).strip()))
    return out


# --- Emilia-Romagna ---------------------------------------------------------------------------------------------------
def ater_stagioni(h):
    """Le pagine delle stagioni, delle rassegne e dei progetti in corso, dai link dell'agenda."""
    return sorted(set(re.findall(r'href="(https://www\.ater\.emr\.it/it/(?:teatri-e-stagioni|festival-e-rassegne|progetti-speciali)/[^"/#]+)/\d+"', h or "")))


def ater(pagine):
    out, visti = [], set()
    for h in pagine:
        for b in re.split(r'(?=<img[^>]+data-src="https://static\.ater\.emr\.it/)', h or "")[1:]:
            t = [x for x in (testo(r) for r in re.split(r"(?i)<br\s*/?>|</?(?:p|div|h\d|li|span|a|button|strong|em)\b[^>]*>", b)) if x and not x.startswith("<")]
            i = next((i for i, x in enumerate(t) if re.match(r"[^,]+ \([A-Z]{2}\), .+|[A-Z][^,]+, (?:Teatro|Cinema|Auditorium|Sala|Rocca|Arena)", x)), None)
            u = re.search(r'href="(https://www\.ater\.emr\.it/it/[^"]+/\d+)"', b)
            if i is None or not i or not u: continue
            com, tea = [x.strip() for x in t[i].split(",", 1)]
            tit = html.unescape((re.search(r'alt="([^"]*)"', b) or [None, ""])[1]).strip() or t[0]
            chi = " ".join(x for x in t[:i] if x != tit and x != t[0])
            bigl = re.search(r'href="(https?://(?!www\.ater)[^"]+)"[^>]*>\s*Acquista', b)
            for x, dopo in zip(t[i + 1:], t[i + 2:] + [""]):
                m = re.match(r"\w+ì? (\d{1,2}) " + MRX + r" (20\d\d)$", x, re.I)
                if not m: continue
                d = data_it(*m.groups()); ora = ora_it(dopo) if re.match(r"(?i)ore\b", dopo) else ""
                k = (tit, d, ora, tea)
                if not d or k in visti or per_le_scuole(d, ora): continue
                visti.add(k); out.append(serata(tit, d, ora, u.group(1), tea, re.sub(r"\s*\(\w\w\)$", "", com), "", chi, bigl.group(1) if bigl else ""))
    return out


# --- Veneto -----------------------------------------------------------------------------------------------------------
def arteven(pagine):
    """Le rappresentazioni sono oggetti già scritti nella pagina: {"name":…,"orario":"20.45","data_rapp":"2027-02-19",…}."""
    out, visti, dec = [], set(), json.JSONDecoder()
    for h in pagine:
        pos = 0
        for m in re.finditer(r'\{"id":"[0-9a-f-]{36}","created_at":"[^"]*","updated_at":"[^"]*","name":"(?:[^"\\]|\\.)*","orario"', h or ""):
            if m.start() < pos: continue
            try: o, pos = dec.raw_decode(h, m.start())
            except ValueError: continue   # muto: pagina tagliata a metà di un oggetto, gli altri restano buoni
            s, t, r = o.get("ref_spettacolo") or {}, o.get("teatro_id") or {}, o.get("rassegna_id") or {}
            tea = re.sub(r"\s*\(\w\w\)\s*$", "", t.get("name") or "")
            com = t.get("comune_web") or (tea.rsplit(" - ", 1)[1].strip() if " - " in tea else "")   # senza comune: è nel nome
            if re.match(r"(?i)[^-]+ - teatro\b", tea): com, tea = tea.split(" - ", 1)   # «PORTO TOLLE - TEATRO PARROCCHIALE…»
            if not (o.get("stato_web") and s.get("name") and s.get("slug") and tea and com) or o["id"] in visti: continue
            d = datetime.date.fromisoformat(o["data_rapp"]); ora = ora_it(o.get("orario"))
            if per_le_scuole(d, ora): continue
            visti.add(o["id"])
            tea = nome_luogo(re.sub(r"(?i)\s+-\s+" + re.escape(com) + r"$", "", tea)); com = nome_luogo(com)
            try: punto = [round(float(t["latitudine"]), 6), round(float(t["longitudine"]), 6)]
            except (TypeError, ValueError, KeyError): punto = None
            out.append(serata(testo(s["name"]), d, ora, "https://www.myarteven.it/spettacoli/" + s["slug"], tea,
                              com, " ".join(re.findall(r"(?i)danza|jazz|musical|concert\w*|sinfonic\w*", r.get("name") or "")), testo(s.get("compagnia_teatrale")), o.get("link_esterno") or "",
                              ingresso="gratuito" if o.get("gratuito") else "", indirizzo=t.get("indirizzo") or "", punto=punto))
    return out


# --- Lombardia --------------------------------------------------------------------------------------------------------
def claps_pagine(p):
    try: return [x["link"] for x in json.loads(p)]
    except (ValueError, TypeError, KeyError): return []


CLAPS_COMUNI = {"teatro linguaggicreativi": ("Teatro Linguaggicreativi", "Milano"), "pacta salone": ("PACTA Salone", "Milano"),
                "teatro sant'afra": ("Teatro Sant'Afra", "Brescia"), "teatro comunale odeon lumezzane": ("Teatro Comunale Odeon", "Lumezzane")}   # comune non scritto o senza segno


def comune_nel_nome(t):
    """«Teatro del Tiracollo - Lonato del Garda (BS)», «Teatro Marconi | Calcinato (BS)», «Teatro Lirico di Magenta»."""
    t = re.sub(r"\s*\((?:BS|MI|VA|BG|CO|CR|LC|LO|MN|MB|PV|SO)\)\s*$", "", t.strip())
    if t.lower().replace("’", "'") in CLAPS_COMUNI: return CLAPS_COMUNI[t.lower().replace("’", "'")]
    m = re.match(r"(.+?)\s*(?:\s[-–|]\s|,)\s*([A-Z][^,|]+)$", t) or re.match(r"(Teatro \w+) di ([A-Z][\w' ]+)$", t)
    return (m.group(1).strip(), m.group(2).strip()) if m else (t, "")


def claps(pagine):
    out, visti = [], set()
    for h in pagine:
        l = re.search(r'(?s)itemprop="location".*?itemprop="name">(.*?)</span>', h or "")
        tea, com = comune_nel_nome(testo(l.group(1))) if l else ("", "")
        for n, u, a, m, g, o in re.findall(r'(?s)"@type": "Event",.{0,600}?"name": "([^"]*)",\s*"url": "([^"]*)",\s*"startDate": "(\d{4})-(\d{1,2})-(\d{1,2})T(\d{1,2}:\d\d)', h or ""):
            try: d = datetime.date(int(a), int(m), int(g))
            except ValueError: continue   # muto: data impossibile, scritta male nella pagina
            k = (u, d, o)
            if not com or k in visti or per_le_scuole(d, o.zfill(5)): continue
            visti.add(k); out.append(serata(testo(n), d, o.zfill(5), u, tea, com))
    return out


# --- Alto Adige -------------------------------------------------------------------------------------------------------
BOLZANO_TEATRI = {"Bolzano": "Teatro Comunale di Bolzano", "Merano": "Teatro Puccini", "Bressanone": "Forum Brixen", "Brunico": "Nobis", "Vipiteno": "Teatro Comunale di Vipiteno"}


def bolzano(pagine):
    """Calendario a mesi: «<h2>Gennaio 2027</h2>», i giorni, e in ogni giorno titolo e «20:30 - Merano»."""
    out, visti = [], set()
    for h in pagine:
        pezzi = re.split(r"(?s)<h2>\s*([A-Z][a-z]+ 20\d\d)\s*</h2>", h or "")
        for mese, corpo in zip(pezzi[1::2], pezzi[2::2]):
            m, a = mese.split()
            for giorno in re.split(r'<span class="day-number', corpo)[1:]:
                g = re.search(r">\s*(\d{1,2})\s*</span>", giorno); d = data_it(g.group(1), m, a) if g else None
                if not d: continue
                for u, tit, det in re.findall(r'(?s)<a href="([^"]+)">\s*<div class="event">\s*<div class="event-title">(.*?)</div>\s*<div class="event-details">(.*?)</div>', giorno):
                    x = re.match(r"(\d{1,2}[:.]\d\d) - (.+)$", testo(det)); tit = testo(re.sub(r"<br\s*/?>", ": ", tit)).replace(" : ", ": ")
                    if not x or per_le_scuole(d, ora_it(x.group(1))): continue
                    com = x.group(2).strip(); k = (u, d, x.group(1), com)
                    if com not in BOLZANO_TEATRI or k in visti or re.match(r"Wednesday Theater Club|Sottosopra il Teatro|Teatro e letteratura", tit): continue   # incontri, non spettacoli
                    visti.add(k); out.append(serata(tit, d, ora_it(x.group(1)), "https://www.teatro-bolzano.it" + u, BOLZANO_TEATRI[com], com))
    return out


# --- Date scritte a parole, modello, stagioni lette ------------------------------------------------------------------------
GIORNI = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"]


INGLESI = {"Jan": "gennaio", "May": "maggio", "Jun": "giugno", "Jul": "luglio", "Aug": "agosto", "Sep": "settembre", "Oct": "ottobre", "Dec": "dicembre"}


def date_it(t, oggi=None):
    """Tutte le date di una frase, in ordine: «19-20-21 Febbraio 2027», «Martedì 16 e mercoledì 17 marzo 2027», «Dal 15 Gen al
    17 Gen», «da venerdì 2 a domenica 4 ottobre», «Venerdì 22 gennaio». Senza anno vale quello più vicino (da quattro mesi fa a
    otto avanti). Il giorno della settimana fa da controllo: se non torna con l'anno scritto né con quello vicino, la data
    non vale (gli anni sbagliati dei comunicati: «giovedì 25 febbraio 2026» per il 2027)."""
    oggi = oggi or datetime.date.today()
    t = re.sub(r"\b(\d\d) (Dec|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov) (\d\d)\b", lambda m: f"{m.group(1)} {INGLESI.get(m.group(2), m.group(2))} 20{m.group(3)}", t or "")   # 12 Jan 27
    t = re.sub(r"\b(\d{1,2})[/-](\d{1,2})[/ -](20\d\d)\b", lambda m: f"{m.group(1)} {list(MESI)[(int(m.group(2)) - 1) % 12]} {m.group(3)}", t or "")   # 29/01 2027
    t = re.sub(r"(?i)\b(\d{1,2})\s+((?:lune|marte|mercole|giove|vener)d[iì]|sabato|domenica)\s+(?=" + MRX + ")", r"\2 \1 ", t)   # «12 martedì gennaio»: il numero grande accanto
    t = re.sub(r"(?i)\b(\d{1,2})[./](\d{1,2})\s+(?=" + MRX + ")", r"\1 e \2 ", t)   # «22.23 Febbraio» (Capo d'Orlando), «18/19 Gennaio» (Fondi)
    # «7 > 17 gennaio», «27 → 31 gennaio», «29 gennaio / 7 febbraio», «28 gennaio - 31 gennaio 2027», «16 — 24 gennaio», «3-5 febbraio» (Tosse), «12 gennaio– 7 febbraio» (Teatro 7): due giorni soli con un segno in mezzo sono un periodo
    due = re.split(r"\s+e\s+", t)   # 27/12/2026, Teatro Troisi: «17 - 20 dicembre 2026 e 1 - 10 gennaio 2027», due periodi
    if len(due) > 1 and all(re.fullmatch(r"(?i)\s*\d{1,2}\s*[–—-]\s*\d{1,2}\s+" + MRX + r"(?:\s+20\d\d)?\s*", x) for x in due):
        return [d for x in due for d in date_it(x, oggi)]
    if re.fullmatch(r"(?i)\s*\d{1,2}(?:\s+" + MRX + r")?(?:\s+20\d\d)?(?:\s+[>→/–—-]\s+|\s*[–—-]\s*)\d{1,2}\s+" + MRX + r"(?:\s+20\d\d)?\s*", t):
        t = "dal " + re.sub(r"\s*[>→/–—-]\s*", " al ", t.strip())
    x = [[m.group(1), int(m.group(2)), m.group(3), m.group(4)] for m in re.finditer(
        r"(?i)(?:\b(lun|mar|mer|gio|ven|sab|dom)[a-zì]*\.?\s+)?(?<![\d:.])\b(\d{1,2})[°º]?(?![\d:.]*\d)(?:\s+" + MRX + r"(?![a-z]))?(?:\s+(20\d\d))?", t or "")]
    mese = anno = None
    for r in reversed(x):   # il mese e l'anno scritti una volta valgono anche per i giorni prima
        if r[2]:   # «31 gennaio e 1 febbraio 2025»: l'anno scritto dopo vale anche per il mese prima («31 dicembre e 1 gennaio 2027»: 2026)
            if not r[3] and anno and mese and MESI[r[2][:3].lower()] > MESI[mese[:3].lower()]: anno = str(int(anno) - 1)
            anno = r[3] or anno; mese = r[2]
        r[2], r[3] = mese, r[3] or anno
    out = []
    for w, g, m, a in x:
        if not m: continue
        vicini = [d for d in (data_it(g, m, y) for y in (oggi.year - 1, oggi.year, oggi.year + 1)) if d and -125 <= (d - oggi).days <= 240]
        prove = ([data_it(g, m, a)] if a else []) + vicini
        d = next((d for d in prove if d and (not w or GIORNI[d.weekday()] == w.lower())), None)
        if d and d not in out: out.append(d)
    if len(out) == 2 and re.search(r"(?i)\b(?:dal?|dall['’])\b.*\b(?:al?|all['’])\b", t) and 0 < (out[1] - out[0]).days < 40:
        out = [out[0] + datetime.timedelta(days=n) for n in range((out[1] - out[0]).days + 1)]
    return out


def nomi(t):
    """Gli interpreti come si scrivono: «DI E CON FRANCESCA PIERANTONI» → «Francesca Pierantoni», una sigla resta com'è."""
    t = re.sub(r"^(?:(?i:di e con|con)|di|DI)\s+", "", (t or "").strip(" .,"))   # «Di Marco Show» è un nome
    grandi = re.findall(r"[^\W\d_a-zà-ù]{3,}", t)
    if len(t) > 9 and len(grandi) > 1:   # «ENZO CASERTANO e Beatrice FAZI»; una sigla sola (BTS, FORM) resta com'è
        t = re.sub(r"[^\W\d_]+", lambda m: m.group(0).capitalize() if m.group(0).isupper() and len(m.group(0)) > 2 else m.group(0), t)
        t = re.sub(r"(?<=\s)(E|DI|DE|CON|Con)(?=\s)", lambda m: m.group(0).lower() if m.group(0) != "DE" else "De", t)
    return t


def modello(c, h, oggi=None):
    """26/12/2026, Stefano: «consolida le fonti»: la pagina di stagione di un teatro si legge con UNA riga dell'elenco, senza un
    programma nuovo. Voce: «modello» = espressione coi nomi (?P<tit>) (?P<data>) e, se ci sono, (?P<ora>) (?P<chi>) (?P<sede>)
    (?P<link>) (?P<cat>) (?P<iso>: data e ora in un pezzo); «sedi» = {espressione: "Teatro, Comune"}; «su» = "righe" (il testo della pagina, una riga per blocco: la norma) o "html"; «luogo» e «comune»
    se la pagina non li scrive; «ora_solita» se la dice una volta sola; «periodo»: le repliche di più di sei giorni stanno in una scheda sola."""
    if c.get("su") != "html":
        h = re.sub(r"(?s)<(script|style|svg|noscript|head)\b.*?</\1>", " ", h or "")
        h = re.sub(r"(?i)<(?:br|/?(?:p|div|li|ul|h\d|tr|td|section|article|header|a))\b[^>]*>", "\n", h)
        h = html.unescape(re.sub(r"<[^>]+>", " " if c.get("spazi") else "", h)).replace("\u200b", "").replace("\u00ad", "")   # «spazi»: la pagina incolla le parole dei pezzi vicini
        h = "\n".join(r for r in (re.sub(r"\s+", " ", r).strip() for r in h.split("\n")) if r)
    out, visti = [], set()
    for m in re.finditer(c["modello"], h or ""):
        g = {k.rstrip("2"): testo(v).rstrip(" ,;") for k, v in m.groupdict().items() if v}   # «tit2»: la seconda forma dello stesso campo
        if g.get("data"): g["data"] = re.sub(r"^(?:[A-Z][a-z]{2})?(\d\d)([A-Z][a-z]{2})$", r"\1 \2", g["data"])   # «Ven01Gen»: il riquadro attacca giorno e mese
        if g.get("data"): g["data"] = re.sub(r"(?i)^(\d\d?)(gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)(20\d\d)$", r"\1 \2 \3", g["data"])   # «6GEN2027» (visitasondrio.it)
        if re.fullmatch(r"\d\d ?[A-Z][a-z]{2}(?: ?/ ?\d\d ?[A-Z][a-z]{2})+", g.get("data", "")): g["data"] = re.sub(r" ?/ ?", " e ", g["data"])   # «16Gen / 30Gen»: due sere, non un periodo (Pordenone)
        if g.get("data"): g["data"] = re.sub(r"(?i)^(\d\d? " + MRX + r") ([a-z]+(?:dì|di)|sabato|domenica)$", lambda m: m.group(m.lastindex) + " " + m.group(1), re.sub(r"(\d)(?=(?:Gen|Feb|Mar|Apr|Mag|Giu|Set|Ott|Nov|Dic)\b)", r"\1 ", g["data"]))   # «01 gennaio giovedì» (La Fenice), «12Gen / 13Gen» (Pordenone)
        if g.get("data"): g["data"] = re.sub(r"^(\d\d?)(?:\. | ?> ?| / )(?=\d\d? [A-Za-z])", r"\1 – ", g["data"])   # «19. 31 gennaio» (Quirino), «22>31 gennaio» (Fontana), «20 / 24 gennaio» (Litta)
        if g.get("data"): g["data"] = re.sub(r"^(?:\d\d?\.){2,}(?=\d\d? [A-Za-z])", lambda m: m.group(0).replace(".", "-"), g["data"])   # «3.4.8.9 Aprile 2027» (Teatro ABC di Catania)
        if g.get("data"): g["data"] = re.sub(r"^(\d\d?)\.(\d\d?)\.(\d\d)$", r"\1/\2/20\3", g["data"])   # «09.01.27» (Audiodrome di Moncalieri)
        if g.get("data"): g["data"] = re.sub(r"(?i)(" + MRX + r"(?:\s+20\d\d)?)\s+(\d{1,2}[.:]\d\d)", r"\1 ore \g<%d>" % (re.compile("(" + MRX + r"(?:\s+20\d\d)?)").groups + 1), g["data"])   # «Venerdì 8 Gennaio 20.45 Sabato 9 Gennaio 20.45»
        ora = ora_it((re.search(r"\d{1,2}(?:[.:,h]\d{2})?", g.get("ora", "").replace("H", ":")) or [""])[0]) or c.get("ora_solita", "")
        if "03:00" < ora < "09:00": ora = ""   # «La Ninetta del Verzee, 8:00»: un refuso del sito, meglio nessuna ora che una sbagliata
        tit = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", g.get("tit", "")).strip(" –-")   # «🌸 LEO CALABASH 🌸»
        if re.match(r"[a-zà-ù]+(?:\s|$)", tit): tit = tit[0].upper() + tit[1:]   # «tootsie – il musical»
        if re.fullmatch(r"[\"“«][^\"“”«»]+[\"”»]", tit): tit = tit[1:-1].strip()
        gen = re.fullmatch(r"(?i)(spettacolo teatrale|(?:live )?in concerto)", tit)   # «Fausto Leali / in concerto»: il titolo è chi c'è, non la parola generica
        if gen: tit = (g.get("chi", "") + (" in concerto" if "concerto" in tit.lower() else "")).strip() if g.get("chi") else ""; g["chi"] = ""
        if tit.endswith("..."): tit = re.split(r"\. | [-–] ", tit)[0] if re.search(r"\. | [-–] ", tit) else ""   # titolo tagliato dall'elenco: mai a metà
        iso = re.match(r"(20\d\d-\d\d-\d\d)T(\d\d:\d\d)", g.get("iso", ""))
        if iso: ora = iso.group(2)
        sue = [(datetime.date.fromisoformat(iso.group(1)), ora)] if iso else \
              [(d, ora_it(o)) for x, o in re.findall(r"(?i)(.+?)\bore\s+(\d{1,2}(?:[.:]\d\d)?)(?!\d)", g.get("data", "")) for d in date_it(x, oggi)] or \
              [(d, ora) for d in date_it(g.get("data", ""), oggi)]   # «sab 10 aprile ore 20:45 dom 11 aprile ore 18:00»: ogni sera la sua ora
        if g.get("com") and g.get("sede"): g["sede"] = f"{g['sede']}, {g['com']}"   # «Frascati - Teatro Capocroce»: prima il comune, poi il luogo
        lunghi = {}
        if c.get("periodo") and not iso:   # «Dal 13 al 24 gennaio», «11 - 27 gennaio e 2 - 10 febbraio»: non si sa in quali sere, una scheda sola dal primo all'ultimo giorno
            for pezzo in re.split(r"\s+e\s+", g.get("data", "")):
                gg = date_it(pezzo, oggi)
                if len(gg) > 6 and (gg[-1] - gg[0]).days == len(gg) - 1:
                    lunghi[gg[0]] = gg[-1]; sue = [x for x in sue if x[0] not in gg[1:]]
        for d, ora in sue:
            k = (tit.lower(), d, ora)
            if re.sub(r"\W", "", tit.lower()) == re.sub(r"\W", "", (c.get("luogo") or "-").lower()): continue   # «ArTeatro» all'Arteatro: il nome del teatro al posto del titolo
            if not tit or re.search(r"(?i)\bnewsletter\b|^(?:privacy|cookie)", tit) or re.fullmatch(r"(?i)il|lo|la|le|i|gli|un|una|l['’]", tit) or k in visti or per_le_scuole(d, ora): continue
            visti.add(k)
            s = serata(tit, d, ora, urllib_join(c["url"], g.get("link", "")), c.get("luogo") or "", c.get("comune") or "", g.get("cat", ""), "")
            s["chi"], s["genere_certo"] = nomi(g.get("chi", "")), genere_certo(g.get("cat", ""))
            if c.get("genere") == "Classica" and (s["genere_certo"] or ("",))[0] == "Pop e altra musica": s["genere_certo"] = ("Classica", "Concerto di musica classica")   # «Concerti 2026/27» della Fenice
            if d in lunghi: s["fino"] = lunghi[d].isoformat()
            if g.get("sede"): s["sede"] = next((v for r, v in (c.get("sedi") or {}).items() if re.search(r, g["sede"], re.I)), re.sub(r"\s+[-–]\s+", ", ", g["sede"]))
            if s.get("sede") and c.get("sedi") and c.get("comune") and not c.get("luogo") and not c.get("luogo_da_evento") and s["sede"].endswith(", " + c["comune"]): s["sede"] = s["sede"][:-len(c["comune"]) - 2]   # «Teatro Litta, Milano»: il comune la voce lo dice già
            out.append(s)
    if c.get("avanti"):   # calendario che va sempre avanti: dopo il 30 giugno 2027, «18 settembre» è del 2027
        prima = ""
        for s in out:
            if prima and s["data"] < prima and (datetime.date.fromisoformat(prima) - datetime.date.fromisoformat(s["data"])).days > 180:
                s["data"] = s["fino"] = (datetime.date.fromisoformat(s["data"]) + datetime.timedelta(days=365)).isoformat()
            prima = max(prima, s["data"])
    if c.get("in_ordine"):   # elenco in ordine di data senza anno, che comincia dalla stagione passata: «14 maggio» in cima è già stato
        limite, buone = "9999", []
        for s in reversed(out):
            if s["data"] <= limite: buone.append(s)
            limite = min(limite, (datetime.date.fromisoformat(s["data"]) + datetime.timedelta(days=45)).isoformat())
        out = buone[::-1]
    return out


def urllib_join(base, link):
    import urllib.parse
    return urllib.parse.urljoin(base, link) if link else base


FILE_LETTI = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "stagioni_lette.txt")


def letti(pagine):
    """dati/stagioni_lette.txt: «# Teatro | Comune | indirizzo della fonte | letto il», poi una riga per spettacolo
    «2027-01-12+13 | 21:00 | Titolo | interpreti | genere» (+13 = anche il 13 dello stesso mese)."""
    out, tea = [], None
    for r in "\n".join(pagine).split("\n"):
        v = [x.strip() for x in r.split("|")]
        if r.startswith("# "): tea = [v[0][2:].strip()] + v[1:]; continue
        if len(v) < 3 or not tea or r.startswith("//"): continue
        mese, giorni = v[0][:8], v[0][8:].split("+")
        for g in giorni:
            d = datetime.date.fromisoformat(mese + g)
            s = serata(v[2], d, v[1], tea[2], tea[0], tea[1], v[4] if len(v) > 4 else "")
            s["chi"], s["genere_certo"] = v[3] if len(v) > 3 else "", genere_certo(v[4]) if len(v) > 4 else None
            out.append(s)
    return out


SALE = {"Zandonai": "Teatro Zandonai, Rovereto", "Valle dei Laghi": "Teatro Valle dei Laghi, Vallelaghi", "Locca di Concei": "Centro Culturale Locca di Concei, Ledro",
        "di Nago": "Casa della Comunità, Nago-Torbole", "Congressi Pin": "Centro Congressi Piné 1000, Baselga di Pinè", "Giacomo Sartori": "Teatro Giacomo Sartori, Ala",
        "Bassa Anaunia": "Auditorium Istituto Comprensivo Bassa Anaunia, Denno", "Rallo": "Teatro Parrocchiale di Rallo, Ville d'Anaunia", "Pala.?anaunia": "Palanaunia, Borgo d'Anaunia",
        "Bersone": "Teatro Comunale di Bersone, Valdaone", "Preore": "Teatro Casa Mondrone, Tre Ville", "di Olle": "Teatro Parrocchiale di Olle, Borgo Valsugana", "Borgo Valsugana": "Teatro di Borgo Valsugana, Borgo Valsugana",
        "Conservatorio di Riva": "Auditorium del Conservatorio, Riva del Garda", "Riva del Garda|Sala 1000": "Palazzo dei Congressi, Riva del Garda", "Scolastico Russel": "Auditorium Polo Scolastico Russell, Cles",
        "Dar[eè]$": "Centro Scolastico di Darè, Porte di Rendena", "Taio": "Teatro Cinema Comunale di Taio, Predaia", "Coredo": "Cinema Teatro Dolomiti, Predaia", "Tione": "Teatro Comunale, Tione di Trento",
        "Giuditta Pasta": "Teatro Giuditta Pasta, Saronno", "Dorsino": "Teatro Comunale, San Lorenzo Dorsino", "Predazzo": "Teatro Comunale, Predazzo", "Lavis$": "Auditorium Comunale di Lavis, Lavis",
        "Cembra": "Teatro Cinema Cembra Lisignago, Cembra Lisignago", "Cartiera": "Teatro alla Cartiera, Rovereto"}


def biglietteria(pagine):
    """Le biglietterie «/list/events» (SecuTix: Coordinamento Teatrale Trentino, Teatro Giuditta Pasta): un riquadro per spettacolo.
    Dove si vende anche il cinema i film hanno l'avviso «Prima di confermare, verifica…» o vanno per giorni di fila: restano fuori."""
    pezzi = [p for h in pagine for p in re.split(r'<section id="prod_', h or "")[1:]]
    prendi = lambda p, r: testo((re.search(r, p, re.S) or [None, ""])[1])  # noqa: E731
    cinema = any("Prima di confermare" in p for p in pezzi)
    film = {re.sub(r" VOS$", "", prendi(p, r'class="title ">([^<]*)')).lower() for p in pezzi if cinema and "TERZI" not in p[:400] and ("Prima di confermare" in p or 'class="range"' in p or re.search(r'class="title ">[^<]* VOS<', p))}
    out = []
    for p in pezzi:
        tit = prendi(p, r'class="title ">([^<]*)')
        sala = " ".join(dict.fromkeys(re.findall(r'class="(?:space|site)">([^<]*)', p)))
        sala = html.unescape(sala)
        sede = next((v for r, v in SALE.items() if re.search(r, sala)), "") or re.sub(r"^((?:\S+ )+?)(?:di|Parrocchiale|don Bosco di) (\S+(?: Terme)?)$", lambda m: f"{m[0]}, {m[2]}", sala)
        giorni = date_it(prendi(p, r'(<p class="[^"]*\bdate">.*?</p>)').replace(" a ", " al "))
        ora = ora_it(prendi(p, r'class="time">([^<]*)'))
        if not tit or re.sub(r" VOS$", "", tit).lower() in film or "," not in sede: continue
        for d in giorni:
            if not per_le_scuole(d, ora): out.append(dict(serata(tit, d, ora, "", *sede.rsplit(", ", 1)), genere_certo=None, chi=""))
    return out


LETTORI = {"cedac": cedac, "puglia": puglia, "umbria": umbria, "ater": ater, "arteven": arteven, "claps": claps, "bolzano": bolzano, "letti": letti, "biglietteria": biglietteria}
# le pagine da aprire partendo dall'indirizzo della voce: nome del circuito → (come trovarle, si tiene anche la prima)
SEGUE = {"puglia": (puglia_rassegne, False), "ater": (ater_stagioni, False), "claps": (claps_pagine, False)}


def leggi(nome, url, prendi):
    """Le serate di un circuito; prendi(indirizzo, dati del modulo) → testo della pagina."""
    if nome == "umbria":   # il calendario mostra un mese; col suo filtro «dal … al …» dà tutta la stagione
        o = datetime.date.today()
        return umbria([prendi(url, {"from": o.isoformat(), "to": (o + datetime.timedelta(days=330)).isoformat()})])
    if nome == "letti": return letti([open(FILE_LETTI, encoding="utf-8").read()])
    prima = prendi(url)
    if nome in SEGUE:
        trova, tieni = SEGUE[nome]
        pagine = ([prima] if tieni else []) + [prendi(u) for u in trova(prima)[:90]]
    else: pagine = [prima]
    return LETTORI[nome](pagine)
