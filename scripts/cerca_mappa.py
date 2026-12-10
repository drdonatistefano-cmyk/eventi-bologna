#!/usr/bin/env python3
"""Cerca mappa (9/12/2026 21:02, Stefano: «creati uno strumento per andare a cercare agevolmente su Google Maps»; deroga
alla REGOLA 1 del 20:42-20:45: indirizzo e punto di un luogo sono del luogo; nella fonte si scrive solo l'indirizzo).

Per ogni luogo rimasto al centro del comune apre la ricerca della mappa in un browser vero (Playwright, Chromium), con
calma (una ricerca ogni pochi secondi), e legge dalla scheda del luogo: nome, indirizzo, punto. Tiene il risultato solo se
il nome è lo stesso (simile() di coordinate_luoghi: tutte le parole che distinguono il luogo) e il punto cade nel comune.
Nient'altro si legge (né voti, né recensioni, né orari, né foto).

Uscita: dati/punti_cercati.json {"Luogo|Comune": {"lat", "lon", "indirizzo", "nome", "quando"}} (anche i «non trovato», per
non ricercarli ogni giorno: si riprovano dopo 30 giorni). Lo legge scripts/coordinate_luoghi.py (punto_cercato()).

Uso: python3 scripts/cerca_mappa.py [--max N] [--minuti M] [sigle…]      (nel flusso «Cerca mappa»)
     python3 scripts/cerca_mappa.py --uno "Teatro a l'Avogaria" Venezia   (una prova a mano)
"""
import datetime, json, os, re, sys, time, urllib.parse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(R, "dati")
OUT = os.path.join(DATI, "punti_cercati.json")
sys.path.insert(0, os.path.join(R, "scripts"))

RE_PUNTO = re.compile(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)")
RE_AT = re.compile(r"@(-?\d+\.\d+),(-?\d+\.\d+),")


def leggi_scheda(pg):
    """Nome, indirizzo, punto dalla scheda aperta (None se la ricerca ha dato un elenco o niente)."""
    url = pg.url
    m = RE_PUNTO.search(url) or (RE_AT.search(url) if "/place/" in url else None)
    if not m or "/place/" not in url:
        return None
    nome = ""
    try:
        nome = pg.locator("h1").first.inner_text(timeout=3000).strip()
    except Exception:  # noqa: BLE001
        pass
    ind = ""
    try:
        b = pg.locator('button[data-item-id="address"]').first
        ind = (b.get_attribute("aria-label", timeout=3000) or b.inner_text(timeout=2000) or "").strip()
        ind = re.sub(r"^(Indirizzo|Address)\s*:\s*", "", ind)
    except Exception:  # noqa: BLE001
        pass
    return {"lat": round(float(m.group(1)), 6), "lon": round(float(m.group(2)), 6), "nome": nome, "indirizzo": ind}


def consenso(pg):
    for testo in ("Rifiuta tutto", "Reject all", "Accetta tutto", "Accept all"):
        try:
            b = pg.get_by_role("button", name=testo)
            if b.count():
                b.first.click(timeout=3000)
                pg.wait_for_timeout(1500)
                return
        except Exception:  # noqa: BLE001
            pass


def cerca(pg, luogo, comune):
    q = f"{luogo}, {comune}"
    pg.goto("https://www.google.com/maps/search/" + urllib.parse.quote(q) + "?hl=it", timeout=45000)
    consenso(pg)
    for _ in range(12):                       # la pagina passa dalla ricerca alla scheda del luogo
        pg.wait_for_timeout(700)
        if "/place/" in pg.url and RE_PUNTO.search(pg.url):
            break
    r = leggi_scheda(pg)
    if r:
        return r
    try:                                      # un elenco: si apre il primo risultato
        a = pg.locator('a[href*="/maps/place/"]').first
        if a.count():
            a.click(timeout=5000)
            for _ in range(14):
                pg.wait_for_timeout(700)
                try:
                    h = pg.locator("h1").first.inner_text(timeout=500).strip()
                except Exception:  # noqa: BLE001
                    h = ""
                if RE_PUNTO.search(pg.url) and h and h.lower() not in ("risultati", "results"):
                    break
            return leggi_scheda(pg)
    except Exception:  # noqa: BLE001
        pass
    return None


