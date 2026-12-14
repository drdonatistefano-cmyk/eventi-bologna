"""Prova degli eventi con poche date sparse (4/12/2026, i Candlelight a San Filippo Neri mostrati tutti i giorni):
date ricavate dalla descrizione, anni che passano a gennaio, date che non tornano scartate, campo «date» controllato,
aggiorna.py che lo conserva, la pagina che mostra l'evento solo nei suoi giorni."""
import json, os, subprocess, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import date_sparse as S

DIFETTI = []
def atteso(nome, ottenuto, giusto):
    if ottenuto != giusto: DIFETTI.append(f"{nome}: {ottenuto!r} (atteso {giusto!r})")

E = {"data": "2026-11-21", "fino": "2027-02-20", "descrizione": "Archi a lume di candela. Date: 21 nov, 4 dic, 20 feb."}
atteso("dalla descrizione, anni", S.date_da_descrizione(E), {"2026-11-21": "", "2026-12-04": "", "2027-02-20": ""})
atteso("prima data diversa da «data»", S.date_da_descrizione(dict(E, data="2026-11-20")), None)
atteso("un giorno solo", S.date_da_descrizione(dict(E, fino="2026-11-21")), None)
atteso("senza «Date:»", S.date_da_descrizione(dict(E, descrizione="Un concerto.")), None)
atteso("mese sbagliato", S.date_da_descrizione(dict(E, descrizione="Date: 21 nov, 4 xyz, 20 feb.")), None)

# date scritte nel testo in qualunque forma (4/12/2026, «fai in modo che non avvenga più»)
T = lambda d, f, s: S.date_dal_testo({"data": d, "fino": f, "descrizione": s})
atteso("testo: Cremonini", sorted(T("2026-11-27", "2026-12-06", "Sette serate, il 27, 28 e 30 novembre e il 2, 4, 5 e 6 dicembre.") or []),
       ["2026-11-27", "2026-11-28", "2026-11-30", "2026-12-02", "2026-12-04", "2026-12-05", "2026-12-06"])
atteso("testo: intervalli corti", sorted(T("2026-12-01", "2026-12-05", "La stanza (1-2 dic) e Alla meta (4-5 dic).") or []),
       ["2026-12-01", "2026-12-02", "2026-12-04", "2026-12-05"])
atteso("testo: prima non ripetuta, anno nuovo", sorted(T("2026-12-07", "2027-01-05", "Repliche 10, 13 dicembre, 2 e 5 gennaio; la Prima del 7 è esaurita.") or []),
       ["2026-12-07", "2026-12-10", "2026-12-13", "2027-01-02", "2027-01-05"])
atteso("testo: «dal… al…» è un periodo", T("2026-11-25", "2026-12-22", "Ciclo di concerti dal 25 novembre al 22 dicembre."), None)
atteso("testo: «fino al» è un periodo", T("2027-02-21", "2027-03-05", "Anche il 22 febbraio; otto serate fino al 5 marzo."), None)
atteso("testo: una data sola", T("2027-01-15", "2027-01-17", "Il 17 gennaio alle 15:30."), None)
atteso("testo: giorni tutti di fila", T("2027-07-05", "2027-07-06", "Due sere, il 5 e il 6 luglio."), None)
atteso("testo: ultima diversa da «fino»", T("2026-12-01", "2026-12-20", "Il 3 e il 5 dicembre."), None)
atteso("da controllare: Fever lungo senza date", S.da_controllare({"data": "2026-12-01", "fino": "2027-01-10", "artista": "Concerto", "fonte": "https://feverup.com/m/1"}), True)
atteso("da controllare: con date no", S.da_controllare({"data": "2026-12-01", "fino": "2027-01-10", "artista": "Candlelight X", "date": {"2026-12-01": ""}}), False)
atteso("da controllare: un giorno no", S.da_controllare({"data": "2026-12-01", "fino": "2026-12-01", "artista": "Candlelight X"}), False)

e = dict(E); atteso("sistema senza errori", S.sistema(e), [])
atteso("sistema mette «date»", sorted(e.get("date", {})), ["2026-11-21", "2026-12-04", "2027-02-20"])
e = {"data": "2026-12-01", "fino": "2026-12-31", "descrizione": "", "date": {"2026-12-10": "19:00", "2026-12-04": "21:30"}}
atteso("sistema con «date» scritte", S.sistema(e), [])
atteso("data = prima, fino = ultima", (e["data"], e["fino"]), ("2026-12-04", "2026-12-10"))
atteso("ordine e ore", e["date"], {"2026-12-04": "21:30", "2026-12-10": "19:00"})
e = {"data": "2026-12-01", "fino": "2026-12-01", "descrizione": "", "date": {"2026-13-40": "x", "2026-12-05": "ore 9"}}
err = S.sistema(e)
atteso("errori per giorno e ora sbagliati", len(err), 2)
atteso("ora sbagliata svuotata", e["date"], {"2026-12-05": ""})

