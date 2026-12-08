"""Prova della velocità di Events (28/11/2026, rifatta il 3/12 per la pagina nuova: la guida di prima è stata eliminata).
Apre la pagina di Bologna come un telefono (rete locale) e controlla che:
  1. le prime schede arrivino in meno di 4 secondi e la pagina non dia errori;
  2. i tocchi che misura ogni mattina velocita.py (tocchi_events) funzionino tutti sulla pagina nuova;
  3. il foglio dei filtri si apra con «Mostra N» uguale al numero dell'elenco.
Serve playwright: dove manca la prova si salta e lo dice.  Uso: python3 scripts/prova_velocita_events.py"""
import os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))


def prova():
    from playwright.sync_api import sync_playwright
    import velocita
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen("http://localhost:8794/", timeout=1).close()
        raise SystemExit("ERRORE: la porta 8794 è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8794"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit("ERRORE: il server locale sulla porta 8794 non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen("http://localhost:8794/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
            err = []
            pg.on("pageerror", lambda e: err.append(str(e)))
            pg.add_init_script(velocita.INIT)   # le stesse misure dei tocchi della mattina
            t0 = time.time()
            pg.goto("http://localhost:8794/")
            pg.wait_for_function("document.querySelectorAll('.voce').length>3", timeout=8000)
            dt = time.time() - t0
            assert dt < 4, f"le prime schede arrivano in {dt:.1f} s (massimo 4)"
            pg.locator("#tempo button", has_text="Tutto").first.tap()
            pg.wait_for_timeout(400)
            n = int(re.search(r"\d+", pg.inner_text(".testa")).group(0))
            pg.locator("#filtri button", has_text="Filtri").first.tap()
            pg.wait_for_timeout(400)
            mostra = pg.inner_text(".filtrif:not([hidden]) .fvedi")
            assert str(n) in mostra, f"il foglio dei filtri dice {mostra!r}, l'elenco {n}"
            pg.mouse.click(5, 5)
            pg.wait_for_timeout(300)
            r = velocita.tocchi_events(pg)
            mancano = {"scheda «Mostre»", "scheda «Spettacoli»", "filtro «Oggi»", "togli «Oggi»", "apri i filtri", "scorri",
                       "apri luogo", "cerca «jazz»", "apri lo scorrimento"} - {k for k, v in r.items() if "errore" not in v}
            assert not mancano, f"tocchi che non si sono potuti misurare: {mancano}"
            assert not err, f"errori JavaScript: {err}"
            b.close()
            return dt
    finally:
        srv.terminate()


def main():
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("prova velocità Events: saltata (manca playwright)")
        return
    dt = prova()
    print(f"prova velocità Events: pagina nuova pronta in {dt:.1f} s, tutti i tocchi della misura del mattino funzionano")


if __name__ == "__main__":
    main()
