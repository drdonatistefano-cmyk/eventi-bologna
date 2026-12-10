"""Prova delle mappe (10/12/2026 20:57: e inquadratura di tutti i punti; 20:42, Stefano: «a Bologna non si vede la mappa, l'applicazione è lenta»): su Tutta Italia,
Bologna e due province la carta si apre senza errori; con le tessere che arrivano si vedono le tessere e nessuna regione
disegnata sopra; senza tessere le regioni compaiono SOTTO lo strato delle tessere; su Tutta Italia i punti stanno su canvas.
Le tessere sono finte (un quadrato azzurro): la prova non dipende da OpenStreetMap."""
import os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8796
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    try:
        urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close(); break
    except Exception:
        time.sleep(0.5)
# un png 1x1 azzurro
PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c4944415408d763a8d3df00000302014f6a1d8a0000000049454e44ae426082")
D = []
FUORI = """()=>{const c=document.getElementById('carta').getBoundingClientRect(),s=document.getElementById('mseg').getBoundingClientRect(),v=document.getElementById('vicino').getBoundingClientRect();
  return [...document.querySelectorAll('.leaflet-overlay-pane path.leaflet-interactive')].map(p=>p.getBoundingClientRect())
    .filter(r=>r.top<s.bottom||r.bottom>c.bottom||r.left<c.left||r.right>c.right||(r.bottom>v.top&&r.right>v.left&&r.left<v.right)).length}"""
STATO = """()=>({tess:document.querySelectorAll('.leaflet-tile-loaded').length,reg:document.querySelectorAll('.leaflet-regioni-pane path').length,
  canv:document.querySelectorAll('.leaflet-overlay-pane canvas').length,
  sotto:(()=>{const t=document.querySelector('.leaflet-tile-pane'),r=document.querySelector('.leaflet-regioni-pane');return !r||+getComputedStyle(r).zIndex<+getComputedStyle(t).zIndex})()})"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for tess in (True, False):
            c = b.new_context(viewport={"width": 390, "height": 844}, geolocation={"latitude": 44.494, "longitude": 11.343}, permissions=["geolocation"])
            c.route("https://tile.openstreetmap.org/**", (lambda r: r.fulfill(status=200, content_type="image/png", body=PNG)) if tess else (lambda r: r.abort()))
            for q, nome in [("italia/", "Italia"), ("?citta=bo", "Bologna"), ("milano/", "Milano"), ("bolzano/", "Bolzano")]:
                pg = c.new_page(); err = []
                pg.on("pageerror", lambda e: err.append(str(e)))
                pg.goto(f"http://localhost:{PORTA}/{q}", wait_until="networkidle"); pg.wait_for_timeout(1200)
                pg.click("nav.basso button[data-v=mappa]")
                pg.wait_for_selector(".leaflet-container", timeout=20000); pg.wait_for_timeout(2000)
                s = pg.evaluate(STATO); t = "con tessere" if tess else "senza tessere"
                if tess and (not s["tess"] or s["reg"]):
                    D.append(f"{t} {nome}: tessere {s['tess']}, regioni disegnate {s['reg']} (dovrebbero essere 0)")
                if not tess and (not s["reg"] or not s["sotto"]):
                    D.append(f"{t} {nome}: regioni di riserva {s['reg']}, sotto le tessere {s['sotto']}")
                if nome == "Italia" and not s["canv"]:
                    D.append(f"{t} Italia: i punti non sono su canvas")
                # 20:57 (Stefano): tutti i punti dentro la carta, mai sotto la barra in alto o sotto «Vicino a me», anche cambiando filtro
                if tess and nome != "Italia":
                    for k in ["", "ora"]:
                        pg.click(f"#mseg button[data-mt='{k}']"); pg.wait_for_timeout(800)
                        n = pg.evaluate(FUORI)
                        if n: D.append(f"{nome} ({k or 'tutti'}): {n} punti nascosti o fuori dalla carta")
                D += [f"{t} {nome}: errore {e[:120]}" for e in err]
                pg.close()
            c.close()
        b.close()
finally:
    srv.terminate()
for d in D:
    print("FALLITA", d)
print("prova_mappa_tessere:", "riuscita" if not D else f"{len(D)} problemi")
sys.exit(1 if D else 0)
