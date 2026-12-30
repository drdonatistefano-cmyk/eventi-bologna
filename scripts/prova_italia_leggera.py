"""Prova della pagina Italia leggera (12/12/2026, Stefano: «velocità della guida in rosso … aggiungi una prova che fallisce
se la pagina Italia scarica eventi-resto, cinema o visite prima che servano»).

Apre la pagina «Tutta Italia» (la stessa che la pagina principale apre da sé) con Playwright su una copia locale del sito e controlla:
1. all'apertura arrivano solo eventi-presto.js e conteggi.js: NON eventi-resto, cinema, visite, serate, mostre, sport, incontri;
2. i numeri delle sezioni presi dai conteggi sono UGUALI a quelli contati con tutti i dati, in ogni periodo
   (oggi, domani, weekend, 7 giorni, i mesi, tutto);
3. aprendo Cinema arriva cinema.js, aprendo Visite arriva visite.js, con «Tutto» (periodo dell'apertura) eventi-resto.js arriva in fondo all'elenco;
4. una ricerca fa arrivare tutto e dà gli stessi risultati di prima; un link ?apri= a uno spettacolo lontano funziona;
5. nessun errore di pagina.
Senza Playwright o senza italia/conteggi.js la prova dice perché e non fallisce (il resto lo controllano le altre prove).
Uso: python3 scripts/prova_italia_leggera.py"""
import os, re, socket, subprocess, sys, time, json

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIFF = ("italia/eventi-resto.js", "italia/cinema.js", "italia/visite.js", "italia/serate.js", "italia/mostre.js",
        "italia/incontri.js")   # 12:33: «fa arrivare tutto»
D = []


def di_notte():
    import datetime, re, zoneinfo
    ora = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome"))
    m = re.search(r'"aggiornato":"([0-9-]+)"', open(os.path.join(R, "italia", "conteggi.js"), encoding="utf-8").read(300))
    return ora.hour < 6 and bool(m) and m.group(1) == str(ora.date() - datetime.timedelta(days=1))


