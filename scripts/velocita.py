"""Controllo velocita' delle tre guide (13/11/2026).

Apre le pagine vere dei tre siti in un browser senza schermo e misura quello
che vede una persona, da quattro punti di vista:

  prima visita 4G   telefono, rete 4G, processore 4 volte piu' lento di un
                    iPhone: la persona che arriva da Google per la prima volta
  prima visita 3G   lo stesso con rete lenta (campagna, treno)
  ritorno           telefono 4G, seconda visita: quello che c'e' nel telefono
                    deve bastare
  pc                computer con rete veloce
  uso               telefono, processore lento: quanto rispondono i tocchi
                    (filtri, ricerca, aprire una scheda, scorrere, mappa)

Per ogni pagina: primo disegno, contenuto visibile (le schede), foto visibili,
dati arrivati, KB scaricati, blocco totale (TBT) e blocco piu' lungo. Le prove
di apertura si ripetono e si tiene la mediana, perche' una sola misura balla.

Uso:  python3 scripts/velocita.py [uscita.json] [guide]   es. guide = places,events
      VEL_BASE_PLACES=http://localhost:8790/ ... per provare su una copia locale
      VEL_GIRI=3  quante volte ripetere le aperture (predefinito 3)
"""
import json
import os
import re
import statistics
import sys
import time

from playwright.sync_api import sync_playwright

GIRI = int(os.environ.get("VEL_GIRI", "3"))

INIT = """window.__LT=[];window.__EV=[];window.__LCP=0;
new PerformanceObserver(l=>{for(const e of l.getEntries())__LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:true});
new PerformanceObserver(l=>{for(const e of l.getEntries())__LCP=Math.round(e.startTime)}).observe({type:'largest-contentful-paint',buffered:true});
try{new PerformanceObserver(l=>{for(const e of l.getEntries())if(e.interactionId)__EV.push([e.name,Math.round(e.duration)])}).observe({type:'event',buffered:true,durationThreshold:16});}catch(e){}"""

RETI = {
    "4G": dict(latency=150, downloadThroughput=int(4e6 / 8), uploadThroughput=int(1.5e6 / 8)),
    "3G": dict(latency=300, downloadThroughput=int(1.6e6 / 8), uploadThroughput=int(0.75e6 / 8)),
    "fibra": dict(latency=20, downloadThroughput=int(50e6 / 8), uploadThroughput=int(10e6 / 8)),
}

FOTO3 = "[...document.querySelectorAll('{sel}')].slice(0,8).filter(i=>i.complete&&i.naturalWidth>0).length>=3"

GUIDE = {
    # 9/12/2026 (coordinamento, Stefano «correggi, fai in modo che non si verifichino più»): dal 3/12 la pagina principale di
    # Places e di Dinners è la guida nuova (Scorri): le condizioni di prima (#grid, filtri.html, button.card) non arrivavano
    # mai e la velocità restava grigia. Elenco = #vista .voce; la mappa è la vista Mappa (Leaflet in #carta).
    "places": {
        "nome": "Places", "base": "https://achplaces.com/",
        "pagine": {
            "guida": {"url": "", "contenuto": "document.querySelectorAll('#vista .voce').length>5",
                      "foto": FOTO3.format(sel="#vista .voce img"), "dati": r"/datis\.[0-9a-f]+\.json"},
            # la mappa si apre dalla guida (pulsante «Mappa» in basso): il tempo conta anche l'arrivo della guida
            "mappa": {"url": "", "prima": "#vista .voce", "tocca": 'nav.basso button[data-v="mappa"]',
                      "contenuto": "document.querySelectorAll('#carta .leaflet-marker-icon, #carta .leaflet-interactive').length>3",
                      "foto": None, "dati": r"/coord\.json"},
        },
    },
    "dinners": {
        "nome": "Dinners", "base": "https://achdinners.com/",
        "pagine": {
            "guida": {"url": "", "contenuto": "document.querySelectorAll('#vista .voce').length>5",
                      "foto": None, "dati": r"/ix1\.[0-9a-f]+\.json"},
        },
    },
    "events": {
        "nome": "Events", "base": "https://achevents.com/",
        "pagine": {
            # 3/12/2026: la pagina è quella nuova (schede .voce), i dati arrivano da eventi.js e dagli altri file della città
            "guida": {"url": "index.html", "contenuto": "document.querySelectorAll('.voce').length>3",
                      "foto": None, "dati": r"/eventi\.js"},
        },
    },    # 23/11/2026 (Stefano: «velocizza tutti i siti»): anche Ach's Dishes, i dati leggeri sono dentro la pagina
    "dishes": {
        "nome": "Dishes", "base": "https://achdishes.com/",
        "pagine": {
            # 9/12/2026: la pagina principale è la guida nuova (.voce, pulsanti in basso); le schede article.card della guida
            # di prima ci sono ancora ma nascoste: contavano il contenuto prima che si vedesse
            "guida": {"url": "", "contenuto": "[...document.querySelectorAll('.voce')].filter(e=>e.offsetParent).length>5",
                      "foto": None, "dati": None},
        },
    },
}


