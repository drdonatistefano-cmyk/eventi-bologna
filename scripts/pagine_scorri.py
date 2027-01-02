"""Le pagine del sito di Events: la pagina nuova («Scorri») come pagina principale e come pagina di ogni città.
uso: python3 scripts/pagine_scorri.py

3/12/2026 07:28, Stefano: «lascia la versione nuova di Events online e togli la vecchia». Il modello è scorri/index.html
(lo stesso che si prova su /scorri/). Per Bologna (index.html) e per ogni città accesa (milano/index.html, …) scrive una
copia con:
- la città già scelta (window.ACH_PAGINA) e gli indirizzi dei file dalla radice del sito (/milano/eventi.js, /lib/…);
- la testata per Google e per WhatsApp della città (titolo, descrizione, canonical, anteprima, icone, app), con i testi di
  scripts/citta.py; niente «noindex» per le città accese (dati/citta_attive.json), «noindex» per quelle preparate e spente;
- l'elenco delle città del pulsante in alto preso dalle città accese (window.ACH_CITTA): una città nuova si accende in
  dati/citta_attive.json e compare da sola;
- il pulsante «Installa» dell'app (installa.js), come prima.
3/12/2026 08:12 (Stefano: «ok procedi»): la guida di prima è stata eliminata; i suoi testi per Google sono qui sotto.
Esce con 1 se il modello non ha i pezzi attesi: meglio nessuna pagina nuova che una pagina rotta."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402
import citta as CI  # noqa: E402
SIGLE = {v[0]: k for k, v in CC.TUTTE.items()}   # 11/12/2026: nome → sigla per i link alle pagine degli eventi (window.ACH_SIGLA)

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELLO = os.path.join(RADICE, "scorri", "index.html")
BOLOGNA = {"nome": "Bologna", "meta": "Bologna e nella Città metropolitana", "url": "https://achevents.com/"}
ITALIA = {"nome": "Italia", "prep": "in", "meta": "tutta Italia, provincia per provincia", "url": "https://achevents.com/italia/"}
ICONA = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' "
         "fill='%233d5f7d'/%3E%3Cpath d='M14 50V26a18 18 0 0 1 36 0v24' fill='none' stroke='%23f6efe4' stroke-width='6' stroke-linecap='round'/%3E%3C/svg%3E")


def esc(s):
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("'", "&#39;").replace("<", "&lt;")


def testa(c):
    """i tag per Google, WhatsApp e app della città (come la guida di prima, testi più giusti per le province)"""
    a = c.get("prep", "a")   # 10/12/2026: «in Italia» per la pagina di Tutta Italia
    tit = f"Ach's Events Guide – concerti, club, teatro, mostre e cinema {a} {c['nome']}"
    des = f"Ach's Events Guide: concerti, club, teatro, mostre e cinema {a} {c['meta']}, con date, orari, luoghi e link ai biglietti."
    ogd = f"Concerti, club, teatro e grandi eventi {a} {c['meta']} nei prossimi 12 mesi."
    return "\n".join([
        f"<title>{tit.replace('<', '&lt;')}</title>", f'<meta name="description" content="{esc(des)}">',
        '<meta property="og:type" content="website">', f'<meta property="og:url" content="{c["url"]}">',
        f'<link rel="canonical" href="{c["url"]}">', f'<meta property="og:title" content="{esc(tit)}">',
        f'<meta property="og:description" content="{esc(ogd)}">', '<meta property="og:locale" content="it_IT">',
        '<meta property="og:image" content="https://achevents.com/anteprima.png">', '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">', '<meta name="twitter:card" content="summary_large_image">',
        f'<link rel="icon" href="{ICONA}">', '<link rel="manifest" href="/app.webmanifest">', '<link rel="apple-touch-icon" href="/icona-180.png">',
        '<meta name="apple-mobile-web-app-capable" content="yes">', '<meta name="mobile-web-app-capable" content="yes">',
        '<meta name="apple-mobile-web-app-title" content="Events">'])


def in_citta(n):
    """30/12/2026: «a Bologna», «ad Aosta», «nel Sud Sardegna», «in tutta Italia» per il titolo della pagina (come inCitta nel modello)"""
    if n == "Italia": return "in tutta Italia"
    if n.startswith(("Verbano", "Sud Sardegna")): return "nel " + n
    return ("ad " if n.startswith("A") else "a ") + n


def snella(s):
    """8/12/2026 (Stefano: «velocizza il sito»): la pagina che arriva al telefono senza commenti e senza rientri.
    I commenti (le note del perché di ogni scelta) restano nel modello scorri/index.html; nella pagina pubblicata erano
    17 KB (il 14% del compresso). Prudente: si toglie solo un commento /* … */ che comincia a inizio riga o dopo ; { } , ),
    una riga che è tutta un commento //, i commenti HTML; mai dentro una riga di codice. Prova: prova_pagine_snelle.py
    (ogni script resta codice valido per Node, la pagina pesa meno, non resta un commento)."""
    def js(m):
        apre, corpo, chiude = m.group(1), m.group(2), m.group(3)
        corpo = re.sub(r"(?s)(^|(?<=[;{},)\]]))[ \t]*/\*.*?\*/", r"\1", corpo, flags=re.M)
        corpo = re.sub(r"(?m)^[ \t]*//[^\n]*\n", "", corpo)
        corpo = re.sub(r"(?m)^[ \t]+", "", corpo)
        corpo = re.sub(r"\n{2,}", "\n", corpo)
        return apre + corpo + chiude
    def css(m):
        corpo = re.sub(r"(?s)/\*.*?\*/", "", m.group(2))
        corpo = re.sub(r"(?m)^[ \t]+", "", corpo)
        corpo = re.sub(r"\n{2,}", "\n", corpo)
        return m.group(1) + corpo + m.group(3)
    s = re.sub(r"(?s)<!--(?!\s*Pagina generata).*?-->\n?", "", s)
    s = re.sub(r"(?s)(<script>)(.*?)(</script>)", js, s)
    s = re.sub(r"(?s)(<style[^>]*>)(.*?)(</style>)", css, s)
    return s


def pagina(modello, c, cartella, accesa, elenco):
    nome = c["nome"]
    s = modello
    for a in ('<meta name="robots" content="noindex, nofollow">\n', "<title>Ach's Events · Scorri (prototipo)</title>\n"):
        if a not in s:
            raise SystemExit(f"pagine_scorri: nel modello manca {a.strip()}")
        s = s.replace(a, "", 1)
    t = testa(c)
    s = s.replace('<meta name="theme-color" content="#ffffff">', '<meta name="theme-color" content="#ffffff">\n' + t
                  + ("" if accesa else '\n<meta name="robots" content="noindex">'), 1)
    h1 = "Concerti, teatro, mostre e cinema a Bologna</h1>"
    if s.count(h1) != 1: raise SystemExit("pagine_scorri: nel modello manca il titolo H1")
    s = s.replace(h1, f"Concerti, teatro, mostre e cinema {in_citta(nome)}</h1>")
    # indirizzi dalla radice del sito (il modello sta in /scorri/ e usa ../)
    s = s.replace('"../', '"/').replace("'../", "'/").replace('fetch("guide_vicine.json")', 'fetch("/scorri/guide_vicine.json")')
    s = s.replace('href="../"', 'href="/"')
    if '"../' in s or "guide_vicine.json\")" in s.replace("/scorri/guide_vicine.json", ""):
        raise SystemExit("pagine_scorri: restano indirizzi relativi nel modello")
    i = s.index("<script>\n(function(){")
    s = s[:i] + f'<script>window.ACH_PAGINA={{"citta":"{nome}"}};window.ACH_SIGLA={json.dumps(SIGLE, ensure_ascii=False)};window.ACH_CITTA={json.dumps(elenco, ensure_ascii=False)};</script>\n' + s[i:]
    s = s.replace("</body>", '<script src="/installa.js" data-colore="#3d5f7d" data-icona="/icona-192.png" data-sw="/sw.js" defer></script>\n</body>', 1)
    s = s.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n<!-- Pagina generata da scripts/pagine_scorri.py dal modello scorri/index.html: si corregge il modello, non questa pagina. -->", 1)
    # 8/12/2026 (Stefano: «velocizza il sito»): versioni.js della città si chiede appena arriva l'intestazione, con lo
    # stesso indirizzo che userà il codice (al minuto): i dati partono senza aspettare che tutto il codice sia eseguito.
    vurl = ("/" + cartella if cartella else "/italia") + "/versioni.js?t="   # 10/12/2026: la pagina principale apre Tutta Italia
    s = s.replace('<meta name="theme-color" content="#ffffff">', '<meta name="theme-color" content="#ffffff">\n<script>(function(){var l=document.createElement("link");'
                  f'l.rel="preload";l.as="script";l.href="{vurl}"+Math.floor(Date.now()/6e4);document.head.appendChild(l)}})()</script>', 1)
    s = snella(s)
    dest = os.path.join(RADICE, cartella, "index.html")
    open(dest, "w", encoding="utf-8").write(s)
    return dest


def main():
    try:   # 11/12/2026: le parole di dove sta ogni luogo, per la ricerca (frazioni come Piangipane)
        import luoghi_dove
        luoghi_dove.scrivi()
    except Exception as e:
        print('luoghi_dove:', e)
    modello = open(MODELLO, encoding="utf-8").read()
    if "<script>\n(function(){" not in modello or "window.ACH_PAGINA" not in modello or "window.ACH_CITTA" not in modello:
        raise SystemExit("pagine_scorri: il modello non ha l'avvio atteso")
    accese = CC.attive(RADICE)
    testi = {"": BOLOGNA, **{k: v for k, v in CI.CITTA.items()}}
    # l'elenco del pulsante della città: le accese, nell'ordine di citta_attive.json, come nel modello ([nome, "/cartella"])
    # 6/12/2026: col terzo elemento, la regione (il foglio delle città le raggruppa)
    elenco = [[CC.TUTTE[k][0], "/" + CC.TUTTE[k][1] if CC.TUTTE[k][1] else "..", CC.regione(k)] for k in accese if k in CC.TUTTE]
    # 10/12/2026 20:06 (Stefano: «pubblica la nuova versione di Events»): in testa «Tutta Italia», i dati uniti da italia.py
    elenco = [["Italia", "/italia", "Italia"]] + elenco
    scritte = []
    for k, (nome, cartella) in CC.TUTTE.items():
        c = testi.get(cartella)
        if not c:
            continue
        if cartella and not os.path.isdir(os.path.join(RADICE, cartella)):
            continue
        scritte.append(pagina(modello, dict(c, nome=nome), cartella, k in accese, elenco))
    if os.path.isdir(os.path.join(RADICE, "italia")):   # la pagina di Tutta Italia (achevents.com/italia/)
        scritte.append(pagina(modello, dict(ITALIA), "italia", True, elenco))
    # 9/12/2026 (Stefano: link con Places «per tutte le province»): l'elenco pubblico delle città accese con la loro cartella,
    # letto da Ach's Places (sorgenti/eventi_qui.py) per il pulsante «Eventi qui»: una provincia accesa qui compare da sola là.
    pub = {"nota": "Città accese di Ach's Events: sigla -> [nome, cartella] (\"\" = Bologna, la radice). Scritto da scripts/pagine_scorri.py.",
           "citta": {k: [CC.TUTTE[k][0], CC.TUTTE[k][1]] for k in accese if k in CC.TUTTE}}
    f = os.path.join(RADICE, "dati", "citta_pubbliche.json")
    try: prima = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError): prima = None
    if prima != pub: json.dump(pub, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"pagine_scorri: {len(scritte)} pagine: " + ", ".join(os.path.relpath(p, RADICE) for p in scritte))
    return 0


if __name__ == "__main__":
    sys.exit(main())
