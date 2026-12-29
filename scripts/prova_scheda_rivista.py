#!/usr/bin/env python3
"""La scheda «Rivista» (29/12/2026, Stefano: «più esteticamente eleganti, più belle, con qualche informazione», «Ok rivista»).
Su ogni sezione: il disegno c'è ed è quello del genere; i giorni di un film si toccano e cambiano orari; «Leggi tutto» mostra il testo intero
e si richiude; «Prossimi appuntamenti» apre la scheda giusta; «Biglietti» porta al link dell'evento; niente asterischi nei testi.
Uso: python3 scripts/prova_scheda_rivista.py [cartelle]   MOTORE=webkit per Safari   FOTO=cartella per le foto"""
import functools, http.server, os, re, sys, threading
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTORE, FOTO = os.environ.get("MOTORE", "chromium"), os.environ.get("FOTO", "")
C = "[...document.querySelectorAll('#flusso .carta')].sort((a,b)=>Math.abs(a.getBoundingClientRect().top)-Math.abs(b.getBoundingClientRect().top))[0]"


def main(cartelle):
    from playwright.sync_api import sync_playwright

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RADICE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    guai, fatti = [], {"schede": 0, "giorni": 0, "leggi": 0, "altri": 0}

    def bene(v, che):
        if not v: guai.append(che)
    # ogni disegno esiste, con la sua figura, e ogni colore scritto sul bianco si legge
    js = open(os.path.join(RADICE, "scorri", "disegni.js"), encoding="utf-8").read()
    for f in ("scorri/index.html",): dis = re.search(r"var DIS=\{(.*?)\};", open(os.path.join(RADICE, f), encoding="utf-8").read(), re.S).group(1)
    for k in re.findall(r"(\w+):\[", dis): bene(f"k==='{k}'" in js, f"manca il disegno «{k}»")
    with sync_playwright() as p:
        b = getattr(p, MOTORE).launch()
        for cart in cartelle:
            for w, h in ((320, 568), (390, 664), (820, 1106), (1470, 800)):
                g = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 1100).new_page(); err = []
                g.on("pageerror", lambda e: err.append(str(e)[:200]))
                g.goto(f"http://127.0.0.1:{s.server_address[1]}/{cart}", wait_until="load")
                g.wait_for_selector(".voce", timeout=30000); g.wait_for_timeout(2500)
                bene(not g.evaluate("!!window.ACH_DISEGNI"), f"{cart} {w}: i disegni arrivano prima di aprire una scheda")
                for i in range(g.locator("#sezioni button").count()):
                    g.evaluate("i=>document.querySelectorAll('#sezioni button')[i].click()", i); g.wait_for_timeout(500)
                    n = g.locator(".voce h4").count()
                    if not n: continue
                    for k in sorted({0, n // 3, n - 1}):
                        qui = f"{cart} {w} sezione {i} scheda {k}"
                        g.evaluate("k=>document.querySelectorAll('.voce h4')[k].click()", k)
                        g.wait_for_function("()=>{const c=" + C + ";return c&&c.querySelector('.s2dis svg')}", timeout=15000); g.wait_for_timeout(150)
                        fatti["schede"] += 1
                        o = g.evaluate("()=>{const c=" + C + """,x=c._v,q=s=>c.querySelector(s),t=c.innerText;return {
                          disegno:!!q('.s2dis svg path,.s2dis svg rect')&&q('.s2dis').innerHTML.length>400,titolo:q('h2').textContent===x.titolo,ast:/\\*\\*|undefined|null|NaN|Invalid/.test(t),
                          link:x.link&&!x.sale?!!q('.s2cta')&&q('.s2cta').getAttribute('href')===x.link:!q('.s2cta'),
                          giorni:c.querySelectorAll('.s2giorni button').length,piu:c.classList.contains('piu'),altri:c.querySelectorAll('.s2altri button').length&&q('.s2altri').offsetHeight>0,quando:q('.s2q').textContent.length>5}}""")
                        for v in ("disegno", "titolo", "link", "quando"): bene(o[v], f"{qui}: {v}")
                        bene(not o["ast"], f"{qui}: asterischi o parole rotte nel testo")
                        if o["giorni"]:
                            r = g.evaluate("()=>{const c=" + C + """,B=c.querySelectorAll('.s2giorni button'),g=B[B.length-1].dataset.g;B[B.length-1].click();
                              return {su:c.querySelector('.s2giorni [aria-pressed=true]').dataset.g===g,giorno:c.dataset.giorno===g,ore:c._v.sale?c._v.sale.every(s=>(s.giorni[g]||[]).length):(c._v.giorni[g]||[]).every(h=>c.innerText.includes(h))}}""")
                            fatti["giorni"] += 1; bene(all(r.values()), f"{qui}: cambio giorno {r}")
                        if o["piu"]:
                            r = g.evaluate("()=>{const c=" + C + """,z=c.querySelector('.s2piu'),d=c.querySelector('.s2descr'),m=c.querySelector('.s2mid');z.click();
                              const r={testo:!d||d.scrollHeight<=d.clientHeight+3,scorre:getComputedStyle(m).overflowY==='auto',tasti:c.querySelector('.rotaia').getBoundingClientRect().bottom<=c.getBoundingClientRect().bottom};z.click();r.chiude=!c.classList.contains('letta');return r}""")
                            fatti["leggi"] += 1; bene(all(r.values()), f"{qui}: Leggi tutto {r}")
                        if o["altri"]:
                            t = g.evaluate("()=>{const c=" + C + ",b=c.querySelector('.s2altri button'),t=b.querySelector('b').textContent;b.click();return t}"); g.wait_for_timeout(200)
                            fatti["altri"] += 1; bene(g.evaluate("()=>" + C + "._x.titolo") == t, f"{qui}: il prossimo appuntamento «{t}» non si apre")
                        if FOTO and k == n // 3: g.screenshot(path=f"{FOTO}/{MOTORE}-{w}-{i}.png")
                        g.evaluate("document.querySelector('#chiudi').click()"); g.wait_for_timeout(120)
                bene(not err, f"{cart} {w}: errori {err[:3]}"); g.context.close()
        b.close()
    bene(all(fatti.values()), f"qualcosa non è mai stato provato: {fatti}")
    for x in guai[:30]: print("  -", x)
    print(f"prova_scheda_rivista ({MOTORE}): {fatti}, {len(guai)} difetti"); return 1 if guai else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["milano/", "?citta=bo"]))
