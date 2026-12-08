#!/usr/bin/env python3
"""Autori e interpreti dalle pagine degli spettacoli (8/12/2026, Stefano: «guarda che ci siano gli autori e gli interpreti»).

Perché: il riquadro dei protagonisti («chi») si ricava dalla descrizione, ma molte fonti (Il Tacco di Bacco, i siti dei
teatri) ne danno solo i primi 150 caratteri: regia e interpreti restavano fuori. L'8/12 erano 1.005 spettacoli di prosa
su 2.651 senza nessun nome, né nel titolo né nel riquadro.

Che cosa fa: per gli spettacoli di Teatro e di Classica senza «chi» e senza un nome nel titolo («Nome - Titolo») apre UNA
volta la pagina «fonte» (se il robots.txt lo permette e non è nella lista MAI: TicketOne, DICE… non si aprono), prende il
testo dal punto in cui la pagina nomina lo spettacolo e cerca SOLO i nomi introdotti da un ruolo esplicito:
«regia di», «di e con», «con», «interpreti», «in scena», «dirige», «direttore». Ogni nome passa lo stesso filtro dei
protagonisti (protagonisti.buono: 2-4 parole con la maiuscola, niente teatri, città, mesi, parole comuni). Se la pagina
non contiene il titolo dello spettacolo (pagina di stagione con tanti titoli, pagina cambiata) non si prende niente.

Il risultato va in dati/crediti_pagine.json { fonte: {"chi": "...", "titolo": "...", "visto": "AAAA-MM-GG"} }; una pagina
già letta non si rilegge (una pagina senza nomi si riprova dopo 14 giorni). protagonisti.chi() lo usa quando la
descrizione non dà nomi. Gira su GitHub: flusso «Crediti dalle pagine» (dati/crediti_pagine.txt = sigle delle città).
Prova: scripts/prova_crediti_pagine.py (senza rete).
uso: python3 scripts/crediti_pagine.py bo mi rm …
"""
import datetime, html, json, os, re, sys, time, unicodedata
from concurrent.futures import ThreadPoolExecutor
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import protagonisti as P

FILE = os.path.join(RADICE, "dati", "crediti_pagine.json")
GENERI = ("Teatro", "Classica")
RIPROVA_GIORNI = 14
FINESTRA = 2500          # caratteri di pagina letti dal punto in cui compare il titolo
NOME_RUOLO = [
    ("regia di", re.compile(rf"\bregia(?:\s+e\s+drammaturgia)?(?:\s+di)?\s*[:\-–]?\s*({P.LISTA})")),
    ("con", re.compile(rf"\b(?:di\s+e\s+con|scritto\s+e\s+interpretato\s+da|interpreti|interpretato\s+da|interpretata\s+da|in\s+scena|con)\s*[:\-–]?\s*({P.LISTA})")),
    ("dirige", re.compile(rf"\b(?:dirige|direttore|direttrice|maestro\s+concertatore|diretto\s+da|diretta\s+da)\s*[:\-–]?\s*({P.LISTA})")),
]


def norm(s):
    return P.norm(s)


def _base(s):
    """minuscole senza accenti, STESSA lunghezza del testo (le posizioni valgono anche nel testo vero)"""
    return "".join((unicodedata.normalize("NFD", c)[0] if c else c).lower() for c in s or "")


def testo_pagina(h):
    """Testo leggibile della pagina: senza script, stili, menu, intestazione e piede."""
    h = re.sub(r"(?is)<(script|style|noscript|nav|header|footer|form|svg)\b.*?</\1>", " ", h or "")
    m = re.search(r"(?is)<(main|article)\b.*?</\1>", h)
    corpo = m.group(0) if m else h
    corpo = re.sub(r"(?i)<br\s*/?>|</(p|h[1-6]|li|div|dd|dt|tr|td|section)>", " · ", corpo)   # fine riga: i nomi non si saldano alla riga dopo
    t = re.sub(r"(?s)<[^>]+>", " ", corpo)
    t = unicodedata.normalize("NFC", html.unescape(t))
    return re.sub(r"\s+", " ", t).strip()


