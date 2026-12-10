"""Prova (9/12/2026, Stefano con la foto dal PC: «nella vista orizzontale le icone vanno a capo, non si può guardare, accade
sia in PC che nell'iPad orizzontale»). Con sette sezioni (Sport compresa) la griglia ne prevedeva sei: Sport andava sotto.
Apre la pagina di Bologna e di Roma su PC, iPad orizzontale e verticale, iPhone, e controlla che le linguette delle sezioni
stiano tutte su una riga (stessa altezza) e dentro lo schermo (sul telefono la riga può scorrere). Sui dispositivi a tocco
le iconcine dei filtri rapidi sono almeno 36 pixel."""
import os, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
PORTA = 8797
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
import urllib.request as _ur   # 9/12/2026 (Cobra): si aspetta che il server risponda, non un secondo fisso (prove_server_pronto)
for _ in range(100):
    try:
        _ur.urlopen(f"http://localhost:{PORTA}/", timeout=2).close()
        break
    except Exception:
        time.sleep(0.1)
male = []
MISURE = [("PC", 1440, 900, False), ("PC piccolo", 1280, 720, False), ("iPad orizzontale", 1180, 820, True),
          ("iPad 10,2 orizzontale", 1080, 810, True), ("iPad verticale", 820, 1180, True), ("iPhone", 390, 844, True)]
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, w, h, tocco in MISURE:
            for c in ("", "roma/"):
                pg = b.new_page(viewport={"width": w, "height": h}, has_touch=tocco, is_mobile=tocco and w < 600)
                pg.goto(f"http://localhost:{PORTA}/{c}")
                pg.wait_for_selector(".sezioni button", timeout=10000)
                pg.wait_for_timeout(400)
                r = pg.evaluate("""()=>{const b=[...document.querySelectorAll('.sezioni button')].filter(x=>x.offsetParent);
                  const t=b.map(x=>Math.round(x.getBoundingClientRect().top));const s=document.querySelector('.sezioni');
                  return {n:b.length,tops:[...new Set(t)],scorre:s.scrollWidth>s.clientWidth+1,
                    dx:Math.max(...b.map(x=>x.getBoundingClientRect().right)),
                    gw:(document.querySelector('.filtri.fa .gw')||{offsetWidth:0}).offsetWidth}}""")
                if len(r["tops"]) != 1: male.append(f"{nome} {c or 'bologna'}: le {r['n']} sezioni stanno su {len(r['tops'])} righe")
                if w >= 700 and (r["scorre"] or r["dx"] > w + 1): male.append(f"{nome} {c or 'bologna'}: sezioni fuori dallo schermo")
                if tocco and r["gw"] and r["gw"] < 30: male.append(f"{nome}: iconcine dei filtri di {r['gw']} pixel (servono almeno 30)")   # 10/12/2026 19:35 Stefano: riga dei filtri più bassa (31 px al tocco, prototipo approvato e pubblicato alle 20:06)
                pg.close()
        b.close()
finally:
    srv.terminate()
for x in male: print("MALE", x)
print("prova_sezioni_una_riga: " + ("riuscita" if not male else "FALLITA"))
sys.exit(1 if male else 0)
