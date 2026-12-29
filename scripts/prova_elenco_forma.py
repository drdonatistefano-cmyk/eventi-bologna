"""Prova (29/12/2026 19:54, Stefano: «porta su Events la modalità Elenco di Places, esattamente uguale»; misure in
coordinamento/places/ELENCO-PER-LE-ALTRE-GUIDE.md) e della vista «Media», quella di mezzo (Stefano, stessa sera). A 360, 390, 768, 1024 e 1470 punti: il tasto è il primo della riga dei
filtri e cambia forma senza perdere il punto; la scelta resta ricaricando e nella pagina del luogo; ogni riga è alta 50-60 e a
390×844 se ne vedono almeno 9; niente esce dai bordi, il titolo non va a capo, il tasto a destra misura almeno 44×44; la seconda
riga comincia con la data; nessun «da verificare»; toccare la riga apre la scheda; tornando in griglia le schede sono come prima.
Uso: python3 scripts/prova_elenco_forma.py [cartella delle foto]   (MOTORE=webkit: Safari)"""
import os, re, subprocess, sys, time, urllib.request
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA, MOTORE = 8794, os.environ.get("MOTORE", "chromium")
FOTO = sys.argv[1] if len(sys.argv) > 1 else ""
D, N = [], [0]
RIGHE = """()=>{const P=document.querySelector('#vista .pagina').getBoundingClientRect();return [...document.querySelectorAll('#vista .voce')].map(v=>{
  v.style.contentVisibility='visible';const r=v.getBoundingClientRect(),q=s=>v.querySelector(s),h=q('h4').getBoundingClientRect(),
  t=[...v.querySelectorAll('.vazioni>*')].filter(x=>x.getBoundingClientRect().width>0).map(x=>x.getBoundingClientRect()),c=q('.cop').getBoundingClientRect(),z=q('.rigaV').getBoundingClientRect(),i=q('.vinfo').getBoundingClientRect();
  const o={h:r.height,su:r.top,giu:r.bottom,fuori:r.right>P.right+1||r.left<P.left-1,nome:h.height,tasti:t.length,tw:t[0]&&t[0].width,th:t[0]&&t[0].height,tFuori:t[0]&&t[0].right>r.right+1,
    sopra:t[0]&&(h.right>t[0].left+1||i.right>t[0].left+1),cop:[c.width,c.height],riga:z.height,data:q('.vdt').innerText.trim(),dataTagliata:q('.vdt').scrollWidth>q('.vdt').clientWidth+1,info:q('.vinfo').textContent,tit:q('h4').textContent};
  v.style.contentVisibility='';return o})}"""
MEDIA = """()=>{const P=document.querySelector('#vista .pagina').getBoundingClientRect();return [...document.querySelectorAll('#vista .voce')].map(v=>{
  v.style.contentVisibility='visible';const r=v.getBoundingClientRect(),q=s=>v.querySelector(s),d=[],h=q('h4').getBoundingClientRect(),z=q('.rigaV').getBoundingClientRect(),
  t=[...v.querySelectorAll('.vazioni>*')].map(x=>x.getBoundingClientRect()).filter(x=>x.width>0),c=q('.cop').getBoundingClientRect(),n=q('.cn').getBoundingClientRect();
  if(r.height<96||r.height>104)d.push('alta '+r.height);if(r.right>P.right+1||r.left<P.left-1)d.push('esce dai bordi');
  if(t.length!==1||t[0].width<44||t[0].height<44||t[0].right>r.right+1)d.push('tasto');else if(h.right>t[0].left+1||z.right>t[0].left+1)d.push('testo sotto il tasto');
  if(h.top<r.top+4||z.bottom>r.bottom-4)d.push('testo tagliato');if(!n.height||n.bottom>c.bottom||n.top<c.top)d.push('data');
  if(/undefined|null|NaN|verificare/.test(q('.rigaV').textContent))d.push('testo');
  v.style.contentVisibility='';return {t:q('h4').textContent,d}})}"""
FORMA = "()=>[...document.querySelectorAll('#vista .voce')].slice(0,12).map(v=>{const r=v.getBoundingClientRect();return [Math.round(r.width),Math.round(r.height),v.innerText].join('|')})"
DATA = re.compile(r"^((lun|mar|mer|gio|ven|sab|dom) \d{1,2} \w{3}( 20\d\d)?(, \d\d:\d\d)?|(dal|fino al) \d{1,2} \w{3}( 20\d\d)?)$")


