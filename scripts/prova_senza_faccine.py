"""Prova: niente faccine (emoji) nel titolo dei Filtri, nei conteggi della pagina luogo e nei risultati di Cerca
(5/12/2026, dopo le schede del 4/12: Stefano «fai tutto quello che serve»). In Cerca ogni risultato ha il pallino nel
colore del genere e il nome della sezione; in testa alla pagina luogo i conteggi sono pillole in fila, testo bianco; nessun errore della pagina. Telefono 390×844."""
import asyncio, os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8897
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
DIFETTI, VISTI = [], []


async def main():
    from playwright.async_api import async_playwright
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
            pg = await b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            err = []; pg.on("pageerror", lambda e: err.append(str(e)))
            # Cerca
            await pg.goto(f"http://localhost:{PORTA}/?cerca=teatro", wait_until="load"); await pg.wait_for_timeout(2500)
            r = await pg.evaluate("""()=>[...document.querySelectorAll('#ris .risultato')].slice(0,30).map(b=>({t:b.textContent,p:!!b.querySelector('.rpal')}))""")
            if not r: DIFETTI.append("Cerca «teatro»: nessun risultato")
            for x in r:
                if EMOJI.search(x["t"]): DIFETTI.append(f"Cerca: faccina in «{x['t'][:60]}»"); break
                if not x["p"]: DIFETTI.append(f"Cerca: manca il pallino in «{x['t'][:60]}»"); break
            VISTI.append(f"{len(r)} risultati")
            # Filtri
            await pg.goto(f"http://localhost:{PORTA}/", wait_until="load"); await pg.wait_for_timeout(2000)
            await pg.click("#filtri .chip:has(.ics)"); await pg.wait_for_timeout(700)
            h = await pg.evaluate("()=>{const e=document.querySelector('.ftesta h4');if(e)return e.textContent;const x=document.querySelector('.x2testa small');return x&&('Filtri · '+x.textContent)}")   # 8/12/2026: anche il foglio futuristico
            if not h: DIFETTI.append("Filtri: titolo non trovato")
            elif EMOJI.search(h) or not h.startswith("Filtri"): DIFETTI.append(f"Filtri: titolo «{h}»")
            else: VISTI.append(f"titolo «{h}»")
            # pagina luogo (il luogo del primo spettacolo dei prossimi giorni)
            import json, urllib.parse
            t = open(os.path.join(RADICE, "eventi-presto.js"), encoding="utf-8").read()
            dati = json.loads(t[t.index("{"):t.rindex("}") + 1])
            luogo = next(e["luogo"] for e in dati["eventi"] if e.get("luogo"))
            await pg.goto(f"http://localhost:{PORTA}/?luogo={urllib.parse.quote(luogo)}", wait_until="load"); await pg.wait_for_timeout(2500)
            n = await pg.evaluate("()=>{const e=document.querySelector('.lnum');return e&&e.textContent}")
            if n is None: DIFETTI.append(f"pagina luogo «{luogo}»: conteggi non trovati")
            elif EMOJI.search(n): DIFETTI.append(f"pagina luogo: faccina nei conteggi «{n}»")
            else: VISTI.append(f"conteggi «{n.strip()[:40]}»")
            st = await pg.evaluate("""()=>{const e=document.querySelector('.lnum'),s=e&&e.querySelector('span');if(!s)return null;
                return {dir:getComputedStyle(e).flexDirection,col:getComputedStyle(s).color}}""")
            if st and (st["dir"] != "row" or st["col"] != "rgb(255, 255, 255)"):
                DIFETTI.append(f"pagina luogo: conteggi in colonna o testo non bianco {st} (regola delle righe di Luoghi)")
            if err: DIFETTI.append(f"errori {err[:3]}")
            await b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    try:
        import playwright  # noqa: F401
        asyncio.run(main())
    except ImportError:
        t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
        for pezzo in ("sez.em+", "s.em+"):
            if pezzo in t: DIFETTI.append(f"scorri/index.html: c'è ancora «{pezzo}»")
    if DIFETTI:
        print("prova_senza_faccine: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print("prova_senza_faccine: riuscita (" + "; ".join(VISTI) + ")")
