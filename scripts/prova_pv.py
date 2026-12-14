#!/usr/bin/env python3
"""Prova di «?pv=<sigla>» (14/12/2026; Stefano: «è determinante l'interscambiabilità tra le guide»): le altre guide
(Places, Dinners, Dishes) mandano a achevents.com/?pv=<sigla> senza sapere le cartelle delle province.
Nel browser, sul sito servito da questa cartella: ?pv=mi → milano/; ?pv=bo → Bologna; una provincia non accesa (?pv=zz),
anche da milano/?pv=zz → Tutta Italia. Senza Playwright controlla solo il modello."""
import os, sys, http.server, socketserver, threading, functools
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori = []
def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c: errori.append(cosa)
m = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
ok('var QPV=(Q.get("pv")||"").toLowerCase();' in m and 'location.replace("/?pv="+QPV)' in m, "il modello legge ?pv=")
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
if sync_playwright and os.path.exists(os.path.join(R, "milano", "index.html")):
    class Muto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Muto, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    chrome = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium") if os.path.exists(p)), None)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=["--no-sandbox"]) if chrome else pw.chromium.launch()
        def vai(q):
            c = b.new_context(locale="it-IT"); p = c.new_page(); p.goto(base + q, wait_until="load"); p.wait_for_timeout(4000)
            r = (p.url[len(base):], p.evaluate("(document.getElementById('cittab')||{}).textContent||''")); c.close(); return r
        u, t = vai("?pv=mi"); ok(u.startswith("milano/") and "Milano" in t, f"?pv=mi → {u} «{t}»")
        u, t = vai("?pv=bo"); ok("Bologna" in t, f"?pv=bo → {u} «{t}»")
        u, t = vai("?pv=zz"); ok("Italia" in t, f"?pv=zz (non accesa) → Tutta Italia «{t}»")
        u, t = vai("milano/?pv=zz"); ok("Italia" in t and not u.startswith("milano"), f"milano/?pv=zz → Tutta Italia «{t}»")
        b.close()
    srv.shutdown()
print("prova_pv:", "riuscita" if not errori else f"{len(errori)} errori"); sys.exit(1 if errori else 0)
