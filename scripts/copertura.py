#!/usr/bin/env python3
"""Copertura della guida per provincia e sezione (6/12/2026, Stefano: «ricerca accurata affinché non siano rimasti fuori
club, spettacoli, mostre, sale cinematografiche … rivedi le fonti in modo strutturato»).

Incrocia il catalogo delle fonti (dati/catalogo_fonti.json: quali famiglie sono accese in ogni provincia per ogni sezione)
con i dati pubblicati (quante voci nei prossimi 30 giorni) e con il censimento dei luoghi (cinema, teatri, locali e musei
che esistono e la guida non legge). Scrive dati/COPERTURA.md: una tabella provincia × sezione con il numero di voci, le
famiglie accese e il segnale 🔴 vuota / 🟠 debole / 🟢, poi l'elenco delle caselle da riempire con la causa probabile
(nessuna famiglia accesa, famiglia accesa ma senza resa, luoghi del censimento fuori dalla guida).
Gira senza rete: python3 scripts/copertura.py (anche nel flusso «Censimento dei luoghi»). Prova: prova_copertura.py.
"""
import datetime, json, os, sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402

SEZIONI = [("spettacoli", "Spettacoli", ["eventi.js:eventi", "eventi-presto.js:eventi", "eventi-resto.js:eventi"]),
           ("mostre", "Mostre", ["mostre.js:mostre"]), ("incontri", "Incontri", ["incontri.js:incontri"]),
           ("club", "Club", ["serate.js:serate", "eventi.js:eventi", "eventi-presto.js:eventi", "eventi-resto.js:eventi"]), ("cinema", "Cinema (sale con film)", ["cinema.js:sale"])]
# sotto queste soglie (voci nei prossimi 30 giorni) la casella è debole: misure prese dalle province che vanno bene,
# ridotte per le province piccole
SOGLIA = {"spettacoli": 40, "mostre": 10, "incontri": 10, "club": 5, "cinema": 10}


def leggi_js(p):
    try:
        t = open(p, encoding="utf-8").read()
        return json.loads(t[t.index("{"):t.rindex("}") + 1])
    except (OSError, ValueError):
        return {}


def conta(base, sez, file_, oggi, fine):
    if sez == "cinema":
        d = leggi_js(os.path.join(base, "cinema.js"))
        return sum(1 for s in d.get("sale", []) if s.get("film"))
    visti, n = set(), 0
    for f in file_:
        nome, chiave = f.split(":")
        for e in leggi_js(os.path.join(base, nome)).get(chiave, []) or []:
            ini = e.get("data") or e.get("inizio") or ""
            fin = e.get("fino") or e.get("fine") or ini
            k = (e.get("id"), ini, e.get("titolo") or e.get("artista"))
            if k in visti or not ini:
                continue
            visti.add(k)
            # 31/12/2026: le serate arrivate da Xceed e dalle agende stanno in eventi.js col genere «Serate e club»: la tabella le
            # contava fra gli Spettacoli e dava Club 0 a Napoli, Rimini e altre 46 province che invece ne avevano
            if sez in ("spettacoli", "club") and nome.startswith("eventi") and (sez == "club") != ("club" in str(e.get("genere") or "").lower()): continue
            if ini <= fine and fin >= oggi:
                n += 1
    return n


def famiglie(cat, sigla, sez):
    out = []
    for f in cat["famiglie"]:
        if sez not in f["sezioni"]:
            continue
        p = f["province"]
        if p.startswith("tutte") or sigla in p.split():
            out.append(f["id"])
    return out


def censimento(sigla):
    p = os.path.join(RADICE, "dati", "censimento_luoghi", f"{sigla}.json")
    if not os.path.exists(p):
        return {}
    r = json.load(open(p, encoding="utf-8"))
    fuori = {}
    for l in r.get("luoghi", []):
        if not l.get("coperto") and l.get("priorita", 2) <= 1:
            fuori[l["cat"]] = fuori.get(l["cat"], 0) + 1
    return fuori


