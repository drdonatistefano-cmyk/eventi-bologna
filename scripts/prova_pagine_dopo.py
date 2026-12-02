"""Prova delle pagine evento/: in «Anche in questo luogo» non si vedono spettacoli già finiti (2/12/2026, Stefano:
«correggi gli errori trovati»: la pagina di Sofonisba mostrava il 2 dicembre spettacoli del 1° dicembre).
uso: python3 scripts/prova_pagine_dopo.py   (scrive le pagine in una cartella di prova e ne apre 40 con Playwright)"""
import datetime, glob, os, random, subprocess, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    d = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(RADICE, "scripts", "pagine_eventi.py"), "--prova", d], check=True, capture_output=True)
    pagine = [p for p in glob.glob(os.path.join(d, "evento", "*", "index.html")) if 'id="altri"' in open(p, encoding="utf-8").read()]
    random.seed(2)
    campione = random.sample(pagine, min(40, len(pagine)))
    oggi = datetime.date.today().isoformat()
    errori = []
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for f in campione:
            pg.goto("file://" + f)
            vis = pg.evaluate("[...document.querySelectorAll('#altri li')].filter(l=>!l.hidden).map(l=>l.getAttribute('data-fino'))")
            if any(x < oggi for x in vis):
                errori.append(f"{f}: si vedono spettacoli finiti {vis}")
            if len(vis) > 8:
                errori.append(f"{f}: più di 8 voci ({len(vis)})")
            if not vis and pg.evaluate("!document.getElementById('dopo').hidden"):
                errori.append(f"{f}: titolo senza voci")
        b.close()
    for e in errori:
        print("ERRORE:", e)
    print(f"prova_pagine_dopo: {len(campione)} pagine aperte,", "riuscita" if not errori else f"{len(errori)} errori")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