# aggiorna.py conserva «date» e non lo mette negli altri eventi
with tempfile.TemporaryDirectory() as d:
    sorg = os.path.join(d, "e.json"); out = os.path.join(d, "eventi.js")
    base = {"ora": "19:30", "luogo": "Oratorio di San Filippo Neri", "citta": "Bologna", "genere": "Pop e altra musica",
            "descrizione": "Archi a lume di candela.", "fonte": "https://feverup.com/m/1"}
    json.dump([dict(base, artista="Candlelight A", data="2026-11-21", fino="2027-02-20", descrizione="Archi. Date: 21 nov, 4 dic, 20 feb."),
               dict(base, artista="Concerto B", data="2026-12-04")]
              + [dict(base, artista=f"Gruppo {chr(65+i%26)}{chr(65+i//26)} dal vivo", luogo=f"Sala numero {i}", data=f"2026-12-{10+i%18}") for i in range(60)], open(sorg, "w"))   # aggiorna vuole almeno 50 eventi
    r = subprocess.run([sys.executable, os.path.join(RADICE, "scripts", "aggiorna.py"), sorg, "--oggi", "2026-12-04", "--out", out],
                       capture_output=True, text=True, cwd=d)
    if r.returncode: DIFETTI.append("aggiorna.py fallito: " + (r.stdout + r.stderr)[-300:])
    else:
        t = open(out, encoding="utf-8").read(); ev = {x["artista"]: x for x in json.loads(t[t.find("{"):t.rfind("}") + 1])["eventi"]}
        atteso("aggiorna: «date» conservate", sorted(ev["Candlelight A"].get("date", {})), ["2026-11-21", "2026-12-04", "2027-02-20"])
        atteso("aggiorna: niente «date» negli altri", "date" in ev["Concerto B"], False)
        if "date da controllare" in r.stdout: DIFETTI.append("aggiorna: segnala da controllare un evento che ha già le date")

# la pagina: un evento con «date» compare solo nei suoi giorni, con la sua ora
t = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
if "Object.assign({},e0,{data:g,fino:g,ora:e0.date[g]||e0.ora})" not in t:
    DIFETTI.append("scorri/index.html: la pagina non usa il campo «date»")
try:
    import asyncio
    from playwright.async_api import async_playwright
    FINTI = [{"id": "e1", "data": "2026-11-21", "fino": "2027-02-20", "ora": "17:30 / 19:30", "artista": "Candlelight Prova", "luogo": "Oratorio di San Filippo Neri",
              "citta": "Bologna", "genere": "Pop e altra musica", "descrizione": "x", "date": {"2026-11-21": "", "2026-12-04": "19:30", "2027-02-20": ""}},
             {"id": "e2", "data": "2026-12-03", "fino": "2027-02-20", "ora": "17:30", "artista": "Candlelight Fuori Giorno", "luogo": "Oratorio di San Filippo Neri",
              "citta": "Bologna", "genere": "Pop e altra musica", "descrizione": "x", "date": {"2026-12-03": "", "2027-02-20": ""}},
             {"id": "e3", "data": "2026-12-04", "fino": "2026-12-04", "ora": "21:00", "artista": "Concerto Normale", "luogo": "Teatro",
              "citta": "Bologna", "genere": "Pop e altra musica", "descrizione": "x"}]
    async def pagina():
        # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
        # invece di provare il sito sbagliato
        try:
            import urllib.request as _ur
            _ur.urlopen("http://localhost:8897/", timeout=1).close()
            raise SystemExit("ERRORE: la porta 8897 è già occupata da un altro server (rimasto da un'altra prova?)")
        except SystemExit:
            raise
        except Exception:
            pass
        srv = subprocess.Popen([sys.executable, "-m", "http.server", "8897"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
        # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
        import time
        import urllib.request as _ur
        for _ in range(60):
            if srv.poll() is not None:
                raise SystemExit("ERRORE: il server locale sulla porta 8897 non è partito (porta già occupata da un'altra prova?)")
            try:
                _ur.urlopen("http://localhost:8897/", timeout=2).close()
                break
            except Exception:
                time.sleep(0.5)
        try:
            async with async_playwright() as p:
                b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
                await pg.clock.set_fixed_time("2026-12-04T12:00:00+01:00")
                corpo = json.dumps({"aggiornato": "2026-12-04", "eventi": FINTI}, ensure_ascii=False)
                await pg.route("**/eventi-presto.js*", lambda r: r.fulfill(body="window.EVENTI_DATA=" + corpo + ";", content_type="application/javascript"))
                await pg.route("**/eventi.js*", lambda r: r.fulfill(body="window.EVENTI_DATA=" + corpo + ";", content_type="application/javascript"))
                await pg.route("**/eventi-resto.js*", lambda r: r.fulfill(body='window.EVENTI_RESTO={"eventi":[]};', content_type="application/javascript"))
                await pg.goto("http://localhost:8897/", wait_until="load"); await pg.wait_for_timeout(2500)
                # 14/12/2026: dal 12/12 la pagina si apre su «Tutto» (Stefano 18:34), che mostra anche le date future: qui si guarda «Oggi»
                await pg.get_by_role("button", name="Oggi", exact=True).first.click(); await pg.wait_for_timeout(600)
                r = await pg.evaluate("""()=>[...document.querySelectorAll('#vista .voce')].map(v=>v.innerText.replace(/\\s+/g,' '))""")
                await b.close(); return r
        finally:
            srv.terminate()
    voci = asyncio.run(pagina())
    prova = [v for v in voci if "Candlelight Prova" in v]
    if len(prova) != 1 or "19:30" not in prova[0] or "17:30" in prova[0]: DIFETTI.append(f"pagina, oggi: Candlelight Prova {prova} (attesa una volta sola, alle 19:30)")
    if any("Fuori Giorno" in v for v in voci): DIFETTI.append("pagina, oggi: compare un evento che oggi non ha date")
    if not any("Concerto Normale" in v for v in voci): DIFETTI.append("pagina, oggi: manca l'evento normale")
except ImportError:
    print("  Playwright non c'è: controllo solo il testo della pagina")

if DIFETTI:
    print("prova_date_sparse: FALLITA"); [print("  -", x) for x in DIFETTI]; sys.exit(1)
print("prova_date_sparse: riuscita")
