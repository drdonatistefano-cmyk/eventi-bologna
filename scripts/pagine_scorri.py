"""Le pagine del sito di Events: la pagina nuova («Scorri») come pagina principale e come pagina di ogni città.
uso: python3 scripts/pagine_scorri.py

3/12/2026 07:28, Stefano: «lascia la versione nuova di Events online e togli la vecchia». Il modello è scorri/index.html
(lo stesso che si prova su /scorri/). Per Bologna (index.html) e per ogni città accesa (milano/index.html, …) scrive una
copia con:
- la città già scelta (window.ACH_PAGINA) e gli indirizzi dei file dalla radice del sito (/milano/eventi.js, /lib/…);
- la testata per Google e per WhatsApp della guida di prima di quella città (titolo, descrizione, canonical, anteprima,
  icone, app), presa dalla sua guida.html; niente «noindex» per le città accese;
- il pulsante «Installa» dell'app (installa.js), come prima.
La guida di prima resta in guida.html (motore delle regole e dei controlli) e sul sito rimanda qui.
Esce con 1 se il modello non ha i pezzi attesi: meglio nessuna pagina nuova che una pagina rotta."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELLO = os.path.join(RADICE, "scorri", "index.html")
TESTA = re.compile(r'<(?:title>[^<]*</title|meta (?:name="description"|property="og:[^"]+"|name="twitter:[^"]+"|name="apple-mobile[^"]*"|'
                   r'name="mobile-web-app-capable")[^>]*|link rel="(?:canonical|icon|manifest|apple-touch-icon)"[^>]*)>')


def testa_di(guida):
    """i tag per Google, WhatsApp e app della guida di prima di quella città"""
    h = guida[:guida.index("</head>")]
    return "\n".join(m.group(0) for m in TESTA.finditer(h))


def pagina(modello, nome, cartella, guida, accesa):
    s = modello
    for a in ('<meta name="robots" content="noindex, nofollow">\n', "<title>Ach's Events · Scorri (prototipo)</title>\n"):
        if a not in s:
            raise SystemExit(f"pagine_scorri: nel modello manca {a.strip()}")
        s = s.replace(a, "", 1)
    t = testa_di(guida)
    if "<title>" not in t or 'rel="canonical"' not in t:
        raise SystemExit(f"pagine_scorri: nella guida di {nome} mancano titolo o canonical")
    s = s.replace('<meta name="theme-color" content="#f6efe4">', '<meta name="theme-color" content="#f6efe4">\n' + t
                  + ("" if accesa else '\n<meta name="robots" content="noindex">'), 1)
    # indirizzi dalla radice del sito (il modello sta in /scorri/ e usa ../)
    s = s.replace('"../', '"/').replace("'../", "'/").replace('fetch("guide_vicine.json")', 'fetch("/scorri/guide_vicine.json")')
    s = s.replace('href="../"', 'href="/"')
    if '"../' in s or "guide_vicine.json\")" in s.replace("/scorri/guide_vicine.json", ""):
        raise SystemExit("pagine_scorri: restano indirizzi relativi nel modello")
    i = s.index("<script>\n(function(){")
    s = s[:i] + f'<script>window.ACH_PAGINA={{"citta":"{nome}"}};</script>\n' + s[i:]
    s = s.replace("</body>", '<script src="/installa.js" data-colore="#3d5f7d" data-icona="/icona-192.png" data-sw="/sw.js" defer></script>\n</body>', 1)
    s = s.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n<!-- Pagina generata da scripts/pagine_scorri.py dal modello scorri/index.html: si corregge il modello, non questa pagina. -->", 1)
    dest = os.path.join(RADICE, cartella, "index.html")
    open(dest, "w", encoding="utf-8").write(s)
    return dest


def main():
    modello = open(MODELLO, encoding="utf-8").read()
    if "<script>\n(function(){" not in modello or "window.ACH_PAGINA" not in modello:
        raise SystemExit("pagine_scorri: il modello non ha l'avvio atteso")
    accese = set(CC.attive("guida.html"))
    scritte = []
    for k, (nome, cartella) in CC.TUTTE.items():
        g = os.path.join(RADICE, cartella, "guida.html")
        if not os.path.isfile(g):
            continue
        scritte.append(pagina(modello, nome, cartella, open(g, encoding="utf-8").read(), k in accese))
    print(f"pagine_scorri: {len(scritte)} pagine: " + ", ".join(os.path.relpath(p, RADICE) for p in scritte))
    return 0


if __name__ == "__main__":
    sys.exit(main())
