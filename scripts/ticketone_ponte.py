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
import json, os, subprocess, sys, tempfile, urllib.request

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


def applica(eventi, sigla, nome, G=None, da_git=False):
    """Mette il link TicketOne agli spettacoli in vendita che non l'hanno. Cambia `eventi` sul posto; restituisce quanti."""
    G = gruppi(sigla, da_git) if G is None else G
    if not G or not eventi:
        return 0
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