def crediti(testo, titolo, genere=""):
    """Il «chi» dello spettacolo dal testo della pagina, o "" (anche quando la pagina non nomina lo spettacolo)."""
    parole = re.findall(r"[a-z0-9]+", _base(re.split(r"\s[-–:]\s", titolo or "")[0]))[:5]
    if not parole or sum(len(w) for w in parole) < 4:
        return ""
    m = re.search(r"\b" + r"[^a-z0-9]+".join(map(re.escape, parole)) + r"\b", _base(testo))
    if not m:
        return ""                                   # la pagina non nomina lo spettacolo: non si prende niente
    inizio = m.start()
    pezzo = testo[inizio:inizio + FINESTRA]
    ruoli = {"con": [], "regia di": [], "dirige": []}
    for ruolo, rx in NOME_RUOLO:
        for m in rx.finditer(pezzo):
            for n in re.split(r"\s*(?:,|\be\b|\bed\b|&)\s*", m.group(1)):
                n = n.strip()
                if P.FILM.search(pezzo[max(0, m.start() - 40):m.start()]): break    # «il film di Roman Polanski»: non è la regia dello spettacolo
                if re.match(r"\s*\(\s*\d{4}", pezzo[pezzo.find(n, m.start()) + len(n):][:12]): continue   # «Hans von Bülow (1830-1894)»: personaggio storico
                if n and P.buono(n, titolo) and all(n not in v for v in ruoli.values()):
                    ruoli[ruolo].append(n)
    con = ruoli["con"][:3]
    parti = []
    if con:
        parti.append(" e ".join(con) if len(con) <= 2 else f"{con[0]}, {con[1]} e {con[2]}")
    if ruoli["regia di"]:
        parti.append("regia di " + ruoli["regia di"][0])
    elif ruoli["dirige"] and (genere == "Classica" or re.search(r"(?i)orchestra|sinfoni|filarmonic|coro", pezzo)):
        parti.append("dirige " + ruoli["dirige"][0])
    t = ", ".join(parti)
    return t if len(t) <= 80 else t[:80].rsplit(",", 1)[0]


def scarta_ripetuti(memoria):
    """Un nome trovato per due spettacoli diversi dello stesso sito viene da una parte comune della pagina (colonna con
    gli altri titoli, piede, pubblicità): si scarta da tutti (8/12/2026: «dirige Nikolai Lugansky» su sei concerti di
    Ferrara Musica, Marisa Laurito su venti schede di mentelocale)."""
    from urllib.parse import urlsplit
    visti = {}
    for u, v in memoria.items():
        for n in re.split(r",\s*|\s+e\s+|regia di |dirige ", v.get("chi") or ""):
            n = n.strip()
            if n: visti.setdefault((urlsplit(u).netloc, n), set()).add(norm(v.get("titolo")))
    tolti = 0
    for u, v in memoria.items():
        nomi = [n.strip() for n in re.split(r",\s*|\s+e\s+|regia di |dirige ", v.get("chi") or "") if n.strip()]
        if any(len(visti[(urlsplit(u).netloc, n)]) > 1 for n in nomi):
            v["chi"], v["nota"], v["scartato"] = "", "nome ripetuto su più spettacoli dello stesso sito", True
            tolti += 1
    return tolti


def da_leggere(eventi, memoria, oggi):
    """Spettacoli senza nomi e con una pagina da aprire (una volta per pagina)."""
    out, viste = [], set()
    titoli_per_fonte = {}
    for e in eventi:
        titoli_per_fonte.setdefault(e.get("fonte") or "", set()).add(norm(e.get("artista")))
    for e in eventi:
        u = e.get("fonte") or ""
        if e.get("genere") not in GENERI or (e.get("chi") or "").strip() or P.chi(e): continue
        if re.search(r"\s[-–]\s", e.get("artista") or ""): continue              # «Nome - Titolo»: il nome è nel titolo
        if not u.startswith("http") or any(x in u for x in MAI) or u in viste: continue
        if len(titoli_per_fonte.get(u, ())) > 1: continue                         # una pagina per più spettacoli: no
        c = memoria.get(u)
        if c and c.get("scartato"): continue                                      # scartato (ripetuto o a mano): mai più
        if c and (c.get("chi") or (datetime.date.fromisoformat(c.get("visto", oggi)) + datetime.timedelta(days=RIPROVA_GIORNI)).isoformat() > oggi):
            continue
        viste.add(u); out.append(e)
    return out


MAI = ("ticketone.", "eventim.", "dice.fm", "songkick.", "facebook.", "instagram.", "vivaticket.", "ticketmaster.", "fever", "xceed.",
       "mentelocale.")   # 8/12/2026: mentelocale ha una colonna con gli altri spettacoli: i loro nomi finivano su tutte le schede


