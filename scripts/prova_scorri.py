"""Prova del prototipo «Scorri» (scorri/index.html, ramo claude/events-scorri): controlla che ci siano tutti i link.
uso: python3 scripts/prova_scorri.py [--pagina]   (--pagina: apre anche la pagina con Playwright, se c'è)

2/12/2026 22:32, Stefano: «metti i tondini degli altri siti in alto, ricrea l'intero sito con tutti gli eventi per la
pubblicazione, ma aspetta… verifica che ci siano tutti i link». Controlla:
1. i link interni della pagina (file e cartelle del sito) esistono;
2. in alto i tondini delle altre guide (Dinners, Places, Dishes); in fondo Chi siamo, Privacy, Collaborano con noi;
3. per ogni città e sezione: quanti appuntamenti futuri ci sono e quanti non hanno un link (biglietti, sito o fonte);
   i link sono indirizzi web veri (http/https);
4. ogni spettacolo futuro ha la sua pagina evento/ (stesso nome di scripts/pagine_eventi.py) e la pagina la trova;
5. con --pagina: la pagina si apre in ogni città senza errori e mostra gli stessi numeri dei dati;
   e (2/12 22:42, Stefano: «sul sito online i clubs sono 164, sul prototipo 22») in ogni città e sezione il prototipo,
   su «Tutto», conta quanto la guida vera (index.html aperta di fianco, stesse regole: SOLO("k"), SOLO("s"), mostre…).
I link esterni (se si aprono davvero e portano alla data giusta) li controlla già scripts/controlla_biglietti.py
nell'officina: qui si legge il suo ultimo riepilogo (dati/controllo_biglietti.json).
Esce con 1 se manca qualcosa che deve esserci."""
import json, os, re, sys, datetime, collections, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pagine_eventi import slug, leggi_js  # noqa: E402  (stesso nome delle pagine evento/)

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGINA = os.path.join(RADICE, "scorri", "index.html")
PERCORSO = {"Bologna": "", "Milano": "milano/", "Firenze": "firenze/", "Ferrara": "ferrara/", "Ravenna": "ravenna/",
            "Modena": "modena/", "Forlì-Cesena": "forli-cesena/"}
CITTA = [("Bologna", "", "bo"), ("Milano", "milano", "mi"), ("Firenze", "firenze", "fi"), ("Ferrara", "ferrara", "fe"),
         ("Ravenna", "ravenna", "ra"), ("Modena", "modena", "mo"), ("Forlì-Cesena", "forli-cesena", "fc")]
SEZ = [("Spettacoli", "eventi.js", "eventi"), ("Clubs", "serate.js", "serate"), ("Incontri", "incontri.js", "incontri"),
       ("Mostre", "mostre.js", "mostre"), ("Visite guidate", "visite.js", "visite"), ("Sport", "sport.js", "eventi"), ("Cinema", "cinema.js", "sale")]
GUIDE = ["https://achdinners.com/", "https://achplaces.com/", "https://achdishes.com/"]
PIEDE = ["/chi-siamo/", "/privacy/", "/collaborano/"]
OGGI = datetime.date.today().isoformat()
errori, avvisi = [], []


def esiste(href):
    """Un link interno porta a un file del sito? (/x/ → x/index.html; ../x relativo a scorri/)"""
    h = href.split("#")[0].split("?")[0]
    p = os.path.normpath(os.path.join(RADICE, h.lstrip("/")) if h.startswith("/") else os.path.join(RADICE, "scorri", h))
    return os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html"))


def link_interni(t):
    l = set(re.findall(r'(?:href|src)="([^"]+)"', t))
    l |= set(re.findall(r'carica\("(\.\./[^"]+)"', t)) | set(re.findall(r'fetch\("(\.\./[^"]+)"', t))
    return sorted(x for x in l if not re.match(r"(https?:|data:|mailto:|tel:|#|javascript:)", x) and "'+" not in x and '"+' not in x)


def futuri(lista, k):
    if k == "Cinema":
        return [(s, f) for s in lista for f in s.get("film") or []
                if any(g >= OGGI for g in (f.get("giorni") or {})) or f.get("orari")]
    if k == "Mostre":
        return [e for e in lista if (e.get("fine") or e.get("inizio") or "") >= OGGI]
    return [e for e in lista if (e.get("fino") or e.get("data") or "") >= OGGI]