def contesto(b, telefono=True):
    return b.new_context(
        viewport={"width": 390, "height": 844} if telefono else {"width": 1366, "height": 900},
        device_scale_factor=3 if telefono else 1, is_mobile=telefono, has_touch=telefono,
        geolocation={"latitude": 44.4949, "longitude": 11.3426}, permissions=["geolocation"],
        locale="it-IT")


# 30/12/2026 (Cobra; Stefano 29/12 «dai un'occhiata a tutte le velocità»): le macchine di GitHub vanno a velocità diverse, e il blocco di
# tutte le guide saliva e scendeva insieme (Dinners, mai toccata: 163 il 29/12, 263 il 30/12), con i colori che ballavano. Ora prima di ogni
# guida si fa un conto sempre uguale e si rallenta il browser quanto serve perché ogni giorno il telefono finto vada alla stessa velocità.
CONTO = """()=>{const t=performance.now();let a=[];for(let i=0;i<60000;i++)a.push({id:'comune-'+i%900+'--'+i,n:(i*7919)%60000});
 a=a.filter(x=>x.id.length>3).sort((x,y)=>x.n-y.n);const m={};for(const x of a)m[x.id]=x;return performance.now()-t}"""
CONTO_MS = float(os.environ.get("VEL_CONTO", "20"))   # ms del conto sulla macchina di riferimento (30/12: 17-20 ms, Dinners 143-146); 0 = senza taratura
TARA = {"conto": None, "per": 1.0}


def tara(b):
    c = b.new_context(); pg = c.new_page(); pg.goto("about:blank")
    TARA["conto"] = round(min(pg.evaluate(CONTO) for _ in range(12)), 1); c.close()
    # radice quadrata: il blocco conta solo ciò che passa i 50 ms e scende più in fretta del rallentamento; in proporzione piena una macchina
    # da 26 ms dava 74 a Dinners contro 143-146 di quelle da 17-20 (30/12): correggeva troppo e nascondeva
    TARA["per"] = min(1.5, max(0.65, (CONTO_MS / TARA["conto"]) ** .5)) if CONTO_MS else 1.0
    print(f"  macchina: conto {TARA['conto']} ms, rallentamento {4 * TARA['per']:.1f} volte")


def prepara(c, pg, rete, cpu):
    s = c.new_cdp_session(pg)
    s.send("Emulation.setCPUThrottlingRate", {"rate": max(1, cpu * TARA["per"])})
    s.send("Network.enable")
    if rete:
        s.send("Network.emulateNetworkConditions", {"offline": False, **RETI[rete]})
    return s


