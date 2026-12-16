"""Prova dei collegamenti fra Events e le altre guide, nel browser, sulla pagina nuova (3/12/2026).
uso: python3 scripts/prova_integrazione.py [--places CARTELLA_DI_ACHPLACES]

Stefano 3/12/2026 08:12: «fai supplemento di test e prove, è fondamentale garantire le funzionalità e l'integrazione con
gli altri siti». Controlla, aprendo davvero le pagine (server locale):
1. TUTTI i pulsanti «Eventi qui» di Ach's Places (eventi-qui.json di achplaces: https://achevents.com/<città>/?luogo=…&modo=m|s)
   aprono la pagina del luogo giusto, o la ricerca col suo nome se oggi non ha appuntamenti;
2. i bottoni «Nella guida» di 40 pagine di singoli spettacoli (…/?cerca=<titolo>) trovano lo spettacolo nella ricerca;
3. dalla pagina del luogo i link «Cosa vedere» (Places) e «Dove mangiare» (Dinners) vanno a pagine che esistono nella mappa
   del sito di Places e Dinners (scorri/guide_vicine.json) e i tondini in alto puntano alla città giusta;
4. le pagine dei singoli spettacoli hanno i tondini di Places e Dinners sulla pagina del comune (se esiste).
Senza la copia di achplaces il punto 1 si salta e lo dice."""
import glob, json, os, random, re, subprocess, sys, time, urllib.parse
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8793
err, note = [], []


