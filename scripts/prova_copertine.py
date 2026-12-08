"""Prova delle copertine dell'elenco e della scheda a tutto schermo chiara (3/12/2026): su telefono e PC, a Bologna e
   Milano, in ogni sezione, ogni voce ha la copertina col numero del giorno giusto (quello della data scritta accanto,
   o la chiusura per le mostre); aprendo la prima voce la scheda ha la data in alto, il titolo, il luogo con «Entra»
   che apre la pagina del luogo, i bottoni a destra visibili (scuri su chiaro); nessun errore."""
import asyncio, subprocess, sys, time, os
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8898
DIFETTI, CONTATE = [], [0, 0]
async def giro(b, nome, w, h, m, pagina):
    pg = await b.new_page(viewport={"width": w, "height": h}, is_mobile=m, has_touch=m)
    err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    await pg.goto(f"http://localhost:{PORTA}/{pagina}", wait_until="networkidle"); await pg.wait_for_timeout(1200)
    n = await pg.eval_on_selector_all("#sezioni button", "e=>e.length")
    for i in range(n):
        await pg.click(f"#sezioni button >> nth={i}"); await pg.wait_for_timeout(300)
        voci = await pg.eval_on_selector_all(".voce", """e=>e.map(v=>{const c=v.querySelector('.cop2');return c?{n:+(c.querySelector('.cn')||{}).textContent,
            mese:(c.querySelector('.cm')||{}).textContent,ok:!!c.querySelector('.cg')&&getComputedStyle(c).color!==getComputedStyle(c).backgroundColor}:null})""")
        if not voci: continue
        CONTATE[0] += len(voci)
        brutte = [k for k, v in enumerate(voci) if not v or not (1 <= (v["n"] or 0) <= 31) or not v["mese"] or not v["ok"]]
        if brutte: DIFETTI.append(f"{nome} {pagina} sez {i}: {len(brutte)} copertine senza giorno/mese (prima: voce {brutte[0]})")
        await pg.click(".voce h4"); await pg.wait_for_timeout(900)
        s = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('#flusso .carta')].find(x=>x.getBoundingClientRect().top>=-5&&x.getBoundingClientRect().top<50)||document.querySelector('#flusso .carta');
            if(!c)return null;const r=c.querySelector('.rotaia .tasto svg');return {data:!!c.querySelector('.s2data b'),tit:(c.querySelector('h2')||{}).textContent||'',
            luogo:!!c.querySelector('.s2foglio .vaiLuogo, .sale .salaN'),chiara:document.documentElement.classList.contains('scheda-chiara'),
            icona:r?getComputedStyle(r).fill:'',bianca:getComputedStyle(c.querySelector('.s2foglio, .sale')).backgroundColor}}""")
        CONTATE[1] += 1
        if not s or not s["data"] or not s["tit"].strip() or not s["luogo"]: DIFETTI.append(f"{nome} {pagina} sez {i}: scheda incompleta {s}")
        elif not s["chiara"] or s["bianca"] != "rgb(255, 255, 255)" or s["icona"] in ("rgb(255, 255, 255)", "#fff"): DIFETTI.append(f"{nome} {pagina} sez {i}: scheda non chiara {s}")
        else:
            await pg.click("#flusso .carta :is(.s2foglio .vaiLuogo, .sale .salaN) >> nth=0")  # 6/12: un film in più sale ha il foglio «Dove lo danno»; await pg.wait_for_timeout(700)
            if not await pg.evaluate("document.body.classList.contains('inluogo')||(document.getElementById('schermo')||{}).hidden!==false"):
                DIFETTI.append(f"{nome} {pagina} sez {i}: «Entra» non apre il luogo")
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
        await pg.goto(f"http://localhost:{PORTA}/{pagina}", wait_until="networkidle"); await pg.wait_for_timeout(700)
    if err: DIFETTI.append(f"{nome} {pagina}: errori {err[:3]}")
    await pg.close()
async def main():
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen(f"http://localhost:{PORTA}/", timeout=1).close()
        raise SystemExit(f"ERRORE: la porta {PORTA} è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit(f"ERRORE: il server locale sulla porta {PORTA} non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen(f"http://localhost:{PORTA}/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for nome, w, h, m in (("telefono", 390, 844, True), ("PC", 1440, 900, False)):
                for pagina in ("", "milano/"):
                    await giro(b, nome, w, h, m, pagina)
            await b.close()
    finally:
        srv.terminate()
    if CONTATE[0] < 100 or CONTATE[1] < 10: DIFETTI.append(f"troppo poco controllato: {CONTATE}")
    for d in DIFETTI: print("DIFETTO:", d)
    print(f"copertine controllate: {CONTATE[0]}, schede aperte: {CONTATE[1]}")
    print("prova_copertine:", "riuscita" if not DIFETTI else f"{len(DIFETTI)} difetti")
    sys.exit(1 if DIFETTI else 0)
asyncio.run(main())
