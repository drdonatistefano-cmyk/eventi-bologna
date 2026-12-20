"""Categoria delle mostre che non la dicono nella scheda (20/12/2026, Stefano: «Il mare d'inverno» era «Pittura» ma sono
fotografie; «usa Orchestra e trova tutto, poi crea i presupposti perché d'ora innanzi tutto sia ben catalogato»).

Per ogni mostra il cui titolo, descrizione e sede non hanno nessuna parola guida (regole_auto.indizi_categoria):
  1. PAGINA: apre UNA volta la pagina «fonte» (robots.txt rispettato, mai social né biglietterie), toglie menu, piè di pagina e
     le frasi di servizio («orari, biglietti, le foto e il comunicato stampa»: su arte.it davano «Fotografia» a tutto), e conta
     le parole guida nel testo vero: dati schema.org, og:description, paragrafi. Se la pagina parla di più mostre si guarda
     solo il testo vicino al titolo. Vale se ci sono almeno 2 indizi.
  2. WIKIDATA: se la pagina non basta, l'artista del titolo («Carol Rama», «Jack Vettriano. …») si cerca su Wikidata: solo
     una persona (Q5) col nome identico; la sua professione (fotografo, pittore, scultore, illustratore, designer, regista…)
     dà la categoria. Wikidata è libero (CC0).
Il risultato, anche vuoto (con gli indizi grezzi della pagina e il sito), resta in dati/categorie_fonti.json: ogni pagina e ogni nome si guardano una volta sola (i vuoti
si riprovano dopo 30 giorni). aggiorna.py lo usa a ogni giro (regole_auto.categoria_da_fonti), così la categoria non si perde
quando le mostre si rigenerano. Qui si applica subito anche ai file delle mostre.

uso: python3 scripts/categorie_fonti.py [--max 600] [--senza-rete] [--rifai]   (--senza-rete: solo la memoria; --rifai: rilegge tutto)
"""
import html, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request, urllib.robotparser
from datetime import date, timedelta
from urllib.parse import urlsplit
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as _CC  # noqa: E402
import regole_auto as RA  # noqa: E402

UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
MAI = ("ticketone.", "eventim.", "dice.fm", "facebook.", "instagram.", "vivaticket.", "ticketmaster.", "fever", "tiktok.", "x.com")
MAX = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 600
RETE = "--senza-rete" not in sys.argv
OGGI = date.today().isoformat()
SENZA = os.path.join(RADICE, "dati", "categorie_senza.txt")
# frasi di servizio delle pagine: non dicono di che mostra si tratta
SERVIZIO = re.compile(r"(?i)orari|bigliett|cookie|newsletter|privacy|iscriviti|calcola il percorso|comunicato stampa|"
                      r"le foto e|gallery|seguici|condividi|accedi|registrati|tutti i diritti|p\.\s?iva|credits?\b")
# professioni di Wikidata (etichetta italiana) → categoria
PROFESSIONI = [(r"fotograf", "Fotografia"), (r"pittor|pittric", "Pittura"), (r"scultor|scultric|ceramist", "Scultura"),
               (r"illustrat|fumettist|disegnat|incisor|\bgrafic|vignettist|cartoonist", "Disegno, grafica e illustrazione"),
               (r"design|stilist|architett|orafo|sart", "Design e moda"), (r"regist", "Cinema e spettacolo"),
               (r"installazion|videoartist|artista concettuale|performer|street artist|artista digitale", "Arte contemporanea e installazioni")]


def get(u, t=20, n=1_500_000):
    r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it"})
    with urllib.request.urlopen(r, timeout=t) as f:
        return f.read(n).decode(f.headers.get_content_charset() or "utf-8", "replace")


