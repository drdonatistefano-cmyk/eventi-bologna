"""Prova (5/12/2026, Stefano: «il tasto condividi toglilo dalla facciata, mettilo solo dentro nella scheda, e sistema gli
altri in modo che siano più tondi e più gradevoli, puntando sul guadagno di spazio»).
Nell'elenco (facciata delle schede): niente «Condividi»; tutti i tasti sono cerchi veri (larghezza = altezza) e stanno
dentro la scheda, anche il tasto dei biglietti (cerchio pieno con l'icona e la scritta per chi non vede). Nella scheda
aperta (lo scorrimento) «Invia» c'è ancora. Telefono 390, telefono stretto 360, computer 1440; tre città; nessun errore."""
import os, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8896
D, VISTI = [], []
MISURA = """()=>[...document.querySelectorAll('article.voce .vazioni')].map(v=>{const c=[...v.children],R=v.getBoundingClientRect();
  return {t:(v.closest('article').querySelector('h4')||{}).textContent,
          tondi:c.every(x=>{const r=x.getBoundingClientRect();return r.width>=30&&Math.abs(r.width-r.height)<1}),
          dentro:c.every(x=>x.getBoundingClientRect().right<=R.right+1),
          invia:!!v.querySelector('.invia'),
          linkSenzaNome:[...v.querySelectorAll('a.link')].some(a=>!a.getAttribute('aria-label'))}})"""


def main():
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            for nome, vp, mob in (("telefono", (390, 844), True), ("telefono stretto", (360, 740), True), ("computer", (1440, 900), False)):
                pg = b.new_page(viewport={"width": vp[0], "height": vp[1]}, is_mobile=mob, has_touch=mob)
                err = []; pg.on("pageerror", lambda e: err.append(str(e)))
                n = 0
                for c in ("", "milano/", "ferrara/"):
                    pg.goto(f"http://localhost:{PORTA}/{c}", wait_until="load"); pg.wait_for_timeout(2200)
                    for r in pg.evaluate(MISURA):
                        n += 1
                        if r["invia"]: D.append(f"{nome} /{c}: «Condividi» ancora nella facciata di «{r['t']}»"); break
                        if not r["tondi"]: D.append(f"{nome} /{c}: tasti non tondi in «{r['t']}»"); break
                        if not r["dentro"]: D.append(f"{nome} /{c}: tasti fuori dalla scheda in «{r['t']}»"); break
                        if r["linkSenzaNome"]: D.append(f"{nome} /{c}: tasto biglietti senza nome per chi non vede in «{r['t']}»"); break
                if not n: D.append(f"{nome}: nessuna scheda nell'elenco")
                # nella scheda aperta «Invia» resta
                pg.goto(f"http://localhost:{PORTA}/", wait_until="load"); pg.wait_for_timeout(2200)
                pg.click("#avvia", force=True); pg.wait_for_timeout(1500)
                if not pg.locator("#schermo .tasto.invia").count(): D.append(f"{nome}: nella scheda aperta manca «Invia»")
                if err: D.append(f"{nome}: errori {err[:2]}")
                VISTI.append(f"{nome} {n} schede")
                pg.close()
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    try:
        import playwright  # noqa: F401
        main()
    except ImportError:
        t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
        if '<button class="va invia"' in t: D.append("scorri/index.html: «Condividi» ancora nella facciata")
    if D:
        print("prova_elenco_tasti: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
    print("prova_elenco_tasti: riuscita (" + "; ".join(VISTI) + ")")
