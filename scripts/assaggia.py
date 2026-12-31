"""Assaggio di tante fonti insieme (31/12/2026, Stefano: «usa l'orchestra potenziato per cercare e consolidare le fonti»).

Prima di scrivere un lettore si vuole sapere, in un colpo solo e senza aprire le pagine a mano: il robots.txt ci lascia
leggere? la pagina risponde a GitHub? quanti eventi futuri ha nei dati schema.org, con quali sedi? altrimenti, quali link di
eventi e quante date scritte? Siti diversi in parallelo, stesso sito in fila (una pagina ogni 1,5 secondi, come i lettori).
Lo usa la sonda (dati/sonda.json, voce «assaggia»: [["nome", "url", opzioni]…]); non salva niente.
Opzioni: «intera» (stampa la pagina compressa), «segui» regex + «n» (assaggia anche le prime n pagine trovate).
Prova: scripts/prova_assaggia.py"""
import base64, collections, concurrent.futures as F, datetime, os, re, sys, urllib.parse, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402

_DATE = re.compile(r"(?i)\b\d{1,2}[/.]\d{1,2}[/.](?:20)?2[67]\b|\b\d{1,2}\s+(?:gen|feb|mar|apr|mag|giu|dic)[a-z]*\b|\b2027-\d\d-\d\d\b")


def giudizio(u, h, oggi=None):
    """Riga di giudizio su una pagina già letta: eventi schema.org futuri con le sedi, date scritte, modelli di link."""
    oggi = oggi or datetime.date.today().isoformat()
    ev = [e for e in LS.jsonld(h) if (LS.data_iso(e["fine"])[0] or LS.data_iso(e["inizio"])[0] or "") >= oggi]
    sedi = collections.Counter(e.get("sede") or "(senza sede)" for e in ev)
    modelli = collections.Counter()
    for a in re.findall(r'href="([^"#]+)"', h):
        p = urllib.parse.urlparse(urllib.parse.urljoin(u, a))
        if p.netloc != urllib.parse.urlparse(u).netloc: continue
        modelli[re.sub(r"[^/]*\d[^/]*|[^/]{25,}", "*", p.path)] += 1
    return {"schema": len(ev), "sedi": sedi.most_common(6), "esempi": [(e["inizio"][:16], e["titolo"][:50]) for e in ev[:3]],
            "date": len(set(_DATE.findall(LS.testo(h)))), "link": [x for x in modelli.most_common(6) if x[1] > 3]}


def una(nome, url, op):
    righe = [f"\n--- {nome} · {url}"]
    if not LS.permesso(url): return righe + ["   VIETATA dal robots.txt"]
    try: f, h = LS.get(url, 3_000_000)
    except Exception as ex: return righe + [f"   NON RISPONDE: {str(ex)[:120]}"]
    g = giudizio(f, h)
    righe.append(f"   {len(h)} caratteri · schema.org futuri {g['schema']} · date scritte {g['date']}")
    if g["sedi"]: righe.append("   sedi: " + " | ".join(f"{k} ×{v}" for k, v in g["sedi"]) + "  es.: " + str(g["esempi"]))
    if g["link"]: righe.append("   link: " + "  ".join(f"{k} ×{v}" for k, v in g["link"]))
    if op.get("intera"): righe.append("   INTERA " + url + " " + base64.b64encode(zlib.compress(h.encode(), 9)).decode())
    if op.get("segui"):
        visti = []
        for a in re.findall(r'href="([^"#]+)"', h):
            a = urllib.parse.urljoin(f, a.replace("&amp;", "&"))
            if re.search(op["segui"], a) and a not in visti: visti.append(a)
        righe.append(f"   da seguire {len(visti)}: " + " ".join(visti[:40]))
        for a in visti[:int(op.get("n", 1))]: righe += una(nome + " »", a, {k: v for k, v in op.items() if k == "intera"})
    return righe


def tutti(voci):
    siti = collections.OrderedDict()
    for v in voci: siti.setdefault(urllib.parse.urlparse(v[1]).netloc, []).append((v[0], v[1], v[2] if len(v) > 2 else {}))
    def sito(gruppo):
        out = []
        for v in gruppo:
            try: out += una(*v)
            except Exception as ex: out.append(f"\n--- {v[0]} · errore {type(ex).__name__}: {str(ex)[:120]}")
        return out
    with F.ThreadPoolExecutor(12) as ex:
        for r in ex.map(sito, siti.values()): print("\n".join(r), flush=True)
