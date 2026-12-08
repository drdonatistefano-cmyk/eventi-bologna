#!/usr/bin/env python3
"""Testi delle pagine degli eventi con descrizione generica (8/12/2026, province nuove: 138 schede da scrivere a mano).
Per ogni scheda con descrizione generica (scripts/descrizioni.py) delle città scelte apre UNA volta la pagina «fonte», se il
robots.txt lo permette e non è nella lista MAI (TicketOne, Eventim…: robots), e stampa titolo, og:description, meta
description e i primi paragrafi. Serve SOLO come materiale: la descrizione si scrive poi a mano, con parole nostre (regola
di Stefano: mai testi copiati, mai descrizioni inventate). Non salva niente. Gira su GitHub (dati/testi_fonti.txt = sigle).
uso: python3 scripts/testi_fonti.py rm na ba …
"""
import html, json, os, re, sys, urllib.request, urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC
import descrizioni as D
UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
MAI = ("ticketone.", "eventim.", "dice.fm", "songkick.", "facebook.", "instagram.", "vivaticket.", "ticketmaster.", "fever")
_rob = {}


def permesso(u):
    b = "{0.scheme}://{0.netloc}".format(urlsplit(u))
    if b not in _rob:
        r = urllib.robotparser.RobotFileParser(b + "/robots.txt")
        try: r.read()
        except Exception: r = None
        _rob[b] = r
    return _rob[b] is None or _rob[b].can_fetch(UA, u)


def pulisci(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def testo(pagina):
    out = []
    for pat in [r"<title[^>]*>(.*?)</title>", r'property=["\']og:description["\'][^>]*content=["\']([^"\']*)',
                r'name=["\']description["\'][^>]*content=["\']([^"\']*)']:
        m = re.search(pat, pagina, re.S | re.I)
        if m and pulisci(m.group(1)): out.append(pulisci(m.group(1)))
    par = [pulisci(p) for p in re.findall(r"<p[^>]*>(.*?)</p>", pagina, re.S | re.I)]
    out += [p for p in par if len(p) > 60][:5]
    return " ‖ ".join(out)[:1400]


def leggi(u):
    if not u or any(m in u for m in MAI): return "(non si apre: TicketOne o simili)"
    try:
        if not permesso(u): return "(robots.txt non lo permette)"
        r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it"})
        with urllib.request.urlopen(r, timeout=20) as f:
            return testo(f.read(1_500_000).decode(f.headers.get_content_charset() or "utf-8", "replace"))
    except Exception as e:
        return f"(errore: {str(e)[:80]})"


def schede(sigla):
    t = open(os.path.join(RADICE, CC.file_di(sigla, "eventi.js")), encoding="utf-8").read()
    ev = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
    return [e for e in ev if D.generica(e.get("descrizione", ""))]


def campi_dice(citta_dice):
    """8/12/2026: che cosa dà DICE per ogni evento (chiavi e campi con artisti e testo), per scrivere le descrizioni."""
    r = urllib.request.Request("https://dice.fm/browse/" + citta_dice, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "it"})
    with urllib.request.urlopen(r, timeout=30) as f: s = f.read().decode("utf-8", "replace")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s, re.S)
    evs = json.loads(m.group(1))["props"]["pageProps"].get("events") or []
    print("eventi", len(evs))
    for x in evs[:3]:
        print("CHIAVI", sorted(x.keys()))
        for k, v in x.items():
            if re.search(r"(?i)artist|lineup|about|desc|summary|tag|genre|type", k): print("  ", k, json.dumps(v, ensure_ascii=False)[:400])


if __name__ == "__main__":
    if sys.argv[1:2] and sys.argv[1].startswith("dice:"):
        campi_dice(sys.argv[1][5:]); sys.exit(0)
    # 8/12/2026: «file:percorso» = elenco «chiave<TAB>indirizzo» (schede vuote di mostre e club, non solo spettacoli)
    L = []
    for s in sys.argv[1:]:
        if s.startswith("file:"):
            for r in open(os.path.join(RADICE, s[5:]), encoding="utf-8"):
                if "\t" in r and not r.startswith("#"):
                    k, u = r.rstrip("\n").split("\t", 1)
                    L.append((k, {"id": "", "data": "", "artista": k, "luogo": "", "fonte": u.strip()}))
        else:
            L += [(s, e) for e in schede(s)]
    with ThreadPoolExecutor(8) as ex:
        T = list(ex.map(lambda x: leggi(x[1].get("fonte") or ""), L))
    for (s, e), tx in zip(L, T):
        print(f"### {s} {e['id']} {e['data']} | {e['artista']} | {e['luogo']}\n    {tx}")