def stesso_nome(a, b, comune=""):
    """Stesso luogo (9/12/2026 22:15, dopo il primo giro: «Tuxedo» = «Tuxedo Torino», «Kora» = «Kora - Contemporary Arts
    Center», «Cafè44» = «Cafè 44», «Zampanó» = «Zampanò | Bar Caffè e Bistrò a Cesena»; «Teatro Concordia» ≠ «Teatro Vittoria»):
      - simile() di coordinate_luoghi sul nome intero o sulla prima parte del nome della mappa (prima di « | », « - », «·»);
      - le stesse parole togliendo il nome del comune;
      - un nome dentro l'altro scritto senza spazi né apostrofi (il più corto di almeno 5 lettere);
      - tutte le parole del nostro nome (una almeno di 4 lettere) nel nome della mappa, che ne ha al più 3 in più."""
    import coordinate_luoghi as CL
    if not b or b.strip().lower() in ("risultati", "results"):
        return False
    ra = set(CL.norma(a).split())
    rb = set(CL.norma(re.split(r"\s+[|–—-]\s+|\s*·\s*", b)[0]).split())   # il nome, senza la descrizione dopo « | »
    tipi = {"teatro", "cinema", "museo", "galleria", "chiesa", "auditorium", "arena", "parco", "villa", "palazzo", "biblioteca",
            "castello", "rocca", "stadio", "palasport", "circolo", "club", "pub", "bar", "discoteca", "fondazione"}
    commercio = {"bar", "caffe", "ristorante", "pizzeria", "trattoria", "osteria", "hotel", "albergo", "parcheggio", "farmacia",
                 "negozio", "agriturismo", "residence", "apartments", "srl", "parking"}
    com0 = set(CL.parole(comune)) if comune else set()
    pa0 = set(CL.parole(a)) - com0
    pb0 = set(CL.parole(re.split(r"\s+[|–—-]\s+|\s*·\s*", b)[0])) - com0
    if len(pa0) >= 2 and pa0 <= pb0 and len(pb0 - pa0) <= 1:   # due parole che distinguono, uguali: basta
        return True
    if (ra & tipi) and not (ra & tipi & rb) and (rb & (tipi | commercio)):   # un teatro non è un bar né un cinema
        return False
    pezzi = [b, re.split(r"\s+[|–—-]\s+|\s*·\s*", b)[0]]
    com = set(CL.parole(comune)) if comune else set()
    for y in pezzi:
        if CL.simile(a, y) >= 1:
            return True
        pa, pb = set(CL.parole(a)) - com, set(CL.parole(y)) - com
        if pa and pa == pb:
            return True
        x, z = re.sub(r"[^a-z0-9]", "", CL.norma(a)), re.sub(r"[^a-z0-9]", "", CL.norma(y))
        c, l = sorted((x, z), key=len)
        if len(c) >= 5 and c in l and len(l) - len(c) <= 15:
            return True
        if pa and pa <= pb and len(pb - pa) <= 3 and any(len(w) >= 4 for w in pa):
            return True
    return False


def da_cercare(sigle):
    import citta_cfg as C
    import coordinate_luoghi as CL
    coord = json.load(open(os.path.join(DATI, "coordinate_luoghi.json"), encoding="utf-8"))
    fatti = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    oggi = datetime.date.today()
    out = []
    for s in sigle or list(C.TUTTE):
        capo, cart = C.TUTTE[s][0], (C.TUTTE[s][1] or ".")
        for (luogo, comune), info in sorted(CL.luoghi_della_citta(cart, capo).items(), key=lambda x: -x[1]["n"]):
            k = f"{luogo}|{comune}"
            v = coord.get(k)
            if v and v[2] == "luogo":
                continue
            f = fatti.get(k)
            if f and f.get("lat"):
                continue
            if f and f.get("scartato") and (oggi - datetime.date.fromisoformat(f["quando"])).days < 30:
                continue          # già visto e scartato con le regole di oggi: si riprova fra 30 giorni
            if f and not f.get("visto") and (oggi - datetime.date.fromisoformat(f["quando"])).days < 30:
                continue          # niente trovato: si riprova fra 30 giorni
            out.append((s, luogo, comune))
    return out


def main(argv):
    from playwright.sync_api import sync_playwright
    import coordinate_luoghi as CL
    if argv[:1] == ["--uno"]:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(locale="it-IT")
            print(json.dumps(cerca(pg, argv[1], argv[2]), ensure_ascii=False))
            b.close()
        return 0
    mx, minuti, sigle = 10 ** 6, 100.0, []
    i = 0
    while i < len(argv):
        if argv[i] == "--max": mx = int(argv[i + 1]); i += 2
        elif argv[i] == "--minuti": minuti = float(argv[i + 1]); i += 2
        else: sigle.append(argv[i]); i += 1
    fatti = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    lista = da_cercare(sigle)[:mx]
    print(f"da cercare: {len(lista)}", flush=True)
    inizio, buoni, no = time.time(), 0, 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(locale="it-IT", viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        for n, (s, luogo, comune) in enumerate(lista):
            if time.time() - inizio > minuti * 60:
                print("tempo finito", flush=True)
                break
            k = f"{luogo}|{comune}"
            try:
                r = cerca(pg, luogo, comune)
            except Exception as ex:  # noqa: BLE001
                print("errore", k, str(ex)[:80], flush=True)
                r = None
            prov = CL.PROVINCIA_OSM.get(s, comune)
            ok = bool(r and stesso_nome(luogo, r["nome"], comune) and CL.dentro((r["lat"], r["lon"]), comune, prov))
            if ok:
                fatti[k] = {**r, "quando": datetime.date.today().isoformat()}
                buoni += 1
            else:   # si tiene quello che si è visto (senza punto buono): una regola nuova lo può rivedere senza rete
                fatti[k] = {"quando": datetime.date.today().isoformat(), "visto": (r or {}).get("nome", ""),
                            "scartato": [r["lat"], r["lon"], r.get("indirizzo", "")] if r else None}
                no += 1
            if n % 20 == 19:
                json.dump(dict(sorted(fatti.items())), open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
                print(f"{n + 1}/{len(lista)}: {buoni} trovati, {no} no", flush=True)
            time.sleep(2.5)
        b.close()
    json.dump(dict(sorted(fatti.items())), open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"fine: {buoni} trovati, {no} non trovati o diversi", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
