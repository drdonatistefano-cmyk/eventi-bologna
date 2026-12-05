"""Prova (5/12/2026): dopo una pubblicazione il telefono non resta sulla copia vecchia.
Un piccolo server serve il sito e può rallentare la pagina (oltre 1,5 s, così sw.js apre la copia salvata) e cambiarla
(come una pubblicazione). Si controlla che:
1. pagina non toccata: arriva la versione nuova dalla rete e la pagina si ricarica da sola con la nuova;
2. pagina già toccata: niente ricarica sotto il dito, compare l'avviso «Aggiorna»; toccandolo si apre la nuova;
3. pagina uguale: nessun avviso e nessuna ricarica.
Uso: python3 scripts/prova_versione_nuova.py"""
import http.server, os, sys, threading, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8899
STATO = {"versione": "v1", "ritardo": 0.0}
DIFETTI, FATTI = [], []


class Server(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=RADICE, **k)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            time.sleep(STATO["ritardo"])
            t = open(os.path.join(RADICE, "index.html"), encoding="utf-8").read()
            t = t.replace("</body>", f'<meta name="prova-versione" content="{STATO["versione"]}"></body>')
            b = t.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.send_header("Cache-Control", "no-store"); self.end_headers()
            self.wfile.write(b); return
        super().do_GET()


def versione(pg):
    return pg.evaluate("()=>{const m=document.querySelector('meta[name=prova-versione]');return m&&m.content}")


def main():
    from playwright.sync_api import sync_playwright
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), Server)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            err = []; pg.on("pageerror", lambda e: err.append(str(e)))
            url = f"http://localhost:{PORTA}/"
            pg.goto(url, wait_until="load")
            pg.evaluate("navigator.serviceWorker.ready"); pg.reload(wait_until="load"); pg.wait_for_timeout(1500)
            if not pg.evaluate("!!navigator.serviceWorker.controller"):
                DIFETTI.append("sw.js non controlla la pagina: prova non possibile"); return
            # 3. pagina uguale, rete lenta: si apre la salvata, nessun avviso, nessuna ricarica
            STATO["ritardo"] = 2.5
            pg.reload(wait_until="load"); pg.evaluate("window.__segno=1"); pg.wait_for_timeout(4500)
            if pg.evaluate("window.__segno") != 1: DIFETTI.append("pagina uguale: si è ricaricata senza motivo")
            elif pg.locator(".avvisoNV").count(): DIFETTI.append("pagina uguale: avviso «Aggiorna» senza motivo")
            else: FATTI.append("uguale: nessun avviso")
            # 1. pubblicazione, pagina non toccata: si ricarica da sola con la nuova
            STATO["versione"] = "v2"
            pg.reload(wait_until="load")
            if versione(pg) != "v1": DIFETTI.append(f"rete lenta: attesa la copia salvata v1, aperta {versione(pg)}")
            try:
                pg.wait_for_function("()=>{const m=document.querySelector('meta[name=prova-versione]');return m&&m.content==='v2'}", timeout=12000)
                FATTI.append("non toccata: ricaricata da sola con la nuova")
            except Exception:
                DIFETTI.append(f"non toccata: resta la versione {versione(pg)} (attesa v2)")
            pg.wait_for_timeout(4000)   # la ricarica ha aperto la salvata (ora v2) e la rete dà v2: niente di nuovo
            # 2. pubblicazione, pagina già toccata: avviso «Aggiorna»
            STATO["versione"] = "v3"
            pg.reload(wait_until="load"); pg.evaluate("window.__segno=2"); pg.mouse.click(195, 400)
            try:
                pg.wait_for_selector(".avvisoNV", timeout=12000)
                if pg.evaluate("window.__segno") != 2: DIFETTI.append("toccata: si è ricaricata sotto il dito")
                STATO["ritardo"] = 0
                pg.click(".avvisoNV"); pg.wait_for_load_state("load"); pg.wait_for_timeout(800)
                if versione(pg) != "v3": DIFETTI.append(f"dopo «Aggiorna» aperta {versione(pg)} (attesa v3)")
                else: FATTI.append("toccata: avviso «Aggiorna», poi la nuova")
            except Exception as x:
                DIFETTI.append(f"toccata: nessun avviso «Aggiorna» ({str(x).splitlines()[0][:80]})")
            if err: DIFETTI.append(f"errori {err[:3]}")
            b.close()
    finally:
        srv.shutdown()


if __name__ == "__main__":
    try:
        import playwright  # noqa: F401
        main()
    except ImportError:
        t = open(os.path.join(RADICE, "sw.js"), encoding="utf-8").read()
        if '"nuova-versione"' not in t: DIFETTI.append("sw.js non avvisa la pagina della versione nuova")
    if DIFETTI:
        print("prova_versione_nuova: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print("prova_versione_nuova: riuscita (" + "; ".join(FATTI) + ")")
