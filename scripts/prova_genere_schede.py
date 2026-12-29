"""Prova del genere nelle schede a tutto schermo (4/12/2026, Stefano: «lascia il genere ma in stile moderno TikTok»):
in ogni sezione, aprendo la prima voce, l'etichetta del genere c'è, ha il testo del genere, nessuna faccina (emoji)
e lo sfondo pieno nel colore della scheda; nessun errore."""
import asyncio, os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8896
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
DIFETTI, VISTE = [], [0]

def contrasto(rgb):   # sul bianco: dal 29/12/2026 (stile «Rivista») l'etichetta è bianca con la scritta del colore del genere
    v = [int(x) / 255 for x in re.findall(r"\d+", rgb)[:3]]
    l = sum(k * (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4) for k, c in zip((.2126, .7152, .0722), v))
    return 1.05 / (l + .05)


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
            await pg.goto(f"http://localhost:{PORTA}/", wait_until="load"); await pg.wait_for_timeout(2000)
            n = await pg.eval_on_selector_all("#sezioni button", "e=>e.length")
            for i in range(n):
                await pg.click(f"#sezioni button >> nth={i}"); await pg.wait_for_timeout(400)
                if not await pg.query_selector(".voce h4"): continue
                await pg.click(".voce h4"); await pg.wait_for_timeout(900)
                g = await pg.evaluate("""()=>{const c=[...document.querySelectorAll('#flusso .carta')].find(x=>Math.abs(x.getBoundingClientRect().top)<60)||document.querySelector('#flusso .carta');
                    const e=c&&c.querySelector('.t2 .genere');if(!e)return null;const s=getComputedStyle(e);return {t:e.textContent.trim(),bg:s.backgroundColor,col:s.color}}""")
                if g is None: DIFETTI.append(f"sezione {i}: scheda senza etichetta del genere")
                else:
                    VISTE[0] += 1
                    if not g["t"]: DIFETTI.append(f"sezione {i}: etichetta del genere vuota")
                    if EMOJI.search(g["t"]): DIFETTI.append(f"sezione {i}: faccina nel genere «{g['t']}»")
                    if g["bg"] != "rgb(255, 255, 255)" or contrasto(g["col"]) < 4.5: DIFETTI.append(f"sezione {i}: genere poco leggibile {g}")
                await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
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
        if 'class="genere g2"' not in t: DIFETTI.append("scorri/index.html: manca l'etichetta del genere nuova")
    if DIFETTI:
        print("prova_genere_schede: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print(f"prova_genere_schede: riuscita ({VISTE[0]} schede controllate)")