def bene(ok, che):
    N[0] += 1
    if not ok:
        D.append(che)


def controlla(pg, dove):
    rr = pg.evaluate(RIGHE)
    bene(rr, f"{dove}: nessuna riga")
    for r in rr:
        chi = f"{dove} «{r['tit'][:40]}»"
        bene(50 <= r["h"] <= 60, f"{chi}: riga alta {r['h']}")
        bene(not r["fuori"] and not r["tFuori"], f"{chi}: esce dai bordi")
        bene(r["nome"] <= 26 and r["riga"] <= 24, f"{chi}: testo a capo")
        bene(r["tasti"] == 1 and r["tw"] >= 44 and r["th"] >= 44, f"{chi}: tasto a destra {r['tasti']} {r['tw']}x{r['th']}")
        bene(not r["sopra"], f"{chi}: il testo finisce sotto il tasto")
        bene(r["cop"] == [46, 46], f"{chi}: disegno {r['cop']}")
        bene(bool(DATA.match(r["data"])) and not r["dataTagliata"], f"{chi}: data «{r['data']}» (tagliata: {r['dataTagliata']})")
        bene(not re.search(r"verificare|undefined|null|NaN", r["info"]), f"{chi}: «{r['info']}»")
    return rr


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
            for w, h in ((360, 740), (390, 844), (768, 1024), (1024, 768), (1470, 830)):
                cx = b.new_context(viewport={"width": w, "height": h}, is_mobile=w < 800, has_touch=w < 800, locale="it-IT", timezone_id="Europe/Rome", device_scale_factor=2)
                cx.route(re.compile(r"^https?://(?!localhost)"), lambda r: r.abort())
                pg = cx.new_page(); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
                for c in ("", "milano/", "ferrara/"):
                    qui = f"{w} /{c}"
                    def apri():
                        pg.goto(f"http://localhost:{PORTA}/{c}", wait_until="load"); pg.wait_for_selector("#vista .voce .rigaV", state="attached", timeout=30000); pg.wait_for_timeout(1800)
                    pg.goto(f"http://localhost:{PORTA}/{c}"); pg.evaluate("localStorage.removeItem('ach-forma')"); apri()
                    prima = pg.evaluate(FORMA)
                    T = pg.locator("#filtri .forma")
                    bene(pg.evaluate("document.querySelector('#filtri').firstElementChild.classList.contains('forma')"), f"{qui}: il tasto non è il primo")
                    bene(T.locator("span").is_visible() == (w >= 700), f"{qui}: scritta del tasto")
                    bene(T.bounding_box()["height"] >= 40, f"{qui}: tasto basso")
                    bene(T.evaluate("e=>{const r=e.getBoundingClientRect();return [...e.children].every(c=>{const q=c.getBoundingClientRect();return !q.width||(q.left>=r.left+8&&q.right<=r.right-8)})}"), f"{qui}: la scritta esce dal tasto")
                    if FOTO and not c: pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-griglia.png")
                    T.click(); pg.wait_for_timeout(500)
                    bene(T.get_attribute("aria-label") == "Vista media: passa a elenco", f"{qui}: il tasto non dice lo stato")
                    mm = pg.evaluate(MEDIA); bene(mm, f"{qui}: vista media vuota")
                    for m in mm: bene(not m["d"], f"{qui} media «{m['t'][:40]}»: {', '.join(m['d'])}")
                    if FOTO: pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-media-{c.strip('/') or 'italia'}.png")
                    apri(); bene(pg.evaluate("document.documentElement.classList.contains('medio')"), f"{qui}: la vista media non resta")
                    T = pg.locator("#filtri .forma"); T.click(); pg.wait_for_timeout(500)
                    bene(T.get_attribute("aria-label") == "Vista elenco: passa a griglia", f"{qui}: il tasto non dice lo stato")
                    rr = controlla(pg, qui)
                    if (w, h) == (390, 844):
                        base = pg.evaluate("innerHeight-document.querySelector('nav.basso').offsetHeight")
                        n = sum(1 for r in rr if r["giu"] <= base)
                        pg.evaluate("document.querySelector('#vista .pagina').scrollTop=600"); pg.wait_for_timeout(900)   # scorrendo la testata si ritira
                        m = pg.evaluate("()=>{const P=document.querySelector('#vista .pagina').getBoundingClientRect();const q=document.querySelector('nav.basso').getBoundingClientRect().top;return [...document.querySelectorAll('#vista .voce')].filter(v=>{const r=v.getBoundingClientRect();return r.top>=P.top-1&&r.bottom<=Math.min(P.bottom,q)+1}).length}")
                        if len(rr) >= 25: bene(n >= 6 and m >= 9, f"{qui}: righe in uno schermo {n} all'apertura, {m} scorrendo")
                        print(f"  {qui}: righe in uno schermo {n} all'apertura, {m} scorrendo")
                        if FOTO: pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-scorre-{c.strip('/') or 'italia'}.png")
                        pg.evaluate("document.querySelector('#vista .pagina').scrollTop=0"); pg.wait_for_timeout(700)
                    if FOTO: pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-{c.strip('/') or 'italia'}.png")
                    apri(); bene(pg.evaluate("document.documentElement.classList.contains('fitto')"), f"{qui}: la scelta non resta")
                    # a metà elenco il cambio non perde il punto
                    pg.evaluate("document.querySelector('#vista .pagina').scrollTop=900"); pg.wait_for_timeout(700)
                    cima = "()=>{const P=document.querySelector('#vista .pagina'),s=P.getBoundingClientRect().top;const v=[...P.querySelectorAll('.voce')].find(a=>a.getBoundingClientRect().bottom>s+30);return +v.dataset.i}"
                    a = pg.evaluate(cima); pg.evaluate("document.querySelector('#filtri .forma').click()"); pg.wait_for_timeout(500); z = pg.evaluate(cima)
                    bene(abs(a - z) <= 3, f"{qui}: cambiando forma si perde il punto ({a} → {z})")
                    apri(); bene(pg.evaluate(FORMA) == prima, f"{qui}: tornando in griglia le schede non sono come prima")
                    for _ in range(2): pg.locator("#filtri .forma").click(); pg.wait_for_timeout(300)
                    # le altre sezioni
                    for k in range(pg.locator("#sezioni button").count()):
                        s = pg.locator("#sezioni button").nth(k); nome = s.inner_text().split("\n")[0]; s.click(); pg.wait_for_timeout(500)
                        if pg.locator("#vista .voce").count(): controlla(pg, f"{qui} {nome}")
                        if FOTO and c == "milano/" and w in (390, 1470): pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-sez{k}.png")
                    # la riga apre la scheda, poi la pagina del luogo
                    apri(); pg.locator("#vista .voce h4").first.click(); pg.wait_for_timeout(700)
                    bene(pg.locator("#schermo .carta").count() > 0, f"{qui}: toccando la riga non si apre la scheda")
                    k = pg.evaluate("""()=>{const c=document.querySelector('#schermo .carta'),f=c.querySelector('.s2fo').getBoundingClientRect(),T=[...c.querySelectorAll('.rotaia .tasto')].map(e=>e.getBoundingClientRect()),b=c.querySelector('.s2cta'),x=c._x;
                      return {fila:T.length>=5&&T.every(t=>Math.abs(t.top-T[0].top)<2&&t.left>=f.left&&t.right<=f.right+1&&t.height>=42&&t.width>=40),fondo:Math.abs(f.bottom-c.getBoundingClientRect().bottom)<2,
                        big:!!b===!!(x.link&&!x.sale)&&(!b||b.href===new URL(x.link,location.href).href&&b.getBoundingClientRect().height>=44)}}""")
                    bene(all(k.values()), f"{qui}: scheda a tutto schermo {k}")
                    if c:
                        pg.evaluate("chiudi=>{document.querySelector('#schermo .vaiLuogo')&&document.querySelector('#schermo .vaiLuogo').click()}"); pg.wait_for_timeout(700)
                        if pg.locator(".luogo-pag .voce").count():
                            controlla(pg, f"{qui} luogo"); bene(pg.locator("#lforma").is_visible(), f"{qui}: nella pagina del luogo manca il tasto")
                            if FOTO: pg.screenshot(path=f"{FOTO}/{MOTORE}-{w}-luogo.png")
                        else: bene(False, f"{qui}: la pagina del luogo non si apre")
                bene(not err, f"{w}: errori {err[:2]}"); cx.close()
            b.close()
    finally:
        srv.terminate()
    for d in D[:40]: print("  DIFETTO:", d)
    print(f"prova_elenco_forma ({MOTORE}): {N[0]} controlli, {len(D)} difetti")
    return 1 if D else 0


if __name__ == "__main__":
    sys.exit(main())
