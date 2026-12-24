#!/usr/bin/env python3
"""Percorso inverso (15/12/2026, Stefano: «Ti devi concentrare su tutte le piccole province e comuni con poche mostre. Fai il
percorso inverso: cerca teatri, musei, palazzi, usa quelli di Places e vedi se ci sono rassegne, spettacoli, mostre o concerti»
e «palazzetti sport, multisale, chiese sconsacrate ecc»).

Invece di partire dalle agende, si parte dai LUOGHI: quelli del censimento di Events (dati/censimento_luoghi/<sigla>.json:
teatri, musei, biblioteche, cinema e multisale, locali, luoghi di eventi, palazzetti, ex chiese) e quelli di Ach's Places
(dati/luoghi_places.json). Per ognuno con un sito proprio, non ancora letto da Events, si guarda se il sito pubblica un
calendario che il programma sa leggere da solo ogni lunedì:
  - «tribe»: l'elenco eventi di WordPress (The Events Calendar), /wp-json/tribe/events/v1/events;
  - «ics»: il calendario da importare nel telefono (?ical=1, /events/?ical=1);
  - «wp»: un tipo di contenuto «evento/mostra/spettacolo» nell'elenco ufficiale di WordPress (/wp-json/wp/v2/types);
  - «jsonld»: dati schema.org «Event» con date future nella pagina principale o nelle pagine eventi/mostre/stagione/agenda.
Scrive dati/percorso_inverso.json: per provincia, i luoghi guardati e i calendari trovati (metodo, indirizzo, eventi futuri).
Una memoria evita di riguardare un sito già guardato negli ultimi 60 giorni. Le province più povere passano per prime.
Uso: python3 scripts/percorso_inverso.py [--sigle "mt aq kr"] [--massimo 900] [--rivedi: solo i luoghi già trovati, con i titoli]
     … --accendi [--secco]   22/12/2026: i calendari trovati con almeno 3 eventi futuri diventano lettori (dati/locali_sito.json)
                             con regole prudenti (voce_lettore) e un registro (dati/fonti_accese.json)
     … --pausa               22/12/2026: guarda le fonti in pausa (siti di luoghi): non risponde / senza calendario leggibile /
                             riparata da sola col metodo giusto; stato in dati/salute_fonti.json
     … --comuni [--sigle …] [--massimo N]   22/12/2026: censimento dei siti dei comuni (elenco degli eventi del modello
                             nazionale o API di io-Comune): dati/comuni_siti.json, dati/agende_comuni.json; li accende --accendi"""
import concurrent.futures as CF, datetime, json, os, re, sys, time, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
OUT = os.path.join(R, "dati", "percorso_inverso.json")
PAGINE = ["", "eventi/", "mostre/", "agenda/", "calendario/", "stagione/", "spettacoli/", "events/"]
NON_SITI = re.compile(r"mymovies|comingsoon|facebook|instagram|wikipedia|tripadvisor|google\.|italia\.it|cultura\.gov\.it|"
                      r"beniculturali|ticketone|vivaticket|eventbrite|booking\.|youtube|linktr\.ee")


def dominio(u):
    return re.sub(r"^https?://(www\.)?", "", u or "").split("/")[0].lower()


def base(u):
    m = re.match(r"(https?://[^/]+)", u or "")
    return (m.group(1) + "/") if m else ""


def candidati(sigla, censimento, places, coperti):
    """I luoghi da guardare di una provincia: con sito proprio, non già letti da Events, un dominio una volta sola."""
    visti, out = set(coperti), []
    quanti = {}   # 22/12/2026: un sito scritto per più luoghi (il comune, la diocesi, l'ufficio turistico) non è il sito di uno solo
    for x in list(censimento) + list(places):
        d = dominio((x.get("sito") or "").strip())
        if d: quanti[d] = quanti.get(d, 0) + 1
    for x in censimento:
        s = (x.get("sito") or "").strip()
        if x.get("coperto") or not s.startswith("http") or NON_SITI.search(s): continue
        d = dominio(s)
        if d in visti: continue
        visti.add(d); out.append({"nome": x.get("nome", ""), "comune": x.get("comune", ""), "cat": x.get("cat", ""), "sito": s, "da": "censimento"})
    for x in places:
        s = (x.get("sito") or "").strip()
        d = dominio(s)
        if not s.startswith("http") or NON_SITI.search(s) or d in visti: continue
        visti.add(d); out.append({"nome": x.get("nome", ""), "comune": x.get("comune_places", ""), "cat": "places", "sito": s, "da": "places"})
    # prima teatri, luoghi di eventi, musei; poi il resto
    for x in out: x["quanti"] = quanti.get(dominio(x["sito"]), 1)
    ordine = {"teatro": 0, "evento": 1, "museo": 2, "musica": 3, "places": 4, "cinema": 5, "biblioteca": 6}
    return sorted(out, key=lambda x: ordine.get(x["cat"], 9))


def eventi_ld(h, oggi):
    """Quanti eventi schema.org con una data da oggi in poi ci sono in una pagina."""
    n = 0
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if isinstance(e, dict) and "Event" in str(e.get("@type", "")) and max(str(e.get("endDate") or ""), str(e.get("startDate") or ""))[:10] >= oggi:
                n += 1
    return n


def esempi_ld(h, oggi):
    """Fino a cinque (data, titolo) futuri dai dati schema.org di una pagina: per far vedere che cosa c'è davvero."""
    out = []
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if isinstance(e, dict) and "Event" in str(e.get("@type", "")):
                d = str(e.get("startDate") or "")[:10]
                if max(str(e.get("endDate") or ""), d)[:10] >= oggi: out.append([d, re.sub(r"\s+", " ", str(e.get("name") or ""))[:90]])
    return out[:5]