ROB = {}
def permesso(u):
    p = urlsplit(u); b = f"{p.scheme}://{p.netloc}"
    if b not in ROB:
        rp = urllib.robotparser.RobotFileParser()
        try: rp.parse(get(b + "/robots.txt", 10).splitlines())
        except Exception: rp.parse([])
        ROB[b] = rp
    return ROB[b].can_fetch(UA, u)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def testo_pagina(h, titolo):
    """il testo che parla della mostra: schema.org, og:description, paragrafi; senza frasi di servizio; se la pagina è lunga
    e contiene il titolo, solo i 1.500 caratteri attorno al titolo"""
    parti = []
    for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        parti += re.findall(r'"(?:description|genre|about)"\s*:\s*"([^"]{10,})"', b)
    parti += re.findall(r'<meta[^>]+(?:property|name)="(?:og:description|description)"[^>]+content="([^"]{20,})"', h, re.I)
    corpo = re.sub(r"(?is)<(script|style|nav|header|footer|aside|form)[^>]*>.*?</\1>", " ", h)
    m = re.search(r"(?is)<(article|main)[^>]*>(.*?)</\1>", corpo)
    corpo = m.group(2) if m else corpo
    parti += [re.sub(r"<[^>]+>", " ", p) for p in re.findall(r"(?is)<(?:p|h1|h2)[^>]*>(.*?)</(?:p|h1|h2)>", corpo)[:60]]
    frasi = [f for p in parti for f in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", html.unescape(p))) if f and not SERVIZIO.search(f)]
    t = " ".join(frasi)
    k = norm(titolo)[:30]
    if len(t) > 3000 and k:
        tn = norm(t); i = tn.find(k)
        if i >= 0:
            # posizione approssimata nel testo vero: la normalizzazione toglie pochi caratteri
            t = t[max(0, i - 500): i + 1500]
    return t[:6000]


PAROLINE = ("de", "di", "da", "van", "von", "del", "della", "le", "la", "e")


def _sembra_nome(w):
    return 2 <= len(w) <= 4 and w[0][0].isupper() and w[-1][0].isupper() and w[-1].lower() not in PAROLINE and \
        all(re.match(r"^[A-ZÀ-Ý][a-zà-ÿ'’.-]+$", x) or x.lower() in PAROLINE for x in w)


def nomi_artista(titolo):
    """i nomi di persona possibili nel titolo, al massimo 3: «In Visita - Carol Rama» → Carol Rama; «LUIGI CONCONI E LA
    SCAPIGLIATURA» → Luigi Conconi; «Stefano Graziani Deriva dei continenti» → Stefano Graziani"""
    t = titolo or ""
    if t.upper() == t: t = t.title()
    out = []
    for pezzo in re.split(r"\s+[-–—|:/]\s+|\.\s+|,\s+|\s+e\s+la\s+|\s+e\s+il\s+", t)[:4]:
        w = pezzo.strip(" .«»\"'“”").split()
        for n in (len(w), 3, 2):
            if n <= len(w) and _sembra_nome(w[:n]):
                c = " ".join(w[:n])
                if c not in out: out.append(c)
    return out[:4]


def wd(params):
    u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(dict(params, format="json"))
    return json.loads(get(u, 20))


def da_wikidata(nome):
    """categoria dalla professione di una persona con quel nome esatto su Wikidata; ('', '') se nessuna o dubbia"""
    try:
        r = wd({"action": "wbsearchentities", "search": nome, "language": "it", "uselang": "it", "type": "item", "limit": 5})
        ids = [x["id"] for x in r.get("search", []) if norm(x.get("label")) == norm(nome)]
        if not ids: return "", ""
        ents = wd({"action": "wbgetentities", "ids": "|".join(ids[:5]), "props": "claims"}).get("entities", {})
        persone = [(q, e) for q, e in ents.items()
                   if any(c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") == "Q5" for c in e.get("claims", {}).get("P31", []))]
        if len(persone) != 1: return "", ""   # nessuna persona, o omonimi: non si indovina
        q, e = persone[0]
        occ = [c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id") for c in e.get("claims", {}).get("P106", [])]
        occ = [o for o in occ if o][:12]
        if not occ: return "", ""
        lab = wd({"action": "wbgetentities", "ids": "|".join(occ), "props": "labels", "languages": "it|en"}).get("entities", {})
        trovate = []   # (categoria, professione) nell'ordine di Wikidata
        for o in occ:
            l = (lab.get(o, {}).get("labels", {}).get("it") or lab.get(o, {}).get("labels", {}).get("en") or {}).get("value", "").lower()
            for rx, k in PROFESSIONI:
                if re.search(rx, l): trovate.append((k, l)); break
        # la prima professione d'arte; «regista» solo se non ce n'è un'altra (Ruth Orkin, Man Ray: fotografi, prima registi)
        arte = [x for x in trovate if x[0] != "Cinema e spettacolo"] or trovate
        if arte: return arte[0][0], f"wikidata {q} ({arte[0][1]})"
    except Exception as x:
        print("  wikidata non letto", nome, x)
    return "", ""


def file_mostre():
    out = []
    for k in _CC.TUTTE:
        f = _CC.file_di(k, "mostre.js")
        if os.path.exists(os.path.join(RADICE, f)): out.append(f)
    return out


def netti(mem):
    """20/12/2026 (prima prova: Matisse, Schiele e Klimt in «Fotografia», Ligabue in «Design»): molte pagine dello stesso sito
    hanno le stesse parole nei riquadri fissi («foto», «stampa», «moda»). Per ogni sito con almeno 4 pagine lette si toglie a
    ogni categoria il valore che ha la metà delle sue pagine (la mediana): resta solo ciò che è proprio di quella mostra."""
    per_host = {}
    for v in mem.values():
        if v.get("punti") is not None and v.get("host"): per_host.setdefault(v["host"], []).append(v["punti"])
    base = {}
    for h, L in per_host.items():
        if len(L) < 4: continue
        cats = {k for d in L for k in d}
        base[h] = {k: sorted(d.get(k, 0) for d in L)[len(L) // 2] for k in cats}
    return base


def decidi(v, base, titolo, sede):
    """la categoria di una voce della memoria: prima Wikidata (la professione dell'artista), poi la pagina al netto dei riquadri
    fissi del sito, con almeno 2 indizi e un vantaggio netto sulla seconda categoria"""
    if v.get("a_mano"): return v["a_mano"], "a mano"   # corretta da una chat dopo averla guardata
    p = dict(v.get("punti") or {})
    for k, x in base.get(v.get("host"), {}).items():
        p[k] = p.get(k, 0) - x
    p = {k: x for k, x in p.items() if x > 0}
    o = sorted(p.items(), key=lambda x: -x[1])
    netta = o and o[0][1] >= 2 and (len(o) == 1 or o[0][1] >= 2 * o[1][1])   # almeno 2 indizi e il doppio della seconda
    pag = (o[0][0], "pagina: " + ", ".join(f"{a} {b}" for a, b in o[:3])) if netta else ("", "")
    # la pagina che ne parla molto (4 indizi netti) vince su Wikidata (Riccardo Cordero: «pittore» su Wikidata, sculture qui)
    if netta and o[0][1] >= 4: return pag
    if v.get("wikidata"): return v["wikidata"], v.get("come_wd", "")
    return pag


def main():
    mem = json.load(open(RA.CAT_FONTI, encoding="utf-8")) if os.path.exists(RA.CAT_FONTI) else {}
    rifai = "--rifai" in sys.argv
    letti = nomi = cambiate = senza = 0
    scaduto = (date.today() - timedelta(days=30)).isoformat()
    mostre = []   # (file, dati, testo, i, j)
    for f in file_mostre():
        p = os.path.join(RADICE, f); s = open(p, encoding="utf-8").read()
        i, j = s.index("{"), s.rindex("}") + 1; mostre.append((p, json.loads(s[i:j]), s, i, j))
    # 1. letture (una volta per mostra; i vuoti dopo 30 giorni; --rifai: tutto da capo)
    for p, d, s, i, j in mostre:
        for m in d.get("mostre", []):
            if RA.indizi_categoria(m.get("titolo"), m.get("descrizione"), m.get("sede")): continue
            k = RA.chiave_fonti(m); v = mem.get(k)
            if not RETE or (v and "punti" in v and not rifai and (v.get("categoria") or v.get("quando", "") >= scaduto)): continue
            v = {"categoria": "", "come": "", "quando": OGGI, "punti": None, "host": "", **({"a_mano": v["a_mano"]} if v and v.get("a_mano") else {})}
            for a in (nomi_artista(m.get("titolo")) if nomi < MAX else []):
                nomi += 1; time.sleep(0.5)
                c, come = da_wikidata(a)
                if c: v["wikidata"], v["come_wd"] = c, come; break
            u = m.get("fonte") or ""
            if u.startswith("http") and not any(x in u for x in MAI) and letti < MAX:
                try:
                    if permesso(u):
                        letti += 1; time.sleep(1)
                        t = testo_pagina(get(u), m.get("titolo"))
                        v["punti"] = RA.indizi_categoria(m.get("titolo"), t, m.get("sede")); v["host"] = urlsplit(u).netloc
                except Exception as x:
                    print("  non letto", u[:80], x)
            mem[k] = v
    # 2. decisione, al netto dei riquadri fissi di ogni sito, e applicazione ai file
    base = netti(mem); restano = []
    for v in mem.values():
        if "punti" in v: v["categoria"], v["come"] = decidi(v, base, "", "")
    for p, d, s, i, j in mostre:
        n0 = 0
        for m in d.get("mostre", []):
            if RA.indizi_categoria(m.get("titolo"), m.get("descrizione"), m.get("sede")): continue
            c = (mem.get(RA.chiave_fonti(m)) or {}).get("categoria")
            if c:
                if m.get("categoria") != c: m["categoria"] = c; n0 += 1
            else:
                senza += 1; restano.append(f"{m.get('titolo')} | {m.get('sede')} | {os.path.basename(os.path.dirname(p)) or 'bologna'} | {m.get('fonte') or ''}")
        if n0:
            open(p, "w", encoding="utf-8").write(s[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + s[j:])
            print(f"{os.path.relpath(p, RADICE)}: {n0} categorie dalle fonti")
        cambiate += n0
    json.dump(mem, open(RA.CAT_FONTI, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    # quelle che né la scheda né la fonte né Wikidata dicono: elenco per la chat di Events (ricerca con Xweb, poi «a_mano»)
    open(SENZA, "w", encoding="utf-8").write("# mostre senza categoria trovata: titolo | sede | città | fonte (scritto da categorie_fonti.py)\n"
                                             + "".join(r + "\n" for r in sorted(set(restano))))
    print(f"pagine lette ora: {letti} · nomi cercati su Wikidata: {nomi} · categorie cambiate: {cambiate} · "
          f"in memoria: {len(mem)} (con categoria {sum(1 for x in mem.values() if x.get('categoria'))}) · "
          f"mostre ancora senza nessun indizio: {senza}")


if __name__ == "__main__":
    main()
