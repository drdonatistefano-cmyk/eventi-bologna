#!/usr/bin/env python3
"""Prova di «Collaborano con noi» nella barra (30/12/2026 11:54, Stefano: «in basso a destra accanto al cuoricino»): in ogni
pagina è l'ultima voce dopo Salvati; stessa misura di icona e scritta, dentro lo schermo, niente sovrapposizioni o scritte
tagliate, da 320 px al computer; in alto non c'è più il tondino; toccandola si apre la pagina."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from servi_copie import servi
from playwright.sync_api import sync_playwright
R, male = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), []


def no(x): male.append(x); print("NO   " + x)


pagine = [f for f in [os.path.join(R, "index.html")] + glob.glob(os.path.join(R, "*", "index.html")) if os.path.basename(os.path.dirname(f)) != "scorri" and "window.ACH_PAGINA" in open(f, encoding="utf-8").read()]
for f in pagine:
    t = open(f, encoding="utf-8").read(); b = t[t.index('<nav class="basso"'):]; b = b[:b.index("</nav>")]
    if not 0 < b.find('data-v="salvati"') < b.find('class="con" href="/collaborano/"') or "collabI" in t or "🤝" in t.split('<nav class="basso"')[0]: no(os.path.relpath(f, R))
print(f"pagine guardate: {len(pagine)}")
if len(pagine) < 100: no("troppo poche pagine")
MISURA = """()=>{const V=[...document.querySelectorAll('nav.basso>button,nav.basso>a.con')].map(e=>{const r=e.getBoundingClientRect(),g=e.querySelector('svg').getBoundingClientRect(),c=getComputedStyle(e),q=document.createRange();q.selectNodeContents(e.querySelector('span')||e.lastChild);const t=q.getBoundingClientRect();
 return {n:e.textContent.trim(),on:e.classList.contains('on'),l:t.left,r:t.right,t:r.top,b:r.bottom,L:r.left,D:r.right,svg:g.width,gy:g.top+g.height/2,gx:g.left,f:c.fontSize,p:c.fontWeight,k:c.color}});
 return {V,W:innerWidth,H:innerHeight,largo:document.documentElement.scrollWidth>innerWidth}}"""
srv, url = servi(R)
try:
    with sync_playwright() as p:
        M = os.environ.get("MOTORE", "chromium"); b = getattr(p, M).launch(**({"channel": "chrome"} if M == "chromium" and os.path.exists("/usr/bin/google-chrome") else {}))
        for w, h in ((320, 568), (360, 740), (390, 844), (768, 1024), (1024, 768), (1100, 700), (1440, 760), (1440, 900)):
            g = b.new_page(viewport={"width": w, "height": h}); g.goto(url + "?citta=bo"); g.wait_for_selector("#vista article", timeout=30000); g.wait_for_timeout(500)
            if w >= 1100: g.add_style_tag(content="nav.basso *{font-family:'DejaVu Sans',Verdana,sans-serif!important}")   # il carattere largo dei server: la scritta andava a capo
            g.evaluate("()=>{const n=document.getElementById('nSalvati');n.hidden=false;n.textContent='12'}")   # il caso più largo
            m = g.evaluate(MISURA); V = m["V"]; c = V[-1]; o = [v for v in V[:-1] if not v["on"]][-1]
            if len(V) != 6 or not c["n"].startswith("Collaborano"): no(f"{w}: voci {[v['n'] for v in V]}")
            if any(abs(c[k] - o[k]) > 1 for k in ("svg",)) or c["f"] != o["f"] or c["p"] != o["p"] or c["k"] != o["k"]: no(f"{w}: stile diverso {c} {o}")
            if any(v["l"] < 0 or v["r"] > m["W"] or v["b"] > m["H"] + 1 for v in V) or m["largo"]: no(f"{w}: fuori dallo schermo {V}")
            if w < 1100:
                if any(x["r"] + 1 > y["l"] for x, y in zip(V, V[1:])): no(f"{w}: scritte che si toccano {[(v['n'], round(v['l']), round(v['r'])) for v in V]}")
                if abs(c["gy"] - o["gy"]) > 1.5: no(f"{w}: icone non allineate {c['gy']} {o['gy']}")
            else:
                if any(x["b"] > y["t"] + 1 for x, y in zip(V, V[1:])): no(f"{w}: voci sovrapposte")
                if abs(c["gx"] - o["gx"]) > 1.5: no(f"{w}: icone non allineate {c['gx']} {o['gx']}")
            if os.environ.get("FOTO"): g.screenshot(path=os.path.join(os.environ["FOTO"], f"{w}x{h}.png"))
            g.close()
        g = b.new_page(viewport={"width": 390, "height": 844}); g.goto(url + "aosta/"); g.wait_for_selector("#vista article"); g.click("nav.basso a.con"); g.wait_for_url("**/collaborano/", timeout=10000); g.close()
        b.close()
finally:
    srv.shutdown()
print("prova_collaborano_barra:", "riuscita" if not male else f"{len(male)} problemi"); sys.exit(1 if male else 0)
