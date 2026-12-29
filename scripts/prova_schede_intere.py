"""Prova: nella scheda a schermo pieno («Scorri») niente si sovrappone, niente è tagliato e tutti i tasti si vedono.
uso: python3 scripts/prova_schede_intere.py [--tutte] [sigla ...]

27/12/2026 21:20, Stefano (foto dal suo Mac, finestra bassa, Perugia, «Andrea Scanzi»): «non va assolutamente bene, tutto
sovrapposto». Apre la pagina di ogni provincia chiesta (di regola Perugia, Bologna, Milano; --tutte = ogni provincia accesa; «italia» = Tutta Italia, le prime 400 schede di ogni sezione),
in ogni sezione carica TUTTE le schede e, per ogni misura di finestra, controlla i rettangoli veri: data, comune, genere, quando,
titolo, chi, descrizione, durata, riquadro del luogo o delle sale, marchio e ogni tasto a destra. Esce con 1 se trova difetti."""
import collections, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINESTRE = [(1280, 480), (1280, 560), (1280, 670), (1440, 900), (1920, 1080), (820, 1180), (844, 390), (390, 844), (390, 664), (320, 568)]
MISURA = """()=>{const out=[];const F=document.querySelector('#flusso');
for(const c of F.querySelectorAll('.carta')){const R=c.getBoundingClientRect(),P=[];
 const add=(n,e)=>{if(!e||!e.offsetWidth||!e.offsetHeight)return;const r=e.getBoundingClientRect();P.push([n,r.left-R.left,r.top-R.top,r.right-R.left,r.bottom-R.top])};
 const q=s=>c.querySelector(s);
 add('marchio',q('.timbro'));add('fatti',q('.s2fatti'));add('altri',q('.s2altri'));add('biglietti',q('.s2cta'));add('leggi tutto',q('.s2piu'));add('genere',q('.genere'));add('quando',q('.s2q'));add('nota',q('.s2n'));
 add('titolo',q('h2'));c.querySelectorAll('.chiS').forEach((e,i)=>add('chi'+i,e));add('descrizione',q('.s2descr'));c.querySelectorAll('.s2foglio>*,.sale>*').forEach((e,i)=>{if(!e.classList.contains('s2giorni'))add('riquadro'+i,e)});
 c.querySelectorAll('.rotaia .tasto').forEach(e=>add('tasto '+(e.getAttribute('aria-label')||e.textContent),e));
 const D=[];for(let i=0;i<P.length;i++){const a=P[i];if(a[1]<-1||a[2]<-1||a[3]>R.width+1||a[4]>R.height+1)D.push(a[0]+' fuori');
  for(let j=i+1;j<P.length;j++){const b=P[j];if(Math.min(a[3],b[3])-Math.max(a[1],b[1])>2&&Math.min(a[4],b[4])-Math.max(a[2],b[2])>2)D.push(a[0]+' sopra '+b[0])}}
 if(!q('.s2dis svg'))D.push('senza disegno');const f=q('.s2foglio');if(f&&(f.scrollWidth>f.clientWidth+2))D.push('riquadro largo');
 const h=q('h2');if(h&&h.scrollWidth>h.clientWidth+2)D.push('titolo largo');
 const S=q('.sale.compatte');if(S&&S.scrollHeight>S.clientHeight+2)D.push('sale tagliate');
 const K=document.querySelector('#chiudi').getBoundingClientRect(),FR=F.getBoundingClientRect();
 for(const a of P)if(Math.min(a[3]+FR.left,K.right)-Math.max(a[1]+FR.left,K.left)>2&&Math.min(a[4]+FR.top,K.bottom)-Math.max(a[2]+FR.top,K.top)>2)D.push(a[0]+' sotto la ✕');
 if(D.length)out.push([c.querySelector('h2').textContent.slice(0,60),D,(c.className.match(/f\\d/g)||[]).length])}
 return {n:F.querySelectorAll('.carta').length,passi:[0,1,2,3,4,5,6].map(k=>[...F.querySelectorAll('.carta')].filter(c=>(c.className.match(/\\bf\\d/g)||[]).length==k).length),out}}"""


def main(arg):
    from playwright.sync_api import sync_playwright

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RADICE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{s.server_address[1]}/"
    sigle = [a for a in arg if not a.startswith("-")] or (
        json.load(open(os.path.join(RADICE, "dati", "citta_attive.json")))["attive"] if "--tutte" in arg else ["pg", "bo", "mi"])
    guai, viste, passi = collections.OrderedDict(), 0, collections.defaultdict(lambda: [0] * 7)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for sg in sigle:
            cart = "?citta=bo" if sg == "bo" else "italia/" if sg == "italia" else CC.TUTTE[sg][1] + "/" if sg in CC.TUTTE and CC.TUTTE[sg][1] else ""
            x = b.new_context(service_workers="block", viewport={"width": 1280, "height": 670}); g = x.new_page()
            g.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
            g.goto(base + cart, wait_until="load"); g.wait_for_function("document.querySelectorAll('.voce').length>0", timeout=30000)
            for i in range(g.locator("#sezioni button").count()):
                g.evaluate("i=>document.querySelectorAll('#sezioni button')[i].click()", i); g.wait_for_timeout(500)
                nome = g.evaluate("i=>document.querySelectorAll('#sezioni button')[i].lastChild.textContent", i)
                if not g.evaluate("!!document.querySelector('.voce h4')"): continue
                g.set_viewport_size({"width": 1280, "height": 670})
                g.evaluate("document.querySelector('.voce h4').click()"); g.wait_for_timeout(250)
                g.evaluate("""async max=>{const F=document.querySelector('#flusso');F.style.scrollSnapType='none';let n=-1,f=0;
                  while(f<3&&n<max){const k=F.querySelectorAll('.carta').length;f=k===n?f+1:0;n=k;F.scrollTop=F.scrollHeight;await new Promise(r=>setTimeout(r,f?120:20))}}""", 400 if sg == "italia" else 99999)
                for w, h in FINESTRE:
                    g.set_viewport_size({"width": w, "height": h}); g.wait_for_timeout(130)
                    g.wait_for_function("!document.querySelector('#flusso').dataset.adatta", timeout=60000); g.wait_for_timeout(30)
                    o = g.evaluate(MISURA); viste += o["n"]
                    for k in range(7): passi[f"{w}x{h}"][k] += o["passi"][k]
                    for t, d, f in o["out"]: guai.setdefault(f"{w}x{h} {', '.join(d[:3])}", []).append(f"{sg} {nome}: {t} [passo {f}]")
                g.set_viewport_size({"width": 1280, "height": 670}); g.evaluate("document.querySelector('#chiudi').click()"); g.wait_for_timeout(150)
            x.close()
        b.close()
    for k, v in passi.items(): print(f"{k}: a misura piena {v[0]}, passi 1-6 {v[1:]}")
    for k, v in sorted(guai.items(), key=lambda z: -len(z[1]))[:40]: print("FALLITO", len(v), k, "es.", v[0])
    print(f"{viste} schede misurate, {sum(map(len, guai.values()))} con difetti")
    return 1 if guai or not viste else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
