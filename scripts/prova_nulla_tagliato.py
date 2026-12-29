"""Prova (6/12/2026, Stefano con la foto dal suo iPhone: «"Vedi le altre sale" è rimasto tagliato … sistemalo e verifica
che non ci siano altri casi del genere in tutto il sito»).

Su telefoni veri lo schermo utile è più basso dei 844 pixel delle prove: con le barre di Safari un iPhone 14 lascia circa
660 pixel, un iPhone SE circa 550. Questa prova apre lo Scorri in ogni sezione di Bologna e Milano su quattro misure
(iPhone SE con barre, iPhone 14 con barre, iPhone 14 a tutto schermo, PC) e, sulle prime schede di ogni sezione, controlla
che ogni cosa da leggere o da toccare (titolo, data, riquadro del luogo o delle sale, «Vedi tutte le N sale», bottoni a
destra) stia tutta dentro la scheda e non sia tagliata da un contenitore che nasconde quello che esce.
Apre anche il foglio delle sale e il riquadro dell'elenco con i tasti."""
import os, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8896
DIFETTI, VISTE = [], [0]
MISURE = [("iPhone SE con le barre", 375, 553, True), ("iPhone 14 con le barre", 390, 664, True),
          ("iPhone 14", 390, 844, True), ("PC", 1440, 900, False)]
DA_VEDERE = "h2, .s2data, .s2q, .s2foglio .s2riga, .vediSale, .saleT, .salaC .salaN, .rotaia .tasto, .chiudi"
TAGLIATI = """(sel)=>{const F=document.getElementById('flusso');const ft=F.getBoundingClientRect().top;
  const out=[];const carte=[...F.querySelectorAll('.carta')];
  for(const c of carte){const k=c.getBoundingClientRect();if(k.top<ft-5||k.top>ft+50)continue;
    for(const e of c.querySelectorAll(sel)){if(!e.offsetParent)continue;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;
      let a=e.parentElement,taglio=null;
      while(a&&a!==document.body){const s=getComputedStyle(a);if(/(hidden|clip|auto|scroll)/.test(s.overflow+s.overflowY)){const q=a.getBoundingClientRect();
          // dentro un elenco che scorre (le sale) va bene se si può scorrere fino a vederlo
          if(/(auto|scroll)/.test(s.overflowY)&&a.scrollHeight>a.clientHeight+1){a=a.parentElement;continue}
          if(r.bottom>q.bottom+1||r.top<q.top-1||r.right>q.right+1){taglio=(a.className||a.id||a.tagName)+'';break}}
        a=a.parentElement}
      if(r.bottom>k.bottom+1||r.top<k.top-1)taglio=taglio||'scheda';
      if(taglio)out.push({cosa:(e.className||e.tagName)+'',testo:(e.textContent||'').trim().slice(0,40),taglio:taglio,titolo:(c.querySelector('h2')||{}).textContent})}}
  return out}"""


def giro(pg, nome, base):
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(2200)
    sez = pg.evaluate("()=>[...document.querySelectorAll('#sezioni button')].map(b=>b.textContent.trim())")
    for i in range(len(sez)):
        pg.evaluate("(i)=>document.querySelectorAll('#sezioni button')[i].click()", i); pg.wait_for_timeout(400)
        pg.evaluate("()=>{const t=[...document.querySelectorAll('#tempo button')].find(b=>/^7 giorni$|^Tutte$/.test(b.textContent.trim()));t&&t.click()}")
        pg.wait_for_timeout(400)
        if not pg.evaluate("()=>!!document.querySelector('.voce h4')"):
            continue
        pg.evaluate("()=>document.querySelector('.voce h4').click()"); pg.wait_for_timeout(900)
        for n in range(6):
            VISTE[0] += 1
            for t in pg.evaluate(TAGLIATI, DA_VEDERE):
                DIFETTI.append(f"{nome} · {base.split('/')[-2] or 'bologna'} · {sez[i]} · «{t['titolo']}»: {t['cosa']} «{t['testo']}» tagliato da {t['taglio']}")
            pg.evaluate("()=>{const F=document.getElementById('flusso');F.scrollBy(0,F.clientHeight)}"); pg.wait_for_timeout(450)
        pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
        pg.evaluate("()=>{const s=document.getElementById('schermo');if(s&&!s.hidden){const c=document.getElementById('chiudi');c&&c.click()}}")
        pg.wait_for_timeout(300)


def main():
    from playwright.sync_api import sync_playwright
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
        with sync_playwright() as p:
            b = p.chromium.launch()
            for nome, w, h, mob in MISURE:
                kw = dict(viewport={"width": w, "height": h})
                if mob:
                    kw.update(is_mobile=True, has_touch=True)
                pg = b.new_page(**kw)
                pg.add_init_script("try{sessionStorage.setItem('ach-sugg','1')}catch(e){}")
                for c in ["", "milano/"]:
                    giro(pg, nome, f"http://localhost:{PORTA}/{c}")
                pg.close()
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
    if DIFETTI:
        visti = []
        print(f"prova_nulla_tagliato: FALLITA ({len(DIFETTI)} casi)")
        for d in DIFETTI:
            if d not in visti:
                visti.append(d); print("  -", d)
        sys.exit(1)
    print(f"prova_nulla_tagliato: riuscita ({VISTE[0]} schede in 4 misure, niente tagliato)")
