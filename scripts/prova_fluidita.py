"""Prova (29/12/2026, Stefano: «non mi sembra molto veloce, funziona a scatti»): il lavoro pesante non si fa mentre si scorre.
Non misura i secondi (cambiano da un computer all'altro) ma quanto lavoro si fa e quando. Milano e Tutta Italia, nelle tre viste:
- a pagina ferma le righe si preparano in anticipo; in un normale scorrimento di sei schermi non se ne aggiunge nessuna;
- scorrendo senza fermarsi se ne aggiungono al massimo 4 per fotogramma, e il fondo non resta mai vuoto;
- aprendo la trentesima scheda se ne costruiscono poche, non trenta; andando avanti e indietro la scheda che si guarda è sempre piena;
- le schede arrivano una per fotogramma. Uso: python3 scripts/prova_fluidita.py   (MOTORE=webkit: Safari)"""
import os, re, subprocess, sys, time, urllib.request
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA, MOTORE = 8793, os.environ.get("MOTORE", "chromium")
D, N = [], [0]
SCORRI = """async([passo,volte])=>{const P=document.querySelector('#vista .pagina');let tot=0,mas=0,vuoto=0;
 const o=new MutationObserver(m=>{let k=0;m.forEach(x=>x.addedNodes.forEach(n=>{if(n.classList&&n.classList.contains('voce'))k++}));tot+=k;mas=Math.max(mas,k)});o.observe(P,{childList:true});
 for(let i=0;i<volte;i++){P.scrollTop+=passo;await new Promise(r=>requestAnimationFrame(r));const v=[...P.querySelectorAll('.voce')].pop();if(v.getBoundingClientRect().bottom<innerHeight&&document.getElementById('ancora'))vuoto++}
 o.disconnect();return {tot,mas,vuoto}}"""
QUI = """()=>{const F=document.querySelector('#flusso'),t=F.getBoundingClientRect().top,c=[...F.querySelectorAll('.carta')].find(c=>Math.abs(c.getBoundingClientRect().top-t)<40);
 return {piena:!!(c&&c.querySelector('h2')),tit:c&&c._x.titolo,h2:c&&c.querySelector('h2')&&c.querySelector('h2').textContent,piene:F.querySelectorAll('.carta h2').length}}"""


def bene(ok, che):
    N[0] += 1
    if not ok: D.append(che)


def main():
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        if srv.poll() is not None: raise SystemExit(f"ERRORE: la porta {PORTA} è già occupata")
        try: urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close(); break
        except OSError: time.sleep(0.5)
    try:
        with sync_playwright() as p:
            b = getattr(p, MOTORE).launch()
            for c in ("milano/", "italia/"):
                for forma in ("", "medio", "fitto"):
                    qui = f"/{c} {forma or 'griglia'}"
                    cx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="it-IT", timezone_id="Europe/Rome")
                    cx.add_init_script(f"localStorage.setItem('ach-forma','{forma}')"); cx.route(re.compile(r"^https?://(?!localhost)"), lambda r: r.abort())
                    pg = cx.new_page(); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
                    pg.goto(f"http://localhost:{PORTA}/{c}", wait_until="load"); pg.wait_for_selector("#vista .voce", timeout=30000)
                    n0 = -1
                    for _ in range(40):   # si aspetta che la preparazione a pagina ferma finisca
                        pg.wait_for_timeout(700); n = pg.locator("#vista .voce").count()
                        if n == n0: break
                        n0 = n
                    r = pg.evaluate(SCORRI, [60, 84])
                    bene(r["tot"] == 0, f"{qui}: {r['tot']} righe aggiunte mentre si scorre")
                    r = pg.evaluate(SCORRI, [90, 160])
                    bene(r["mas"] <= 4, f"{qui}: {r['mas']} righe in un colpo"); bene(r["vuoto"] == 0, f"{qui}: fondo vuoto per {r['vuoto']} fotogrammi")
                    pg.evaluate("document.querySelectorAll('#vista .voce h4')[30].click()")
                    s = pg.evaluate(QUI); bene(s["piena"] and s["tit"] == s["h2"], f"{qui}: scheda aperta vuota o sbagliata {s}")
                    bene(s["piene"] <= 6, f"{qui}: aprendo la numero 31 se ne costruiscono {s['piene']}")
                    pg.wait_for_timeout(700); s = pg.evaluate(QUI); bene(s["piene"] <= 14, f"{qui}: {s['piene']} schede piene a riposo")
                    for passo in (-1, -1, -1, -8, -19, 1, 9, 25):
                        pg.evaluate("k=>{const F=document.querySelector('#flusso');F.scrollTop+=k*F.clientHeight}", passo); pg.wait_for_timeout(250)
                        s = pg.evaluate(QUI); bene(s["piena"] and s["tit"] == s["h2"], f"{qui}: scheda vuota dopo {passo}: {s}")
                    bene(not err, f"{qui}: errori {err[:2]}"); cx.close()
            b.close()
    finally:
        srv.terminate()
    for d in D[:30]: print("  DIFETTO:", d)
    print(f"prova_fluidita ({MOTORE}): {N[0]} controlli, {len(D)} difetti")
    return 1 if D else 0


if __name__ == "__main__":
    sys.exit(main())
