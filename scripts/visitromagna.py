"""Visit Romagna (visitromagna.it): eventi e mostre di tutta la Romagna e del Ferrarese (6/12/2026).

Perché: le mostre della provincia di Ravenna arrivavano solo da turismo.ra.it e arte.it, che non coprono la Bassa Romagna
(Lugo, Bagnacavallo, Massa Lombarda…): mancava «In ponta d'pì» al Museo delle Cappuccine di Bagnacavallo (Stefano 6/12 11:45).
Il sito mostra l'elenco degli eventi solo con JavaScript, ma ha la mappa del sito degli eventi (sitemap-eventi.xml, robots.txt
permette tutto) e ogni scheda è una pagina normale: titolo, sottotitolo, «Luogo», «Eventi» (categoria, es. «Mostre ed Arte»),
«Data», «Costo», descrizione e calendario dei giorni. Le schede lette si tengono in dati/visitromagna.json (ognuna si rilegge
dopo 7 giorni, le finite mai più), così un giro legge solo le novità.
Usato da scripts/eventi_auto.py (funzione visitromagna, per tutte le città: entrano solo i comuni del perimetro).
Prova: scripts/prova_visitromagna.py.
"""
import datetime, html, json, os, re, time

SITEMAP = "https://www.visitromagna.it/sitemap-eventi.xml"
MESI = {"gen": 1, "feb": 2, "mar": 3, "apr": 4, "mag": 5, "giu": 6, "lug": 7, "ago": 8, "set": 9, "ott": 10, "nov": 11, "dic": 12}
MAX_NUOVE = 400          # schede nuove al massimo in un giro (1 al secondo)


