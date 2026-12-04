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
        srv = subprocess.Popen([sys.executable, "-m", "http.server", "8897"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        import time; time.sleep(1)
        try:
            async with async_playwright() as p:
                b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
                await pg.clock.set_fixed_time("2026-12-04T12:00:00+01:00")
                corpo = json.dumps({"aggiornato": "2026-12-04", "eventi": FINTI}, ensure_ascii=False)
                await pg.route("**/eventi-presto.js*", lambda r: r.fulfill(body="window.EVENTI_DATA=" + corpo + ";", content_type="application/javascript"))
                await pg.route("**/eventi.js*", lambda r: r.fulfill(body="window.EVENTI_DATA=" + corpo + ";", content_type="application/javascript"))
                await pg.route("**/eventi-resto.js*", lambda r: r.fulfill(body='window.EVENTI_RESTO={"eventi":[]};', content_type="application/javascript"))
                await pg.goto("http://localhost:8897/", wait_until="load"); await pg.wait_for_timeout(2500)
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
