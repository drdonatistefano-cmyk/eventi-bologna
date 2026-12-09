#!/usr/bin/env python3
"""Dal censimento dei luoghi alla mappa delle fonti: la pagina del programma di ogni teatro e locale che la guida non legge.

6/12/2026, Stefano («tutti e due»: il lettore di Visit Romagna e i 152 teatri con sito ufficiale che il censimento ha
trovato fuori dalla guida). Per ogni teatro, sala da concerto, centro d'arte, locale con musica o spazio per eventi del
censimento (dati/censimento_luoghi/<sigla>.json) che non è nella guida e ha un sito:
  1. apre la home e cerca fra i link dello stesso sito quelli del programma (programma, stagione, cartellone, calendario,
     eventi, spettacoli, concerti, agenda…), preferendo quelli con l'anno o la stagione in corso;
  2. apre i due migliori e conta le date dei prossimi sei mesi («12 dicembre», «12/12/2026», «sab 12 dic»…);
  3. tiene la pagina con più date future (almeno 3), o la home se le date stanno lì.
Risultato: dati/censimento_luoghi/calendari_<sigla>.json (tutti, con l'esito) e, con --applica, le pagine buone in
dati/fonti.json con «sorveglia»: true (la sentinella e il flusso Cartelloni le leggono gratis ogni settimana; il giro del
lunedì guarda le novità). Un sito già nella mappa delle fonti non si aggiunge due volte.

Uso (rete: nel flusso «Censimento dei luoghi», dopo il censimento):
    python3 scripts/calendari_luoghi.py --citta ra [--citta fe] | --tutte [--applica]
Prova: scripts/prova_calendari_luoghi.py.
"""
import datetime, html, json, os, re, sys, time, urllib.parse, urllib.request

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402
CEN = os.path.join(RADICE, "dati", "censimento_luoghi")
FONTI = os.path.join(RADICE, "dati", "fonti.json")
UA = "AchEventsCensimento/1.0 (+https://achevents.com; ricerca dei calendari dei luoghi)"
PAROLE = [("programma", 5), ("cartellone", 5), ("stagione", 5), ("calendario", 4), ("spettacoli", 4), ("concerti", 4),
          ("eventi", 3), ("agenda", 3), ("events", 3), ("program", 3), ("rassegn", 3), ("prossim", 2), ("live", 1), ("news", 0)]
NO_DOMINI = re.compile(r"facebook\.|instagram\.|wikipedia\.|youtube\.|twitter\.|tripadvisor\.|google\.|linktr\.ee")
MESI = {"gennaio": 1, "febbraio": 2, "marzo": 3, "aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7, "agosto": 8,
        "settembre": 9, "ottobre": 10, "novembre": 11, "dicembre": 12, "gen": 1, "feb": 2, "mar": 3, "apr": 4, "mag": 5,
        "giu": 6, "lug": 7, "ago": 8, "set": 9, "ott": 10, "nov": 11, "dic": 12}
CAT_FONTE = {"teatro": ("teatro", ["spettacoli"]), "musica": ("locale", ["concerti"]), "evento": ("locale", ["spettacoli", "concerti"]),
             # 6/12/2026 (mostre deboli a Modena e Forlì-Cesena): anche i musei, con la pagina delle mostre temporanee
             "museo": ("museo", ["mostre"]),
             # 6/12/2026 (incontri vuoti a Modena, Forlì-Cesena e Firenze): le biblioteche, con la pagina di incontri e presentazioni
             "biblioteca": ("biblioteca", ["incontri"]),
             # 6/12/2026 (Stefano: il CinemaCity di Ravenna ha concerti e spettacoli con artisti dal vivo che non
             # comparivano): anche i cinema, con la pagina degli eventi dal vivo, pure quando la sala è già nella guida
             "cinema": ("cinema", ["spettacoli", "concerti"])}
PAROLE_MOSTRE = [("mostre", 5), ("mostra", 5), ("esposizion", 5), ("exhibition", 4), ("in corso", 4), ("temporane", 4),
                 ("eventi", 2), ("calendario", 2), ("agenda", 2), ("news", 0)]
PAROLE_INCONTRI = [("incontri", 5), ("presentazion", 5), ("autori", 4), ("eventi", 4), ("iniziative", 4), ("appuntamenti", 4),
                   ("conferenz", 3), ("calendario", 2), ("agenda", 2), ("news", 0)]
