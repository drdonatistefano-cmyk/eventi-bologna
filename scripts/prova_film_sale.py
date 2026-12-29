"""Prova (6/12/2026, Stefano: «perché per ogni spettacolo in cinema vedo nella scheda solo una sala?» e poi «fai in modo che
le sale stiano tutte nella scheda», «anche per iPhone»): nella sezione Cinema ogni film compare UNA volta per giorno, con
dentro tutte le sale che lo danno.

Controlla, sul telefono (390x844, tocco) e sul PC (1440x900), a Bologna e Milano:
- nell'elenco nessun film è ripetuto nello stesso giorno;
- un film in più sale ha il riquadro «In N cinema» e la scheda grande con «Dove lo danno»: fino a 6 sale tutte nella scheda,
  oltre le prime 5 e «Vedi tutte le N sale», che apre il foglio dal basso con N righe (modello Airbnb scelto da Stefano il 6/12);
- le sale sono tutte: confronto con i dati per sala;
- l'elenco del foglio dal basso scorre senza trascinare la scheda (overscroll-behavior: contain, che vale anche su iPhone) e si chiude col ✕;
- il nome della sala apre il programma di quel cinema;
- la testata conta ancora sale e proiezioni vere."""
import os, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8897
DIFETTI, VISTI = [], []

APRI_CINEMA = """()=>{const b=[...document.querySelectorAll('button')].find(b=>/Cinema/.test(b.textContent)&&b.closest('nav,header,.sezioni'));b&&b.click();
  const t=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='7 giorni');t&&t.click();return !!b}"""
ELENCO = """()=>{const r={doppi:[],gruppi:[]};let g='';const visti={};
  document.querySelectorAll('.elenco-pag > *').forEach(e=>{if(e.matches('h3.giorno'))g=e.textContent;
    if(e.matches('.voce')){const t=e.querySelector('h4').textContent.trim().toLowerCase(),k=g+'|'+t+'|'+((e.querySelector('.vcom')||{}).textContent||'');if(visti[k])r.doppi.push(k);visti[k]=1;
      const v=e.querySelector('.vsale');if(v)r.gruppi.push({i:+e.dataset.i,t:t,n:+v.querySelector('b').textContent.replace(/\\D/g,'')})}});
  r.testa=(document.querySelector('.testa')||{}).textContent||'';return r}"""
def sale_dai_dati(cartella, titolo):
    """Le sale che danno il film secondo cinema.js della città (i dati per sala, prima dell'unione)."""
    import json, re, unicodedata
    n = lambda x: re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFD", x.lower()).encode("ascii", "ignore").decode()).strip()
    s = open(os.path.join(RADICE, cartella, "cinema.js"), encoding="utf-8").read()
    d = json.loads(s[s.index("{"):s.rindex("}") + 1])
    return [c["nome"] for c in d["sale"] if any(n(f["titolo"]) == n(titolo) for f in c.get("film") or [])]
SCHEDA = """()=>{const F=document.getElementById('flusso').getBoundingClientRect().top;const c=[...document.querySelectorAll('#flusso .carta')].find(c=>{const r=c.getBoundingClientRect();return r.top>F-5&&r.top<F+45});
  if(!c)return null;const L=c.querySelector('.saleL');const V=c.querySelector('.vediSale');const st=L?getComputedStyle(L):null;
  return {oggiFinito:!!c.dataset.giorno&&c.dataset.giorno!==c.dataset.primo,n:c._v&&c._v.sale?c._v.sale.length:1,film:c.classList.contains('film'),titolo:c.querySelector('h2').textContent,
    sale:[...c.querySelectorAll('.sala,.salaC')].map(s=>({nome:s.querySelector('.salaN b').textContent,orari:s.querySelectorAll('.salaO span').length,
      dentro:(()=>{const r=s.querySelector('.salaN').getBoundingClientRect(),k=c.getBoundingClientRect();return r.right<=k.right+1&&r.left>=k.left-1})()})),
    vedi:V?+V.textContent.replace(/\\D/g,''):0,
    foglio:(()=>{const f=c.querySelector('.sale');if(!f)return null;const r=f.getBoundingClientRect(),k=c.getBoundingClientRect();return {basso:r.bottom<=k.bottom+1,alto:r.top>=k.top}})(),
    sovrapposto:(()=>{const f=c.querySelector('.sale'),ro=c.querySelector('.rotaia');if(!f||!ro)return false;const a=f.getBoundingClientRect(),b=ro.getBoundingClientRect();return a.right>b.left+2&&a.bottom>b.top&&a.top<b.bottom})()}}"""