def apri(pg, s, url, p, timeout=90000):
    """Una apertura: tempi in millisecondi dall'inizio della navigazione."""
    st = {"kb": 0, "dati": None, "t0": None, "url": {}}

    def chiesto(e):
        st["url"][e["requestId"]] = e["request"]["url"]
        if st["t0"] is None:
            st["t0"] = e["timestamp"]

    def finito(e):
        st["kb"] += e.get("encodedDataLength", 0)
        u = st["url"].get(e["requestId"], "")
        if st["dati"] is None and p["dati"] and re.search(p["dati"], u) and st["t0"] is not None:
            st["dati"] = round((e["timestamp"] - st["t0"]) * 1000)

    s.on("Network.requestWillBeSent", chiesto)
    s.on("Network.loadingFinished", finito)
    t0 = time.time()
    pg.goto(url, wait_until="commit")
    if p.get("tocca"):   # 9/12/2026: una vista che si apre da un pulsante (la Mappa delle guide nuove)
        pg.wait_for_selector(p["prima"], timeout=timeout)
        pg.click(p["tocca"], timeout=timeout)   # click: vale anche per la misura da computer, che non ha il tocco
    visibile = None
    if p.get("visibile"):
        pg.wait_for_function(p["visibile"], polling=20, timeout=timeout)
        visibile = round((time.time() - t0) * 1000)
    pg.wait_for_function(p["contenuto"], timeout=timeout)
    contenuto = round((time.time() - t0) * 1000)
    foto = None
    if p["foto"]:
        try:
            pg.wait_for_function(p["foto"], timeout=30000)
            foto = round((time.time() - t0) * 1000)
        except Exception:
            foto = None
    pg.wait_for_timeout(3000)
    r = pg.evaluate("({fcp:Math.round((performance.getEntriesByName('first-contentful-paint')[0]||{}).startTime||0),lcp:__LCP,lt:__LT.slice()})")
    lt = [d for _, d in r["lt"]]
    s.remove_listener("Network.requestWillBeSent", chiesto)
    s.remove_listener("Network.loadingFinished", finito)
    return {"primo_disegno": r["fcp"], "visibile": visibile if visibile is not None else contenuto, "contenuto": contenuto, "foto": foto, "dati": st["dati"],
            "kb": round(st["kb"] / 1024), "tbt": sum(max(0, d - 50) for d in lt), "blocco_max": max(lt, default=0)}


def mediana(prove):
    out = {}
    for k in prove[0]:
        v = [p[k] for p in prove if p[k] is not None]
        out[k] = round(statistics.median(v)) if v else None
    out["giri"] = len(prove)
    return out


def apertura(b, g, nome_p, p, rete, cpu, telefono=True, ritorno=False, giri=GIRI):
    prove = []
    for _ in range(giri):
        c = contesto(b, telefono)
        pg = c.new_page()
        pg.add_init_script(INIT)
        s = prepara(c, pg, rete, cpu)
        url = g["base"] + p["url"]
        try:
            if ritorno:
                apri(pg, s, url, p)
                pg.goto("about:blank")
            prove.append(apri(pg, s, url, p))
        except Exception as e:
            print(f"  {g['nome']} {nome_p}: apertura non riuscita ({str(e)[:80]})")
            # 4/12/2026 (Cobra): i giri del 4/12 sono stati annullati a 40 minuti (6 tentativi da 90 s per pagina, su
            # tutte le guide) senza dire che cosa arrivava. Ora: che cosa ha ricevuto il browser (es. una pagina di
            # controllo di Cloudflare) e niente altri tentativi su questa pagina.
            try:
                print(f"    ricevuto: titolo «{pg.title()[:80]}» · testo «"
                      + pg.evaluate("(document.body&&document.body.innerText||'').replace(/\\s+/g,' ').slice(0,160)") + "»")
            except Exception:
                pass
            c.close()
            break
        c.close()
    return mediana(prove) if prove else {"errore": "la pagina non si e' aperta"}