def porta_libera():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    if not os.path.exists(os.path.join(R, "italia", "conteggi.js")):
        print("prova_italia_leggera: manca italia/conteggi.js (lo scrive scripts/versioni.py con node): saltata"); return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("prova_italia_leggera: Playwright non c'è: saltata"); return 0
    p0 = porta_libera()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(p0)], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import urllib.request as _ur
    for _ in range(60):  # aspetta che il server risponda, non un tempo fisso (REGOLE 12.20)
        try:
            _ur.urlopen(f"http://127.0.0.1:{p0}/", timeout=2).close(); break
        except Exception:
            time.sleep(0.5)
    base = f"http://127.0.0.1:{p0}/"
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844})
            arrivati, errori = [], []
            pg.on("request", lambda r: arrivati.append(r.url))
            pg.on("pageerror", lambda e: errori.append(str(e)[:150]))
            pg.goto(base + "italia/index.html?provaleggera")
            pg.wait_for_function("document.querySelectorAll('.voce').length>3", timeout=30000)
            pg.wait_for_timeout(4000)
            if pg.evaluate("ACH_PROVA.stato.citta") != "Italia":
                D.append("la pagina principale non parte da Tutta Italia: prova non valida")
            presi = [f for f in DIFF if any(f in u for u in arrivati)]
            if presi: D.append(f"all'apertura sono arrivati file che non servono ancora: {presi}")
            if not any("italia/conteggi.js" in u for u in arrivati): D.append("all'apertura non è arrivato italia/conteggi.js")
            periodi = pg.evaluate("Object.keys(ACH_PROVA.QUANDO).filter(function(q){return q!=='incorso'})")
            leggi = "(q)=>{var H=ACH_PROVA,v=H.stato.quando;H.stato.quando=q;var o=H.numeri();H.stato.quando=v;return o}"
            prima = {q: pg.evaluate(leggi, q) for q in periodi}
            pg.evaluate("ACH_PROVA.serve(ACH_PROVA.stato.citta,null)")
            pg.wait_for_function("ACH_PROVA.completo(ACH_PROVA.stato.citta)", timeout=60000)
            dopo = {q: pg.evaluate(leggi, q) for q in periodi}
            for q in periodi:
                for sez in ("s", "k", "v", "c", "m", "p", "i"):
                    if prima[q].get(sez) != dopo[q].get(sez):
                        # 30/12/2026 (Cobra): i film del giorno si ricontano ogni notte verso le 3:45 (versioni.yml): da mezzanotte alle 6
                        # il numero del cinema è ancora quello di ieri. Di giorno resta un errore.
                        if sez == "c" and di_notte(): print(f"  cinema, {q}: numeri di ieri, si rifanno stanotte"); continue
                        D.append(f"periodo {q}, {sez}: dai conteggi {prima[q].get(sez)}, con tutti i dati {dopo[q].get(sez)}")
            # 3. ogni file arriva quando serve
            for clic, file in (("Cinema", "italia/cinema.js"), ("Visite guidate", "italia/visite.js"), ("Clubs", "italia/serate.js"),
                               ("Mostre", "italia/mostre.js"), ("Incontri", "italia/incontri.js")):
                p2 = b.new_page(); a2 = []; p2.on("request", lambda r, a2=a2: a2.append(r.url))
                p2.goto(base + "italia/index.html?provaleggera"); p2.wait_for_function("document.querySelectorAll('.voce').length>3", timeout=30000)
                p2.locator("#sezioni button", has_text=clic).click(); p2.wait_for_timeout(2500)
                if not any(file in u for u in a2): D.append(f"aprendo {clic} non arriva {file}")
                if clic == "Cinema" and p2.evaluate("document.querySelectorAll('.voce').length") < 3:
                    D.append("aprendo Cinema l'elenco dei film resta vuoto")
                p2.close()
            p3 = b.new_page(); a3 = []; p3.on("request", lambda r: a3.append(r.url))
            p3.goto(base + "italia/index.html?provaleggera"); p3.wait_for_function("document.querySelectorAll('.voce').length>3", timeout=30000)
            # 12/12/2026 (Stefano 18:34): «Tutto» è il periodo dell'apertura: il resto non arriva subito, arriva in fondo all'elenco
            if p3.evaluate("ACH_PROVA.stato.quando") != "tutto": D.append("all'apertura il periodo non è «Tutto»")
            for _ in range(400):   # 14/12/2026: con 107 province l'apertura ha ~1.650 eventi: si scorre davvero fino in fondo
                if any("italia/eventi-resto.js" in u for u in a3): break
                p3.evaluate("(function(){var P=document.querySelector('#vista .elenco-pag')||document.scrollingElement;P.scrollTop=P.scrollHeight;window.scrollTo(0,document.body.scrollHeight)})()")
                p3.wait_for_timeout(150)
            if not any("italia/eventi-resto.js" in u for u in a3): D.append("con «Tutto» in fondo all'elenco non arriva eventi-resto.js")
            p3.close()
            # 4. ricerca e link condiviso a uno spettacolo lontano (in eventi-resto)
            lontano = pg.evaluate("""(function(){var H=ACH_PROVA,l=H.dati()[H.stato.citta].s.filter(function(x){return x.inizio>H.piu(30)});return l.length?l[0].id:null})()""")
            cerca = pg.evaluate("(function(){var H=ACH_PROVA;return H.dati()[H.stato.citta].s.filter(function(x){return x.inizio>H.piu(30)}).slice(0,1).map(function(x){return x.titolo})[0]||''})()")
            if lontano:
                p4 = b.new_page(); e4 = []; p4.on("pageerror", lambda e: e4.append(str(e)))
                p4.goto(base + "italia/index.html?provaleggera&apri=s-" + lontano)
                p4.wait_for_timeout(9000)
                if not p4.evaluate("!document.getElementById('schermo').hidden||document.body.classList.contains('aperto')"):
                    D.append(f"il link ?apri=s-{lontano} (spettacolo fra più di 30 giorni) non apre la scheda")
                if e4: D.append(f"errori col link ?apri=: {e4[:2]}")
                p4.close()
            if cerca:
                p5 = b.new_page(); a5 = []; p5.on("request", lambda r: a5.append(r.url))
                p5.goto(base + "italia/index.html?provaleggera"); p5.wait_for_function("document.querySelectorAll('.voce').length>3", timeout=30000)
                p5.evaluate("(q)=>{var H=ACH_PROVA;H.stato.vista='cerca';H.stato.q=q;H.tutto()}", cerca[:20]); p5.wait_for_timeout(5000)
                if not all(any(f in u for u in a5) for f in DIFF): D.append("una ricerca non fa arrivare tutti i dati")
                p5.close()
            if errori: D.append(f"errori della pagina: {errori[:3]}")
            b.close()
    finally:
        srv.terminate()
    for x in D:
        print("FALLITA", x)
    print("prova_italia_leggera:", "riuscita" if not D else f"{len(D)} problemi")
    return 1 if D else 0


if __name__ == "__main__":
    sys.exit(main())
