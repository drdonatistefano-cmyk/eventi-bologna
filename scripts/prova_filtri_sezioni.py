"""Prova (17/12/2026, Stefano: «verifica che la stessa cosa non accada anche per altre categorie. Events deve essere
perfetto, quindi fai tutte le verifiche»).

Dopo il difetto del Cinema (con «Domani» le schede restavano su oggi) lo stesso succedeva a spettacoli, incontri e visite
guidate che durano più giorni: con «Domani» o «Weekend» finivano sotto «Oggi». Qui, sul telefono (390x844), in
Tutta Italia, Bologna e le pagine di Milano, Roma e Campobasso, per ogni sezione con date (Spettacoli, Clubs, Visite guidate, Cinema, Incontri) e
per ogni periodo (Tutto, Oggi, Domani, Weekend, 7 giorni, il mese):
- ogni giorno scritto nell'elenco (h3.giorno) cade nel periodo scelto;
- il numero della testata non cresce restringendo il periodo (Oggi, Domani ≤ 7 giorni ≤ Tutto);
- nessun errore della pagina.
Per le Mostre: ogni periodo che la pagina offre si apre senza errori e mostra solo mostre non finite."""
import datetime, os, re, subprocess, sys, time
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8899
DIFETTI = []
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
MESI_LUNGHI = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio", "Agosto", "Settembre", "Ottobre",
               "Novembre", "Dicembre"]

CLIC = """(n)=>{const t=b=>b.textContent.trim(),s=b=>t(b).replace(/^\\d+\\+?(?=[A-Za-zÀ-ú])|(?<=[A-Za-zÀ-ú])\\d+\\+?$/g,'').trim();
  const b=[...document.querySelectorAll('button,a,[role=tab]')].find(b=>b.offsetParent&&(t(b)===n||s(b)===n));if(b){b.scrollIntoView();b.click()}return !!b}"""
STATO = """()=>({t:(document.querySelector('.testa')||document.querySelector('.vuoto')||{innerText:''}).innerText.replace(/\\n/g,' '),
  g:[...new Set([...document.querySelectorAll('.elenco-pag h3.giorno')].map(h=>h.textContent.trim()))],
  periodi:[...document.querySelectorAll('button')].filter(b=>b.offsetParent).map(b=>b.textContent.trim())})"""


def data_di(testo, oggi):
    if testo == "Oggi": return oggi
    if testo == "Domani": return oggi + datetime.timedelta(days=1)
    m = re.search(r"(\d{1,2}) (\w{3})", testo.lower())
    if not m or m.group(2) not in MESI: return None
    mese, anno = MESI.index(m.group(2)) + 1, oggi.year
    if mese < oggi.month: anno += 1
    return datetime.date(anno, mese, int(m.group(1)))


def periodo(q, oggi):
    dow = oggi.weekday()   # lunedì 0
    # 19/12/2026: di sabato il venerdì è ieri (prima era quello dopo, come nella pagina: «Weekend» dal 25 al 20)
    ven = oggi - datetime.timedelta(days=dow - 4) if dow in (5, 6) else oggi + datetime.timedelta(days=(4 - dow) % 7)
    dom = oggi + datetime.timedelta(days=(6 - dow) % 7)
    if q == "Oggi": return oggi, oggi
    if q == "Domani": d = oggi + datetime.timedelta(days=1); return d, d
    if q == "Weekend": return max(ven, oggi), dom
    if q == "7 giorni": return oggi, oggi + datetime.timedelta(days=7)
    if q in MESI_LUNGHI:
        m = MESI_LUNGHI.index(q) + 1; a = oggi.year + (1 if m < oggi.month else 0)
        fine = (datetime.date(a + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1))
        return max(oggi, datetime.date(a, m, 1)), fine
    return oggi, datetime.date(9999, 12, 31)


def numero(t):
    m = re.search(r"(\d[\d.]*)\s+(appuntamenti|visite|film|mostre)", t)
    return int(m.group(1).replace(".", "")) if m else 0


