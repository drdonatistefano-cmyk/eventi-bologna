"""Prova (6/12/2026): il foglio delle città (Stefano: «il filtro delle città è antiestetico e poco funzionale»).
Sul telefono (390x844), pagina di Bologna:
- le città sono raggruppate per regione (titoli h5) in schede .schedaCitta, quella scelta con il segno di spunta;
- con più di 8 città compare la ricerca e filtra mentre si scrive (simulata con 12 città finte nella pagina);
- una ricerca senza risultati lo dice; Esc e il tocco fuori chiudono il foglio;
- il foglio non esce dallo schermo e l'elenco scorre al suo interno;
- le scritte della barra in basso sono almeno di 12 px e le icone di 26 px (ingrandite il 6/12).
Anche: ogni scheda della pagina generata porta alla pagina della sua città, e pagine_scorri.py scrive la regione."""
import json
import os
import re
import subprocess
import sys
import time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import citta_cfg as CC  # noqa: E402

D = []
t = open(os.path.join(RADICE, "index.html"), encoding="utf-8").read()
m = re.search(r"window\.ACH_CITTA=(\[.*?\]);</script>", t)
el = json.loads(m.group(1)) if m else []
if not el or any(len(x) < 3 or not x[2] for x in el):
    D.append(f"pagine_scorri: le città accese senza regione: {el}")
if len(CC.REGIONE_SIGLA) != 107:
    D.append(f"REGIONE_SIGLA ha {len(CC.REGIONE_SIGLA)} province invece di 107")

FINTE = [["Bologna", "..", "Emilia-Romagna"], ["Parma", "/parma", "Emilia-Romagna"], ["Rimini", "/rimini", "Emilia-Romagna"],
         ["Reggio Emilia", "/reggio-emilia", "Emilia-Romagna"], ["Piacenza", "/piacenza", "Emilia-Romagna"],
         ["Ferrara", "/ferrara", "Emilia-Romagna"], ["Milano", "/milano", "Lombardia"], ["Bergamo", "/bergamo", "Lombardia"],
         ["Firenze", "/firenze", "Toscana"], ["Torino", "/torino", "Piemonte"], ["Modena", "/modena", "Emilia-Romagna"],
         ["Forlì-Cesena", "/forli-cesena", "Emilia-Romagna"]]

from playwright.sync_api import sync_playwright  # noqa: E402

# 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
# invece di provare il sito sbagliato
try:
    import urllib.request as _ur
    _ur.urlopen("http://localhost:8798/", timeout=1).close()
    raise SystemExit("ERRORE: la porta 8798 è già occupata da un altro server (rimasto da un'altra prova?)")
except SystemExit:
    raise
