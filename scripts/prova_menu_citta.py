#!/usr/bin/env python3
"""10/12/2026: il menu ora è quello delle province con «Tutta Italia» (parte 2). Prima: prova del PROTOTIPO dei menu delle città (7/12/2026 11:19, Stefano: «menu selezione delle città modello TikTok o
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
            pg.wait_for_function("document.querySelectorAll('#sezioni button').length>=6", timeout=20000)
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

        # 2. 10/12/2026 (Stefano: «pubblica la nuova versione di Events»): il menu delle province con «Tutta Italia».
        # La pagina principale apre Tutta Italia con l'ordine «vicino a me» (qui la posizione è finta, a Modena): prima
        # gli eventi della provincia dove sei. Il foglio: Italia in testa, le regioni con le iconcine, la ricerca, la mappa;
        # toccando una provincia si va alla sua pagina.
        ctx = b.new_context(viewport={"width": 390, "height": 844}, geolocation={"latitude": 44.647, "longitude": 10.925}, permissions=["geolocation"])
        pg = ctx.new_page(); err = []
        pg.on("pageerror", lambda x: err.append(str(x)))
        # 20:53 (Stefano): la pagina principale, se sei vicino a una provincia della guida, passa a quella (anche nel menu in alto)
        pg.goto(U)
        pg.wait_for_function("document.querySelectorAll('#sezioni button').length>=6", timeout=20000)
        pg.wait_for_timeout(2500)
        if "Modena" not in pg.inner_text(".pm1"):
            errori.append(f"con la posizione a Modena la pagina principale non passa a Modena: {pg.inner_text('.pm1')!r}")
        # Tutta Italia scelta (/italia/): l'ordine «vicino a me» già attivo, prima la provincia dove sei
        pg.goto(U + "italia/")
        pg.wait_for_function("document.querySelectorAll('#sezioni button').length>=6", timeout=20000)
        pg.wait_for_timeout(2500)
        if "Tutta Italia" not in pg.inner_text(".pm1"):
            errori.append("/italia/ non apre Tutta Italia")
        if not pg.is_visible(".pmOrd") or "Vicino a me" not in pg.inner_text(".pmOrd"):
            errori.append(f"l'ordine «vicino a me» non è già attivo: {pg.inner_text('.pmOrd') if pg.locator('.pmOrd').count() else 'manca'}")
        # 14/12/2026: dentro il primo giorno prima gli eventi della provincia dove sei, poi gli altri dal più vicino; se quel giorno
        # la provincia non ne ha (lunedì Modena era vuota) in testa va la provincia più vicina (Bologna, 37 km), non è un errore
        luoghi = pg.evaluate("""()=>{const L=[...document.querySelectorAll('.giorno,.voce')];let out=[],g=0;
          for(const x of L){if(x.classList.contains('giorno')){if(++g>1)break;continue}out.push(((x.querySelector('.vcom')||{}).textContent||''))}return out}""")
        # 19/12/2026: si guarda la sigla della provincia (MO), non la parola «Modena»: «Castelvetro di Modena» dopo Bomporto e
        # Carpi (tutti MO) sembrava un evento di Modena fuori posto
        mod = [i for i, x in enumerate(luoghi) if x.strip().endswith("MO")]
        if not luoghi:
            errori.append("con la posizione a Modena l'elenco di Tutta Italia è vuoto")
        elif mod and mod != list(range(len(mod))):
            errori.append(f"con la posizione a Modena gli eventi di Modena del primo giorno non sono in testa: {luoghi[:6]}")
        elif not mod and "Bologna" not in luoghi[0]:
            errori.append(f"senza eventi a Modena il primo giorno non parte dalla provincia più vicina (Bologna): {luoghi[:3]}")
        if pg.evaluate("[...document.querySelectorAll('.tempo .chip.on,.filtri .chip.on')].some(e=>getComputedStyle(e).backgroundColor==='rgb(35, 29, 24)')"):
            errori.append("resta il nero sui tasti scelti")
        pg.click(".pm1 > :first-child"); pg.wait_for_timeout(500)
        if not pg.is_visible(".pmF"):
            errori.append("il foglio delle province non si apre")
        # 14/12/2026: il menu «assistente» con le linguette Chiedi e Mappa
        if "Dove vuoi uscire?" not in pg.inner_text(".pmF") or not pg.locator(".pmF .mvG", has_text="In tutta Italia").count():
            errori.append("il foglio non chiede «Dove vuoi uscire?» con «In tutta Italia»")
        pg.fill(".pmF input", "tor"); pg.wait_for_timeout(200)
        nomi = pg.eval_on_selector_all(".pmF .griglia .mvR b", "l=>l.map(x=>x.textContent)")
        if nomi != ["Torino"]:
            errori.append(f"la ricerca «tor» trova {nomi}")
        pg.fill(".pmF input", ""); pg.wait_for_timeout(200)
        pg.locator(".pmF .mvTile button", has_text="Basilicata").click(); pg.wait_for_timeout(200)
        nomi = pg.eval_on_selector_all(".pmF .griglia .mvTile button b", "l=>l.map(x=>x.textContent)")
        if nomi != ["Matera", "Potenza"]:
            errori.append(f"la regione Basilicata mostra {nomi}")
        pg.click(".pmF .vista button[data-v=m]"); pg.wait_for_timeout(300)
        if pg.locator(".pmF svg g.b").count() != 2 or pg.locator(".pmF .carta .mvTile button").count() != 2:
            errori.append("la linguetta Mappa non resta sulla Basilicata con le sue province sotto")
        pg.click(".pmF .carta .indietro"); pg.wait_for_timeout(300)
        if pg.locator(".pmF svg g.b").count() < 100:
            errori.append(f"la mappa d'Italia ha {pg.locator('.pmF svg g.b').count()} bolle invece di tutte")
        pg.click(".pmF .vista button[data-v=g]"); pg.wait_for_timeout(200)
        pg.locator(".pmF .mvTile button", has_text="Toscana").click(); pg.wait_for_timeout(200)
        pg.locator(".pmF .mvTile button", has_text="Firenze").click()
        pg.wait_for_timeout(2000)
        if "firenze" not in pg.url or "Firenze" not in pg.inner_text(".pm1"):
            errori.append(f"toccando Firenze non si va alla sua pagina ({pg.url})")
        if pg.is_visible(".pmOrd"):
            errori.append("su una provincia l'ordine (che serve per Tutta Italia) si vede")
        errori += ["menu: " + e for e in err]
        ctx.close()
        b.close()
finally:
    srv.terminate()
for e in errori:
    print("FALLITA", e)
print("prova_menu_citta:", "riuscita" if not errori else f"{len(errori)} problemi")
sys.exit(1 if errori else 0)