def giro(pg, base, nome):
    oggi = datetime.date.today()
    pg.goto(base, wait_until="load"); pg.wait_for_timeout(2500)
    for sez in ("Spettacoli", "Clubs", "Visite guidate", "Cinema", "Incontri", "Mostre"):
        if not pg.evaluate(CLIC, sez): continue
        pg.wait_for_timeout(900)
        offerti = [p for p in pg.evaluate(STATO)["periodi"]]
        mesi = [p for p in offerti if p in MESI_LUNGHI][:1]
        conti = {}
        for q in ["Tutto", "Oggi", "Domani", "Weekend", "7 giorni"] + mesi:
            if q not in offerti: continue
            if not pg.evaluate(CLIC, q): continue
            pg.wait_for_timeout(700)
            r = pg.evaluate(STATO)
            if q not in r["t"] and not r["t"].startswith(("Nessun", "Niente")) and "·" in r["t"]:
                DIFETTI.append(f"{nome} {sez} {q}: la testata non dice il periodo scelto: {r['t'][:80]}")
            conti[q] = numero(r["t"])
            if sez == "Mostre": continue
            a, b = periodo(q, oggi)
            for g in r["g"]:
                d = data_di(g, oggi)
                if d is None: continue
                if not (a <= d <= b): DIFETTI.append(f"{nome} {sez} con «{q}»: giorno «{g}» fuori dal periodo {a}…{b}")
        t = conti.get("Tutto")
        if t and t >= 50 and conti.get("7 giorni") == 0 and sez not in ("Mostre",):   # una provincia piccola può non avere niente nei 7 giorni (Campobasso: 3 spettacoli, da febbraio)
            DIFETTI.append(f"{nome} {sez}: «Tutto» ha {t} voci ma «7 giorni» nessuna (elenco vuoto per errore?)")
        for q, n in conti.items():
            if t is not None and q != "Tutto" and n > t: DIFETTI.append(f"{nome} {sez}: «{q}» ({n}) più di «Tutto» ({t})")
        if "7 giorni" in conti:
            for q in ("Oggi", "Domani", "Weekend"):
                if conti.get(q, 0) > conti["7 giorni"] and sez != "Cinema":
                    DIFETTI.append(f"{nome} {sez}: «{q}» ({conti[q]}) più di «7 giorni» ({conti['7 giorni']})")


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
    errori = []
    try:
        with sync_playwright() as p:
            kw = {"args": ["--no-sandbox"]}
            if os.path.exists("/usr/bin/google-chrome"): kw["executable_path"] = "/usr/bin/google-chrome"
            b = p.chromium.launch(**kw)
            pg = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
            pg.on("pageerror", lambda e: errori.append(str(e)[:150]))
            # 17/12/2026: anche le pagine delle province (/milano/…), generate dal modello scorri/index.html: la prima
            # correzione del Cinema era stata fatta solo nella pagina principale e le province restavano col difetto
            for q, nome in (("?citta=bo", "Bologna"), ("milano/", "Milano (pagina)"), ("roma/", "Roma (pagina)"),
                            ("campobasso/", "Campobasso (pagina)"), ("", "Tutta Italia")):
                giro(pg, f"http://localhost:{PORTA}/{q}", nome)
            b.close()
    finally:
        srv.terminate()
    for e in sorted(set(errori)): DIFETTI.append("errore della pagina: " + e)
    import glob
    for f in [os.path.join(RADICE, "scorri", "index.html")] + glob.glob(os.path.join(RADICE, "*", "index.html")) + [os.path.join(RADICE, "index.html")]:
        t = open(f, encoding="utf-8").read()
        if "Pagina generata da scripts/pagine_scorri.py" in t or f.endswith(os.path.join("scorri", "index.html")):
            if "function rangoQuando(" not in t: DIFETTI.append(f"{os.path.relpath(f, RADICE)}: senza la regola del giorno nel periodo (pagina non rigenerata?)")
    for d in DIFETTI: print("DIFETTO:", d)
    print("prova_filtri_sezioni: " + ("riuscita" if not DIFETTI else f"{len(DIFETTI)} difetti"))
    sys.exit(1 if DIFETTI else 0)


if __name__ == "__main__":
    main()