def main(pagina=False):
    t = open(PAGINA, encoding="utf-8").read()
    # 1. link interni
    for h in link_interni(t):
        if not esiste(h):
            errori.append(f"link interno che non porta a niente: {h}")
    # 2. tondini e piede
    testa = t[t.index("<header"):t.index("</header>")]
    for u in GUIDE:
        if f'href="{u}"' not in testa:
            errori.append(f"manca in alto il tondino di {u}")
    for u in PIEDE:
        if u not in t:
            errori.append(f"manca in fondo il link {u}")
        elif not esiste(u):
            errori.append(f"la pagina {u} non esiste")
    # 2b. link a Places e Dinners (3/12 00:16, Stefano: «tutti i link con Places e Dinners gestiti e corretti»)
    gv = os.path.join(RADICE, "scorri", "guide_vicine.json")
    if not os.path.isfile(gv):
        errori.append("manca scorri/guide_vicine.json (scripts/guide_vicine.py)")
    else:
        com = json.load(open(gv, encoding="utf-8")).get("comuni") or {}
        for n, v in com.items():
            if v.get("p") and not re.match(r"https://achplaces\.com/#[a-z0-9-]+-[a-z]{2}$", v["p"]):
                errori.append(f"Places, link strano per {n}: {v['p']}")
            # 13/12/2026: «Dove mangiare» apre il comune nella guida nuova (#<comune>-<pv>, dall'elenco comuni.json di Dinners);
            # la sola pagina iniziale resta valida quando l'elenco non si è potuto leggere
            if v.get("d") and v["d"] != "https://achdinners.com/" and not re.match(r"https://achdinners\.com/#[a-z0-9-]+-[a-z]{2}$", v["d"]):
                errori.append(f"Dinners, link strano per {n}: {v['d']}")
        for capo in ("Bologna", "Milano", "Firenze", "Ferrara", "Ravenna", "Modena", "Forlì"):
            if not (com.get(capo) or {}).get("p"):
                errori.append(f"manca la pagina Places di {capo}")
        print(f"Link alle altre guide: {len(com)} comuni (Places {sum('p' in v for v in com.values())}, Dinners {sum('d' in v for v in com.values())})")
    # 3-4. dati e pagine evento/
    pagine = {p["nome"] for p in json.load(open(os.path.join(RADICE, "evento", "elenco.json"), encoding="utf-8"))}
    righe, attese = [], {}
    for nome, cart, sig in CITTA:
        conti = {}
        for k, f, lista in SEZ:
            p = os.path.join(RADICE, cart, f)
            if not os.path.isfile(p):
                avvisi.append(f"{nome}: manca {cart or '.'}/{f}")
                continue
            dati = futuri(leggi_js(p).get(lista) or [], k)
            if k == "Cinema":
                senza = [f["titolo"] for s, f in dati if not (f.get("biglietti") or f.get("scheda") or s.get("sito") or s.get("fonte"))]
                brutti = [x for s, f in dati for x in [f.get("biglietti") or f.get("scheda") or s.get("sito") or s.get("fonte")] if x and not x.startswith("http")]
            elif k == "Mostre":
                senza = [e["titolo"] for e in dati if not (e.get("biglietti") or e.get("sito") or e.get("fonte"))]
                brutti = [x for e in dati for x in [e.get("biglietti") or e.get("sito") or e.get("fonte")] if x and not x.startswith("http")]
            else:
                senza = [e["artista"] for e in dati if not (e.get("biglietti") or e.get("fonte"))]
                brutti = [x for e in dati for x in [e.get("biglietti") or e.get("fonte")] if x and not x.startswith("http")]
            conti[k] = (len(dati), len(senza))
            if senza:
                avvisi.append(f"{nome} · {k}: {len(senza)} senza link (es. {', '.join(senza[:3])})")
            for x in brutti[:5]:
                errori.append(f"{nome} · {k}: link che non è un indirizzo web: {x[:80]}")
            if k == "Spettacoli":
                # 14/12/2026: le «Visite guidate» la pagina le mette nella sua sezione, non fra gli spettacoli (8/12)
                dati = [e for e in dati if not re.match(r"^\s*visit[ae] guidat", e.get("artista") or "", re.I)]
                nomi = [f"{sig}-{slug(e['id'], 12)}-{slug(e['artista'])}" for e in dati]
                manca = [n for n in nomi if n not in pagine]
                # nella pagina gli spettacoli stanno fra Spettacoli e Clubs (concerti e serate nei locali): si contano insieme
                # 14/12/2026: con le repliche («date») la pagina mostra una scheda per ogni data che viene
                rep = {f"{sig}-{slug(e['id'], 12)}-{slug(e['artista'])}": (sum(1 for g in e["date"] if g >= OGGI) or 1)
                       if isinstance(e.get("date"), dict) and e["date"] else 1 for e in dati}
                attese[nome] = sum(rep[n] for n in nomi if n not in manca)
                conti["schede"] = (len(nomi) - len(manca), len(manca))
                if manca:
                    avvisi.append(f"{nome}: {len(manca)} spettacoli futuri senza pagina evento/ (es. {', '.join(manca[:2])})")
        righe.append((nome, conti))
    print("Città          " + "  ".join(f"{k[:10]:>12}" for k, _, _ in SEZ) + "   schede evento/")
    for nome, c in righe:
        print(f"{nome:14} " + "  ".join(f"{c.get(k, (0, 0))[0]:>5} (-{c.get(k, (0, 0))[1]:<3})" for k, _, _ in SEZ)
              + f"   {c.get('schede', (0, 0))[0]:>5} (-{c.get('schede', (0, 0))[1]})")
    print("(fra parentesi: senza link; per le schede: spettacoli senza pagina evento/)")
    # ultimo controllo dei link esterni fatto dall'officina
    cb = os.path.join(RADICE, "dati", "controllo_biglietti.json")
    if os.path.isfile(cb):
        d = json.load(open(cb, encoding="utf-8"))
        r = d.get("riepilogo") or d
        print(f"Link dei biglietti controllati dall'officina il {r.get('giorno')}: {r.get('link')} — {r.get('esiti')}")
    # 5. la pagina vera
    if pagina:
        prova_pagina(attese)
    for a in avvisi:
        print("  avviso:", a)
    for e in errori:
        print("  ERRORE:", e)
    print("prova_scorri:", "riuscita" if not errori else f"{len(errori)} errori")
    return 1 if errori else 0