def misura(pg, nome, fn, res):
    pg.evaluate("__LT.length=0;__EV.length=0")
    try:
        fn()
    except Exception as e:
        res[nome] = {"errore": str(e)[:80]}
        return
    pg.wait_for_timeout(900)
    ev = pg.evaluate("__EV.slice()")
    lt = pg.evaluate("__LT.slice()")
    res[nome] = {"risposta": max([d for _, d in ev], default=0), "blocco_max": max([d for _, d in lt], default=0)}


def tocchi_guida_nuova(pg, parola):
    """9/12/2026: le guide nuove (Places, Dinners): scorrere l'elenco, aprire una scheda, cercare, aprire la mappa."""
    r = {}
    misura(pg, "scorri", lambda: [(pg.mouse.wheel(0, 1500), pg.wait_for_timeout(200)) for _ in range(8)], r)
    pg.mouse.wheel(0, -20000)
    pg.wait_for_timeout(500)
    misura(pg, "apri scheda", lambda: pg.locator(".voce:visible").nth(2).tap(), r)
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(500)
    cerca = pg.locator('button[data-v="cerca"]:visible').first   # 29/12: su Places la ricerca sta in alto (#cercab), non più nella barra
    misura(pg, f"cerca «{parola}»", lambda: (cerca.tap(), pg.wait_for_timeout(200), pg.keyboard.type(parola, delay=80)), r)
    if pg.locator('nav.basso button[data-v="mappa"]').count():   # Dishes non ha la mappa
        misura(pg, "apri la mappa", lambda: pg.locator('nav.basso button[data-v="mappa"]').tap(), r)
    return r


def tocchi_places_guida(pg):
    return tocchi_guida_nuova(pg, "torre")


def tocchi_places_mappa(pg):
    r = {}
    misura(pg, "zoom (doppio tocco)", lambda: pg.mouse.dblclick(195, 420), r)   # 9/12: la mappa nuova non ha i tasti +/-
    misura(pg, "trascina", lambda: (pg.mouse.move(200, 400), pg.mouse.down(),
                                    [pg.mouse.move(200 + i * 8, 400 + i * 5) for i in range(20)], pg.mouse.up()), r)
    misura(pg, "torna all'elenco", lambda: pg.tap('nav.basso button[data-v="elenco"]'), r)
    return r


def tocchi_dinners(pg):
    return tocchi_guida_nuova(pg, "osteria")


def tocchi_events(pg):
    """3/12/2026: la pagina nuova di Events (la guida di prima è stata eliminata): due sezioni, «Oggi» e «Tutto», il foglio
    dei filtri, la ricerca, lo scorrimento dell'elenco, una pagina del luogo, lo scorrimento a tutto schermo."""
    r = {}
    for nome in ("Mostre", "Spettacoli"):
        bt = pg.locator("#sezioni button", has_text=nome)
        if bt.count():
            misura(pg, f"scheda «{nome}»", lambda bt=bt: bt.first.tap(), r)
    oggi = pg.locator("#tempo button", has_text="Oggi").first
    tutto = pg.locator("#tempo button", has_text="Tutto").first
    if oggi.count() and tutto.count():
        misura(pg, "filtro «Oggi»", lambda: oggi.tap(), r)
        misura(pg, "togli «Oggi»", lambda: tutto.tap(), r)
    f = pg.locator("#filtri button", has_text="Filtri").first
    if f.count():
        misura(pg, "apri i filtri", lambda: f.tap(), r)
        pg.mouse.click(5, 5)
        pg.wait_for_timeout(300)
    misura(pg, "scorri", lambda: [(pg.mouse.wheel(0, 1500), pg.wait_for_timeout(200)) for _ in range(8)], r)
    pg.mouse.wheel(0, -20000)
    pg.wait_for_timeout(500)
    misura(pg, "apri luogo", lambda: pg.locator(".voce .vl").nth(1).tap(), r)
    if pg.locator("#lind").count():
        pg.locator("#lind").tap()
        pg.wait_for_timeout(400)
    cerca = pg.locator("nav.basso button[data-v='cerca']")
    if cerca.count():
        misura(pg, "cerca «jazz»", lambda: (cerca.tap(), pg.wait_for_timeout(200), pg.keyboard.type("jazz", delay=80)), r)
        pg.locator("nav.basso button[data-v='elenco']").tap()
        pg.wait_for_timeout(400)
    if pg.locator(".voce h4").count():
        misura(pg, "apri lo scorrimento", lambda: pg.locator(".voce h4").first.tap(), r)
    return r