def esempi_ics(t, oggi):
    out = []
    for v in re.findall(r"(?s)BEGIN:VEVENT(.*?)END:VEVENT", t or ""):
        d = re.search(r"DTSTART[^:\n]*:(\d{8})", v); s = re.search(r"\nSUMMARY[^:\n]*:(.*)", v)
        if d and d.group(1) >= oggi.replace("-", ""):
            g = d.group(1); out.append([f"{g[:4]}-{g[4:6]}-{g[6:]}", (s.group(1).strip() if s else "")[:90]])
    return sorted(out)[:5]


def ics_futuri(t, oggi):
    oggi8 = oggi.replace("-", "")
    return sum(1 for d in re.findall(r"DTSTART[^:\n]*:(\d{8})", t or "") if d >= oggi8) if "BEGIN:VCALENDAR" in (t or "") else 0


def guarda(luogo, get, oggi):
    """Prova i quattro modi su un sito; restituisce i calendari trovati [{metodo, url, futuri}]."""
    b, trovati = base(luogo["sito"]), []
    if not b: return trovati
    _, t = get(b + "wp-json/tribe/events/v1/events?per_page=20&start_date=" + oggi)
    try:
        j = json.loads(t or "")
        ev = j.get("events", []) if isinstance(j, dict) else []
        if ev: trovati.append({"metodo": "tribe", "url": b, "futuri": len(ev), "sedi": sedi_tribe(ev),
                               "esempi": [[str(e.get("start_date", ""))[:10], re.sub(r"<[^>]+>", "", str(e.get("title", "")))[:90]] for e in ev[:5]]})
    except ValueError: pass
    for u in (b + "?ical=1", b + "events/?ical=1", b + "eventi/?ical=1"):
        _, t = get(u)
        n = ics_futuri(t, oggi)
        if n: trovati.append({"metodo": "ics", "url": u, "futuri": n, "sedi": sedi_ics(t, oggi), "esempi": esempi_ics(t, oggi)}); break
    _, t = get(b + "wp-json/wp/v2/types")
    try:
        j = json.loads(t or "")
        tipi = [k for k in (j if isinstance(j, dict) else {}) if re.search(r"event|evento|mostr|spettacol|concert|show|rassegn", k, re.I)]
        tipi = [k for k in tipi if k not in ("tribe_events",)]
        if tipi:
            # 15/12: un tipo «evento» vuoto o fermo da anni non serve; si guarda la data dell'ultima scheda e i titoli
            u = b + "wp-json/wp/v2/" + (j[tipi[0]].get("rest_base") or tipi[0])
            _, t2 = get(u + "?per_page=5&_fields=title,modified,link")
            try: sch = json.loads(t2 or "[]")
            except ValueError: sch = []
            sch = [s for s in sch if isinstance(s, dict)] if isinstance(sch, list) else []
            ult = max((str(s.get("modified", ""))[:10] for s in sch), default="")
            if ult: trovati.append({"metodo": "wp", "url": u, "futuri": 0, "tipo": tipi[0], "ultima": ult,
                                    "esempi": [[str(s.get("modified", ""))[:10], re.sub(r"<[^>]+>", "", str((s.get("title") or {}).get("rendered", "")))[:90]] for s in sch]})
    except (ValueError, AttributeError): pass
    titolo = ""
    for i, p in enumerate([luogo["sito"]] + [b + x for x in PAGINE[1:]]):
        _, h = get(p)
        if i == 0:   # 22/12/2026: il titolo della prima pagina dice di chi è il sito (per accendere da soli solo i calendari giusti)
            titolo = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", (re.search(r"(?is)<title[^>]*>(.*?)</title>", h or "") or [None, ""])[1])).strip()[:120]
        n = eventi_ld(h, oggi)
        if n: trovati.append({"metodo": "jsonld", "url": p, "futuri": n, "sedi": sedi_ld(h, oggi), "esempi": esempi_ld(h, oggi)}); break
    for t in trovati: t["titolo_sito"] = titolo
    return trovati


# ---------- 22/12/2026: accendere da soli i calendari trovati e riparare le fonti in pausa ----------
# Stefano 11:22: «fai in modo che le fonti siano stabilizzate per ogni provincia e comune, che se ne trovino altre… in modo
# lineare, economico e con grande qualità». Misura del 22/12: 38 calendari con eventi futuri trovati dal percorso inverso e mai
# accesi (bisognava accenderli a mano), 218 siti di teatri e locali in pausa (208 non hanno mai dato un evento) senza sapere perché.
MIN_FUTURI = 3
ACCESE = os.path.join(R, "dati", "fonti_accese.json")    # registro: che cosa si è acceso o riparato da solo, quando e perché
SALUTE = os.path.join(R, "dati", "salute_fonti.json")    # perché una fonte in pausa non dà eventi
STANDARD = ("Il Tacco di Bacco", "Xceed", "Mentelocale", "Giornale –", "Sardegna Turismo", "Songkick", "Zero –", "ATCL", "ERT ")
GENERICHE = set("""museo musei teatro teatri cinema biblioteca galleria comunale civico civica nazionale provinciale diocesano
palazzo centro sala auditorium associazione fondazione circolo club arte della delle degli dello nazionali casa villa""".split())
RUMORE = re.compile(r"(?i)\bchius|riapertur|orari[oe]? di apertura|gita scolastica|\bcors[oi]\b|tesserament|\bscuol[ae]\b|"
                    r"\bmessa\b|\brosario\b|adorazione|catechesi|\bvespri\b|\bnovena\b")   # 22/12: il calendario di una diocesi non è un cartellone
ESCLUDI_MISTA = r"(?i)\bcors[oi] (?:di|base|online)\b|laborator|per le scuole|sportello|assemblea|riunione|tesserament|open day|webinar"