def tabella(oggi=None):
    oggi = oggi or datetime.date.today()
    o, f = oggi.isoformat(), (oggi + datetime.timedelta(days=30)).isoformat()
    cat = json.load(open(os.path.join(RADICE, "dati", "catalogo_fonti.json"), encoding="utf-8"))
    righe = []
    for sigla, (nome, cart) in CC.TUTTE.items():
        base = os.path.join(RADICE, cart) if cart else RADICE
        cen = censimento(sigla)
        r = {"sigla": sigla, "nome": nome, "celle": {}}
        for sez, _, file_ in SEZIONI:
            n = conta(base, sez, file_, o, f)
            fam = famiglie(cat, sigla, sez if sez != "club" else "club")
            stato = "vuota" if n == 0 else "debole" if n < SOGLIA[sez] else "ok"
            luoghi_fuori = {"spettacoli": cen.get("teatro", 0), "club": cen.get("musica", 0), "mostre": cen.get("museo", 0),
                            "cinema": cen.get("cinema", 0), "incontri": cen.get("biblioteca", 0)}[sez]
            r["celle"][sez] = {"voci": n, "famiglie": fam, "stato": stato, "luoghi_fuori": luoghi_fuori}
        righe.append(r)
    return righe


# 14/12/2026 (Stefano 17:45: «cerca di nuovo … con almeno 10 ottiche differenti … incorporato nelle regole base del lunedì»):
# le dieci ottiche con cui si cerca una sezione povera, nell'ordine in cui costano meno. Le prime sette le fanno i giri
# automatici (gratis, repository pubblico); l'ottava e la nona sono ricerche della chat; la decima è la posta.
OTTICHE = [
    ("aggregatori nazionali", "Tacco di Bacco, Xceed, Cose di Casa, arte.it, Ticketmaster: accesi per tutte le province"),
    ("giornale cittadino", "agenda Citynews (scripts/citynews.py, metodo «citynews»): 55 città"),
    ("circuito regionale", "registro regione per regione in dati/catalogo_fonti.json («circuiti») e in testa a dati/COPERTURA.md: prima si chiude quello"),
    ("calendario del sito", "per ogni teatro, club, museo o biblioteca: /events.ics, ?ical=1, The Events Calendar (tribe), dati schema.org"),
    ("pagina a righe o a schede", "metodi «righe», «elenco», «atcl», «ertfvg», «sardegna_turismo» in locali_sito.py"),
    ("pagine di zona", "technoairlines (north-italy, central-italy, south-italy, sicily, sardinia) e località per le serate"),
    ("biglietterie", "DICE, Ticketmaster/TicketOne, Vivaticket, Ciaotickets: pagine del luogo o dell'organizzatore"),
    ("censimento dei luoghi", "luoghi che esistono (OpenStreetMap, Comuni) e la guida non legge: cercarne il calendario"),
    ("agende del Comune e del turismo", "pagine eventi dei Comuni, uffici turistici e regioni (sardegnaturismo, visitromagna…)"),
    ("posta", "lettere approvate a musei, biblioteche e club (contatti/elenchi/events-*): i programmi arrivano e si caricano da soli"),
]


# 15/12/2026 (Stefano 09:53: «non esiste una singola mostra a Matera? … rimettere in discussione le modalità di ricerca ed
# introdurre almeno 10 metodi con ottiche e meccanismi diversi»): i canali delle MOSTRE, ognuno con un meccanismo diverso.
# «acceso» = gira da solo ogni lunedì in eventi_auto.py (accanto, la funzione).
OTTICHE_MOSTRE = [
    ("portale d'arte per provincia", "arte.it, calendario per provincia", "acceso: arte"),
    ("elenco ufficiale di un giornale d'arte", "Artribune, /wp-json/wp/v2/event cercato per città + dati schema.org della scheda", "acceso: artribune_mostre"),
    ("banca dati dello Stato", "Ministero della Cultura, ricerca eventi dei musei statali per regione (modulo col gettone), tenute le schede della provincia", "acceso: mic_mostre"),
    ("calendario mensile per provincia", "Cose di Casa, una pagina al mese per provincia + scheda schema.org", "acceso: cosedicasa_mostre"),
    ("giornale cittadino", "Citynews (55 città), sezione mostre", "acceso: citynews_mostre"),
    ("agenda regionale", "Il Tacco di Bacco (Puglia, Basilicata), Visit Romagna, Bologna Welcome, Ferrara Info, Visit Modena", "acceso: tacco_mostre, visitromagna, portale"),
    ("calendario del museo", "il calendario ICS o i dati schema.org pubblicati dal museo stesso (dati/musei_sito.json)", "acceso: musei_mostre"),
    ("censimento dei musei", "musei e gallerie di OpenStreetMap e del Ministero nella provincia: per ognuno si cerca il calendario (esplora_siti.py) e si aggiunge a musei_sito.json", "mensile: censimento_luoghi.yml"),
    ("ricerca per nome della sede", "i musei del censimento cercati per nome su Artribune e arte.it (non solo il nome della città)", "da accendere"),
    ("posta", "lettera approvata a musei e biblioteche: i programmi arrivano per posta e si caricano da soli", "approvata il 14/12 (lettera «3 Events Musei e biblioteche»): la spedisce il giro della posta della coordinazione"),
]