SIGLE = {"Clubs": "k", "Spettacoli": "s", "Incontri": "i", "Mostre": "m", "Sport": "p"}


def conta_schede(pg):
    """i numeri delle schede del prototipo su «Tutto» (Tutte per le mostre)"""
    r = {}
    for nome, k in SIGLE.items():
        pg.locator("#sezioni button", has_text=nome).first.click()
        pg.wait_for_timeout(500)
        pg.locator("#tempo button", has_text=re.compile("^Tutt")).first.click()
        pg.wait_for_timeout(500)
        bt = pg.locator("#sezioni button", has_text=nome).first.inner_text().replace(nome, "")
        m = re.search(r"(\d+)", bt)
        r[k] = int(m.group(1)) if m else 0
        if "+" in bt:   # 14/12/2026: oltre 999 il pulsante scrive «999+»: il numero vero è nell'intestazione («1027 appuntamenti»)
            m2 = re.search(r"(\d[\d.]*)\s+appuntament", pg.locator("#vista").inner_text())
            if m2:
                r[k] = int(m2.group(1).replace(".", ""))
    return r


def vkey(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"\b(club|circolo|teatro|milano|bologna)\b", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def conta_dati(nome):
    """3/12/2026 (la guida di prima non c'è più): quanti appuntamenti futuri ci sono nei dati, con le stesse regole della guida
    di prima e della pagina nuova (spettacoli e serate insieme, serate saltate se quel giorno nel locale c'è uno spettacolo)"""
    cart = os.path.join(RADICE, PERCORSO[nome])
    L = lambda f, k: (leggi_js(os.path.join(cart, f)).get(k) or []) if os.path.isfile(os.path.join(cart, f)) else []  # noqa: E731
    ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    fut = lambda e: (e.get("fino") or e.get("data") or "") >= OGGI  # noqa: E731
    ev = [e for e in L("eventi.js", "eventi") if e and ISO.match(e.get("data") or "") and e.get("artista")]
    # 14/12/2026: come la pagina (costruisci, 11/12): doppione anche se un nome del luogo è più lungo («Teatro Socjale» e
    # «Teatro Socjale di Piangipane», «Mama's Club» e «Mama’s Club Ravenna»); le visite guidate non sono spettacoli.
    # Prima la prova contava quei doppioni due volte: 8 errori di conteggio (Bologna, Milano, Firenze, Ravenna, Forlì-Cesena)
    gia = {}
    for e in ev:
        gia.setdefault(e["data"], []).append(vkey(e.get("luogo")))
    def doppio(e):
        v = vkey(e["luogo"])
        return any(k == v or (len(k) >= 4 and len(v) >= 4 and (k.startswith(v) or v.startswith(k))) for k in gia.get(e["data"], []))
    se = [e for e in L("serate.js", "serate") if e and ISO.match(e.get("data") or "") and e.get("artista") and e.get("luogo")
          and not doppio(e)]
    VISITA = re.compile(r"^\s*visit[ae] guidat", re.I)
    ev = [e for e in ev if not VISITA.match(e.get("artista") or "")]
    se = [e for e in se if not VISITA.match(e.get("artista") or "")]
    # 14/12/2026: un evento con «date» (repliche sparse: Otello alla Scala, i Candlelight) la pagina lo mostra una volta per
    # ogni data (4/12/2026), non una volta sola per tutto il periodo: la prova conta allo stesso modo
    def repliche(l):
        out = []
        for e in l:
            dt = sorted(e["date"]) if isinstance(e.get("date"), dict) and e["date"] else []
            out += [dict(e, data=g, fino=g) for g in dt] if dt else [e]
        return out
    ev, se = repliche(ev), repliche(se)
    mo = [m for m in L("mostre.js", "mostre") if m and ISO.match(m.get("inizio") or "") and ISO.match(m.get("fine") or "") and m.get("titolo") and m.get("sede")]
    return {"ks": sum(map(fut, ev + se)), "i": sum(1 for e in L("incontri.js", "incontri") if e and ISO.match(e.get("data") or "") and fut(e)),
            "v": sum(1 for e in L("visite.js", "visite") if e and ISO.match(e.get("data") or "") and fut(e)),
            "m": sum(1 for m in mo if m["fine"] >= OGGI), "p": sum(1 for e in L("sport.js", "eventi") if e and ISO.match(e.get("data") or "") and fut(e))}


def prova_pagina(attese):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        avvisi.append("Playwright non c'è: pagina non aperta")
        return
    import subprocess, time
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen("http://localhost:8799/", timeout=1).close()
        raise SystemExit("ERRORE: la porta 8799 è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8799"], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit("ERRORE: il server locale sulla porta 8799 non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen("http://localhost:8799/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            for nome, _, _ in CITTA:
                pg = b.new_page(viewport={"width": 390, "height": 844})
                err = []
                pg.on("pageerror", lambda e: err.append(str(e)))
                pg.add_init_script(f"localStorage.setItem('ach-scorri',JSON.stringify({{citta:{json.dumps(nome)},sez:'s'}}))")
                pg.goto("http://localhost:8799/scorri/index.html")
                pg.wait_for_timeout(2500)
                n = 0
                for sez in ("Spettacoli", "Clubs"):
                    pg.locator("#sezioni button", has_text=sez).first.click()
                    pg.wait_for_timeout(500)
                    pg.locator("#tempo button", has_text="Tutto").first.click()
                    pg.wait_for_timeout(800)
                    for _ in range(200):   # 3/12/2026: l'elenco si disegna a pezzi mentre si scorre
                        if not pg.locator("#ancora").count():
                            break
                        pg.evaluate("(()=>{const a=document.getElementById('ancora');if(a)a.scrollIntoView()})()")
                        pg.wait_for_timeout(60)
                    n += pg.locator(".voce .scheda").count()
                    pg.evaluate("(()=>{const p=document.querySelector('#vista .elenco-pag');if(p)p.scrollTop=0})()")
                    pg.wait_for_timeout(350)
                proto = conta_schede(pg)
                gvj = json.load(open(os.path.join(RADICE, "scorri", "guide_vicine.json"), encoding="utf-8"))["comuni"]
                capo = "Forlì" if nome == "Forlì-Cesena" else nome
                for g, a2 in (("p", "https://achplaces.com/"), ("d", "https://achdinners.com/")):
                    h = pg.locator(f".tondo[data-g='{g}']").get_attribute("href")
                    atteso = (gvj.get(capo) or {}).get(g) or a2
                    if h != atteso:
                        errori.append(f"{nome}: tondino {g} porta a {h}, doveva portare a {atteso}")
                pg.close()
                # 3/12/2026: la guida di prima non c'è più; i numeri si confrontano con i dati (conta_dati, stesse regole,
                # verificata uguale alla guida di prima in tutte le città il 3/12 prima di toglierla)
                vera = conta_dati(nome)
                for k in ("i", "m", "p"):
                    if proto.get(k) != vera[k]:
                        errori.append(f"{nome} · {k}: la pagina ne conta {proto.get(k)}, i dati {vera[k]}")
                if proto.get("k", 0) + proto.get("s", 0) != vera["ks"]:
                    errori.append(f"{nome}: Clubs + Spettacoli = {proto.get('k', 0) + proto.get('s', 0)}, i dati {vera['ks']}")
                print(f"{nome}: dati {vera} · pagina {proto}")
                pg = b.new_page()
                if err:
                    errori.append(f"{nome}: errori nella pagina: {err[:2]}")
                if attese.get(nome) and n != attese[nome]:
                    errori.append(f"{nome}: la pagina mostra {n} link alla scheda, i dati ne hanno {attese[nome]}")
                print(f"pagina {nome}: {n} appuntamenti con la scheda evento/ (Spettacoli + Clubs)")
                pg.close()
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    sys.exit(main("--pagina" in sys.argv))