def principale(sigle, scarica, permesso, attesa=0.2):
    import citta_cfg as CC
    memoria = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {}
    oggi = datetime.date.today().isoformat()
    lavoro = []
    for s in sigle:
        t = open(os.path.join(RADICE, CC.file_di(s, "eventi.js")), encoding="utf-8").read()
        ev = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
        lavoro += [(s, e) for e in da_leggere(ev, memoria, oggi)]

    def uno(x):
        s, e = x
        u = e["fonte"]
        try:
            if not permesso(u):
                return u, {"chi": "", "titolo": e["artista"], "visto": oggi, "nota": "robots.txt"}
            c = crediti(testo_pagina(scarica(u)), e["artista"], e.get("genere", ""))
            if attesa: time.sleep(attesa)
            return u, {"chi": c, "titolo": e["artista"], "visto": oggi}
        except Exception as ex:
            return u, {"chi": "", "titolo": e["artista"], "visto": oggi, "nota": str(ex)[:80]}

    with ThreadPoolExecutor(8) as ex:
        for u, r in ex.map(uno, lavoro):
            memoria[u] = r
    scarta_ripetuti(memoria)
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    json.dump(memoria, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    trovati = sum(1 for _, e in lavoro if memoria.get(e["fonte"], {}).get("chi"))
    print(f"crediti dalle pagine: {len(lavoro)} pagine lette, {trovati} con nomi — da verificare a mano: {len(da_verificare(memoria))} (python3 scripts/crediti_pagine.py --da-verificare)")
    if da_verificare(memoria) and os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning::{len(da_verificare(memoria))} crediti nuovi da verificare a mano prima che si vedano (scripts/crediti_pagine.py --da-verificare)")
    for s, e in lavoro:
        c = memoria.get(e["fonte"], {})
        print(f"  {s} {e['id']} | {e['artista'][:45]} | {c.get('chi') or '—'} {('(' + c['nota'] + ')') if c.get('nota') else ''}")
    return trovati


def da_verificare(memoria):
    return {u: v for u, v in memoria.items() if v.get("chi") and not (v.get("verificato") or v.get("a_mano") or v.get("scartato"))}


def segna(memoria, voci, come):
    """come = "verificato" (si mostra) oppure "scartato" (non si mostra e non si rilegge più)"""
    n = 0
    for u in voci:
        if u in memoria:
            if come == "verificato": memoria[u]["verificato"] = True
            else: memoria[u].update(chi="", scartato=True, nota="scartato a mano")
            n += 1
    return n


if __name__ == "__main__" and sys.argv[1:2] in (["--da-verificare"], ["--verifica"], ["--scarta"]):
    # REGOLA 8/12/2026: un nome letto da una pagina entra nel riquadro SOLO dopo il controllo a mano (8/12: su 75 trovati
    # 49 erano sbagliati). python3 scripts/crediti_pagine.py --da-verificare        elenco con la pagina da aprire
    #                     python3 scripts/crediti_pagine.py --verifica URL …       giusti: si mostrano
    #                     python3 scripts/crediti_pagine.py --scarta URL …         sbagliati: mai più
    memoria = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {}
    if sys.argv[1] == "--da-verificare":
        dv = da_verificare(memoria)
        for u, v in dv.items(): print(f"{v['titolo'][:45]:45} | {v['chi']} | {u}")
        print(f"crediti da verificare a mano: {len(dv)}")
        sys.exit(0)
    n = segna(memoria, sys.argv[2:], "verificato" if sys.argv[1] == "--verifica" else "scartato")
    json.dump(memoria, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{n} voci segnate"); sys.exit(0)


if __name__ == "__main__":
    import urllib.request, urllib.robotparser
    from urllib.parse import urlsplit
    UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
    _rob = {}

    def permesso(u):
        b = "{0.scheme}://{0.netloc}".format(urlsplit(u))
        if b not in _rob:
            r = urllib.robotparser.RobotFileParser(b + "/robots.txt")
            try: r.read()
            except Exception: r = None
            _rob[b] = r
        return _rob[b] is None or _rob[b].can_fetch(UA, u)

    def scarica(u):
        r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it"})
        with urllib.request.urlopen(r, timeout=20) as f:
            return f.read(1_500_000).decode(f.headers.get_content_charset() or "utf-8", "replace")

    principale([x for x in sys.argv[1:] if not x.startswith("-")], scarica, permesso)
