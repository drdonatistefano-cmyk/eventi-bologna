"""Prova delle pagine del sito nuove (scripts/pagine_scorri.py): python3 scripts/prova_pagine_scorri.py
3/12/2026 07:28, Stefano: «lascia la versione nuova di Events online e togli la vecchia». Controlla:
1. per Bologna e per ogni città la pagina è quella nuova, con la sua città già scelta, la testata per Google (titolo,
   canonical giusto, niente noindex), gli indirizzi dalla radice, l'app (installa.js);
2. la guida di prima non c'è più (eliminata il 3/12 con l'OK di Stefano): nessun guida.html, nessun file che la cerca;
   il pulsante delle città elenca le città accese di dati/citta_attive.json;
3. aperta nel browser: nessun errore, la città giusta, i link che arrivavano alla guida di prima funzionano:
   ?cerca= (pagine dei singoli spettacoli), ?luogo=&modo= («Eventi qui» di Places), ?sv=1 (anteprima Serate speciali);
   il pulsante della città porta alla pagina della città;
4. scorrendo l'elenco in giù spariscono la barra in basso, la riga del logo e le sezioni (restano Quando e Generi, che si
   toccano), scorrendo in su ricompaiono (Stefano 3/12/2026 09:03)."""
import json, os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CITTA = [("Bologna", ""), ("Milano", "milano"), ("Ravenna", "ravenna"), ("Ferrara", "ferrara"), ("Modena", "modena"),
         ("Forlì-Cesena", "forli-cesena"), ("Firenze", "firenze")]
err = []


