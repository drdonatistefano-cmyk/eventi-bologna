"""Link TicketOne (affiliato Awin) anche agli spettacoli entrati fra un giro settimanale e l'altro (9/12/2026).

Stefano 9/12/2026: «fai una bella verifica molto accurata che tutti i luoghi di Events che hanno biglietti siano linkati
con le affiliazioni che abbiamo fatto». Il controllo incrociato ha trovato 75 spettacoli in vendita su TicketOne con un
altro link o senza link (Brignano, Ruffini, Frassica, Salemme, Recalcati, Saviano a Bologna; Harry Potter a Firenze…): erano
entrati in guida dopo il giro della domenica (cartelloni.py), l'unico che abbinava i gruppi TicketOne. Ora ogni giro che
aggiunge spettacoli (eventi_auto.py, lunedì e giovedì) rilegge l'ultimo elenco TicketOne della città (ramo «cartelloni»,
<sigla>/ticketone.json) e lancia lo stesso abbinamento (ticketone_abbina.py, senza aggiungere spettacoli nuovi).

Uso: import ticketone_ponte as T; n = T.applica(eventi, sigla, nome_capoluogo)   → quanti link cambiati
     python3 scripts/ticketone_ponte.py [--git]   applica a tutte le città accese (con --git legge il ramo
                                                  origin/cartelloni della copia locale invece che da GitHub)
Prova: scripts/prova_ticketone_ponte.py."""
import json, os, re, subprocess, sys, tempfile, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
RAW = "https://raw.githubusercontent.com/drdonatistefano-cmyk/eventi-bologna/cartelloni/{}/ticketone.json"


def gruppi(sigla, da_git=False):
    """L'ultimo elenco dei gruppi TicketOne della città; [] se non si legge (il giro va avanti senza)."""
    try:
        if da_git:
            t = subprocess.run(["git", "-C", RADICE, "show", f"origin/cartelloni:{sigla}/ticketone.json"],
                               capture_output=True, text=True, check=True).stdout
        else:
            with urllib.request.urlopen(RAW.format(sigla), timeout=60) as r:
                t = r.read().decode("utf-8")
        g = json.loads(t)
        return g if isinstance(g, list) else []
    except Exception as e:
        print(f"ticketone_ponte {sigla}: elenco TicketOne non letto ({type(e).__name__})")
        return []


def controlla_date(eventi, G):
    """11/12/2026 (verifica di tutti i link dei biglietti, Stefano 19:48): un link TicketOne a una data (…/event/…-<id>/)
    deve portare a una data dentro quella della scheda. Il 11/12 a Roma 14 link portavano a un altro spettacolo o a
    un'altra data (Brancaccio: «Viaggio al centro della fisica» → Schettini; Opera: Don Chisciotte → 4/6/2027).
    Se nello stesso gruppo c'è la data giusta il link passa a quella, altrimenti si toglie (e l'abbinamento ci riprova).
    Restituisce (cambiati, tolti). I prodotti che l'elenco non contiene non si toccano."""
    prod, del_gruppo = {}, {}
    for g in G or []:
        for p in g.get("products", []):
            d = (((p.get("typeAttributes") or {}).get("liveEntertainment") or {}).get("startDate") or "")[:10]
            prod[str(p.get("productId"))] = (d, g.get("productGroupId"), p)
            del_gruppo.setdefault(g.get("productGroupId"), []).append((d, p))
    cambiati = tolti = date_corrette = 0
    for e in eventi:
        u = e.get("biglietti") or ""
        m = re.search(r"ticketone\.it/(?:[a-z]{2}/)?event/[^#?]*-(\d+)/?(?:[?#].*)?$", u)
        if not m or m.group(1) not in prod: continue
        d, gid, _ = prod[m.group(1)]
        da, fino = e.get("data") or "", e.get("fino") or e.get("data") or ""
        if not d or not da or da <= d <= fino: continue
        giusto = next((p for dd, p in sorted(del_gruppo.get(gid, []), key=lambda x: x[0]) if da <= dd <= fino), None)
        p0 = prod[m.group(1)][2]
        nome_p = p0.get("name") or ""; luogo_p = (((p0.get("typeAttributes") or {}).get("liveEntertainment") or {}).get("location") or {}).get("name") or ""
        if giusto:
            e["biglietti"] = giusto["url"]["domain"] + giusto["url"]["path"]; cambiati += 1; esito = "cambiato"
        elif stesso_titolo(e.get("artista"), nome_p) and stesso_titolo(e.get("luogo"), luogo_p) and d >= OGGI \
                and (not e.get("chi") or _parole(e["chi"]) & _parole(nome_p)):   # Brancaccio: stesso titolo, altri interpreti
            # stesso spettacolo nello stesso teatro: la data giusta è quella di chi vende (Opera di Roma, 11/12/2026:
            # le schede dicevano 17/12-31/12 per tutta la stagione)
            e["data"] = e["fino"] = d; e.pop("date", None); date_corrette += 1; esito = "data corretta"
        else:
            e["biglietti"], e["biglietti_tipo"] = "", ""; tolti += 1; esito = "tolto"
        print(f"ticketone_ponte: {e.get('id')} {e.get('artista', '')[:40]} ({da}) portava al {d}: {esito}")
    controlla_date.date_corrette = date_corrette
    return cambiati, tolti


