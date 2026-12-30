"""Prova degli scatti nello scorrimento (3/12/2026, Stefano: «il sito va a scatti»): sul telefono, a Bologna e Milano,
   scorrendo l'elenco in giù e in su (le barre spariscono e ricompaiono) il contenuto segue il dito senza salti e la zona
   che scorre non cambia misura; in cima il primo evento non è coperto dalla testata, con le barre visibili o nascoste;
   nessun errore. Senza Playwright controlla solo che il modello abbia la regola giusta."""
import asyncio, subprocess, sys, time, os
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8899
DIFETTI = []

def statica():
    t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
    if "#vista:has(>.pagina:not(.luogo-pag)){top:calc(var(--alto) - var(--su,0px))" not in t:
        DIFETTI.append("scorri/index.html: manca la regola che tiene ferma la zona che scorre negli elenchi")

    # 29/12/2026 (Cobra, «tutte le velocità»): aprire un luogo costava 0,2-0,6 s: la lingua delle date rifatta a ogni riga, la barra
    # nascosta misurata lo stesso, tutto il programma disegnato prima di mostrare la pagina
    if t.count("toLocaleDateString(") and any("toLocaleDateString(" in r for r in t.splitlines() if "function giorno" in r):
        DIFETTI.append("scorri/index.html: giorno e giornoBreve rifanno la lingua delle date a ogni riga (usare DATE)")
    if "if(vedi)allinea()" not in t:
        DIFETTI.append("scorri/index.html: la barra degli strumenti si misura anche quando è nascosta")

# un luogo col programma lungo: prima poche voci, poi tutte, senza doppioni né buchi
LUOGO = """async()=>{const n={};document.querySelectorAll('.voce .vl').forEach(b=>{const k=b.textContent.trim();n[k]=(n[k]||0)+1});
 const k=Object.keys(n).sort((a,b)=>n[b]-n[a])[0];if(!k)return null;[...document.querySelectorAll('.voce .vl')].find(b=>b.textContent.trim()===k).click();
 await new Promise(r=>setTimeout(r,4000));const v=[...document.querySelectorAll('.luogo-pag .voce')].map(e=>+e.dataset.i);
 const s=document.querySelector('.ltit');return {luogo:k,scritti:parseInt((s?s.textContent:'').replace(/[^0-9]/g,'')),voci:v.length,ordine:v.every((x,i)=>x===i),resto:!!document.getElementById('lresto')}}"""

SCORRI = """async()=>{const P=document.querySelector('#vista .elenco-pag');if(!P)return {nulla:1};const voci=P.querySelectorAll('.voce');
 if(voci.length<6)return {poche:voci.length};const it=voci[3],V=document.getElementById('vista');
 let prev=it.getBoundingClientRect().top,salti=0,cambi=0,pc=document.body.classList.contains('compatto'),alt=new Set([V.clientHeight]);
 const passi=[...Array(40).fill(30),...Array(6).fill(-12),...Array(25).fill(30),...Array(6).fill(-12)];
 for(const d of passi){const a=P.scrollTop;P.scrollTop+=d;await new Promise(r=>requestAnimationFrame(r));const mv=P.scrollTop-a;
   const t=it.getBoundingClientRect().top,c=document.body.classList.contains('compatto');if(c!==pc){cambi++;pc=c}
   if(Math.abs(prev-t-mv)>3)salti++;prev=t;alt.add(V.clientHeight)}
 return {salti,cambi,misure:alt.size}}"""
CIMA = """()=>{const P=document.querySelector('#vista .elenco-pag');P.scrollTop=0;const h=document.querySelector('header').getBoundingClientRect().bottom;
 const g=P.querySelector('.giorno,.voce');return g?Math.round(g.getBoundingClientRect().top-h):null}"""

async def giro(b, citta):
    pg = await b.new_page(viewport={"width": 393, "height": 851}, is_mobile=True, has_touch=True, device_scale_factor=2)
    err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    await pg.goto(f"http://localhost:{PORTA}/{citta}", wait_until="load"); await pg.wait_for_timeout(2500)
    r = await pg.evaluate(SCORRI)
    if r.get("nulla") or r.get("poche") is not None: print(f"  {citta or 'bologna'}: elenco troppo corto per la prova ({r}), saltata")
    else:
        if not r["cambi"]: DIFETTI.append(f"{citta or 'bologna'}: le barre non spariscono più scorrendo ({r})")
        if r["salti"]: DIFETTI.append(f"{citta or 'bologna'}: {r['salti']} salti del contenuto scorrendo ({r})")
        if r["misure"] > 1: DIFETTI.append(f"{citta or 'bologna'}: la zona che scorre cambia misura ({r})")
    await pg.wait_for_timeout(500)
    for stato in ("barre nascoste", "barre visibili"):
        d = await pg.evaluate(CIMA)
        await pg.wait_for_timeout(500)
        d = await pg.evaluate(CIMA)
        if d is not None and d < -2: DIFETTI.append(f"{citta or 'bologna'}, in cima con {stato}: il primo elemento è sotto la testata di {-d} px")
        await pg.evaluate("document.body.classList.toggle('compatto')")
    if err: DIFETTI.append(f"{citta or 'bologna'}: errori {err[:3]}")
    await pg.close()

async def main():
    from playwright.async_api import async_playwright
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen(f"http://localhost:{PORTA}/", timeout=1).close()
        raise SystemExit(f"ERRORE: la porta {PORTA} è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit(f"ERRORE: il server locale sulla porta {PORTA} non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen(f"http://localhost:{PORTA}/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for c in ("", "milano/"): await giro(b, c)
            for c in ("", "milano/"):
                g = await b.new_page(viewport={"width": 390, "height": 844}); await g.goto(f"http://localhost:{PORTA}/{c}"); await g.wait_for_selector(".voce .vl", timeout=60000)
                await g.wait_for_timeout(1500); r = await g.evaluate(LUOGO); await g.close(); print("  luogo", c or "bologna/", r)
                if not r or r["voci"] != r["scritti"] or not r["ordine"] or r["resto"]: DIFETTI.append(f"{c or 'bologna'}: la pagina del luogo non ha tutto il programma: {r}")
            await b.close()
    finally:
        srv.terminate()

if __name__ == "__main__":
    statica()
    try:
        import playwright  # noqa: F401
        asyncio.run(main())
    except ImportError:
        print("  Playwright non c'è: solo il controllo del modello")
    if DIFETTI:
        print("prova_scatti: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print("prova_scatti: riuscita (scorrendo nessun salto, zona ferma, primo evento libero)")