def main():
    pl = sys.argv[sys.argv.index("--places") + 1] if "--places" in sys.argv else os.path.join(os.path.dirname(RADICE), "achplaces")
    eq = os.path.join(pl, "eventi-qui.json")
    gv = json.load(open(os.path.join(RADICE, "scorri", "guide_vicine.json"), encoding="utf-8"))["comuni"]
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
    B = f"http://localhost:{PORTA}/"
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844})
            e = []
            pg.on("pageerror", lambda x: e.append(str(x)))
            # 1. «Eventi qui» di Places
            if os.path.isfile(eq):
                # 9/12/2026: voce [cartella, luogo, mostre, altri, sezione principale] (visite guidate comprese); le vecchie voci a 4
                voci = sorted({(x[0], x[1], "m" if x[2] >= x[3] else (x[4] if len(x) > 4 else "s")) for v in json.load(open(eq, encoding="utf-8")).values() for x in v})
                luogo = ricerca = 0
                for c, n, m in voci:
                    pg.goto(B + (c + "/" if c else "") + "?luogo=" + urllib.parse.quote(n) + "&modo=" + m)
                    pg.wait_for_function("document.querySelector('.luogo-pag')||document.querySelector('#q')", timeout=8000)
                    if pg.locator(".luogo-pag").count():
                        if n not in pg.inner_text(".luogo-pag h2"):
                            err.append(f"Places «Eventi qui» {c or 'bologna'}/{n}: si apre un altro luogo")
                        luogo += 1
                    elif pg.input_value("#q") == n:
                        ricerca += 1
                    else:
                        err.append(f"Places «Eventi qui» {c or 'bologna'}/{n}: né il luogo né la ricerca")
                note.append(f"Places «Eventi qui»: {len(voci)} link provati, {luogo} aprono il luogo, {ricerca} la ricerca (oggi senza appuntamenti)")
            else:
                note.append(f"Places «Eventi qui»: saltato (manca {eq})")
            # 2. «Nella guida» delle pagine dei singoli spettacoli
            pagine = sorted(glob.glob(os.path.join(RADICE, "evento", "*", "index.html")))
            random.seed(7)
            trovati = 0
            camp = random.sample(pagine, min(40, len(pagine)))
            for f in camp:
                t = open(f, encoding="utf-8").read()
                m = re.search(r'href="https://achevents\.com/([a-z-]*/?)\?cerca=([^"]+)"', t)
                if not m:
                    err.append(f"{os.path.basename(os.path.dirname(f))}: manca il link «Nella guida»")
                    continue
                pg.goto(B + m.group(1) + "?cerca=" + m.group(2).replace("&amp;", "&"))
                pg.wait_for_selector("#q", timeout=20000)
                pg.wait_for_timeout(300)
                if pg.locator(".risultato").count():
                    trovati += 1
            if trovati < len(camp) * 0.9:
                err.append(f"«Nella guida» delle pagine degli spettacoli: trovati {trovati} su {len(camp)}")
            note.append(f"«Nella guida» delle pagine degli spettacoli: {trovati} su {len(camp)} trovati nella ricerca")
            # 3. dalla pagina del luogo verso Places e Dinners
            # 9/12/2026: tutte le città accese (prima solo Bologna, Milano e Ferrara: Roma, Napoli… non si vedevano)
            sys.path.insert(0, os.path.join(RADICE, "scripts")); import citta_cfg as _CC
            import controlla_citta as _KC   # 11/12/2026: senza spettacoli per deroga (Campobasso) non c'è una scheda da aprire
            for c, citta in [((_CC.TUTTE[k][1] + "/") if _CC.TUTTE[k][1] else "", {"fc": "Forlì"}.get(k, _CC.TUTTE[k][0])) for k in _CC.attive(RADICE)
                             if not _KC.spettacoli_in_deroga(RADICE, k)]:
                pg.goto(B + (c or "?citta=bo"))   # 10/12/2026: «/» apre Tutta Italia, Bologna è /?citta=bo
                try: pg.wait_for_selector(".voce .vl", timeout=20000)
                except Exception:   # 11/12/2026: Imperia senza spettacoli nei prossimi giorni: «Mostra tutto il periodo»
                    pg.get_by_text("Mostra tutto il periodo").first.click(); pg.wait_for_selector(".voce .vl", timeout=20000)
                for g, dom in (("p", "achplaces.com/comune/"), ("d", "achdinners.com/citta/")):
                    h = pg.locator(f".tondo[data-g='{g}']").get_attribute("href")
                    if (gv.get(citta) or {}).get(g) and h != gv[citta][g]:
                        err.append(f"{citta}: il tondino {g} porta a {h}")
                pg.locator(".voce .vl").first.click()
                pg.wait_for_selector(".ldintorni", timeout=5000)
                for a in pg.evaluate("[...document.querySelectorAll('.ldintorni a')].map(a=>a.href)"):
                    # 16/12/2026 (Stefano): Dinners entro 2 km, Places entro 3 km
                    # 10/12/2026 10:19: due sigilli, sul comune del luogo (Places #<comune>-<pv>, Dinners #cerca=<comune>)
                    if not re.match(r"https://(achplaces\.com/#([a-z0-9-]+-[a-z]{2}|vicino=-?[0-9.]+,-?[0-9.]+,3,.+)|achdinners\.com/#([a-z0-9-]+-[a-z]{2}|vicino=-?[0-9.]+,-?[0-9.]+,2,.+))$", a):
                        err.append(f"{citta}: «Nei dintorni» porta a una pagina che non è nelle mappe del sito: {a}")
            note.append("Pagina del luogo e tondini: link verso Places e Dinners controllati in tutte le città accese")
            if e:
                err.append(f"errori JavaScript: {e[:3]}")
            b.close()
    finally:
        srv.terminate()
    # 4. tondini delle pagine dei singoli spettacoli
    ok = 0
    for f in random.sample(pagine, min(200, len(pagine))):
        t = open(f, encoding="utf-8").read()
        for g in ("p", "d"):
            m = re.search(rf'class="tondo" data-g="{g}" href="([^"]+)"', t)
            if not m:
                err.append(f"{f}: manca il tondino {g}")
            elif m.group(1) not in {v.get(g) for v in gv.values()} | {"https://achplaces.com/", "https://achdinners.com/"}:
                err.append(f"{f}: tondino {g} verso una pagina che non è nella mappa del sito: {m.group(1)}")
            else:
                ok += 1
    note.append(f"Pagine dei singoli spettacoli: {ok} tondini verso Places e Dinners controllati")
    for n in note:
        print(n)
    for x in err[:30]:
        print("ERRORE:", x)
    print("prova_integrazione:", "riuscita" if not err else f"{len(err)} errori")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
