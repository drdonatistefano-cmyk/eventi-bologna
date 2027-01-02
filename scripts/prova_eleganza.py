#!/usr/bin/env python3
"""Il vestito «A1» (Stefano 2/1/2027): bianco come Places, e SOLO aspetto. Controlla che i caratteri ci siano e siano leggeri, che le prove e la
linguetta di confronto non siano rimaste nelle pagine, e nel browser che a telefono, tablet e computer: il fondo sia bianco, nessun tasto sia sparito
rispetto alla pagina senza il vestito, niente esca di lato e le date delle mostre non siano tagliate."""
import functools, http.server, os, re, shutil, sys, threading
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = []
def bene(c, t):
    if not c: D.append(t)
tot = 0
for f in ("inter-400", "inter-600", "space-grotesk-700"):
    p = os.path.join(R, "font", f + ".woff2"); ok = os.path.isfile(p); bene(ok, f"manca il carattere {f}"); tot += os.path.getsize(p) if ok else 0
bene(tot < 90000, f"caratteri troppo pesanti: {tot} byte")
for f in ("scorri", "milano", "italia", "."):
    t = open(os.path.join(R, f, "index.html"), encoding="utf-8").read()
    bene("provaStili" not in t and "data-stile" not in t, f"{f}: è rimasta la linguetta delle prove")
    bene("space-grotesk-700.woff2" in t, f"{f}: senza il vestito nuovo")
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
if sync_playwright:
    class Muto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muto, directory=R)); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f"http://127.0.0.1:{s.server_port}/milano/"
    CONTA = '()=>[...document.querySelectorAll("header button,header a,nav.basso button,nav.basso a,.voce:nth-of-type(-n+6) .va")].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0}).length'
    with sync_playwright() as p:
        c = next((x for x in ("/usr/bin/google-chrome", shutil.which("google-chrome"), shutil.which("chromium")) if x and os.path.exists(x)), None)
        b = p.chromium.launch(**({"executable_path": c, "args": ["--no-sandbox"]} if c else {}))
        for w, h in ((390, 844), (768, 1024), (1280, 850)):
            g = b.new_context(viewport={"width": w, "height": h}, service_workers="block").new_page()
            g.route(re.compile(r"^https?://(?!127)"), lambda r: r.abort())
            g.goto(U, wait_until="domcontentloaded"); g.wait_for_selector(".voce h4", timeout=20000); g.wait_for_timeout(1500)
            bene(g.evaluate('getComputedStyle(document.body).backgroundColor') == "rgb(255, 255, 255)", f"{w}: il fondo non è bianco")
            bene("Titoli" in g.evaluate('getComputedStyle(document.querySelector(".voce h4")).fontFamily'), f"{w}: titoli senza il carattere nuovo")
            bene(g.evaluate("document.documentElement.scrollWidth<=innerWidth"), f"{w}: la pagina esce di lato")
            con = g.evaluate(CONTA)
            g.evaluate('[...document.querySelectorAll("style")].filter(s=>s.textContent.includes("font-family:Titoli")).forEach(s=>s.disabled=s.sheet.disabled=true)')
            senza = g.evaluate(CONTA); bene(con == senza, f"{w}: tasti visibili {con}, senza il vestito {senza}")
            g.reload(wait_until="domcontentloaded"); g.wait_for_selector(".voce h4"); g.locator("#sezioni button").nth(1).click(); g.wait_for_timeout(1500)
            n = g.evaluate('[...document.querySelectorAll(".voce .durT")].filter(e=>e.offsetWidth&&e.scrollWidth>e.clientWidth+1).length'); bene(n == 0, f"{w}: {n} date di mostre tagliate")
        b.close()
print("prova_eleganza:", "riuscita" if not D else "FALLITA\n- " + "\n- ".join(D)); sys.exit(bool(D))
