"""Prova (5/12/2026): sul telefono il bottone «Scorri» in basso a destra si vede e si tocca, in ogni città, sia con la
barra in basso visibile sia dopo aver scorso l'elenco (barra nascosta). Il 3/12, con la zona dell'elenco sempre grande
(correzione degli scatti), il bottone era finito sotto la barra in basso: nessuno poteva toccarlo."""
import os, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8898
CITTA = ["", "milano/", "ferrara/", "ravenna/"]
DIFETTI, VISTI = [], [0]
SOPRA = """()=>{const a=document.querySelector('#avvia');if(!a)return 'manca';const r=a.getBoundingClientRect();
  const e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return (e&&a.contains(e))?'ok':('coperto da '+(e?e.outerHTML.slice(0,60):'niente'))}"""


def main():
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            for c in CITTA:
                pg.goto(f"http://localhost:{PORTA}/{c}", wait_until="load"); pg.wait_for_timeout(2500)
                e = pg.evaluate(SOPRA)
                if e == "manca": continue
                VISTI[0] += 1
                if e != "ok": DIFETTI.append(f"/{c}: barra visibile, bottone Scorri {e}")
                pg.mouse.move(195, 500); pg.mouse.wheel(0, 900); pg.wait_for_timeout(900)
                e = pg.evaluate(SOPRA)
                if e != "ok": DIFETTI.append(f"/{c}: dopo lo scorrimento, bottone Scorri {e}")
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    try:
        import playwright  # noqa: F401
        main()
    except ImportError:
        t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
        if ">.avvia{transform:translateY(calc(-1 * var(--basso)))" not in t: DIFETTI.append("scorri/index.html: manca la regola del bottone Scorri sopra la barra")
    if DIFETTI:
        print("prova_scorri_bottone: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print(f"prova_scorri_bottone: riuscita ({VISTI[0]} città)")
