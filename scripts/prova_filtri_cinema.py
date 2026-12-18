"""Prova (17/12/2026, Stefano: «i filtri, domani, oggi, weekend, se vado su cinema non funzionano, devi subito correggere»).

Il difetto: nella sezione Cinema, scelto «Domani» o «Weekend», le schede restavano sul giorno di oggi (titolo del giorno
«Oggi», orari di oggi): il giorno della scheda era sempre il primo giorno futuro del film, non il primo del periodo scelto.
E «Oggi» contava anche i film con i soli orari del giorno prima (il campo «orari» vale per il giorno del file, non per oggi).

Sul telefono (390x844), a Bologna, Milano e Roma, per Oggi, Domani e Weekend:
- ogni giorno scritto nell'elenco (h3.giorno) è dentro il periodo scelto;
- le schede di «Domani» sono tutte di domani;
- «Oggi» conta solo film che hanno orari di oggi nei dati (giorni[oggi])."""
import datetime, json, os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8898
DIFETTI = []

CLIC = """(n)=>{const b=[...document.querySelectorAll('button,a,[role=tab]')].find(b=>b.offsetParent&&b.textContent.replace(/^\\d+\\+?(?! giorni)|\\d+\\+?$/g,'').trim()===n);if(b)b.click();return !!b}"""
GIORNI = """()=>[...document.querySelectorAll('.elenco-pag h3.giorno')].map(h=>h.textContent.trim())"""
DATE_VOCI = """()=>[...document.querySelectorAll('.elenco-pag .voce')].slice(0,60).map(v=>(v.querySelector('.data,.vdata,time')||v).textContent.replace(/\\s+/g,' ').trim().slice(0,40))"""


def film_oggi(cartella, oggi):
    """I film con orari di oggi in tutti i file cinema.js (la pagina di una città legge anche sale di file vicini)."""
    import glob
    out = set()
    for fp in glob.glob(os.path.join(RADICE, "*", "cinema.js")) + [os.path.join(RADICE, "cinema.js")]:
        try:
            s = open(fp, encoding="utf-8").read(); d = json.loads(s[s.index("{"):s.rindex("}") + 1])
        except (OSError, ValueError): continue
        out |= {f["titolo"].lower() for c in d.get("sale", []) for f in c.get("film") or [] if (f.get("giorni") or {}).get(oggi)}
    return out


def giro(pg, base, cartella):
    oggi = datetime.date.today()
    domani = oggi + datetime.timedelta(days=1)
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(2500)
    if not pg.evaluate(CLIC, "Cinema"): DIFETTI.append(f"{cartella}: sezione Cinema non trovata"); return
    pg.wait_for_timeout(900)
    tasti = pg.evaluate("()=>[...document.querySelectorAll('#tempo .chip')].filter(b=>b.offsetParent).map(b=>b.textContent.replace(/^\\d+\\+?(?! giorni)|\\d+\\+?$/g,'').trim())")
    acceso = pg.evaluate("()=>{const b=document.querySelector('#tempo .chip.on');return b?b.textContent.replace(/^\\d+\\+?(?! giorni)|\\d+\\+?$/g,'').trim():''}")
    if [t for t in tasti if t] != ["Oggi", "Weekend", "7 giorni"]: DIFETTI.append(f"{cartella}: periodi del Cinema {tasti} (devono essere solo Oggi, Weekend, 7 giorni)")
    if acceso != "7 giorni": DIFETTI.append(f"{cartella}: all'apertura del Cinema è acceso «{acceso}», non «7 giorni»")
    for q in ("Oggi", "Weekend", "7 giorni"):
        if not pg.evaluate(CLIC, q): DIFETTI.append(f"{cartella}: tasto {q} non trovato"); continue
        pg.wait_for_timeout(900)
        g = pg.evaluate(GIORNI)
        if not g: continue
        if q == "Oggi" and any(x != "Oggi" for x in g): DIFETTI.append(f"{cartella}: con «Oggi» giorni {g[:4]}")
        if q == "Domani" and any(x != "Domani" for x in g): DIFETTI.append(f"{cartella}: con «Domani» giorni {g[:4]} (le schede restano su oggi)")
        if q == "Weekend":
            fuori = [x for x in g if x == "Oggi" and oggi.weekday() < 4]
            if fuori: DIFETTI.append(f"{cartella}: con «Weekend» c'è ancora «Oggi» (giovedì o prima): {g[:4]}")
        if q == "Oggi":
            veri = film_oggi(cartella, oggi.isoformat())
            titoli = pg.evaluate("()=>[...document.querySelectorAll('.elenco-pag .voce h4')].map(h=>h.textContent.trim().toLowerCase())")
            estranei = [t for t in titoli if t not in veri]
            if estranei: DIFETTI.append(f"{cartella}: con «Oggi» film senza orari di oggi nei dati: {estranei[:3]}")


def main():
    from playwright.sync_api import sync_playwright
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # si aspetta che il server risponda (fino a 30 s), non un tempo fisso: nel giro notturno con altre prove in corso
    # un secondo non basta (come prova_scorri di Dinners, 7/12/2026)
    import urllib.request
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        with sync_playwright() as p:
            kw = {"args": ["--no-sandbox"]}
            if os.path.exists("/usr/bin/google-chrome"): kw["executable_path"] = "/usr/bin/google-chrome"
            b = p.chromium.launch(**kw)
            pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
            for cart, sig in (("", "bo"), ("milano", "mi"), ("roma", "rm")):
                if os.path.exists(os.path.join(RADICE, cart, "cinema.js")):
                    giro(pg, f"http://localhost:{PORTA}/?citta={sig}", cart or ".")
                    if cart: giro(pg, f"http://localhost:{PORTA}/{cart}/", cart + " (pagina)")   # 17/12/2026: anche la pagina della provincia
            b.close()
    finally:
        srv.terminate()
    for d in DIFETTI: print("DIFETTO:", d)
    print("prova_filtri_cinema: " + ("riuscita" if not DIFETTI else f"{len(DIFETTI)} difetti"))
    sys.exit(1 if DIFETTI else 0)


if __name__ == "__main__":
    main()