OGGI = __import__("datetime").date.today().isoformat()
_VUOTE = set("e and the di il la lo i gli le de del della dei in a al teatro live tour di roma".split())


def _parole(t):
    import unicodedata
    t = unicodedata.normalize("NFD", (t or "").lower().replace("’", "'"))   # 27/12/2026: «L’esorcismo» e «L'esorcismo»
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("'", "")
    return {w for w in re.findall(r"[a-z0-9]+", t) if len(w) > 1 and w not in _VUOTE}


def stesso_titolo(a, b):
    """Almeno metà delle parole del più corto dei due titoli sta anche nell'altro («Don Chisciotte» e
    «DON CHISCIOTTE A Teatro dellOpera di Roma»; «Teatro dell'Opera di Roma» e «Teatro dellOpera di Roma»)."""
    x, y = _parole(a), _parole(b)
    return bool(x and y) and len(x & y) * 2 >= min(len(x), len(y))


def stessa_sala(a, b):
    """29/12/2026: più severa di stesso_titolo, che dava «Unipol Forum» uguale a «Unipol Dome» (una parola su due): il nome di uno
    sta tutto nell'altro, o hanno almeno due parole in comune («Centro Servizi Culturali Santa Chiara», «Auditorium Santa Chiara»)."""
    nudo = lambda t: re.sub(r"\b([dns]ell|dall)(?=[aeiou])", "", (t or "").lower().replace("’", "'").replace("ell'", "ell ").replace("all'", "all "))   # TicketOne: «Stadio DallAra»
    x, y = _parole(nudo(a)), _parole(nudo(b))
    return bool(x and y) and (x <= y or y <= x or len(x & y) > 1)


def posto_sbagliato(p, sale):
    """La scheda pronta dice un posto e il suo biglietto ne vende un altro? `sale`: numero del biglietto → sala vera."""
    m = re.search(r"/event/[^?#]*-(\d+)/?$", re.sub(r"[?#].*$", "", p.get("biglietti") or "")); vera = sale.get(m.group(1)) if m else None
    return bool(vera) and not any(stessa_sala(x, vera) for x in (p.get("luogo"), p.get("luogo_anche")) if x)


def sale_vere(G):
    out = {}
    for g in G or []:
        for x in g.get("products") or []:
            n = re.search(r"-(\d+)/?$", ((x.get("url") or {}).get("path") or "")); s = (((x.get("typeAttributes") or {}).get("liveEntertainment") or {}).get("location") or {}).get("name")
            if n and s: out[n.group(1)] = s
    return out


def applica(eventi, sigla, nome, G=None, da_git=False):
    """Mette il link TicketOne agli spettacoli in vendita che non l'hanno. Cambia `eventi` sul posto; restituisce quanti."""
    G = gruppi(sigla, da_git) if G is None else G
    if not G or not eventi:
        return 0
    controlla_date(eventi, G)   # 11/12/2026: prima si tolgono i link a un'altra data, poi si abbina
    with tempfile.TemporaryDirectory() as d:
        json.dump(eventi, open(os.path.join(d, "eventi.json"), "w"), ensure_ascii=False)
        json.dump(G, open(os.path.join(d, "g.json"), "w"), ensure_ascii=False)
        p = subprocess.run([sys.executable, os.path.join(QUI, "ticketone_abbina.py"), d, os.path.join(d, "g.json"), nome],
                           capture_output=True, text=True, cwd=d)
        if p.returncode:
            print("ticketone_ponte: abbinamento non riuscito: " + p.stderr[-300:])
            return 0
        dopo = json.load(open(os.path.join(d, "eventi.json")))
    if len(dopo) < len(eventi):
        return 0
    n = 0
    for a, b in zip(eventi, dopo):
        if a.get("id") == b.get("id") and b.get("biglietti") != a.get("biglietti") and "ticketone.it" in (b.get("biglietti") or ""):
            a["biglietti"], a["biglietti_tipo"] = b["biglietti"], b.get("biglietti_tipo") or "Acquista"
            n += 1
    return n


