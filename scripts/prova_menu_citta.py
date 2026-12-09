#!/usr/bin/env python3
"""Prova del PROTOTIPO dei menu delle città (7/12/2026 11:19, Stefano: «menu selezione delle città modello TikTok o
modello Airbnb», con tasti e icone più grandi). 11:41 Stefano: «pubblica … il menu città modello Airbnb» → è il menu fisso; ?menu=vecchio rimette quello di prima.
Sul telefono (390x844), pagina di Bologna:
- la barra «Dove?» apre il foglio a tutto schermo, la ricerca filtra, i tasti delle regioni filtrano,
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

# 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
# invece di provare il sito sbagliato
try:
    import urllib.request as _ur
    _ur.urlopen("http://localhost:8795/", timeout=1).close()
    raise SystemExit("ERRORE: la porta 8795 è già occupata da un altro server (rimasto da un'altra prova?)")
except SystemExit:
    raise
except Exception:
    pass
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8795"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
# (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
import urllib.request as _ur
for _ in range(60):
    if srv.poll() is not None:
        raise SystemExit("ERRORE: il server locale sulla porta 8795 non è partito (porta già occupata da un'altra prova?)")
    try:
        _ur.urlopen("http://localhost:8795/", timeout=2).close()
        break
    except Exception:
        time.sleep(0.5)
U = "http://localhost:8795/"
try:
    with sync_playwright() as p:
        b = p.chromium.launch()

        def pagina(q):
            pg = b.new_page(viewport={"width": 390, "height": 844})
            err = []
            pg.on("pageerror", lambda x: err.append(str(x)))
            pg.goto(U + q)
            pg.wait_for_function("document.querySelectorAll('#sezioni button').length===7", timeout=20000)
            pg.wait_for_timeout(400)
            return pg, err

        def citta(pg):
            return pg.evaluate("document.getElementById('cittab').textContent").replace("▾", "").strip()

        # 0. misure; con ?menu=vecchio torna il pulsante di prima
        pg, err = pagina("?menu=vecchio")
        if not pg.locator("#cittab").is_visible() or pg.locator(".abDove").count():
            errori.append("con ?menu=vecchio il pulsante di prima non torna")
        w = pg.evaluate("document.querySelector('.sezioni svg').getBoundingClientRect().width")
        wb = pg.evaluate("document.querySelector('nav.basso svg').getBoundingClientRect().width")
        if w < 28 or wb < 29:
            errori.append(f"icone ancora piccole: sezioni {w:.0f} px, barra in basso {wb:.0f} px")
        # 8/12/2026 20:30 (Stefano: le sezioni «troppo strette… fai in modo che scorrano, ma ben leggibili»): sul telefono la fila
        # può scorrere; ogni linguetta però è larga almeno 78 px e il suo nome sta intero, senza toccare quello accanto
        if pg.evaluate("[...document.querySelectorAll('.sezioni button')].some(b=>b.getBoundingClientRect().width<78||b.scrollWidth>b.clientWidth+1)||[...document.querySelectorAll('.sezioni button')].some((b,i,a)=>i&&b.getBoundingClientRect().left-a[i-1].getBoundingClientRect().right<10)"):
            errori.append("linguette delle sezioni troppo strette o nome tagliato")
        errori += ["menu vecchio: " + e for e in err]
        pg.close()

        # 2. Airbnb
        pg, err = pagina("")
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
        if pg.locator("#cittab").is_visible():
            errori.append("Airbnb: il vecchio pulsante si vede ancora")
        if "Firenze" not in pg.inner_text(".abDove") and "firenze" not in pg.url:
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
