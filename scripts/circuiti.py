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

Le serate del mattino nei giorni di scuola (matinée per le classi) non sono per il pubblico: non entrano."""
import datetime, html, json, re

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


PICCOLE = set("il lo la i gli le l un uno una di del dello della dei degli delle d da dal dallo dalla dai dagli dalle a al allo alla ai agli alle in nel nello nella nei negli nelle con su sul sullo sulla sui sugli sulle per tra fra e ed o ma se che chi non ne ci vi si mi ti c ho ha è né nè come the of and an on to for".split())


ROMANI = re.compile(r"(?=.)X{0,3}(?:IX|IV|V?I{0,3})")


def titolo(t):
    """26/12/2026: «VE NE DICO QUATTRO» → «Ve ne Dico Quattro», «IL RITRATTO DI DORIAN GRAY» → «Il Ritratto di Dorian Gray»;
    «MOLIÈRE. L’arte della beffa» → «Molière. L’arte della beffa»; il trattino attaccato («imperatore– Il») si stacca."""
    t = re.sub(r"\s+", " ", t or "").strip()
    t = re.sub(r"(?<=[a-zà-ùA-Z])\s*[–-]\s+(?=[A-Z])", " – ", t)
    if " – " in t and len(t.split(" – ")[0]) < 12: t = re.sub(r" – (.)", lambda m: ". " + m.group(1).upper(), t, count=1)   # «Napoleon. Il fantasma dell’imperatore»
    def parola(w, inizio):
        if len(w) > 1 and w != "VI" and ROMANI.fullmatch(w): return w   # Riccardo III
        if w.lower() in PICCOLE and not inizio: return w.lower()
        return w[:1].upper() + w[1:].lower()
    if t.isupper():
        out, inizio = [], True
        for x in re.findall(r"[^\W\d_]+|[\W\d_]+", t):
            if x[0].isalpha(): out.append(parola(x, inizio)); inizio = False
            else:
                out.append(x)
                if re.search(r"[.!?:/]\s|[–(«“\"]", x): inizio = True
        return "".join(out)
    # titolo misto: solo le parole lunghe gridate (non le sigle)
    return re.sub(r"\b[A-ZÀ-Ý]{4,}\b", lambda m: m.group(0) if m.group(0) in ("FORM", "RAI") or ROMANI.fullmatch(m.group(0)) else m.group(0).capitalize(), t)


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


LETTORI = {"cedac": cedac, "puglia": puglia, "umbria": umbria, "ater": ater, "arteven": arteven}
# le pagine da aprire partendo dall'indirizzo della voce: nome del circuito → (come trovarle, si tiene anche la prima)
SEGUE = {"puglia": (puglia_rassegne, False), "ater": (ater_stagioni, False)}


def leggi(nome, url, prendi):
    """Le serate di un circuito; prendi(indirizzo, dati del modulo) → testo della pagina."""
    if nome == "umbria":   # il calendario mostra un mese; col suo filtro «dal … al …» dà tutta la stagione
        o = datetime.date.today()
        return umbria([prendi(url, {"from": o.isoformat(), "to": (o + datetime.timedelta(days=330)).isoformat()})])
    prima = prendi(url)
    if nome in SEGUE:
        trova, tieni = SEGUE[nome]
        pagine = ([prima] if tieni else []) + [prendi(u) for u in trova(prima)[:90]]
    else: pagine = [prima]
    return LETTORI[nome](pagine)
