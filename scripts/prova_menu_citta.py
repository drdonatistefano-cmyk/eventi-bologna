#!/usr/bin/env python3
"""Prova del PROTOTIPO dei menu delle città (7/12/2026 11:19, Stefano: «menu selezione delle città modello TikTok o
modello Airbnb», con tasti e icone più grandi). Sul telefono (390x844), pagina di Bologna:
- senza ?menu resta il pulsante di sempre; il selettore «Attuale · TikTok · Airbnb» porta ai tre modelli;
- ?menu=tiktok: la fila di città scorre in orizzontale, Bologna è segnata, toccando Milano la pagina passa a Milano;
- ?menu=airbnb: la barra «Dove?» apre il foglio a tutto schermo, la ricerca filtra, i tasti delle regioni filtrano,
  «Vedi gli eventi» passa alla città scelta e il foglio si chiude;
- le icone delle sezioni sono almeno di 28 px e quelle della barra in basso di 29 px; nessun errore nella pagina.
Uso: python3 scripts/prova_menu_citta.py
"""
import os
import subprocess
import sys
import time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori = []
from playwright.sync_api import sync_playwright  # noqa: E402

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8795"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
U = "http://localhost:8795/"
try:
    with sync_playwright() as p:
        b = p.chromium.launch()

        def pagina(q):
            pg = b.new_page(viewport={"width": 390, "height": 844})
            err = []
            pg.on("pageerror", lambda x: err.append(str(x)))
            pg.goto(U + q)
            pg.wait_for_function("document.querySelectorAll('#sezioni button').length===6", timeout=20000)
            pg.wait_for_timeout(400)
            return pg, err

        def citta(pg):
            return pg.inner_text("#cittab").replace("▾", "").strip()

        # 0. senza menu
        pg, err = pagina("")
        if not pg.locator("#cittab").is_visible():
            errori.append("senza ?menu il pulsante della città non si vede")
        if pg.locator(".provaMenu a").count() != 3:
            errori.append("manca il selettore Attuale · TikTok · Airbnb")
        w = pg.evaluate("document.querySelector('.sezioni svg').getBoundingClientRect().width")
        wb = pg.evaluate("document.querySelector('nav.basso svg').getBoundingClientRect().width")
        if w < 28 or wb < 29:
            errori.append(f"icone ancora piccole: sezioni {w:.0f} px, barra in basso {wb:.0f} px")
        if pg.evaluate("document.querySelector('.sezioni').scrollWidth>document.querySelector('.sezioni').clientWidth+2"):
            errori.append("con le icone più grandi le sezioni escono dallo schermo")
        errori += ["senza menu: " + e for e in err]
        pg.close()

        # 1. TikTok
        pg, err = pagina("?menu=tiktok")
        if pg.locator(".ttCitta button").count() < 7:
            errori.append("TikTok: la fila delle città non c'è")
        if pg.locator(".ttCitta button.on").inner_text() != "Bologna":
            errori.append("TikTok: Bologna non è segnata")
        if pg.locator("#cittab").is_visible():
            errori.append("TikTok: il vecchio pulsante si vede ancora")
        pg.locator(".ttCitta button", has_text="Milano").click()
        pg.wait_for_timeout(1500)
        if pg.locator(".ttCitta button.on").inner_text() != "Milano" or citta(pg) != "Milano":
            errori.append(f"TikTok: toccando Milano la pagina non passa a Milano ({citta(pg)})")
        errori += ["TikTok: " + e for e in err]
        pg.close()

        # 2. Airbnb
        pg, err = pagina("?menu=airbnb")
        if "Bologna" not in pg.inner_text(".abDove"):
            errori.append("Airbnb: la barra «Dove?» non dice la città")
        pg.click(".abDove")
        pg.wait_for_timeout(500)
        if not pg.evaluate("document.querySelector('.abFoglio').classList.contains('aperto')"):
            errori.append("Airbnb: il foglio non si apre")
        pg.fill(".abCerca input", "tor")
        pg.wait_for_timeout(200)
        nomi = pg.eval_on_selector_all(".abLista .abRiga b", "l=>l.map(x=>x.textContent)")
        if nomi != ["Torino"]:
            errori.append(f"Airbnb: la ricerca «tor» trova {nomi}")
        pg.fill(".abCerca input", "")
        pg.locator(".abRegioni button", has_text="Toscana").click()
        nomi = pg.eval_on_selector_all(".abLista .abRiga b", "l=>l.map(x=>x.textContent)")
        if nomi != ["Firenze"]:
            errori.append(f"Airbnb: il tasto Toscana mostra {nomi}")
        pg.locator(".abLista .abRiga", has_text="Firenze").click()
        pg.click(".abPiede .vai")
        pg.wait_for_timeout(1500)
        if pg.evaluate("document.querySelector('.abFoglio').classList.contains('aperto')"):
            errori.append("Airbnb: dopo «Vedi gli eventi» il foglio resta aperto")
        if citta(pg) != "Firenze" or "Firenze" not in pg.inner_text(".abDove"):
            errori.append(f"Airbnb: la pagina non è passata a Firenze ({citta(pg)})")
        errori += ["Airbnb: " + e for e in err]
        pg.close()
        b.close()
finally:
    srv.terminate()
for e in errori:
    print("FALLITA", e)
print("prova_menu_citta:", "riuscita" if not errori else f"{len(errori)} problemi")
sys.exit(1 if errori else 0)