def giro(pg, base, nome):
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(2500)
    if not pg.evaluate(APRI_CINEMA): DIFETTI.append(f"{nome}: sezione Cinema non trovata"); return
    pg.wait_for_timeout(900)
    r = pg.evaluate(ELENCO)
    for d in r["doppi"][:5]: DIFETTI.append(f"{nome}: film ripetuto nello stesso giorno nell'elenco: {d}")
    for v in pg.evaluate("()=>[...document.querySelectorAll('.voce .vsale')].map(v=>v.closest('.voce').querySelector('h4').textContent+'|'+v.textContent)"):
        nomi_v = v.split(":", 1)[1].split(" e altri")[0].split(" e un altro")[0].split(" tutte")[0].split(", ")
        if len(set(nomi_v)) < len(nomi_v): DIFETTI.append(f"{nome}: la stessa sala due volte nel riquadro: {v[:120]}")
    if "proiezioni" not in r["testa"]: DIFETTI.append(f"{nome}: testata senza proiezioni: {r['testa'][:80]}")
    if not r["gruppi"]: return
    VISTI.append(nome)
    g = max(r["gruppi"], key=lambda x: x["n"])
    nomi = sale_dai_dati(base.split(str(PORTA) + "/")[1].split("?")[0], g["t"])
    pg.evaluate("(i)=>{const v=document.querySelector('.voce[data-i=\"'+i+'\"]');v.scrollIntoView();v.querySelector('h4').click()}", g["i"])
    pg.wait_for_timeout(1300)
    s = pg.evaluate(SCHEDA)
    if s and s["oggiFinito"]:   # 29/12/2026: finiti gli spettacoli di oggi la scheda parte dal giorno dopo, con le sale di quel giorno
        if s["n"] < 2: return
        g = dict(g, n=s["n"])
    if not s or not s["film"]: DIFETTI.append(f"{nome}: «{g['t']}» in {g['n']} cinema ma la scheda grande non ha il foglio delle sale"); return
    if g["n"] > 6:
        if s["vedi"] != g["n"] or len(s["sale"]) != 5: DIFETTI.append(f"{nome}: «{g['t']}» in {g['n']} cinema: nella scheda {len(s['sale'])} sale e «Vedi tutte» {s['vedi']}")
        pg.evaluate("()=>{const F=document.getElementById('flusso').getBoundingClientRect().top;[...document.querySelectorAll('#flusso .carta')].find(c=>{const r=c.getBoundingClientRect().top;return r>F-5&&r<F+45}).querySelector('.vediSale').click()}")
        pg.wait_for_timeout(700)
        f = pg.evaluate("""()=>{const t=document.querySelector('.tendina.su');if(!t)return null;const L=t.querySelector('.tLista');return {n:L.querySelectorAll('.sala').length,nomi:[...L.querySelectorAll('.salaN b')].map(b=>b.textContent),os:getComputedStyle(L).overscrollBehaviorY,
          dentro:(()=>{const r=t.querySelector('.tFoglio').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1})()}}""")
        if not f: DIFETTI.append(f"{nome}: «Vedi tutte» non apre il foglio delle sale")
        else:
            if f["n"] != g["n"]: DIFETTI.append(f"{nome}: il foglio mostra {f['n']} sale invece di {g['n']}")
            fuori = [x for x in f["nomi"] if x not in nomi]
            if fuori: DIFETTI.append(f"{nome}: nel foglio sale che non danno il film: {fuori}")
            if f["os"] != "contain": DIFETTI.append(f"{nome}: il foglio trascinerebbe la scheda (overscroll {f['os']!r})")
            if not f["dentro"]: DIFETTI.append(f"{nome}: il foglio esce dallo schermo")
            pg.evaluate("()=>document.querySelector('.tendina .tChiudi').click()"); pg.wait_for_timeout(500)
            if pg.evaluate("()=>!!document.querySelector('.tendina')"): DIFETTI.append(f"{nome}: il ✕ non chiude il foglio")
    elif len(s["sale"]) != g["n"]: DIFETTI.append(f"{nome}: «{g['t']}»: il riquadro dice {g['n']} cinema, la scheda ne mostra {len(s['sale'])}")
    fuori = [x["nome"] for x in s["sale"] if x["nome"] not in nomi]
    if fuori: DIFETTI.append(f"{nome}: «{g['t']}»: sale che nei dati non danno il film: {fuori}")
    for x in s["sale"]:
        if not x["dentro"]: DIFETTI.append(f"{nome}: «{g['t']}»: il nome di {x['nome']} esce dalla scheda")
    if not s["foglio"] or not s["foglio"]["basso"] or not s["foglio"]["alto"]: DIFETTI.append(f"{nome}: il riquadro delle sale esce dalla scheda {s['foglio']}")
    if s["sovrapposto"]: DIFETTI.append(f"{nome}: il riquadro delle sale finisce sotto i tasti a destra")
    primo = s["sale"][0]["nome"]
    pg.evaluate("()=>{const F=document.getElementById('flusso').getBoundingClientRect().top;const c=[...document.querySelectorAll('#flusso .carta')].find(c=>{const r=c.getBoundingClientRect().top;return r>F-5&&r<F+45});c.querySelector('.salaN').click()}")
    pg.wait_for_timeout(900)
    testo = pg.evaluate("()=>document.getElementById('vista').innerText")
    if primo not in testo or not pg.evaluate("()=>document.body.classList.contains('inluogo')"): DIFETTI.append(f"{nome}: toccando {primo} non si apre il suo programma")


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
            for disp, kw in [("telefono", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
                                user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")),
                             ("PC", dict(viewport={"width": 1440, "height": 900}))]:
                pg = b.new_page(**kw); err = []
                pg.on("pageerror", lambda e: err.append(str(e)))
                for c in ["?citta=bo", "milano/", "forli-cesena/"]:   # 6/12: a Forlì-Cesena la stessa sala c'era due volte (due fonti); 10/12: «/» apre Tutta Italia, Bologna è /?citta=bo
                    giro(pg, f"http://localhost:{PORTA}/{c}", f"{disp} /{c}")
                for e in err[:3]: DIFETTI.append(f"{disp}: errore nella pagina: {e[:120]}")
                pg.close()
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    try:
        import playwright  # noqa: F401
        main()
    except ImportError:
        t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
        for s in ("function perFilm(", "function apriFoglioSale(", "overscroll-behavior:contain", "perFilm(elenco())"):
            if s not in t: DIFETTI.append(f"scorri/index.html: manca {s}")
    if DIFETTI:
        print("prova_film_sale: FALLITA"); [print("  -", d) for d in DIFETTI]; sys.exit(1)
    print(f"prova_film_sale: riuscita ({len(VISTI)} giri con film in più sale)")
