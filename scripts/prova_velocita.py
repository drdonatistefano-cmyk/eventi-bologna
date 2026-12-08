#!/usr/bin/env python3
"""Prova della velocità d'apertura (7/12/2026 10:11, Stefano: «velocizza il sito»).

La carta (Leaflet, circa 150 KB) non deve bloccare il disegno della pagina: nel modello scorri/index.html e nelle 12
pagine delle città non c'è più il <script> né il foglio di stile della carta nell'intestazione; la carta si carica con
caricaMappa() quando si apre la mappa, oppure con calma (mappaConCalma) dopo il primo disegno.
Uso: python3 scripts/prova_velocita.py
"""
import glob
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori = []
pagine = [os.path.join(R, "scorri", "index.html"), os.path.join(R, "index.html")]
pagine += [p for p in glob.glob(os.path.join(R, "*", "index.html"))
           if open(p, encoding="utf-8").read(300).find("pagine_scorri.py") >= 0]
for p in pagine:
    t = open(p, encoding="utf-8").read()
    nome = os.path.relpath(p, R)
    if re.search(r'<script[^>]+src="[^"]*leaflet', t):
        errori.append(f"{nome}: la carta si carica ancora con un <script> che blocca la pagina")
    if re.search(r'<link[^>]+href="[^"]*leaflet\.css', t):
        errori.append(f"{nome}: il foglio di stile della carta blocca ancora il disegno")
    if "function caricaMappa()" not in t or "caricaMappa().then" not in t:
        errori.append(f"{nome}: la mappa non chiede la carta con caricaMappa() prima di usarla")
    if "function sezioniSubito()" not in t or "rinfresca(citta)" not in t:
        errori.append(f"{nome}: all'apertura si aspettano ancora tutte le sezioni invece di quelle che servono subito")
    if "mappaConCalma();" not in t:
        errori.append(f"{nome}: la carta non viene preparata con calma dopo il primo disegno")
    i = t.find("function vistaMappa(")
    j = t.find("caricaMappa().then", i)
    k = t.find("L.map(", i)
    if i < 0 or j < 0 or k < 0 or not (j < k):
        errori.append(f"{nome}: in vistaMappa la carta va chiesta prima di L.map")
    # nessun uso della carta fuori dalla mappa: tutto quello che usa L. deve stare dopo vistaMappa
    prima = t[:i] if i > 0 else t
    if re.search(r"\bL\.(map|circleMarker|layerGroup|tileLayer|marker)\(", prima):
        errori.append(f"{nome}: la carta è usata prima che la mappa la carichi")
# Nel browser (telefono 390x844): all'apertura la carta non si chiede prima che la pagina mostri le schede;
# aprendo la mappa la carta arriva e si disegna.
try:
    import subprocess
    import time
    from playwright.sync_api import sync_playwright
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen("http://localhost:8797/", timeout=1).close()
        raise SystemExit("ERRORE: la porta 8797 è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8797"], cwd=R,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit("ERRORE: il server locale sulla porta 8797 non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen("http://localhost:8797/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844})
            err, chieste = [], []
            pg.on("pageerror", lambda x: err.append(str(x)))
            pg.route("**/tile.openstreetmap.org/**", lambda r: r.abort())   # niente rete esterna nella prova
            pg.on("request", lambda r: chieste.append((time.time(), r.url)))
            t0 = time.time()
            pg.goto("http://localhost:8797/scorri/", wait_until="domcontentloaded")
            pg.wait_for_function("document.querySelectorAll('.sezioni button,.sezioni a').length>0", timeout=20000)
            disegno = time.time()
            prima = [u for (t, u) in chieste if "leaflet" in u and t <= disegno]
            if prima:
                errori.append("nel browser la carta è stata chiesta prima che la pagina fosse disegnata")
            # le sezioni secondarie (cinema, incontri, sport, mostre) arrivano dopo il primo disegno e completano i numeri
            # (sezioni: Clubs, Spettacoli, Incontri, Mostre, Cinema, Sport): i numeri di Incontri, Mostre e Cinema compaiono dopo
            try:
                pg.wait_for_function("(function(){var b=document.querySelectorAll('#sezioni button');"
                                     "return ['Incontri','Mostre','Cinema'].every(function(n){return [].some.call(b,function(x){"
                                     "return x.textContent.indexOf(n)>=0&&x.querySelector('small')})})})()",   # 8/12/2026: c'è anche Visite guidate, 7 sezioni
                                     timeout=20000)
            except Exception:  # noqa: BLE001
                errori.append("dopo il primo disegno i numeri di Incontri, Mostre e Cinema non sono arrivati")
            pg.click('button[data-v="mappa"]')
            pg.wait_for_selector("#carta.leaflet-container", timeout=20000)
            if err:
                errori.append("errori nella pagina: " + "; ".join(err[:3]))
            print(f"prova_velocita: pagina disegnata in {disegno - t0:.1f} s, poi mappa aperta")
            b.close()
    finally:
        srv.terminate()
except Exception as x:  # noqa: BLE001
    errori.append(f"prova nel browser non riuscita: {x}")
if len(pagine) < 13:
    errori.append(f"trovate solo {len(pagine)} pagine (attese: il modello e le 12 città)")
for e in errori:
    print("FALLITA", e)
print("prova_velocita:", "tutto a posto" if not errori else f"{len(errori)} problemi", f"({len(pagine)} pagine)")
sys.exit(1 if errori else 0)