def tocchi_dishes(pg):
    """9/12/2026: Dishes ha la guida nuova come pagina principale (come Places e Dinners)."""
    return tocchi_guida_nuova(pg, "ragù")


TOCCHI = {("places", "guida"): tocchi_places_guida, ("places", "mappa"): tocchi_places_mappa,
          ("dinners", "guida"): tocchi_dinners, ("events", "guida"): tocchi_events,
          ("dishes", "guida"): tocchi_dishes}


def uso(b, chiave, g, nome_p, p):
    c = contesto(b)
    pg = c.new_page()
    pg.add_init_script(INIT)
    prepara(c, pg, None, 4)
    try:
        pg.goto(g["base"] + p["url"])
        if p.get("tocca"):
            pg.wait_for_selector(p["prima"], timeout=90000)
            pg.click(p["tocca"], timeout=90000)
        pg.wait_for_function(p["contenuto"], timeout=90000)
        pg.wait_for_timeout(4000)
        r = TOCCHI[(chiave, nome_p)](pg)
    except Exception as e:
        r = {"errore": str(e)[:100]}
    c.close()
    return r


def giudizio(v):
    """verde / giallo / rosso, con le soglie di Google per i siti veloci."""
    out = {}
    a = v.get("prima visita 4G", {})
    vis = a.get("visibile", a.get("contenuto"))
    if vis is not None:
        out["contenuto"] = "verde" if vis <= 1500 else "giallo" if vis <= 3000 else "rosso"
    if a.get("tbt") is not None:
        out["blocco"] = "verde" if a["tbt"] <= 200 else "giallo" if a["tbt"] <= 600 else "rosso"
    tocchi = [x.get("risposta", 0) for x in v.get("uso", {}).values() if isinstance(x, dict) and "risposta" in x]
    if tocchi:
        m = max(tocchi)
        out["tocchi"] = "verde" if m <= 200 else "giallo" if m <= 500 else "rosso"
    # 18/11/2026: un tocco che non si è potuto provare non è un tocco veloce (REGOLE 8 bis, lezione 6):
    # almeno giallo, e il nome dice quali mancano. Prima ricerca e scheda di Places scadevano e il giudizio era verde.
    mancati = [k for k, x in v.get("uso", {}).items() if isinstance(x, dict) and "errore" in x]
    if mancati:
        out["tocchi"] = "rosso" if out.get("tocchi") == "rosso" else "giallo"
        out["tocchi_non_misurati"] = ", ".join(mancati)
    ordine = {"verde": 0, "giallo": 1, "rosso": 2}
    out["insieme"] = max((x for x in out.values() if x in ordine), key=lambda x: ordine[x]) if out else "grigio"
    return out


