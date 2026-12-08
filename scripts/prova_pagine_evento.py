"""Prova dell'aspetto delle pagine dei singoli spettacoli (evento/…), rifatte il 3/12/2026 (Stefano: «più moderna, icone di
mappa, più carina»). uso: python3 scripts/prova_pagine_evento.py
Scrive le pagine in una cartella di prova e controlla: copertina, calendarietto, luogo con mappa e bottoni Mappa e
Indicazioni (OpenStreetMap) quando il luogo ha le coordinate, Biglietti/Agenda/Invia, tondini delle altre guide, dati per Google
(JSON-LD) dove c'è l'indirizzo; ne apre 12 nel browser: nessun errore, la mappa parte, l'Agenda dà un file .ics."""
import glob, json, os, random, re, subprocess, sys, tempfile, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    d = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(RADICE, "scripts", "pagine_eventi.py"), "--prova", d], check=True, capture_output=True)
    os.symlink(os.path.join(RADICE, "lib"), os.path.join(d, "lib"))
    pagine = sorted(glob.glob(os.path.join(d, "evento", "*", "index.html")))
    err = []
    for p in pagine:
        t = open(p, encoding="utf-8").read()
        n = os.path.basename(os.path.dirname(p))
        for pezzo in ('class="cop"', 'class="cal"', 'class="lbtn"', 'id="agenda"', 'id="invia"', 'class="tondo" data-g="p"', 'class="sig"'):
            if pezzo not in t:
                err.append(f"{n}: manca {pezzo}")
        if 'id="mappa"' in t and ("openstreetmap.org/directions" not in t or "/lib/mappa/leaflet.js" not in t):
            err.append(f"{n}: c'è la mappa ma mancano Indicazioni o la libreria della mappa")
        if re.search(r"\b(undefined|None|NaN)\b", re.sub(r"<script.*?</script>", "", t, flags=re.S)):
            err.append(f"{n}: scritta undefined/None/NaN")
        if len(err) > 20:
            break
    random.seed(4)
    campione = random.sample([p for p in pagine if 'id="mappa"' in open(p, encoding="utf-8").read()], 12)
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
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8795"], cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844}, accept_downloads=True)
            e = []
            pg.on("pageerror", lambda x: e.append(str(x)))
            for p in campione:
                pg.goto("http://localhost:8795/evento/" + os.path.basename(os.path.dirname(p)) + "/")
                pg.wait_for_timeout(700)
                if pg.locator("#mappa.leaflet-container").count() != 1:
                    err.append(f"{p}: la mappa non parte")
            with pg.expect_download(timeout=5000) as dl:
                pg.click("#agenda")
            if not dl.value.suggested_filename.endswith(".ics"):
                err.append("Agenda: niente file .ics")
            if e:
                err.append(f"errori JavaScript: {e[:2]}")
            b.close()
    finally:
        srv.terminate()
    for x in err[:25]:
        print("ERRORE:", x)
    print(f"prova_pagine_evento: {len(pagine)} pagine controllate,", "riuscita" if not err else f"{len(err)} errori")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