except Exception:
    pass
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8798"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
# (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
import urllib.request as _ur
for _ in range(60):
    if srv.poll() is not None:
        raise SystemExit("ERRORE: il server locale sulla porta 8798 non è partito (porta già occupata da un'altra prova?)")
    try:
        _ur.urlopen("http://localhost:8798/", timeout=2).close()
        break
    except Exception:
        time.sleep(0.5)
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        # 1. pagina vera di Bologna
        pg = b.new_page(viewport={"width": 390, "height": 844})
        err = []
        pg.on("pageerror", lambda x: err.append(str(x)))
        pg.goto("http://localhost:8798/?menu=vecchio")   # 7/12: il foglio di prima resta con ?menu=vecchio
        pg.wait_for_timeout(2500)
        pg.click("#cittab")
        pg.wait_for_timeout(300)
        if pg.is_hidden("#foglio"):
            D.append("il foglio non si apre")
        schede = pg.locator("#elencoCitta .schedaCitta")
        if schede.count() != len(el):
            D.append(f"schede {schede.count()} invece di {len(el)}")
        on = pg.locator("#elencoCitta .schedaCitta.on")
        if on.count() != 1 or "Bologna" not in on.inner_text() or on.locator(".spunta").count() != 1:
            D.append("la città scelta non è segnata (una sola, con la spunta)")
        regioni = list(dict.fromkeys(x[2] for x in el))
        h5 = pg.eval_on_selector_all("#elencoCitta h5", "e=>e.map(x=>x.textContent)")
        if len(regioni) > 1 and h5 != regioni:
            D.append(f"titoli delle regioni {h5} invece di {regioni}")
        hr = pg.eval_on_selector_all("#elencoCitta a.schedaCitta", "e=>e.map(a=>a.getAttribute('href'))")
        if len(hr) != len(el) or any(not (h.endswith("/") or h == "/?citta=bo") for h in hr):   # 10/12/2026: Bologna è /?citta=bo («/» apre Tutta Italia)
            D.append(f"le schede non portano alle pagine delle città: {hr}")
        box = pg.eval_on_selector("#foglio>div", "e=>e.getBoundingClientRect().top")
        if box < 0:
            D.append("il foglio esce dallo schermo in alto")
        if pg.is_visible("#cercaCittaBox") and len(el) <= 8:
            D.append("la ricerca compare anche con poche città")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(200)
        if not pg.is_hidden("#foglio"):
            D.append("Esc non chiude il foglio")
        fs = pg.eval_on_selector("nav.basso button", "e=>parseFloat(getComputedStyle(e).fontSize)")
        ic = pg.eval_on_selector("nav.basso button:not(.on) svg", "e=>e.getBoundingClientRect().width")
        if fs < 12 or ic < 26:
            D.append(f"barra in basso: scritte {fs}px, icone {ic}px (attese almeno 12 e 26)")
        sz = pg.eval_on_selector("#sezioni", "e=>[e.scrollWidth,e.clientWidth,[...e.children].map(b=>Math.round(b.getBoundingClientRect().width))]")
        # 8/12/2026 20:30 (Stefano: «troppo stretti… fai in modo che scorrano, ma ben leggibili»): la fila può scorrere,
        # ogni linguetta però è larga almeno 78 px (prova_menu_citta.py controlla anche lo spazio fra l'una e l'altra)
        if min(sz[2]) < 78:
            D.append(f"linguette delle sezioni troppo strette sul telefono: {sz[2]}")
        if err:
            D.append("errori nella pagina: " + "; ".join(err[:3]))
        # 2. tante città (12 finte): ricerca, gruppi, nessun risultato, scorrimento, tocco fuori
        pg = b.new_page(viewport={"width": 390, "height": 844})
        pg.goto("http://localhost:8798/scorri/?menu=vecchio")
        pg.wait_for_timeout(2500)
        pg.click("#cittab")
        pg.wait_for_timeout(300)
        # nel modello ci sono le 7 città di riserva: le finte si provano col costruttore stesso, rifacendo CITTA
        if pg.evaluate("typeof window.provaCitta") == "function":
            pg.evaluate("window.provaCitta(" + json.dumps(FINTE, ensure_ascii=False) + ")")
            pg.wait_for_timeout(300)
            if not pg.is_visible("#cercaCittaBox"):
                D.append("con 12 città la ricerca non compare")
            pg.fill("#cercaCitta", "reg")
            pg.wait_for_timeout(200)
            nomi = pg.eval_on_selector_all("#elencoCitta .schedaCitta", "e=>e.map(x=>x.textContent.trim())")
            if nomi != ["Reggio Emilia"]:
                D.append(f"ricerca «reg»: {nomi}")
            pg.fill("#cercaCitta", "lombardia")
            pg.wait_for_timeout(200)
            nomi = pg.eval_on_selector_all("#elencoCitta .schedaCitta", "e=>e.map(x=>x.textContent.trim())")
            if nomi != ["Milano", "Bergamo"]:
                D.append(f"ricerca per regione «lombardia»: {nomi}")
            pg.fill("#cercaCitta", "zzz")
            pg.wait_for_timeout(200)
            if "Nessuna città" not in pg.inner_text("#elencoCitta"):
                D.append("ricerca senza risultati: manca l'avviso")
            pg.fill("#cercaCitta", "")
            pg.wait_for_timeout(200)
            alto = pg.eval_on_selector("#foglio>div", "e=>e.getBoundingClientRect().height")
            if alto > 844 * 0.83:
                D.append(f"il foglio con 12 città è alto {alto}px (oltre l'82% dello schermo)")
            pg.mouse.click(195, 20)
            pg.wait_for_timeout(200)
            if not pg.is_hidden("#foglio"):
                D.append("il tocco fuori non chiude il foglio")
        else:
            D.append("manca window.provaCitta nel modello (serve alla prova con tante città)")
        b.close()
finally:
    srv.terminate()
if D:
    print("prova_foglio_citta: FALLITA")
    [print("  -", d) for d in D]
    sys.exit(1)
print("prova_foglio_citta: riuscita")
