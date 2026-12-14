"""Agende dei quotidiani della rete Citynews (14/12/2026, Stefano: «Pisa ha 2 mostre? … in quasi nessuna provincia ci sono
incontri»). Ogni giornale cittadino (pisatoday.it, livornotoday.it, veronasera.it …) ha l'agenda della sua provincia divisa per
tipo: /eventi/tipo/mostre/, /eventi/tipo/incontri/, /eventi/tipo/concerti/, /eventi/tipo/teatri/. Ogni scheda
(/eventi/<nome>.html) ha i dati schema.org (titolo, giorno d'inizio, luogo con indirizzo); il giorno di chiusura e l'ora si
leggono nel testo della scheda («dal 6 novembre al 10 gennaio», «alle 18»). Una scheda senza date chiare si salta: non si inventa.
Letto nel rispetto del robots.txt, una pagina ogni secondo. Usato da eventi_auto.py (mostre) e incontri_auto.py (incontri).
Prova: scripts/prova_citynews.py (senza rete)."""
import datetime, html, json, re, time

DOMINI = {
    "ag": "www.agrigentonotizie.it", "an": "www.anconatoday.it", "ar": "www.arezzonotizie.it", "av": "www.avellinotoday.it",
    "ba": "www.baritoday.it", "bo": "www.bolognatoday.it", "bs": "www.bresciatoday.it", "br": "www.brindisireport.it",
    "ca": "www.cagliaritoday.it", "ce": "www.casertanews.it", "ct": "www.cataniatoday.it", "ch": "www.chietitoday.it",
    "fe": "www.ferraratoday.it", "fi": "www.firenzetoday.it", "fg": "www.foggiatoday.it", "fr": "www.frosinonetoday.it",
    "ge": "www.genovatoday.it", "pe": "www.ilpescara.it", "pc": "www.ilpiacenza.it", "lt": "www.latinatoday.it",
    "le": "www.lecceprima.it", "lc": "www.leccotoday.it", "li": "www.livornotoday.it", "me": "www.messinatoday.it",
    "mi": "www.milanotoday.it", "mo": "www.modenatoday.it", "mb": "www.monzatoday.it", "na": "www.napolitoday.it",
    "no": "www.novaratoday.it", "pd": "www.padovaoggi.it", "pa": "www.palermotoday.it", "pr": "www.parmatoday.it",
    "pg": "www.perugiatoday.it", "pi": "www.pisatoday.it", "pn": "www.pordenonetoday.it", "co": "www.quicomo.it",
    "ra": "www.ravennatoday.it", "rc": "www.reggiotoday.it", "rn": "www.riminitoday.it", "rm": "www.romatoday.it",
    "sa": "www.salernotoday.it", "ss": "www.sassaritoday.it", "so": "www.sondriotoday.it", "ta": "www.tarantotoday.it",
    "tr": "www.ternitoday.it", "to": "www.torinotoday.it", "tn": "www.trentotoday.it", "tv": "www.trevisotoday.it",
    "ts": "www.triesteprima.it", "ud": "www.udinetoday.it", "ve": "www.veneziatoday.it", "vr": "www.veronasera.it",
    "vi": "www.vicenzatoday.it", "vt": "www.viterbotoday.it", "fc": "www.forlitoday.it",
}
MESI = {m: i for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(), 1)}
_M = "|".join(MESI)


def link_schede(h, dominio):
    """Indirizzi delle schede nella pagina di un tipo (in ordine, senza doppioni)."""
    out = []
    for u in re.findall(r'href="((?:https?:)?(?://%s)?/eventi/[a-z0-9][a-z0-9-]+\.html)"' % re.escape(dominio), h or ""):
        u = "https://" + dominio + u if u.startswith("/eventi/") else ("https:" + u if u.startswith("//") else u)
        if "/eventi/weekend/" not in u and u not in out: out.append(u)
    return out


def _data(g, m, a, rif):
    """Giorno e mese in parole; l'anno mancante è quello che mette la data più vicina dopo rif."""
    g, m = int(g), MESI[m.lower()]
    if a: return datetime.date(int(a), m, g)
    d = datetime.date(rif.year, m, g)
    return d if d >= rif - datetime.timedelta(days=200) else datetime.date(rif.year + 1, m, g)


