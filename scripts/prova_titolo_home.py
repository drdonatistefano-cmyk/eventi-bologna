#!/usr/bin/env python3
"""Prova del titolo principale H1 (30/12/2026, Stefano «Sì»): in ogni pagina di città ce n'è uno solo, con la città giusta;
nel browser si vede tutto, non si sovrappone a niente, segue la città aperta e su telefono sparisce col logo scorrendo."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC, pagine_scorri as PS
from servi_copie import servi
R, male = PS.RADICE, []


def no(x): male.append(x); print("NO   " + x)


pagine = [("Italia", "italia")] + [v[:2] for v in CC.TUTTE.values()]
viste = 0
for nome, c in pagine:
    f = os.path.join(R, c, "index.html")
    if not os.path.exists(f): continue
    viste += 1
    h = re.findall(r"(?s)<h1[^>]*>(.*?)</h1>", open(f, encoding="utf-8").read())
    if h != [f"Concerti, teatro, mostre e cinema {PS.in_citta(nome)}"]: no(f"{nome}: H1 {h}")
print(f"pagine guardate: {viste}")
if viste < 100: no("troppo poche pagine")
for n, a in {"Aosta": "ad Aosta", "Bologna": "a Bologna", "L'Aquila": "a L'Aquila", "Italia": "in tutta Italia", "Sud Sardegna": "nel Sud Sardegna"}.items():
    if PS.in_citta(n) != a: no(n)
MISURA = """()=>{const h=document.getElementById('titoloH'),r=h.getBoundingClientRect();
 const t=(e)=>{const q=e.getBoundingClientRect();return q.width&&q.height&&!(q.right<=r.left+.5||q.left>=r.right-.5||q.bottom<=r.top+.5||q.top>=r.bottom-.5)};
 return {testo:h.textContent,n:document.querySelectorAll('h1').length,alto:r.height,vede:r.width>50&&r.left>=0&&r.right<=innerWidth&&h.scrollWidth<=h.clientWidth+1,
  sopra:[...document.querySelectorAll('header .marchio,header .cittab,header .guide a,header .sezioni button,header .tempo,header .filtri,header .pmRiga>*')].filter(t).map(e=>e.className||e.id),
  citta:document.getElementById('cittab').textContent,largo:document.documentElement.scrollWidth>innerWidth}}"""
from playwright.sync_api import sync_playwright
srv, url = servi(R)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome") if os.path.exists("/usr/bin/google-chrome") else p.chromium.launch()
        for vp in ((360, 740), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1440, 760), (1100, 700)):
            for via in ("", "?citta=bo", "aosta/", "barletta-andria-trani/", "verbano-cusio-ossola/"):
                if via.endswith("/") and not os.path.isdir(os.path.join(R, via)): continue
                g = b.new_page(viewport={"width": vp[0], "height": vp[1]}); errori = []
                g.on("pageerror", lambda e: errori.append(str(e)))
                g.goto(url.rstrip("/") + "/" + via); g.wait_for_selector("#vista article", timeout=30000); g.wait_for_timeout(500)
                m = g.evaluate(MISURA); dove = f"{vp[0]}×{vp[1]} /{via}"
                if m["testo"] != f"Concerti, teatro, mostre e cinema {PS.in_citta(m['citta'].replace(' ▾', ''))}": no(f"{dove}: {m}")
                if m["n"] != 1 or not m["vede"] or m["sopra"] or m["largo"] or errori: no(f"{dove}: {m} {errori}")
                if vp[0] < 700:
                    # la testata non deve crescere: una riga in meno nella vista «Elenco» (30/12/2026, prova con Safari)
                    alta, tetto = g.evaluate("()=>document.querySelector('header').offsetHeight"), {360: 340, 390: 356}[vp[0]]
                    if not via and alta > tetto: no(f"{dove}: testata alta {alta} px, al massimo {tetto}")
                    g.mouse.move(vp[0] / 2, vp[1] * .7)
                    for _ in range(5): g.mouse.wheel(0, 150); g.wait_for_timeout(120)
                    g.wait_for_timeout(600)
                    if g.evaluate("()=>document.getElementById('titoloH').getBoundingClientRect().bottom") > 1: no(f"{dove}: scorrendo il titolo resta")
                if os.environ.get("FOTO"): 
                    g.reload(); g.wait_for_selector("#vista article"); g.wait_for_timeout(1500)
                    g.screenshot(path=os.path.join(os.environ["FOTO"], f"{vp[0]}x{vp[1]}-{re.sub('[^a-z]', '', via) or 'home'}.png"))
                g.close()
        b.close()
finally:
    srv.shutdown()
print("prova_titolo_home:", "riuscita" if not male else f"{len(male)} problemi"); sys.exit(1 if male else 0)