# categorie con una pagina speciale: (parole per scegliere il link, di che cosa deve parlare la pagina, date future minime)
PAROLE_LIVE = [("eventi", 5), ("live", 5), ("spettacoli", 5), ("concerti", 5), ("teatro", 3), ("rassegn", 3), ("calendario", 2), ("news", 0)]
SPECIALI = {"cinema": (PAROLE_LIVE, r"(?i)esibizion|dal vivo|\blive\b|concerto|stand.?up|spettacolo teatrale|in scena|sul palco", 2),
            "museo": (PAROLE_MOSTRE, r"(?i)mostr|esposizion|exhibition", 2),
            "biblioteca": (PAROLE_INCONTRI, r"(?i)incontr|presentazion|autor|conferenz|lettur", 2)}


def scarica(url, pausa=0.7):
    time.sleep(pausa)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.geturl(), r.read(1_500_000).decode("utf-8", errors="replace")


def testo(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", h, flags=re.S | re.I)))


def date_future(t, oggi):
    """quante date diverse dei prossimi 6 mesi ci sono nel testo"""
    fine = oggi + datetime.timedelta(days=183)
    trovate = set()
    for g, m, a in re.findall(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{2,4})\b", t):
        try:
            a = int(a) + (2000 if len(a) == 2 else 0)
            trovate.add(datetime.date(a, int(m), int(g)))
        except ValueError:
            pass
    nomi = "|".join(sorted(MESI, key=len, reverse=True))
    for g, m, a in re.findall(r"\b(\d{1,2})\s+(" + nomi + r")\.?(?:\s+(\d{4}))?\b", t.lower()):
        mm = MESI[m]
        aa = int(a) if a else (oggi.year if mm >= oggi.month - 1 else oggi.year + 1)
        try:
            trovate.add(datetime.date(aa, mm, int(g)))
        except ValueError:
            pass
    return len({d for d in trovate if oggi <= d <= fine})


def link_programma(base, h, oggi, parole=None):
    """link dello stesso sito che sembrano il programma (o le mostre), dal più promettente"""
    parole = parole or PAROLE
    dom = urllib.parse.urlparse(base).netloc.replace("www.", "")
    out = {}
    for href, txt in re.findall(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', h, re.S | re.I):
        try:   # 8/12/2026: un link malformato («[caldera_form id=…]», Genova) faceva fallire tutto il censimento
            u = urllib.parse.urljoin(base, html.unescape(href))
            p = urllib.parse.urlparse(u)
            _ = p.hostname
        except ValueError:
            continue
        if p.scheme not in ("http", "https") or p.netloc.replace("www.", "") != dom or re.search(r"\.(pdf|jpe?g|png|zip)$", p.path, re.I):
            continue
        chi = (p.path + " " + testo(txt)).lower()
        s = sum(v for k, v in parole if k in chi)
        if not s:
            continue
        anno = str(oggi.year)
        if anno in chi or str(oggi.year + 1) in chi or re.search(r"\b\d{2}[-/]\d{2}\b", chi):
            s += 3
        out[u.split("?")[0] if "?" not in p.path else u] = max(s, out.get(u, 0))
    return sorted(out, key=lambda u: (-out[u], len(u)))


def calendario(sito, oggi, museo=False, cat=None):
    """(pagina, date future, esito) per un sito; per un museo la pagina delle mostre (deve parlare di mostre), per una
    biblioteca quella di incontri e presentazioni (6/12/2026). museo=True vale come cat="museo"."""
    cat = cat or ("museo" if museo else None)
    parole, tema, minimo = SPECIALI.get(cat, (None, None, 3))
    if not sito.startswith("http"):
        sito = "https://" + sito
    if NO_DOMINI.search(sito):
        return "", 0, "sito social: niente calendario leggibile"
    try:
        base, h = scarica(sito)
    except Exception as e:
        return "", 0, f"sito non raggiungibile ({type(e).__name__})"
    migliore, n_m = base, date_future(testo(h), oggi)
    if tema and not re.search(tema, testo(h)):
        n_m = 0
    for u in link_programma(base, h, oggi, parole)[:2]:
        try:
            uu, hh = scarica(u)
        except Exception:
            continue
        tt = testo(hh)
        n = date_future(tt, oggi) if (not tema or re.search(tema, tt)) else 0
        if n > n_m or (n == n_m and n and migliore == base):
            migliore, n_m = uu, n
    if n_m >= minimo:
        return migliore, n_m, "ok"
    return migliore, n_m, "poche date future (programma non pubblicato o pagina che si apre solo con JavaScript)"


def cerca(sigla, oggi=None, limite=400, solo=None):
    oggi = oggi or datetime.date.today()
    r = json.load(open(os.path.join(CEN, f"{sigla}.json"), encoding="utf-8"))
    out = []
    for l in r["luoghi"]:
        # la sala del cinema è già nella guida per i film, ma i suoi eventi dal vivo no: si guarda lo stesso
        if solo and l["cat"] not in solo:
            continue
        if (l["coperto"] and l["cat"] != "cinema") or l["cat"] not in CAT_FONTE or not l.get("sito") or l.get("priorita", 2) > 1:
            continue
        if len(out) >= limite:
            break
        try: pag, n, esito = calendario(l["sito"], oggi, cat=l["cat"])
        except Exception as ex: pag, n, esito = "", 0, f"errore: {str(ex)[:80]}"   # 8/12/2026: un sito rotto non ferma gli altri
        out.append({"nome": l["nome"], "comune": l["comune"], "cat": l["cat"], "sito": l["sito"], "pagina": pag, "date_future": n, "esito": esito})
    json.dump({"sigla": sigla, "data": oggi.isoformat(), "luoghi": out}, open(os.path.join(CEN, f"calendari_{sigla}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return out


def applica(sigla, data=None):
    """le pagine buone in dati/fonti.json; restituisce i nomi aggiunti"""
    pc = os.path.join(CEN, f"calendari_{sigla}.json")
    if not os.path.exists(pc):
        return []
    c = json.load(open(pc, encoding="utf-8"))
    f = json.load(open(FONTI, encoding="utf-8"))
    dom = lambda u: urllib.parse.urlparse(u).netloc.replace("www.", "").lower()
    noti = {(p["citta"], dom(p["url"])) for p in f["pagine"]} | {(p["citta"], p["url"].rstrip("/")) for p in f["pagine"]}
    nuove = []
    for l in c["luoghi"]:
        if l["esito"] != "ok" or (sigla, dom(l["pagina"])) in noti or (sigla, l["pagina"].rstrip("/")) in noti:
            continue
        if not l["pagina"].startswith("https://"):   # la mappa delle fonti vuole indirizzi https (fonti.py --controlla)
            continue
        if re.search(r"(?i)\bscuola\b|\bbanda\b|corsi\b|scolastic|\bliceo\b|istituto (comprensivo|tecnico|superiore)|universit", l["nome"]):   # scuole e bande: niente cartellone per il pubblico
            continue
        perim = {x.lower() for x in CC.comuni(sigla)} if hasattr(CC, "comuni") else set()
        if l.get("comune") and perim and l["comune"].lower() not in perim:   # 9/12/2026: Nuragus fra le fonti di Cagliari
            continue
        tipo, copre = CAT_FONTE[l["cat"]]
        f["pagine"].append({"citta": sigla, "nome": f"{l['nome']} ({l['comune']}) – " + {"museo": "mostre", "biblioteca": "incontri", "cinema": "eventi dal vivo"}.get(l["cat"], "programma"), "url": l["pagina"], "tipo": tipo,
                            "copre": copre, "sorveglia": True,
                            "note": f"dal censimento dei luoghi del {c['data']} ({l['date_future']} date nei prossimi sei mesi)"})
        noti.add((sigla, dom(l["pagina"])))
        nuove.append(f"{l['nome']} ({l['comune']})")
    if nuove:
        json.dump(f, open(FONTI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(FONTI, "a", encoding="utf-8").write("\n")
    return nuove


def main(a):
    sigle = [f[:-5] for f in sorted(os.listdir(CEN)) if re.match(r"^[a-z]{2}\.json$", f)] if "--tutte" in a else []
    for i, x in enumerate(a):
        if x == "--citta":
            sigle += a[i + 1].replace(",", " ").split()
    for s in dict.fromkeys(sigle):
        if "--solo-applica" not in a:
            solo = set(a[a.index("--cat") + 1].replace(",", " ").split()) if "--cat" in a else None   # es. --cat cinema
            out = cerca(s, solo=solo)
            print(f"{s}: {len(out)} siti guardati, calendario trovato {sum(x['esito'] == 'ok' for x in out)}")
        if ("--applica" in a or "--solo-applica" in a) and s not in CC.TUTTE:
            # 6/12/2026: provincia censita ma non ancora preparata (nuova_provincia.py): i calendari restano in
            # calendari_<sigla>.json e entrano nella mappa delle fonti dopo, con --solo-applica
            print(f"{s}: provincia non ancora nella guida, pagine tenute in calendari_{s}.json")
        elif "--applica" in a or "--solo-applica" in a:
            n = applica(s)
            print(f"{s}: pagine nuove nella mappa delle fonti {len(n)}" + (": " + ", ".join(n) if n else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
