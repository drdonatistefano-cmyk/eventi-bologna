"""Prova dell'elenco dei Luoghi moderno (3/12/2026): su telefono e PC, a Bologna e Milano, per ogni sezione,
   le righe ci sono, ognuna col tondo, il nome, il prossimo appuntamento e il numero; i tipi di luogo e la ricerca
   restringono; toccare una riga apre la pagina del luogo; su PC niente riga che esce di lato; nessun errore."""
import asyncio, subprocess, sys, time, os
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8897
DIFETTI = []
VISTE = [0]
async def giro(b, nome, w, h, m, pagina):
    pg = await b.new_page(viewport={"width": w, "height": h}, is_mobile=m, has_touch=m)
    err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    await pg.goto(f"http://localhost:{PORTA}/{pagina}", wait_until="networkidle"); await pg.wait_for_timeout(1200)
    sezioni = await pg.eval_on_selector_all("#sezioni button", "e=>e.map(x=>x.dataset.k||x.dataset.s||'')")
    for i in range(len(sezioni)):
        await pg.evaluate("window.scrollTo(0,0)")
        await pg.click(f"#sezioni button >> nth={i}"); await pg.wait_for_timeout(250)
        await pg.click('nav.basso button[data-v="luoghi"]'); await pg.wait_for_timeout(400)
        if not await pg.query_selector(".luoghi-pag"):
            DIFETTI.append(f"{nome} {pagina} sezione {i}: la vista Luoghi non c'è"); continue
        n = await pg.eval_on_selector_all(".lriga", "e=>e.length"); VISTE[0] += n
        if n == 0:
            if not await pg.query_selector(".lvuoto"): DIFETTI.append(f"{nome} {pagina} sez {i}: né righe né avviso")
            continue
        manca = await pg.eval_on_selector_all(".lriga", "e=>e.filter(r=>!r.querySelector('.lav')||!r.querySelector('.lcorpo b').textContent.trim()||!r.querySelector('.lprox em')||!(+r.querySelector('.lnum b').textContent>0)).length")
        if manca: DIFETTI.append(f"{nome} {pagina} sez {i}: {manca} righe incomplete")
        tot = await pg.eval_on_selector_all(".lriga .lnum b", "e=>e.reduce((s,x)=>s+ +x.textContent,0)")
        if not m:
            fuori = await pg.evaluate("[...document.querySelectorAll('.lriga')].filter(r=>r.getBoundingClientRect().right>innerWidth+1).length")
            if fuori: DIFETTI.append(f"{nome} {pagina} sez {i}: {fuori} righe escono di lato")
        tipi = await pg.query_selector_all(".ltipi button")
        if len(tipi) > 1:
            await tipi[1].click(); await pg.wait_for_timeout(150)
            n2 = await pg.eval_on_selector_all(".lriga", "e=>e.length")
            atteso = int((await tipi[1].inner_text()).split()[-1])
            if n2 != atteso: DIFETTI.append(f"{nome} {pagina} sez {i}: il tipo dice {atteso}, righe {n2}")
            await (await pg.query_selector_all(".ltipi button"))[0].click(); await pg.wait_for_timeout(150)
        primo = await pg.eval_on_selector(".lriga", "e=>e.dataset.l")
        await pg.fill("#lq", primo[:6]); await pg.wait_for_timeout(300)
        trovati = await pg.eval_on_selector_all(".lriga", "e=>e.map(x=>x.dataset.l)")
        if primo not in trovati: DIFETTI.append(f"{nome} {pagina} sez {i}: cercando «{primo[:6]}» non si trova {primo}")
        await pg.fill("#lq", ""); await pg.wait_for_timeout(300)
        await pg.click(".lriga"); await pg.wait_for_timeout(500)
        if not await pg.evaluate("document.body.classList.contains('inluogo')||!document.querySelector('.luoghi-pag')"):
            DIFETTI.append(f"{nome} {pagina} sez {i}: toccando {primo} non si apre il luogo")
        await pg.click('nav.basso button[data-v="elenco"]'); await pg.wait_for_timeout(250)
    if err: DIFETTI.append(f"{nome} {pagina}: errori {err[:3]}")
    await pg.close()
async def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for nome, w, h, m in (("telefono", 390, 844, True), ("PC", 1440, 900, False)):
                for pagina in ("", "milano/"):
                    await giro(b, nome, w, h, m, pagina)
            await b.close()
    finally:
        srv.terminate()
    if VISTE[0] < 50: DIFETTI.append(f"troppo poche righe controllate: {VISTE[0]}")
    print("righe di luoghi controllate:", VISTE[0])
    for d in DIFETTI: print("DIFETTO:", d)
    print("prova_luoghi:", "riuscita" if not DIFETTI else f"{len(DIFETTI)} difetti")
    sys.exit(1 if DIFETTI else 0)
asyncio.run(main())