def _norm(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip()


def sedi_tribe(ev):
    import html as _h
    out = set()
    for e in ev:
        v = e.get("venue")
        if isinstance(v, dict) and str(v.get("venue") or "").strip():
            out.add(", ".join(_h.unescape(str(v.get(k) or "")).strip() for k in ("venue", "city") if str(v.get(k) or "").strip()))
    return sorted(out)[:8]


def sedi_ics(t, oggi):
    out = set()
    for v in re.findall(r"(?s)BEGIN:VEVENT(.*?)END:VEVENT", re.sub(r"\r?\n[ \t]", "", t or "")):
        d = re.search(r"DTSTART[^:\n]*:(\d{8})", v); l = re.search(r"\nLOCATION[^:\n]*:(.*)", v)
        if d and d.group(1) >= oggi.replace("-", "") and l and l.group(1).strip(): out.add(l.group(1).replace("\\,", ",").strip()[:80])
    return sorted(out)[:8]


def sedi_ld(h, oggi):
    out = set()
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if isinstance(e, dict) and "Event" in str(e.get("@type", "")) and max(str(e.get("endDate") or ""), str(e.get("startDate") or ""))[:10] >= oggi:
                loc = e.get("location"); loc = loc[0] if isinstance(loc, list) and loc else loc
                n = loc.get("name") if isinstance(loc, dict) else (loc if isinstance(loc, str) else "")
                if n and str(n).strip(): out.add(str(n).strip()[:80])
    return sorted(out)[:8]


def parole_forti(nome, comune=""):
    via = set(_norm(comune).split())
    return {w for w in _norm(nome).split() if len(w) >= 4 and w not in GENERICHE and w not in via}


TIPI = ("teatro", "museo", "auditorium", "biblioteca", "galleria", "palazzo", "sala", "castello", "fondazione", "centro")


def suo(luogo, tr):
    """Vero se il sito è proprio di quel luogo: una parola forte del nome sta nel dominio, nel titolo della prima pagina o
    nei luoghi scritti negli eventi. Un nome fatto solo di parole comuni («Teatro Comunale» di Carpi) vale se nel dominio
    o nel titolo ci sono insieme il tipo e il comune. 22/12/2026: il censimento dà anche siti sbagliati (alla biblioteca di
    Settimo San Pietro il sito del museo di Sinnai): senza questa conferma un calendario finirebbe sul luogo sbagliato."""
    nome, comune = luogo.get("nome", ""), luogo.get("comune", "")
    dom = re.sub(r"[^a-z0-9]", "", dominio(tr.get("url", "")).rsplit(".", 1)[0])
    tit = set(_norm(tr.get("titolo_sito", "")).split())
    forti = parole_forti(nome, comune)
    if forti:
        return bool(forti & tit) or any(w in dom for w in forti) or any(forti & set(_norm(x).split()) for x in tr.get("sedi", []))
    tipo = [w for w in _norm(nome).split() if w in TIPI]
    com = [w for w in _norm(comune).split() if len(w) >= 4]
    if not tipo or not com: return False
    return (tipo[0] in dom and any(w in dom for w in com)) or (tipo[0] in tit and all(w in tit for w in com))


def voce_lettore(sigla, luogo, tr, oggi, comuni=()):
    """La voce di dati/locali_sito.json per un calendario trovato, oppure (None, perché no). Regole prudenti (22/12/2026):
    - mai i cinema (i film li legge la sezione Cinema), mai meno di MIN_FUTURI eventi futuri, mai se gli esempi sono solo
      chiusure, corsi, gite;
    - sempre come agenda «mista»: a valle entra solo ciò che si riconosce come spettacolo, mostra o visita
      (regole_auto.genere_evento, tipo_non_spettacolo), il resto si scarta;
    - calendario di PIÙ luoghi (più luoghi scritti negli eventi, o sito condiviso da più luoghi): ogni evento va nel luogo
      scritto nell'evento; se tra i luoghi ci sono altri comuni il comune deve essere scritto, altrimenti vale quello del sito;
    - calendario di UN luogo: solo se il sito è davvero suo (funzione suo)."""
    import regole_auto as RA
    if luogo.get("cat") == "cinema": return None, "programma di un cinema: i film li legge la sezione Cinema"
    if tr.get("metodo") not in ("tribe", "ics", "jsonld"): return None, f"metodo «{tr.get('metodo')}» senza lettore automatico"
    if int(tr.get("futuri") or 0) < MIN_FUTURI: return None, f"solo {tr.get('futuri', 0)} eventi futuri (ne servono {MIN_FUTURI})"
    titoli = [t for _, t in tr.get("esempi", []) if t]
    if titoli and all(RA.NON_SPETTACOLO.search(t) or RUMORE.search(t) for t in titoli): return None, "negli esempi solo chiusure, corsi, gite o visite"
    if titoli and sum(1 for t in titoli if re.search(r"[čšžćđČŠŽ]", t)) * 2 >= len(titoli): return None, "titoli non in italiano"
    url = base(tr["url"]).rstrip("/") if tr["metodo"] == "tribe" else tr["url"]
    sedi = [x for x in tr.get("sedi", []) if _norm(x)]
    v = {"nome": luogo.get("nome", ""), "comune": luogo.get("comune", ""), "url": url, "metodo": tr["metodo"], "misto": True, "escludi": ESCLUDI_MISTA,
         "nota": f"{oggi}: acceso da solo dal percorso inverso ({tr.get('futuri')} eventi futuri)"}
    if luogo.get("cat") == "teatro":   # il calendario di un teatro: ciò che non è musica è «Teatro», come i lettori dei teatri del 14/12
        v.pop("misto"); v["genere"] = "Teatro"   # (prova del 22/12: «Sei vivo, cretino!» al Teatro delle Muse cadeva come «genere non riconoscibile»)
    diversi = {_norm(x.split(",")[0]) for x in sedi}
    if len(diversi) >= 2 or (int(luogo.get("quanti") or 1) >= 2 and sedi):
        mio = _norm(luogo.get("comune", ""))
        altri = {_norm(c) for c in comuni} - {mio, ""}
        fuori = any(_norm(parte) in altri for x in sedi for parte in x.split(",")[1:])
        v.update({"nome": "Agenda – " + dominio(url), "citta": sigla, "luogo_da_evento": True})
        if fuori or not mio: v.update({"comune": "", "comune_obbligatorio": True})
        return v, ""
    if int(luogo.get("quanti") or 1) >= 2: return None, "sito condiviso da più luoghi e gli eventi non dicono dove sono"
    if luogo.get("da") != "censimento" and not suo(luogo, tr): return None, "luogo di Places: il sito non porta il suo nome"
    if not suo(luogo, tr): return None, "non si capisce se il sito è di questo luogo (nome assente da dominio, titolo ed eventi)"
    return v, ""


def accendi(memoria, letti, oggi, comuni_di=None):
    """Aggiunge a `letti` (dati/locali_sito.json) le voci dei calendari trovati e non ancora letti. Un dominio una volta
    sola in tutta la guida. Restituisce (accese, saltate): [(sigla, voce)], [(sigla, nome, perché)]."""
    coperti = {dominio(u) for v in letti.values() for e in v for u in (e["url"] if isinstance(e.get("url"), list) else [e.get("url", "")])}
    accese, saltate = [], []
    for sigla, luoghi in memoria.get("province", {}).items():
        for l in luoghi:
            buoni = sorted((t for t in l.get("trovati", []) if int(t.get("futuri") or 0) > 0), key=lambda t: -int(t.get("futuri") or 0))
            if not buoni: continue
            if dominio(buoni[0]["url"]) in coperti or dominio(l.get("sito")) in coperti: continue
            v, perche = voce_lettore(sigla, l, buoni[0], oggi, comuni_di(sigla) if comuni_di else ())
            if not v:
                saltate.append((sigla, l.get("nome", ""), perche)); continue
            if any(x["nome"] == v["nome"] for x in letti.get(sigla, [])):
                saltate.append((sigla, v["nome"], "c'è già un lettore con questo nome")); continue
            letti.setdefault(sigla, []).append(v); coperti.add(dominio(v["url"])); accese.append((sigla, v))
    return accese, saltate


def da_riparare(letti, pausa):
    """Le fonti in pausa che sono siti di luoghi (non le famiglie uguali per tutte le province): [(sigla, voce)]."""
    out = []
    for sigla, nomi in pausa.items():
        for v in letti.get(sigla, []):
            if v.get("nome") in nomi and not v.get("standard") and not str(v.get("nome", "")).startswith(STANDARD) and v.get("metodo") in ("elenco", "jsonld", "ics", "tribe"):
                out.append((sigla, v))
    return out


def cadute(letti, resa, pausa, minimo=8):
    """24/12/2026 (Stefano: «ricontrolla che tutto sia in ordine per un'ottima gestione degli aggiornamenti»): le fonti
    ACCESE cadute di colpo a zero — l'ultima lettura dà 0 eventi e prima ne dava di solito almeno `minimo` (mediana di almeno
    3 letture). Nel giro del 24/12 erano 8 (Teatro di Varese da 47 a 0, Teatro Giordano di Foggia da 22 a 0…): prima
    passavano tre giri a zero (dieci giorni) prima che qualcuno le guardasse. Ora la domenica si guardano subito, come le
    fonti in pausa: perché non rispondono e, se il sito ha cambiato calendario, la riparazione. → [(sigla, voce)]."""
    out = []
    for sigla, voci in letti.items():
        for v in voci:
            if v.get("standard") or str(v.get("nome", "")).startswith(STANDARD) or v.get("metodo") not in ("elenco", "jsonld", "ics", "tribe"): continue
            if v.get("nome") in pausa.get(sigla, []): continue
            n = [int(x.get("sul_sito") or 0) for x in (resa.get(sigla, {}).get(v.get("nome")) or []) if x.get("esito") == "ok"]
            if len(n) >= 4 and n[-1] == 0 and sorted(n[:-1])[len(n[:-1]) // 2] >= minimo: out.append((sigla, v))
    return out


def ripara(voce, get, oggi):
    """Perché una fonte in pausa non dà eventi, e la voce corretta se il sito ha un calendario che il programma sa leggere.
    → (stato, voce nuova o None). Stati: «non risponde», «riparata», «calendario leggibile, lettore da guardare»,
    «senza calendario leggibile»."""
    u0 = voce["url"] if isinstance(voce.get("url"), str) else (voce.get("url") or [""])[0]
    _, h = get(base(u0))
    if not h:
        _, h = get(u0)
        if not h: return "non risponde", None
    tr = [t for t in guarda({"sito": u0}, get, oggi) if t.get("metodo") in ("tribe", "ics", "jsonld") and int(t.get("futuri") or 0) >= 2]
    if not tr: return "senza calendario leggibile", None
    t = max(tr, key=lambda t: int(t["futuri"]))
    url = base(t["url"]).rstrip("/") if t["metodo"] == "tribe" else t["url"]
    if not voce.get("luogo_da_evento"):
        # 22/12/2026 (primo giro: il Priscilla Club, letto da una pagina di rivieradisco.it, «riparato» col calendario di
        # TUTTI i locali di quel sito, 384 eventi): il calendario trovato deve essere del locale, non del sito che lo ospita
        if len({_norm(x.split(",")[0]) for x in t.get("sedi", []) if _norm(x)}) >= 2: return "il sito ha il calendario di più luoghi", None
        if not suo({"nome": voce.get("nome", ""), "comune": voce.get("comune", "")}, t): return "il calendario trovato non porta il nome del locale", None
    if t["metodo"] == voce.get("metodo") and dominio(url) == dominio(u0) and url.rstrip("/") == u0.rstrip("/"):
        return "calendario leggibile, lettore da guardare", None
    nuova = {k: v for k, v in voce.items() if k not in ("scopri", "link", "pagine", "url_trovato")}
    nuova.update({"metodo": t["metodo"], "url": url,
                  "nota_riparata": f"{oggi}: da «{voce.get('metodo')}» {u0} a «{t['metodo']}» ({t['futuri']} eventi futuri), riparata da sola"})
    return "riparata", nuova


def segna_salute(salute, sigla, nome, stato, oggi):
    """Tiene per ogni fonte in pausa lo stato e da quando: «non risponde» tre volte di fila = sito da togliere (lo decide Stefano)."""
    v = salute.setdefault(sigla, {}).get(nome) or {}
    if v.get("stato") == stato: v = dict(v, visto=oggi, volte=int(v.get("volte", 1)) + (0 if v.get("visto") == oggi else 1))
    else: v = {"stato": stato, "dal": oggi, "visto": oggi, "volte": 1}
    salute[sigla][nome] = v
    return v


# ---------- 22/12/2026: i siti dei comuni (Stefano 11:22: «fonti stabilizzate per ogni provincia e comune») ----------
# Ogni comune ha un sito ufficiale (elenco da Wikidata: codice ISTAT e sito) e quasi tutti lo hanno rifatto col modello
# nazionale, che ha un elenco degli eventi fatto allo stesso modo ovunque (scripts/locali_sito.py: lettori «comune» e
# «plone»). Qui si guarda ogni sito una volta ogni 60 giorni: se l'elenco c'è e ha almeno un evento in arrivo con luogo e
# data leggibili, il comune diventa una fonte. Costo: zero (archivio pubblico); circa 10 richieste per comune.
COMUNI_SITI = os.path.join(R, "dati", "comuni_siti.json")
AGENDE_COMUNI = os.path.join(R, "dati", "agende_comuni.json")
WIKIDATA = ("https://query.wikidata.org/sparql?format=json&query=" +
            "SELECT%20%3Fistat%20%3Fnome%20%3Fsito%20WHERE%20%7B%20%3Fc%20wdt%3AP635%20%3Fistat%20%3B%20wdt%3AP856%20%3Fsito%20%3B%20rdfs%3Alabel%20%3Fnome%20.%20FILTER(LANG(%3Fnome)%20%3D%20%22it%22)%20%7D")
ELENCHI_COMUNE = ("vivere-il-comune/eventi/", "it/events", "Vivere-il-comune/Eventi", "it-it/appuntamenti", "eventi/", "it/vivere/eventi")


def siti_dei_comuni(risposta, comuni_italia):
    """Dalla risposta di Wikidata → {sigla: {comune: sito}}. Solo i comuni dell'elenco ISTAT (codice di 6 cifre, nome
    uguale); con più siti vale quello col dominio «comune.»."""
    nomi = {k.lower(): (k, v.lower()) for k, v in comuni_italia.items()}
    out = {}
    for b in (risposta.get("results") or {}).get("bindings", []):
        istat, nome, sito = (b.get(k, {}).get("value", "") for k in ("istat", "nome", "sito"))
        k = nomi.get(nome.lower())
        if not k or not re.fullmatch(r"\d{6}", istat) or not sito.startswith("http"): continue
        prima = out.setdefault(k[1], {}).get(k[0])
        if not prima or ("comune." in dominio(sito) and "comune." not in dominio(prima)): out[k[1]][k[0]] = sito
    return out


def guarda_comune(sito, get, oggi, leggi_elenco, leggi_scheda, schede=6):
    """Che cosa offre il sito di un comune: {"metodo": "plone"|"comune", "url", "schede", "futuri", "esempi"} oppure None
    (sito che non risponde, senza elenco degli eventi, o fatto in un altro modo). «futuri» = eventi in arrivo con titolo,
    data e luogo letti dal programma (per «plone»: quanti ne dichiara l'API)."""
    b = base(sito)
    if not b: return None
    f0, h0 = get(b)
    if not h0: return None
    b = base(f0) or b   # il sito può essersi spostato (comune.re.it → comune.reggioemilia.it)
    if re.search(r"plone|volto|\+\+api\+\+|io-comune", h0, re.I):
        _, t = get(b + f"++api++/@search?portal_type=Event&end.query={oggi}&end.range=min&b_size=1")
        try:
            j = json.loads(t or "")
            if isinstance(j, dict) and int(j.get("items_total") or 0) > 0:
                return {"metodo": "plone", "url": b.rstrip("/"), "schede": int(j["items_total"]), "futuri": int(j["items_total"]),
                        "esempi": [["", str(x.get("title", ""))[:80], ""] for x in (j.get("items") or [])[:3] if isinstance(x, dict)]}
        except ValueError: pass   # muto: non è l'API di Plone, si prova l'elenco delle pagine
    # l'elenco: prima il collegamento scritto in prima pagina, poi gli indirizzi del modello
    scritti = [m for m in re.findall(r'href="([^"#?]+)"', h0) if re.search(r"(?i)(?:^|/)(?:eventi|events|appuntamenti|manifestazion[ei](?:-ed-eventi)?)/?$", m)]
    visti = []
    for p in [urllib.parse.urljoin(f0 or b, x) for x in scritti[:2]] + [b + x for x in ELENCHI_COMUNE]:
        if p.rstrip("/").lower() in visti or dominio(p) != dominio(b): continue
        visti.append(p.rstrip("/").lower())
        if len(visti) > 5: break
        f, h = get(p)
        n_ld = eventi_ld(h, oggi)
        if n_ld:   # 22/12/2026: l'elenco ha già gli eventi schema.org (siti «it-it/appuntamenti»): li legge il lettore «jsonld»
            return {"metodo": "jsonld", "url": f or p, "schede": n_ld, "futuri": n_ld, "esempi": [[d, t, ""] for d, t in esempi_ld(h, oggi)[:4]]}
        voci = leggi_elenco(f or p, h or "")
        if not voci: continue
        fut, es = 0, []
        for u, v in list(voci.items())[:schede]:
            _, h2 = get(u)
            sc = leggi_scheda(h2 or "")
            ini, fin = (sc["data"], sc["fino"]) if sc["data"] else v["date"]
            if sc["titolo"] and ini and (fin or ini) >= oggi:   # senza luogo scritto il comune fa da luogo (locali_sito.m_comune)
                fut += 1; es.append([ini, sc["titolo"][:80], sc["luogo"][:50]])
        return {"metodo": "comune", "url": f or p, "schede": len(voci), "futuri": fut, "esempi": es[:4]}
    return None


def accendi_comuni(agende, letti, oggi, minimo=1):
    """I comuni con almeno un evento in arrivo letto bene diventano lettori (dati/locali_sito.json). Un sito una volta
    sola; rilanciato non fa doppioni. → (accesi, saltati)."""
    coperti = {dominio(u) for v in letti.values() for e in v for u in (e["url"] if isinstance(e.get("url"), list) else [e.get("url", "")])}
    accesi, saltati = [], []
    for sigla, el in agende.get("province", {}).items():
        for x in el:
            if dominio(x.get("url")) in coperti or dominio(x.get("sito")) in coperti: continue
            if int(x.get("futuri") or 0) < minimo:
                saltati.append((sigla, x["comune"], "nessun evento in arrivo letto bene")); continue
            nome = f"Comune di {x['comune']} – agenda"
            if any(v.get("nome") == nome for v in letti.get(sigla, [])): continue
            v = {"nome": nome, "comune": x["comune"], "citta": sigla, "url": x["url"], "metodo": x["metodo"], "luogo_da_evento": True, "misto": True, "tipi": True,
                 "escludi": ESCLUDI_MISTA, "nota": f"{oggi}: agenda del sito del comune, accesa da sola ({x['futuri']} eventi in arrivo)"}
            if x["metodo"] == "jsonld": v.pop("tipi")   # gli eventi schema.org non dicono il tipo: resta agenda mista
            letti.setdefault(sigla, []).append(v); coperti.add(dominio(x["url"])); accesi.append((sigla, v))
    return accesi, saltati


if __name__ == "__main__":
    import citta_cfg as CC, locali_sito as LS
    a = sys.argv[1:]
    sigle = a[a.index("--sigle") + 1].split() if "--sigle" in a else None
    massimo = int(a[a.index("--massimo") + 1]) if "--massimo" in a else 900
    rivedi = "--rivedi" in a   # 15/12: riguarda solo i luoghi già trovati (con i titoli degli eventi), senza la memoria dei 60 giorni
    oggi = datetime.date.today().isoformat()
    try: memoria = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError): memoria = {"province": {}, "guardati": {}}
    guardati = memoria.setdefault("guardati", {})
    limite = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    attive = json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]
    places = json.load(open(os.path.join(R, "dati", "luoghi_places.json"), encoding="utf-8")).get("province", {})
    letti = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
    coperti = {dominio(u) for v in letti.values() for e in v for u in (e["url"] if isinstance(e.get("url"), list) else [e.get("url", "")])}
    try: coperti |= {dominio(m["url"]) for v in json.load(open(os.path.join(R, "dati", "musei_sito.json"), encoding="utf-8")).values() if isinstance(v, list) for m in v}
    except (OSError, ValueError): pass

    def get(u):
        if not LS.permesso(u): return 0, ""
        try: return LS.get(u)
        except Exception: return 0, ""

    def _scrivi(p, d):
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(p, "a").write("\n")

    def _permesso():
        """Il sì di Stefano perché le fonti si accendano e si riparino da sole su main: dati/orchestra.json, «accendi_da_sole»."""
        try: return bool(json.load(open(os.path.join(R, "dati", "orchestra.json"), encoding="utf-8")).get("accendi_da_sole"))
        except (OSError, ValueError): return False

    def _registro(righe):
        try: reg = json.load(open(ACCESE, encoding="utf-8"))
        except (OSError, ValueError): reg = []
        _scrivi(ACCESE, reg + righe)

    if "--pausa" in a:   # perché le fonti in pausa non danno eventi; chi ha un calendario leggibile si ripara da sola
        PL, PR = os.path.join(R, "dati", "fonti_in_pausa.json"), os.path.join(R, "dati", "resa_fonti.json")
        pausa = json.load(open(PL, encoding="utf-8")); resa = json.load(open(PR, encoding="utf-8"))
        try: salute = json.load(open(SALUTE, encoding="utf-8"))
        except (OSError, ValueError): salute = {}
        giu = cadute(letti, resa, pausa)
        lavoro = [(s, v) for s, v in giu + da_riparare(letti, pausa) if not sigle or s in sigle][:massimo]
        print(f"fonti da guardare: {len(lavoro)} ({len(giu)} accese e cadute a zero di colpo: " + ", ".join(f"{s} {v['nome']}" for s, v in giu[:20]) + ")", flush=True)
        ripara_davvero = "--se-permesso" not in a or _permesso()   # su main le riparazioni si scrivono solo col sì di Stefano
        if not ripara_davvero: print("riparazioni: solo elenco (manca il sì di Stefano in dati/orchestra.json); lo stato resta in dati/salute_fonti.json")
        conti, righe = {}, []
        with CF.ThreadPoolExecutor(max_workers=12) as ex:
            for (s, v), (stato, nuova) in zip(lavoro, ex.map(lambda sv: ripara(sv[1], get, oggi), lavoro)):
                conti[stato] = conti.get(stato, 0) + 1
                sal = segna_salute(salute, s, v["nome"], stato, oggi)
                if nuova and not ripara_davvero:
                    sal["riparabile"] = {"metodo": nuova["metodo"], "url": nuova["url"]}; continue
                if nuova:
                    letti[s][letti[s].index(v)] = nuova
                    resa.get(s, {}).pop(v["nome"], None)   # storia azzerata: al prossimo giro si rilegge col metodo nuovo
                    if v["nome"] in pausa.get(s, []): pausa[s].remove(v["nome"])
                    righe.append({"quando": oggi, "sigla": s, "nome": v["nome"], "che": "riparata", "metodo": nuova["metodo"], "url": nuova["url"], "nota": nuova["nota_riparata"]})
                    print(f"  riparata {s} {v['nome']}: {nuova['nota_riparata']}", flush=True)
        _scrivi(SALUTE, salute); _scrivi(os.path.join(R, "dati", "locali_sito.json"), letti); _scrivi(PL, pausa); _scrivi(PR, resa)
        if righe: _registro(righe)
        print("salute delle fonti in pausa: " + ", ".join(f"{k} {n}" for k, n in sorted(conti.items(), key=lambda x: -x[1])))
        sys.exit(0)

    if "--accendi" in a:   # i calendari trovati con eventi futuri diventano lettori (dati/locali_sito.json), con il registro
        accese, saltate = accendi(memoria, letti, oggi, LS.comuni_di)
        try: agende = json.load(open(AGENDE_COMUNI, encoding="utf-8"))
        except (OSError, ValueError): agende = {}   # muto: il censimento dei comuni non è ancora passato
        acc_c, salt_c = accendi_comuni(agende, letti, oggi)   # 22/12/2026: anche i siti dei comuni con eventi in arrivo
        accese += acc_c
        print(f"comuni: {len(acc_c)} agende da accendere, {len(salt_c)} senza eventi in arrivo letti bene")
        if "--se-permesso" in a and not _permesso():   # su main le fonti nuove si accendono da sole solo se Stefano ha detto sì
            a.append("--secco"); print("accensione: solo elenco (manca il sì di Stefano in dati/orchestra.json)")
        for s, v in accese: print(f"  accesa {s} {v['nome']} [{v['metodo']}] {v['url']}" + (" (agenda di più luoghi)" if v.get("luogo_da_evento") else ""))
        for s, n, perche in saltate: print(f"  non accesa {s} {n}: {perche}")
        if accese and "--secco" not in a:
            _scrivi(os.path.join(R, "dati", "locali_sito.json"), letti)
            _registro([{"quando": oggi, "sigla": s, "nome": v["nome"], "che": "accesa", "metodo": v["metodo"], "url": v["url"], "nota": v["nota"]} for s, v in accese])
        print(f"percorso inverso, accensione: {len(accese)} fonti accese, {len(saltate)} lasciate (col perché)")
        sys.exit(0)

    def povertà(s):   # le province più povere prima: mostre + spettacoli già in guida
        cart = CC.TUTTE[s][1].strip("./")   # Bologna sta nella cartella principale (15/12: prima risultava «vuota» e passava prima)
        n = 0
        for f in ("mostre.js", "eventi.js"):
            try:
                t = open(os.path.join(R, cart, f), encoding="utf-8").read(); n += len(json.JSONDecoder().raw_decode(t[t.index("["):])[0])
            except (OSError, ValueError): pass
        return n
    if "--comuni" in a:   # 22/12/2026: censimento dei siti dei comuni (vedi guarda_comune)
        try: siti = json.load(open(COMUNI_SITI, encoding="utf-8"))
        except (OSError, ValueError): siti = {}
        if not siti.get("comuni") or siti.get("aggiornato", "") < (datetime.date.today() - datetime.timedelta(days=30)).isoformat():
            try:
                _, t = LS.get(WIKIDATA, 20_000_000)
                nuovi = siti_dei_comuni(json.loads(t or "{}"), json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"])
            except (OSError, ValueError, KeyError) as ex:
                nuovi = {}; print(f"elenco dei siti dei comuni non aggiornato: {type(ex).__name__}")
            if sum(len(v) for v in nuovi.values()) >= 5000:   # un elenco monco non sostituisce quello buono
                siti = {"_nota": "Siti ufficiali dei comuni (Wikidata: codice ISTAT P635 e sito ufficiale P856), per sigla di provincia. Rifatto ogni 30 giorni da scripts/percorso_inverso.py --comuni.",
                        "aggiornato": oggi, "comuni": nuovi}
                json.dump(siti, open(COMUNI_SITI, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True); open(COMUNI_SITI, "a").write("\n")
            print(f"siti dei comuni: {sum(len(v) for v in siti.get('comuni', {}).values())} (aggiornato {siti.get('aggiornato', 'mai')})", flush=True)
        try: agende = json.load(open(AGENDE_COMUNI, encoding="utf-8"))
        except (OSError, ValueError): agende = {}
        agende.setdefault("guardati", {}); agende.setdefault("province", {})
        lavoro = []
        for sg in (sigle or sorted(attive, key=povertà)):
            for com, sito in sorted(siti.get("comuni", {}).get(sg, {}).items()):
                if agende["guardati"].get(dominio(sito), "") >= limite or dominio(sito) in coperti: continue
                lavoro.append((sg, com, sito))
        lavoro = lavoro[:massimo]
        print(f"comuni da guardare: {len(lavoro)}", flush=True)

        def un_comune(x):
            try: return x, guarda_comune(x[2], get, oggi, LS.elenco_comune, LS.scheda_comune)
            except Exception as ex: return x, {"errore": f"{type(ex).__name__}: {str(ex)[:80]}"}

        def salva_agende():
            agende["_nota"] = ("Censimento dei siti dei comuni (scripts/percorso_inverso.py --comuni): per provincia, i comuni con un elenco degli eventi leggibile "
                               "(metodo «comune» = modello nazionale, «plone» = io-Comune) e quanti eventi in arrivo; «guardati»: siti già visti (60 giorni).")
            agende["_aggiornato"] = oggi
            json.dump(agende, open(AGENDE_COMUNI, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True); open(AGENDE_COMUNI, "a").write("\n")
        fatti, conti = 0, {}
        with CF.ThreadPoolExecutor(max_workers=24) as ex:   # siti tutti diversi: nessuno riceve più di una richiesta alla volta
            for (sg, com, sito), r in ex.map(un_comune, lavoro):
                fatti += 1
                agende["guardati"][dominio(sito)] = oggi
                el = agende["province"].setdefault(sg, []); el[:] = [y for y in el if y.get("comune") != com]
                if r and r.get("errore"): conti["errore"] = conti.get("errore", 0) + 1; print(f"  {sg} {com}: {r['errore']}", flush=True)
                elif r:
                    el.append(dict(r, comune=com, sito=sito, visto=oggi))
                    k = f"{r['metodo']}, {'con' if r['futuri'] else 'senza'} eventi in arrivo"; conti[k] = conti.get(k, 0) + 1
                    if r["futuri"]: print(f"  {sg} {com}: {r['metodo']} {r['futuri']} in arrivo su {r['schede']} · " + " | ".join(f"{e[0]} {e[1]} @ {e[2]}" for e in r["esempi"][:2]), flush=True)
                else: conti["senza elenco leggibile"] = conti.get("senza elenco leggibile", 0) + 1
                if fatti % 300 == 0:
                    print(f"  … {fatti}/{len(lavoro)} {conti}", flush=True); salva_agende()
        salva_agende()
        print(f"censimento dei comuni: {fatti} guardati · " + ", ".join(f"{k} {v}" for k, v in sorted(conti.items(), key=lambda x: -x[1])))
        sys.exit(0)

    ordine = sigle or sorted(attive, key=povertà)
    lavoro = []
    for s in ordine:
        try: cen = json.load(open(os.path.join(R, "dati", "censimento_luoghi", s + ".json"), encoding="utf-8")).get("luoghi", [])
        except (OSError, ValueError): cen = []
        for x in candidati(s, cen, places.get(s, []), coperti):
            if rivedi or guardati.get(dominio(x["sito"]), "") >= limite: continue
            lavoro.append((s, x))
    lavoro = lavoro[:massimo]
    if rivedi:
        lavoro = [(s, {k: v for k, v in x.items() if k not in ("trovati", "visto")}) for s, el in memoria["province"].items() for x in el]
        conti = {}   # 22/12/2026: quanti luoghi (censimento e Places, tutta Italia) hanno lo stesso sito
        for s in attive:
            try: cen = json.load(open(os.path.join(R, "dati", "censimento_luoghi", s + ".json"), encoding="utf-8")).get("luoghi", [])
            except (OSError, ValueError): cen = []
            for y in list(cen) + list(places.get(s, [])):
                d = dominio((y.get("sito") or "").strip())
                if d: conti[d] = conti.get(d, 0) + 1
        for _, x in lavoro: x["quanti"] = max(1, conti.get(dominio(x["sito"]), 1))
    print(f"percorso inverso: {len(lavoro)} siti da guardare ({len(ordine)} province)", flush=True)

    def uno(sx):
        s, x = sx
        try: return s, x, guarda(x, get, oggi)
        except Exception: return s, x, []
    fatti = 0
    with CF.ThreadPoolExecutor(max_workers=12) as ex:
        for s, x, tr in ex.map(uno, lavoro):
            fatti += 1
            guardati[dominio(x["sito"])] = oggi
            if tr:
                el = memoria["province"].setdefault(s, [])
                el[:] = [y for y in el if dominio(y["sito"]) != dominio(x["sito"])] + [dict(x, trovati=tr, visto=oggi)]
                print(f"  {s} {x['nome']} ({x['comune']}): " + ", ".join(f"{t['metodo']} {t['futuri']}" + (f" (ultima {t['ultima']})" if t.get("ultima") else "") for t in tr), flush=True)
                for t in tr:
                    for d, ti in t.get("esempi", []): print(f"      {t['metodo']} {d} {ti}", flush=True)
            elif rivedi:
                el = memoria["province"].get(s, []); el[:] = [y for y in el if dominio(y["sito"]) != dominio(x["sito"])]
            if fatti % 100 == 0:
                print(f"  … {fatti}/{len(lavoro)}", flush=True)
                json.dump(memoria, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    memoria["_nota"] = ("Percorso inverso (scripts/percorso_inverso.py): per provincia, i luoghi con un calendario leggibile dal "
                        "programma (tribe, ics, wp, jsonld) e quanti eventi futuri; «guardati»: domini già visti (non si rivedono per 60 giorni).")
    memoria["_aggiornato"] = oggi
    json.dump(memoria, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"percorso inverso: {fatti} siti guardati, {sum(len(v) for v in memoria['province'].values())} luoghi con un calendario in memoria")