def piano(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def data_it(s):
    m = re.match(r"\s*(\d{1,2}) ([a-z]{3})\w* (\d{4})", (s or "").lower())
    return f"{m.group(3)}-{MESI[m.group(2)]:02d}-{int(m.group(1)):02d}" if m and m.group(2) in MESI else ""


def scheda(h, url):
    """Una scheda evento → dizionario; ValueError se la pagina non ha la struttura attesa."""
    t = re.search(r"<h1>(.*?)</h1>", h, re.S)
    if not t:
        raise ValueError("struttura cambiata (manca h1)")
    sotto = re.search(r"</h1>\s*<h2>(.*?)</h2>", h, re.S)
    info = {piano(k).lower(): piano(v) for k, v in re.findall(
        r'<div class="title">(.*?)</div>\s*<div class="value[^"]*">(.*?)</div>', h, re.S)}
    giorni = sorted(set(re.findall(r'"(\d{4}-\d{2}-\d{2})"', (re.search(r"dates:\s*\[(.*?)\]", h, re.S) or [None, ""])[1])))
    dd = [x.strip() for x in info.get("data", "").split(" - ")]
    ini = giorni[0] if giorni else data_it(dd[0] if dd else "")
    fin = giorni[-1] if giorni else data_it(dd[-1] if dd else "")
    desc = re.search(r'id="descrizione"[^>]*>(.*?)<div id="more-info"', h, re.S)
    testo = piano(desc.group(1)) if desc else ""
    # «Dal 24 settembre 2026 al 10 gennaio 2027» nel testo vale più del calendario (che a volte chiude un giorno prima)
    MESE = r"(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)"
    m = re.search(r"[Dd]al (\d{1,2})(?: " + MESE + r")?(?: (\d{4}))? al (\d{1,2}) " + MESE + r" (\d{4})", testo[:400])
    if m:
        f_ = f"{m.group(6)}-{MESI[m.group(5)[:3]]:02d}-{int(m.group(4)):02d}"
        i_ = f"{m.group(3) or m.group(6)}-{MESI[(m.group(2) or m.group(5))[:3]]:02d}-{int(m.group(1)):02d}"
        if i_ <= f_:
            giorni = sorted(set(giorni) | {i_, f_})
            ini, fin = giorni[0], giorni[-1]
    loc = re.findall(r"emiliaromagnaturismo\.it/\w+/localita/([a-z0-9-]+)", desc.group(1) if desc else "")
    uff = re.search(r'<span itemprop="url">.*?href="(https?://[^"]+)"', h, re.S)
    return {"url": url, "titolo": piano(t.group(1)), "sottotitolo": piano(sotto.group(1)) if sotto else "",
            "luogo": info.get("luogo", ""), "categoria": info.get("eventi", ""), "costo": info.get("costo", ""),
            "inizio": ini, "fine": fin or ini, "descr": testo, "localita": loc[0].replace("-", " ") if loc else "",
            "slug": url.rstrip("/").rsplit("/", 1)[-1].replace("-", " "), "sito": uff.group(1) if uff else ""}


SI_MOSTRA = re.compile(r"(?i)\bmostr[ae]\b|esposizion|\bespost|personale di|collettiva|fotograf|\bopere\b|pittur|scultur|"
                       r"installazion|incision|\bdisegni\b|ceramich|antologic|retrospettiv|\bmusei?\b|pinacotec|galleri")
NON_MOSTRA = re.compile(r"(?i)\bsagr[ae]\b|\bfest[ae]\b|festival|natal|christmas|capodanno|carnevale|mercat|fiera|\bpresepi|"
                        r"concert|spettacol|teatro|cinema|degustaz|\bcorsa\b|maratona|luna park|villaggio|\bpista\b|pattin|"
                        r"\bcena\b|pranzo|visita guidata|visite guidate|laboratori|escursion|\btour\b")


def e_mostra(v):
    """Una scheda di «Mostre ed Arte» è una mostra vera? (6/12: la categoria comprende anche sagre, Natale, feste)
    Sì se titolo, sottotitolo o inizio della descrizione parlano di mostra/esposizione/opere/fotografia e non di sagra,
    festa, Natale, mercato, spettacolo; mai se dura un giorno solo o è «in più luoghi» (feste di paese)."""
    if not re.search(r"(?i)mostr|arte", v.get("categoria", "")):
        return False
    if v.get("inizio") and v.get("fine") and v["inizio"] == v["fine"]:
        return False
    if re.search(r"(?i)e altri luoghi|vari luoghi|centro storico|piazz", v.get("luogo", "")):
        return False
    testa = " ".join([v.get("titolo", ""), v.get("sottotitolo", "")])
    corpo = testa + " " + v.get("descr", "")[:300]
    if NON_MOSTRA.search(testa):
        return False
    return bool(SI_MOSTRA.search(corpo))


def leggi(get, cache_file, oggi=None, pausa=1.0, filtro=None):
    """Le schede attuali (dalla cache e le nuove). get(url) -> testo o None. filtro(url) -> True per le schede da leggere:
    il nome del comune è all'inizio dell'indirizzo («…/eventi/40017/bagnacavallo-mostra-…»), così ogni città legge solo le sue
    (6/12: senza filtro il primo giro leggeva 750 schede e il flusso degli eventi rischiava di scadere)."""
    oggi = oggi or datetime.date.today().isoformat()
    cache = json.load(open(cache_file, encoding="utf-8")) if os.path.exists(cache_file) else {}
    sm = get(SITEMAP) or ""
    urls = [u for u in re.findall(r"<loc>(https://www\.visitromagna\.it/eventi/\d+/[^<]+)</loc>", sm) if not filtro or filtro(u)]
    nuove = 0
    limite = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=7)).isoformat()
    for u in urls:
        c = cache.get(u)
        if c and (c.get("fine", "9") < oggi or c.get("letto", "") >= limite):
            continue
        if nuove >= MAX_NUOVE:
            break
        h = get(u)
        time.sleep(pausa)
        nuove += 1
        if not h:
            continue
        try:
            s = scheda(h, u)
        except ValueError:
            continue
        s["letto"] = oggi
        cache[u] = s
    vive = {u: c for u, c in cache.items() if c.get("fine", "") >= oggi and u in set(urls)}
    json.dump({u: c for u, c in cache.items() if c.get("fine", "9") >= oggi}, open(cache_file, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return list(vive.values()), nuove


if __name__ == "__main__":   # controllo: python3 scripts/visitromagna.py --elenco ra fc fe → quali schede sarebbero mostre
    import sys, urllib.request
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import citta_cfg as CC
    sig = [s for s in sys.argv[1:] if not s.startswith("-")]
    nomi = sorted({re.sub(r"[^a-z0-9]+", "-", c.lower().replace("ì", "i").replace("à", "a").replace("ò", "o").replace("è", "e").replace("é", "e")).strip("-")
                   for s in sig for c in CC.comuni(s) + list(CC.CITTA[s].get("alias", {}))}, key=len, reverse=True)
    def get(u):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "AchEvents/1.0"}), timeout=30).read().decode("utf-8", "replace")
        except Exception:
            return None
    cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dati", "visitromagna.json")
    voci, n = leggi(get, cf, filtro=lambda u: any(re.search(r"/eventi/\d+/" + re.escape(x) + r"(-|$)", u) for x in nomi if len(x) >= 3))
    print(f"schede {len(voci)} (lette ora {n})")
    for v in sorted(voci, key=lambda v: (not e_mostra(v), v.get("categoria", ""), v["titolo"])):
        print(("MOSTRA " if e_mostra(v) else "no     ") + f"{v.get('categoria','')[:16]:16} {v['inizio']}→{v['fine']} {v['titolo'][:60]} | {v.get('sottotitolo','')[:50]} | {v.get('luogo','')[:40]}")
