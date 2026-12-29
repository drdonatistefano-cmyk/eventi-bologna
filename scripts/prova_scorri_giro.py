"""Giro completo del prototipo «Scorri» come lo farebbe una persona: tocca tutto e cerca i difetti.
uso: python3 scripts/prova_scorri_giro.py        (serve Playwright; apre un server locale sulla porta 8798)

2/12/2026 22:53, Stefano: «controlla tutti i link del sito, i collegamenti, verifica che tutto funzioni, che non vi siano
bug». Su telefono e su PC, in tutte le 7 città: ogni sezione e ogni periodo, il pannello dei filtri, le viste Luoghi,
Mappa, Cerca, Salvati, la pagina del luogo, lo scorrimento (avanti, salva, agenda, invia, chiudi). Dopo ogni passo:
- nessun errore JavaScript;
- nessuna scritta «undefined», «null», «NaN» o «[object» nella pagina;
- ogni link: interno → il file esiste; esterno → indirizzo http/https; mai vuoto;
- le linguette mostrano un numero e l'elenco ha tante schede quante dice la testata.
Esce con 1 se trova un difetto."""
import os, re, sys, json, subprocess, time

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8798
CITTA = [c for c in ["Bologna", "Milano", "Firenze", "Ferrara", "Ravenna", "Modena", "Forlì-Cesena"] if not os.environ.get("SOLO_CITTA") or c == os.environ["SOLO_CITTA"]]
SEZIONI = ["Clubs", "Spettacoli", "Incontri", "Mostre", "Visite", "Cinema"]
difetti = []


def esiste(href):
    h = href.split("#")[0].split("?")[0]
    if h.startswith("http://localhost"):
        h = re.sub(r"^http://localhost:\d+", "", h)
    p = os.path.normpath(os.path.join(RADICE, h.lstrip("/")))
    return os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html"))


def controlla(pg, dove):
    t = pg.evaluate("document.body.innerText")
    for brutto in ("undefined", "NaN", "[object", "null"):
        m = re.search(r"\b" + re.escape(brutto) + r"\b", t) if brutto[0].isalpha() else (re.search(re.escape(brutto), t))
        if m:
            i = m.start()
            difetti.append(f"{dove}: scritta «{brutto}» nella pagina: …{t[max(0, i - 40):i + 20]!r}")
    for href in pg.evaluate("[...document.querySelectorAll('a')].map(a=>a.href)"):
        if not href:
            difetti.append(f"{dove}: link vuoto")
        elif href.startswith("http://localhost"):
            if not esiste(href):
                difetti.append(f"{dove}: link interno che non porta a niente: {href}")
        elif not re.match(r"(https?:|mailto:|tel:|blob:)", href):
            difetti.append(f"{dove}: link strano: {href[:80]}")


def tutte(pg):
    """3/12/2026: l'elenco si disegna a pezzi mentre si scorre; per contare le schede si scorre fino in fondo"""
    for _ in range(200):
        if not pg.locator("#ancora").count():
            break
        pg.evaluate("(()=>{const a=document.getElementById('ancora');if(a)a.scrollIntoView()})()")
        pg.wait_for_timeout(60)
    # e si torna in cima: scorrendo in giù le sezioni si nascondono (3/12/2026 09:03)
    pg.evaluate("(()=>{const p=document.querySelector('#vista .elenco-pag');if(p)p.scrollTop=0})()")
    pg.wait_for_timeout(350)


def numero(s):
    m = re.search(r"(\d+)", s)
    return int(m.group(1)) if m else None