def main():
    sys.path.insert(0, QUI)
    import citta_cfg as CC
    da_git = "--git" in sys.argv
    tot = 0
    for s in CC.attive(RADICE):
        nome, cart = CC.TUTTE[s]
        src = os.path.join(RADICE, cart, "eventi.json")
        if not os.path.exists(src):
            continue
        ev = json.load(open(src, encoding="utf-8"))
        n = applica(ev, s, nome, da_git=da_git)
        if not n:
            continue
        tmp = tempfile.mkdtemp()
        f = os.path.join(tmp, "eventi.json")
        json.dump(ev, open(f, "w"), ensure_ascii=False)
        cc = ["--citta", s] if s != "bo" else []
        q = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), f, "--out", os.path.join(RADICE, cart, "eventi.js")] + cc,
                           capture_output=True, text=True, cwd=os.path.join(RADICE, cart) if cart else RADICE)
        print(f"{nome}: {n} link TicketOne" + ("" if q.returncode == 0 else " — NON scritti, convalida: " + q.stdout[-300:]))
        tot += n if q.returncode == 0 else 0
    print(f"ticketone_ponte: {tot} link TicketOne scritti")


if __name__ == "__main__":
    main()


RAW_C = "https://raw.githubusercontent.com/drdonatistefano-cmyk/eventi-bologna/cartelloni/{}/candidati.json"


def _generica(t):
    try:
        import descrizioni as _D
        return _D.generica(t or "")
    except Exception:
        return not (t or "").strip()


def pronti(sigla, eventi, da_git=False):
    """11/12/2026 (Stefano 22:31: «usa la procedura anche per le precedenti province, datti una regola»): gli spettacoli che il
    giro dei cartelloni ha già preparato (candidati con «evento_pronto», quasi tutti di TicketOne) entrano in guida a ogni giro
    di eventi_auto, in tutte le province, non più a mano solo per quelle nuove. L'11/12 ne aspettavano circa 2.000 (Firenze 215,
    Napoli 140, Varese 131, Palermo 113…). Restituisce gli eventi nuovi (non li aggiunge): quelli con lo stesso biglietto o
    con lo stesso titolo nello stesso giorno sono già in guida e si saltano."""
    try:
        if da_git:
            t = subprocess.run(["git", "-C", RADICE, "show", f"origin/cartelloni:{sigla}/candidati.json"],
                               capture_output=True, text=True, check=True).stdout
        else:
            with urllib.request.urlopen(RAW_C.format(sigla), timeout=60) as r:
                t = r.read().decode("utf-8")
        d = json.loads(t)
    except Exception as e:
        print(f"ticketone_ponte {sigla}: candidati dei cartelloni non letti ({type(e).__name__})")
        return []
    gia_b = {re.sub(r"[?#].*$", "", e.get("biglietti") or "").rstrip("/") for e in eventi if e.get("biglietti")}
    gia_t = {(e.get("data"), frozenset(_parole(e.get("artista")))) for e in eventi}
    perimetro = set()
    try:
        import citta_cfg as _CC
        if sigla in _CC.CITTA:
            perimetro = {x.lower() for x in _CC.comuni(sigla)} | {k.lower() for k in _CC.CITTA[sigla].get("alias", {})}
    except Exception as e: print(f"ticketone_ponte {sigla}: perimetro non letto ({type(e).__name__})")
    nuovi, sale = [], sale_vere(gruppi(sigla, da_git))
    for c in d.get("candidati", []) if isinstance(d, dict) else []:
        p = c.get("evento_pronto") if isinstance(c, dict) else None
        if not p or not p.get("data") or (p.get("fino") or p["data"]) < OGGI: continue
        if perimetro and (p.get("citta") or "").lower() not in perimetro: continue   # Verona nell'elenco di Venezia
        if posto_sbagliato(p, sale): print(f"ticketone_ponte {sigla}: {p['data']} {p.get('artista')}: il biglietto non è per {p.get('luogo')}, non entra"); continue
        if _generica(p.get("descrizione")): continue   # 12/12/2026: senza una descrizione vera aspetta (regola del 2%)
        b = re.sub(r"[?#].*$", "", p.get("biglietti") or "").rstrip("/")
        if b and b in gia_b and "/event/" in b: continue   # 27/12/2026: la pagina dell'artista vale per più serie e più teatri
        if any(d0 == p["data"] and len(t0 & _parole(p.get("artista"))) * 2 >= max(1, min(len(t0), len(_parole(p.get("artista"))))) and t0
               for d0, t0 in gia_t): continue
        nuovi.append(dict(p, id=""))
        gia_b.add(b); gia_t.add((p["data"], frozenset(_parole(p.get("artista")))))
    return nuovi
