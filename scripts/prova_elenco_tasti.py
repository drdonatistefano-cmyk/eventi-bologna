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
        with sync_playwright() as p:
            b = p.chromium.launch()
            for nome, vp, mob in (("telefono", (390, 844), True), ("telefono stretto", (360, 740), True), ("iPad mini", (744, 1133), True), ("iPad", (768, 1024), True), ("iPad largo", (820, 1180), True), ("computer", (1440, 900), False)):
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
                pg.locator(".voce h4").first.click()   # 29/12/2026: «Scorri» non c'è più, si tocca la scheda
                pg.wait_for_timeout(1500)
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