def giro(b, w, h, nome):
    pg = b.new_page(viewport={"width": w, "height": h}, accept_downloads=True)
    err = []
    pg.on("pageerror", lambda e: err.append(str(e)))
    pg.on("console", lambda m: err.append(m.text) if m.type == "error" and "tile.openstreetmap" not in m.text and "net::" not in m.text else None)
    pg.set_default_timeout(6000)
    pg.add_init_script("try{localStorage.clear()}catch(e){}")
    pg.goto(f"http://localhost:{PORTA}/scorri/index.html?menu=vecchio")   # il giro usa il menu di prima: quello Airbnb lo prova prova_menu_citta.py
    pg.wait_for_timeout(2500)
    clic = lambda sel, **k: (pg.locator(sel, **k).first.click(), pg.wait_for_timeout(450))
    for citta in CITTA:
        clic("#cittab")
        pg.locator("#elencoCitta button", has_text=citta).first.click()
        pg.wait_for_timeout(1500)
        dove = f"{nome} · {citta}"
        if citta not in pg.inner_text("#cittab"):
            difetti.append(f"{dove}: la città non cambia")
        for sez in SEZIONI:
          try:
            clic("#sezioni button", has_text=sez)
            # tutti i periodi
            # 8/12/2026: «Altri mesi ▾» apre e chiude i mesi: si cliccano solo i bottoni che si vedono in quel momento
            n = pg.locator("#tempo button:visible").count()
            for i in range(n):
                if i >= pg.locator("#tempo button:visible").count(): break
                pg.locator("#tempo button:visible").nth(i).click()
                pg.wait_for_timeout(250)
                testa = pg.locator(".testa").first.inner_text() if pg.locator(".testa").count() else ""
                attese = numero(testa) if testa else 0
                if sez == "Cinema" and testa:   # «35 film in 24 sale · 151 proiezioni»: le schede sono le proiezioni
                    attese = numero(next((x for x in testa.split("·") if "proiezion" in x), ""))
                tutte(pg)
                trovate = pg.locator(".voce").count()
                if sez == "Cinema":   # 6/12/2026: un film in più sale è un riquadro solo, «In N cinema»: N proiezioni
                    trovate = pg.evaluate("()=>[...document.querySelectorAll('.voce')].reduce((s,v)=>{const g=v.querySelector('.vsale b');return s+(g?+g.textContent.replace(/\\D/g,''):1)},0)")
                if testa and attese != trovate:
                    difetti.append(f"{dove} · {sez} · {pg.locator('#tempo button:visible').nth(i).inner_text()}: la testata dice {attese}, le schede sono {trovate}")
            controlla(pg, f"{dove} · {sez}")
            # filtri: apri, scegli il primo valore, mostra, azzera
            clic("#filtri button", has_text="Filtri")
            if pg.locator(".filtrif:not([hidden]) .fapri").count():
                pg.locator(".filtrif:not([hidden]) .fapri").first.click()
                pg.wait_for_timeout(200)
                ch = pg.locator(".filtrif:not([hidden]) .fgr.aperto .fchips .chip")
                if ch.count():
                    ch.first.click()
                    pg.wait_for_timeout(300)
            if pg.locator(".filtrif:not([hidden]) .fvedi").count():
                clic(".filtrif:not([hidden]) .fvedi")
            controlla(pg, f"{dove} · {sez} · filtro")
            if pg.locator("#filtri button", has_text="Azzera").count():
                clic("#filtri button", has_text="Azzera")
            pg.locator("#tempo button", has_text=re.compile("^7 giorni" if sez.startswith("Cinema") else "^Tutt")).first.click()   # nel Cinema «Tutto» non c'è più (Stefano 18/12)
            pg.wait_for_timeout(400)
            # scorrimento
            if pg.locator(".voce h4").count():
                clic(".voce h4")
                pg.wait_for_timeout(600)
                controlla(pg, f"{dove} · {sez} · scorri")
                pg.keyboard.press("ArrowDown")
                pg.wait_for_timeout(700)
                car = pg.locator("#schermo .carta").nth(1 if pg.locator("#schermo .carta").count() > 1 else 0)
                car.locator(".salva").click()
                pg.wait_for_timeout(200)
                if "salvato" not in (car.locator(".salva").get_attribute("class") or ""):
                    difetti.append(f"{dove} · {sez}: «Salva» sulla scheda non salva")
                if car.locator(".calendario").count():
                    with pg.expect_download(timeout=5000) as d:
                        car.locator(".calendario").click()
                    if not d.value.suggested_filename.endswith(".ics"):
                        difetti.append(f"{dove} · {sez}: l'agenda non dà un file .ics")
                car.locator(".invia").click()
                pg.wait_for_timeout(200)
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(400)
                if not pg.locator("#schermo").is_hidden():
                    difetti.append(f"{dove} · {sez}: lo scorrimento non si chiude")
            # pagina del luogo dalla prima scheda
            if pg.locator(".voce .vl:not(.vsale)").count():   # «In N cinema» apre la scheda del film, non un luogo
                clic(".voce .vl:not(.vsale)")
                pg.wait_for_timeout(500)
                if not pg.locator(".luogo-pag").count():
                    difetti.append(f"{dove} · {sez}: «programma ›» non apre la pagina del luogo")
                else:
                    controlla(pg, f"{dove} · {sez} · luogo")
                    if pg.locator(".luogo-pag .voce").count() == 0:
                        difetti.append(f"{dove} · {sez}: pagina del luogo vuota")
                    clic("#lscorri")
                    pg.keyboard.press("Escape")
                    pg.wait_for_timeout(300)
                    clic("#lind")
          except Exception as ex:
            difetti.append(f"{dove} · {sez}: passo non riuscito: {' | '.join(str(ex).splitlines()[:3])[:300]}")
            pg.keyboard.press("Escape")
            pg.evaluate("document.querySelectorAll('.foglio').forEach(f=>f.hidden=true)")
        print(f"  {nome} {citta} fatto", flush=True)
        # le altre viste
        for v in ("luoghi", "mappa", "cerca", "salvati", "elenco"):
            clic(f"nav.basso button[data-v='{v}']")
            pg.wait_for_timeout(700 if v == "mappa" else 300)
            if v == "luoghi" and pg.locator("#vista .luogo").count():
                clic("#vista .luogo")
                if not pg.locator(".luogo-pag").count():
                    difetti.append(f"{dove}: in Luoghi il luogo non si apre")
                clic("#lind")
            if v == "mappa":
                for b2 in range(pg.locator("#mseg button").count()):
                    pg.locator("#mseg button").nth(b2).click()
                    pg.wait_for_timeout(250)
                if not pg.locator("#carta").count():
                    difetti.append(f"{dove}: la mappa non c'è")
            if v == "cerca":
                pg.fill("#q", "teatro")
                pg.wait_for_timeout(400)
                if pg.locator(".risultato").count() == 0 and citta in ("Bologna", "Milano"):
                    difetti.append(f"{dove}: la ricerca di «teatro» non trova niente")
                if pg.locator(".risultato").count():
                    clic(".risultato")
            if v == "salvati" and pg.locator(".voce").count() == 0:
                difetti.append(f"{dove}: Salvati vuoto dopo aver salvato")
            controlla(pg, f"{dove} · vista {v}")
    for e in sorted(set(err)):
        difetti.append(f"{nome}: errore JavaScript: {e[:160]}")
    pg.close()