def testo(h):
    h = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", h or "")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def scheda(h, url=""):
    """Dati di una scheda: titolo, inizio, fine, ora, luogo, indirizzo, gratis. None se mancano titolo, data o luogo."""
    ev = None
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: dati = json.loads(b)
        except ValueError: continue
        for x in (dati if isinstance(dati, list) else [dati]):
            if isinstance(x, dict) and x.get("@type") == "Event": ev = x; break
        if ev: break
    if not ev or not ev.get("name") or not re.match(r"\d{4}-\d{2}-\d{2}", ev.get("startDate") or ""): return None
    loc = ev.get("location") or {}
    luogo = html.unescape((loc.get("name") or "").strip()) if isinstance(loc, dict) else ""
    ind = html.unescape(loc.get("address") or "") if isinstance(loc, dict) and isinstance(loc.get("address"), str) else ""
    if not luogo or luogo.lower() in ("location varie", "luoghi vari", "varie"): return None
    inizio = datetime.date.fromisoformat(ev["startDate"][:10])
    t = testo(h)
    fine = inizio
    m = re.search(r"(?i)\bdal(?:l')?\s*(\d{1,2})\s*(%s)?\s*(\d{4})?\s+al(?:l')?\s*(\d{1,2})\s*(%s)\s*(\d{4})?" % (_M, _M), t)
    if m:
        try:
            a = _data(m.group(1), m.group(2) or m.group(5), m.group(3) or (m.group(6) if not m.group(2) else None), inizio)
            b = _data(m.group(4), m.group(5), m.group(6), a)
            if a == inizio and b >= a: fine = b
        except (ValueError, KeyError): pass
    else:
        m = re.search(r"(?i)\bfino al(?:l')?\s*(\d{1,2})\s*(%s)\s*(\d{4})?" % _M, t)
        if m:
            try:
                b = _data(m.group(1), m.group(2), m.group(3), inizio)
                if b >= inizio: fine = b
            except (ValueError, KeyError): pass
    ora = ""
    o = re.search(r"(?i)\b(?:alle(?: ore)?|ore|dalle(?: ore)?)\s*(\d{1,2})(?:[.:](\d{2}))?\b", t)
    if o and int(o.group(1)) < 24: ora = f"{int(o.group(1)):02d}:{o.group(2) or '00'}"
    tit = html.unescape(ev["name"]).strip()
    q = re.match(r"(?i)^(?:mostra|esposizione|incontro|presentazione(?: del libro)?|conferenza)\s*[:\-–]?\s*['‘’\"“«](.+?)['’\"”»](.*)$", tit)
    if q: tit = q.group(1).strip()
    else:   # 14/12/2026: titoli-notizia («Alla Fondazione Fioroni di Legnago la mostra “Comune sentire”»): si tiene il titolo virgolettato
        v = re.search(r'[“«"]([^”»"]{3,120})[”»"]', tit)
        if v and (len(tit) > 60 or not tit.startswith(v.group(0))): tit = v.group(1).strip(" ,.:")
    return {"titolo": tit, "inizio": inizio, "fine": fine, "ora": ora, "luogo": luogo, "indirizzo": ind, "url": url,
            "gratis": bool(re.search(r"(?i)\b(gratis|gratuit[oa]|ingresso libero)\b", t[:4000]))}


def leggi(sigla, tipo, get, permesso=lambda u: True, pagine=2, massimo=60, pausa=1.0):
    """Schede di un tipo per la provincia: lista di dict (vedi scheda). get(u) -> html."""
    dom = DOMINI.get(sigla)
    if not dom: return [], "nessun giornale Citynews"
    base = f"https://{dom}/eventi/tipo/{tipo}/"
    if not permesso(base): return [], "robots.txt vieta"
    links = []
    for p in range(1, pagine + 1):
        h = get(base if p == 1 else f"{base}pag/{p}/")
        if not h: break
        nuovi = [u for u in link_schede(h, dom) if u not in links]
        if not nuovi: break
        links += nuovi
        time.sleep(pausa)
    out = []
    for u in links[:massimo]:
        h = get(u)
        time.sleep(pausa)
        s = scheda(h, u)
        if s: out.append(s)
    return out, f"{len(links)} schede, {len(out)} con dati"