METODI_CIRCUITO = ("circuito", "atcl", "ertfvg")
APERTI = ("da fare", "chiuso", "da cercare")


def circuiti(cat=None, legge=None):
    """26/12/2026 (Stefano: «Possibile che li trovi solo adesso? Consolida le fonti»): il circuito teatrale di ogni regione, con
    lo stato e le date lette nell'ultimo giro. «caduto» = un circuito che legge da solo e ha dato zero in tutte le sue province."""
    cat = cat or json.load(open(os.path.join(RADICE, "dati", "catalogo_fonti.json"), encoding="utf-8"))
    if legge is None:
        conf = json.load(open(os.path.join(RADICE, "dati", "locali_sito.json"), encoding="utf-8"))
        def legge(r):
            sito = r["sito"].split("//")[1].split("/")[0].replace("www.", ""); n, letto = 0, False
            for s in r["province"].split():
                nomi = {c["nome"] for c in conf.get(s, []) if sito in str(c["url"])}
                rep = (leggi_json(f"auto_{s}.json").get("fonti") or {}).get("siti dei locali") or {}
                for k, v in rep.items():
                    if k in nomi: n += int(v.get("sul_sito") or 0); letto = True
            return n if letto else None
    out = []
    for r in cat["circuiti"]["regioni"]:
        n = legge(r) if r["stato"] == "letto" else None
        out.append(dict(r, date=n, caduto=n == 0))
    return out


def modelli_caduti(oggi=None):
    """26/12/2026: le pagine di stagione lette «a modello» (una riga di locali_sito.json per teatro) che da ottobre a marzo non danno
    più nessuna data: la pagina è cambiata o la stagione nuova ha un altro indirizzo. E le stagioni lette in chat, se finite."""
    oggi = oggi or datetime.date.today()
    if not (oggi.month >= 10 or oggi.month <= 3): return []
    conf = json.load(open(os.path.join(RADICE, "dati", "locali_sito.json"), encoding="utf-8")); out = []
    for s, voci in conf.items():
        if not isinstance(voci, list): continue
        rep = (leggi_json(f"auto_{s}.json").get("fonti") or {}).get("siti dei locali") or {}
        out += [f"{c['nome']} ({s})" for c in voci if c.get("metodo") == "modello" and not c.get("ferma") and c["nome"] in rep and not rep[c["nome"]].get("sul_sito")]
    return out


def leggi_json(nome):
    try: return json.load(open(os.path.join(RADICE, "dati", nome), encoding="utf-8"))
    except (OSError, ValueError): return {}   # muto: una provincia mai letta non ha ancora il suo registro