def statiche():
    import glob
    if glob.glob(os.path.join(RADICE, "guida.html")) + glob.glob(os.path.join(RADICE, "*", "guida.html")):
        err.append("c'è ancora una guida.html (la guida di prima è stata eliminata)")
    attive = json.load(open(os.path.join(RADICE, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]
    sys.path.insert(0, os.path.join(RADICE, "scripts"))
    import citta_cfg as CC
    attese = ["Italia"] + [CC.TUTTE[k][0] for k in attive]   # 10/12/2026: in testa «Tutta Italia» (italia.py)
    for nome, c in CITTA:
        p = os.path.join(RADICE, c, "index.html")
        t = open(p, encoding="utf-8").read()
        dove = c or "Bologna"
        if f'window.ACH_PAGINA={{"citta":"{nome}"}}' not in t:
            err.append(f"{dove}: la pagina non è quella nuova con la sua città")
        url = f"https://achevents.com/{c + '/' if c else ''}"
        if f'<link rel="canonical" href="{url}">' not in t:
            err.append(f"{dove}: canonical diverso da {url}")
        if 'name="robots"' in t:
            err.append(f"{dove}: la pagina nuova non deve avere noindex")
        if '"../' in t:
            err.append(f"{dove}: restano indirizzi relativi ../")
        if "/installa.js" not in t or "<title>" not in t:
            err.append(f"{dove}: mancano titolo o installa.js")
        m = re.search(r"window\.ACH_CITTA=(\[.*?\]);</script>", t)
        if not m or [x[0] for x in json.loads(m.group(1))] != attese:
            err.append(f"{dove}: il pulsante delle città non elenca le città accese ({attese})")
        if "Ach&#39;s Events Guide: concerti, club, teatro, mostre e cinema a " not in t or "nella Città metropolitana" in t and nome not in ("Bologna",):
            err.append(f"{dove}: descrizione per Google sbagliata")


def browser():
    from playwright.sync_api import sync_playwright
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen("http://localhost:8797/", timeout=1).close()
        raise SystemExit("ERRORE: la porta 8797 è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8797"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit("ERRORE: il server locale sulla porta 8797 non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen("http://localhost:8797/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    B = "http://localhost:8797/"
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            for nome, c in CITTA:
                pg = b.new_page(viewport={"width": 390, "height": 844})
                e = []
                pg.on("pageerror", lambda x: e.append(str(x)))
                pg.goto(B + (c + "/" if c else "?citta=bo"))   # 10/12/2026: «/» apre Tutta Italia, Bologna è /?citta=bo
                pg.wait_for_timeout(2500)
                if nome not in pg.inner_text("#cittab"):
                    err.append(f"{nome}: la pagina mostra la città {pg.inner_text('#cittab')!r}")
                if pg.locator(".voce").count() == 0 and pg.locator(".vuoto").count() == 0:
                    err.append(f"{nome}: elenco vuoto senza spiegazione")
                # 10/12/2026: il menu è quello delle province (pastiglia in alto, foglio con «Tutta Italia» e le province accese)
                if nome not in pg.inner_text(".pm1"):
                    err.append(f"{nome}: il menu delle province non dice la città ({pg.inner_text('.pm1')!r})")
                pg.click(".pm1 > :first-child")
                pg.wait_for_timeout(400)
                # 14/12/2026: il menu «assistente» (Chiedi / Mappa): «In tutta Italia» e le regioni contano tutte le province accese
                nb = pg.eval_on_selector_all(".pmF .mvTile button small", "l=>l.map(x=>parseInt(x.textContent))")
                tutta = pg.locator(".pmF .mvG", has_text="In tutta Italia").count()
                if not tutta or sum(nb) != len(json.load(open(os.path.join(RADICE, "dati", "citta_attive.json")))["attive"]):
                    err.append(f"{nome}: il foglio delle province non ha Tutta Italia e tutte le accese ({sum(nb)})")
                if e:
                    err.append(f"{nome}: errori nella pagina: {e[:2]}")
                pg.close()
            # 3/12/2026 09:03: scorrendo in giù spariscono la barra in basso e le prime due righe, restano Quando e Generi
            pg = b.new_page(viewport={"width": 390, "height": 844})
            pg.goto(B + "milano/")
            pg.wait_for_timeout(2500)
            pg.locator("#tempo button", has_text="Tutto").first.click()
            pg.wait_for_timeout(500)
            pg.mouse.move(200, 500)
            for _ in range(6):
                pg.mouse.wheel(0, 400)
                pg.wait_for_timeout(120)
            pg.wait_for_timeout(500)
            giu = pg.evaluate("[document.body.classList.contains('compatto'), document.querySelector('nav.basso').getBoundingClientRect().top >= innerHeight-1, document.getElementById('tempo').getBoundingClientRect().top >= -1, getComputedStyle(document.querySelector('.riga1')).opacity]")
            if giu[:3] != [True, True, True] or giu[3] != "0":
                err.append(f"scorrendo in giù: barre non nascoste come previsto {giu}")
            pg.locator("#filtri button", has_text="Filtri").first.click()
            pg.wait_for_timeout(400)
            if not pg.locator(".filtrif:not([hidden])").count():
                err.append("scorrendo in giù: la striscia dei generi non si può più toccare")
            pg.locator(".filtrif:not([hidden]) .fvedi").click()
            pg.wait_for_timeout(400)
            pg.mouse.move(200, 500)
            for _ in range(4):
                pg.mouse.wheel(0, 400)
                pg.wait_for_timeout(120)
            pg.wait_for_timeout(300)
            pg.mouse.wheel(0, -300)
            pg.wait_for_timeout(500)
            if pg.evaluate("document.body.classList.contains('compatto')"):
                err.append("scorrendo in su: le barre non ricompaiono")
            pg.close()
            # 3/12/2026: i generi hanno i loro colori (un nome uguale nel codice li aveva fatti tutti blu)
            pg = b.new_page(viewport={"width": 390, "height": 844})
            pg.goto(B + "milano/")
            pg.wait_for_timeout(2500)
            pg.locator("#sezioni button", has_text="Spettacoli").first.click()
            pg.locator("#tempo button", has_text="Tutto").first.click()
            pg.wait_for_timeout(600)
            colori = set(pg.evaluate("[...document.querySelectorAll('.voce .cop')].slice(0,40).map(e=>e.getAttribute('style')||'')"))
            if len(colori) < 3:
                err.append(f"le copertine degli spettacoli hanno {len(colori)} colori: i colori dei generi non funzionano")
            pg.close()
            # link in arrivo
            pg = b.new_page(viewport={"width": 390, "height": 844})
            e = []
            pg.on("pageerror", lambda x: e.append(str(x)))
            # 7/12/2026: una parola di uno spettacolo di Milano ancora in corso (prima «Sofonisba», finito il 6/12: la prova cadeva da sola)
            import datetime as _dt
            _t = open(os.path.join(RADICE, "milano", "eventi.js"), encoding="utf-8").read()
            _ev = json.loads(_t[_t.index("{"):_t.rindex("}") + 1])["eventi"]
            _oggi = _dt.date.today().isoformat()
            _par = next((w for e2 in _ev if (e2.get("fino") or e2.get("data", "")) >= _oggi and e2.get("data", "") <= _oggi
                         for w in re.findall(r"[A-Za-zÀ-ÿ]{8,}", e2.get("artista", ""))), "Sofonisba")
            pg.goto(B + "milano/?cerca=" + _par)
            pg.wait_for_timeout(2500)
            if pg.locator("#q").count() == 0 or pg.input_value("#q") != _par or pg.locator(".risultato").count() == 0:
                err.append(f"?cerca={_par}: la ricerca non si apre con il risultato")
            pg.goto(B + "milano/?luogo=Teatro%20Elfo%20Puccini&modo=s")
            pg.wait_for_timeout(2500)
            if "Teatro Elfo Puccini" not in (pg.inner_text(".luogo-pag") if pg.locator(".luogo-pag").count() else ""):
                err.append("?luogo=…&modo=s: non apre la pagina del luogo")
            pg.goto(B + "milano/?luogo=Luogo%20Che%20Non%20Esiste")
            pg.wait_for_timeout(2500)
            if pg.locator("#q").count() == 0:
                err.append("?luogo= di un luogo senza eventi: non cade sulla ricerca")
            pg.goto(B + "modena/?sv=1&n=Bar%20Prova&c=Modena&lat=44.64&lon=10.92")
            pg.wait_for_timeout(2500)
            if "Bar Prova" not in pg.inner_text("body") or pg.locator(".avvisoSV").count() != 1:
                err.append("?sv=1: l'anteprima Serate speciali non compare")
            elif "qui la vostra" not in pg.locator(".voce h4").first.inner_text():
                err.append("?sv=1: la serata d'anteprima non è la prima dell'elenco")
            if e:
                err.append(f"link in arrivo: errori {e[:2]}")
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    statiche()
    if "--senza-browser" not in sys.argv:
        browser()
    for x in err:
        print("ERRORE:", x)
    print("prova_pagine_scorri:", "riuscita" if not err else f"{len(err)} errori")
    sys.exit(1 if err else 0)