def main():
    uscita = sys.argv[1] if len(sys.argv) > 1 else "velocita.json"
    scelte = sys.argv[2].split(",") if len(sys.argv) > 2 else list(GUIDE)
    try:
        R = json.load(open(uscita))
    except Exception:
        R = {"guide": {}}
    # 9/12/2026 (coordinamento): Bot Fight Mode di Cloudflare (acceso sui quattro domini, Stefano 5/12) ferma il browser di GitHub
    # sui siti veri («Just a moment…»): la misura era ferma e la Verifica la mostrava grigia. Con VEL_COPIE si misurano le copie
    # scaricate da scripts/copie_siti.sh (stesso contenuto pubblicato), servite compresse come GitHub Pages (servi_copie.py).
    serviti = {}
    if os.environ.get("VEL_COPIE"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from servi_copie import servi, copie
        serviti = {k: servi(d) for k, d in copie(os.environ["VEL_COPIE"]).items()}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for chiave in scelte:
            g = GUIDE[chiave]
            vero = g["base"]
            g["base"] = serviti[chiave][1] if chiave in serviti else os.environ.get("VEL_BASE_" + chiave.upper(), g["base"])
            out = {"nome": g["nome"], "sito": vero, "pagine": {}}
            if chiave in serviti:
                out["misurata_su"] = "copia del sito pubblicato servita come GitHub Pages (Cloudflare Bot Fight Mode ferma il browser di GitHub)"
            tara(b); out["macchina"] = dict(TARA)
            for nome_p, p in g["pagine"].items():
                print(f"{g['nome']} · {nome_p}")
                v = {"prima visita 4G": apertura(b, g, nome_p, p, "4G", 4)}
                if "errore" in v["prima visita 4G"]:   # 4/12/2026: se non si apre, le altre prove della pagina si saltano
                    print("  le altre prove di questa pagina si saltano: la pagina non si apre")
                else:
                    v.update({
                        "prima visita 3G": apertura(b, g, nome_p, p, "3G", 4, giri=1),
                        "ritorno": apertura(b, g, nome_p, p, "4G", 4, ritorno=True, giri=1),
                        "pc": apertura(b, g, nome_p, p, "fibra", 1, telefono=False, giri=1),
                        "uso": uso(b, chiave, g, nome_p, p),
                    })
                v["giudizio"] = giudizio(v)
                out["pagine"][nome_p] = v
                print("  ", json.dumps(v["prima visita 4G"]), v["giudizio"])
            out["aggiornato"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            R["guide"][chiave] = out
        b.close()
    R["aggiornato"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(R, open(uscita, "w"), ensure_ascii=False, indent=1)

    # storico: una riga per guida, pagina e giorno (si tiene un anno)
    sto = os.path.join(os.path.dirname(os.path.abspath(uscita)) or ".", "velocita_storico.csv")
    TESTA = "data,guida,pagina,contenuto_4g,foto_4g,tbt_4g,kb_4g,contenuto_3g,ritorno,pc,tocco_max,giudizio"
    # 24/11/2026: la testata si rimette sempre (era andata persa) e lo storico tiene un anno per DATA, non per numero
    # di righe: con Dishes le righe al giorno sono 5 e «3*366 righe» teneva solo sette mesi.
    righe = [TESTA] + [r for r in (open(sto).read().splitlines() if os.path.exists(sto) else []) if r[:1].isdigit()]
    oggi = time.strftime("%Y-%m-%d", time.gmtime())
    for chiave in scelte:
        for nome_p, v in R["guide"][chiave]["pagine"].items():
            # 4/12/2026: una pagina che non si apre ha solo «prima visita 4G» (le altre prove si saltano)
            a, t = v["prima visita 4G"], [x.get("risposta", 0) for x in v.get("uso", {}).values() if isinstance(x, dict)]
            righe = [r for r in righe if not r.startswith(f"{oggi},{chiave},{nome_p},")]
            val = [a.get("contenuto"), a.get("foto"), a.get("tbt"), a.get("kb"), v.get("prima visita 3G", {}).get("contenuto"),
                   v.get("ritorno", {}).get("contenuto"), v.get("pc", {}).get("contenuto"), max(t, default=None), v["giudizio"].get("insieme")]
            righe.append(",".join([oggi, chiave, nome_p] + ["" if x is None else str(x) for x in val]))
    limite = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 366 * 86400))
    testa, corpo = righe[0], sorted(r for r in righe[1:] if r[:10] >= limite)
    open(sto, "w").write("\n".join([testa] + corpo) + "\n")
    print("salvato", uscita, "e", sto)


if __name__ == "__main__":
    main()