def main():
    global SEZIONI, CITTA
    if "--citta" in sys.argv:   # 3/12/2026: per far girare le città in parallelo: --citta Bologna,Milano
        CITTA = sys.argv[sys.argv.index("--citta") + 1].split(",")
    if "--sezioni" in sys.argv:   # per rifare solo alcune sezioni: --sezioni Cinema,Mostre
        SEZIONI = sys.argv[sys.argv.index("--sezioni") + 1].split(",")
    from playwright.sync_api import sync_playwright
    global PORTA
    if "--porta" in sys.argv:
        PORTA = int(sys.argv[sys.argv.index("--porta") + 1])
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
            formati = [f for f in (("telefono", 390, 844), ("PC", 1440, 900)) if "--solo" not in sys.argv or sys.argv[sys.argv.index("--solo") + 1] == f[0]]
            for nome, w, h in formati:
                t0 = time.time()
                giro(b, w, h, nome)
                print(f"giro {nome}: {time.time() - t0:.0f} s", flush=True)
            b.close()
    finally:
        srv.terminate()
    vis = sorted(set(difetti))
    for d in vis[:80]:
        print("  DIFETTO:", d)
    print("prova_scorri_giro:", "riuscita" if not vis else f"{len(vis)} difetti")
    return 1 if vis else 0


if __name__ == "__main__":
    sys.exit(main())