def scrivi(righe, oggi=None):
    oggi = oggi or datetime.date.today()
    seg = {"vuota": "🔴", "debole": "🟠", "ok": "🟢"}
    t = ["# Copertura della guida per provincia e sezione", "",
         f"Scritto da `scripts/copertura.py` il {oggi.isoformat()} (voci dei prossimi 30 giorni; cinema = sale con film). "
         "Famiglie di fonti: `dati/catalogo_fonti.json`. Luoghi fuori: dal censimento dei luoghi (con sito o in due fonti).", "",
         "| Provincia | " + " | ".join(t_ for _, t_, _ in SEZIONI) + " |", "|---|" + "---|" * len(SEZIONI)]
    for r in righe:
        t.append(f"| {r['nome']} | " + " | ".join(f"{seg[c['stato']]} {c['voci']}" for c in r["celle"].values()) + " |")
    t += ["", "## Circuiti teatrali, regione per regione (la prima fonte degli spettacoli)", "",
          "Prima di dire che una provincia ha pochi spettacoli si chiudono le righe 🔴 della sua regione. Registro: `dati/catalogo_fonti.json`, voce «circuiti».", "",
          "| Regione | Circuito | Stato | Date lette | Nota |", "|---|---|---|---|---|"]
    for c in circuiti():
        s = "🔴 caduto a zero" if c["caduto"] else ("🔴 " if c["stato"] in APERTI else "🟠 " if c["stato"] == "a mano" else "🟢 ") + c["stato"]
        t.append(f"| {c['regione']} | {c['nome'] or '—'} | {s} | {'—' if c['date'] is None else c['date']} | {c['nota']} |")
    conf = json.load(open(os.path.join(RADICE, "dati", "locali_sito.json"), encoding="utf-8"))
    mod = sum(1 for v in conf.values() if isinstance(v, list) for c in v if c.get("metodo") == "modello")
    t += ["", f"Teatri letti uno per uno, con la pagina della loro stagione: {mod}. Muti nell'ultimo giro: {', '.join(modelli_caduti(oggi)) or 'nessuno'}."]
    # la tabella qui sopra guarda 30 giorni: una stagione teatrale ne dura 180, e il vuoto da febbraio in poi non si vedeva
    lunga = (oggi + datetime.timedelta(days=180)).isoformat()
    poveri = sorted((conta(os.path.join(RADICE, CC.TUTTE[r["sigla"]][1]) if CC.TUTTE[r["sigla"]][1] else RADICE, "spettacoli", SEZIONI[0][2],
                           (oggi + datetime.timedelta(days=31)).isoformat(), lunga), r["nome"]) for r in righe)
    t += ["", "## Spettacoli da 31 a 180 giorni: le venti province più povere", "", ", ".join(f"{n} {k}" for k, n in poveri[:20])]
    t += ["", "## Caselle da riempire", ""]
    for r in righe:
        for sez, c in r["celle"].items():
            if c["stato"] == "ok":
                continue
            causa = "nessuna famiglia di fonti accesa per questa sezione" if not c["famiglie"] else \
                f"famiglie accese ({', '.join(c['famiglie'])}) ma con poca resa"
            if c["luoghi_fuori"]:
                causa += f"; {c['luoghi_fuori']} luoghi del censimento fuori dalla guida"
            t.append(f"- {seg[c['stato']]} **{r['nome']} · {sez}** ({c['voci']} voci): {causa}")
    t += ["", "## Le dieci ottiche per una casella povera (in ordine di costo)", ""]
    t += [f"{i}. **{n}**: {d}" for i, (n, d) in enumerate(OTTICHE, 1)]
    t += ["", "## Le dieci ottiche delle mostre (15/12/2026)", ""]
    t += [f"{i}. **{n}**: {d} — _{s}_" for i, (n, d, s) in enumerate(OTTICHE_MOSTRE, 1)]
    t += ["", "Una casella resta in deroga (`dati/citta_attive.json`) solo dopo aver provato tutte le ottiche: il motivo scrive quali."]
    open(os.path.join(RADICE, "dati", "COPERTURA.md"), "w", encoding="utf-8").write("\n".join(t) + "\n")
    return t


if __name__ == "__main__":
    if "--caduti" in sys.argv:   # per l'allarme del lunedì (ripasso.yml): i circuiti che non danno più niente
        print("; ".join([f"{c['regione']} ({c['nome']})" for c in circuiti() if c["caduto"]] + modelli_caduti())); sys.exit(0)
    print("\n".join(scrivi(tabella())[:16]))
