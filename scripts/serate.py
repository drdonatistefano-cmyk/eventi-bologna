"""Serate nei club (Bologna, Milano, Firenze, riviera di Ravenna) dai calendari mensili di technoairlines.com.

Uso: python3 scripts/serate.py            (scarica e scrive serate.js e milano/serate.js)
     python3 scripts/serate.py --file X.html bo   (prova su una pagina già scaricata)

Fonte: https://www.technoairlines.com/events/<bologna|milan>/AAAA-MM (permesse dal robots.txt,
che consente esplicitamente anche ClaudeBot/Claude-User). Ogni pagina ha l'elenco completo in HTML
(titolo, locale, ora; la data è in fondo all'indirizzo della serata) e i dati strutturati
(schema.org MusicEvent) per una parte delle serate: da questi prendiamo artisti e link ai biglietti
(Resident Advisor). Si leggono il mese in corso e i due successivi, una pagina ogni 2 secondi.

Scrive window.SERATE_DATA={"aggiornato","fonte","serate":[...]} con lo stesso formato degli
eventi (genere "Serate e club"): la pagina le unisce agli spettacoli e salta quelle già presenti
(stesso giorno e stesso locale). Non tocca eventi.js.
"""
import datetime, html, json, re, sys, time, urllib.request

UA = "AchEventsGuide/1.0 (+https://achevents.com)"
CITTA = {"bo": ("bologna", "Bologna", "serate.js"), "mi": ("milan", "Milano", "milano/serate.js"),
         # 30/11/2026 (Stefano: «per Bologna Milano Faenza Firenze cerca quanti più locali modello club possibile»):
         # anche Firenze e la riviera di Ravenna (pagina «Milano Marittima» del sito: Cervia, Ravenna e lidi)
         "fi": ("florence", "Firenze", "firenze/serate.js"), "ra": ("milano-marittima", "Cervia", "ravenna/serate.js")}
# 6/12/2026: le altre città prendono la pagina dal codice «techno» in citta_cfg.py (la sonda di nuova_provincia lo prova),
# così una provincia nuova ha le serate senza toccare questo file. Le città piccole: pagina vuota = normale.
try:
    import os as _os
    sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    import citta_cfg as _CC
    for _k, _v in _CC.CITTA.items():
        if _v.get("techno") and _k not in CITTA:
            CITTA[_k] = (_v["techno"], _v["nome"], f"{_v['cartella']}/serate.js")
except ImportError:
    _CC = None
# comuni accettati per la pagina di una città (il resto di quella pagina è fuori dalla nostra provincia); vuoto = tutti
COMUNI_OK = {"ra": {"cervia", "milano marittima", "pinarella", "ravenna", "marina di ravenna", "lido di classe", "lido adriano",
                    "punta marina", "faenza", "lugo", "russi", "bagnacavallo"}}
if _CC:
    for _k in _CC.CITTA:
        if _k in CITTA and _k not in COMUNI_OK and _CC.CITTA[_k].get("techno"):
            COMUNI_OK[_k] = {c.lower() for c in _CC.comuni(_k)} | set(_CC.CITTA[_k].get("alias", {}))
NOMI_CITTA = {"": None, "Bologna": None, "Milan": None, "Milano": None, "Florence": None, "Firenze": None,
              "Milano Marittima": "Cervia", "Pinarella": "Cervia", "Marina di Ravenna": "Ravenna", "Lido di Classe": "Ravenna",
              "Lido Adriano": "Ravenna", "Punta Marina": "Ravenna"}
# frazioni e località delle province di citta_cfg → comune (es. «Lido degli Estensi» → Comacchio)
ALIAS = {a: c for v in (_CC.CITTA.values() if _CC else []) for a, c in v.get("alias", {}).items()}
# città piccole: una pagina senza serate è normale, non un allarme
PICCOLE = {"fi", "ra"} | ({k for k in (_CC.CITTA if _CC else {}) if k not in ("fi", "ra")})
SCARTA_LUOGHI = re.compile(r"^(tba|secret location.*|unnamed.*|location segreta.*)$", re.I)
# nomi dei locali come li scriviamo già nel sito
RINOMINA = {"Dumbo": "DumBO", "DURO": "Duro", "Apollo Club": "Apollo Milano", "BIKO": "Biko", "Tunnel": "Tunnel Club",
            "Kindergarten": "Kindergarten Club", "Alcatraz Milano": "Alcatraz", "Circolo Masada + Circolo Amelia": "Masada"}
# locali fuori città che conosciamo (il resto della pagina "milan" è Milano città)
COMUNE = {"Circolo Magnolia": "Segrate", "Bagno Mundial": "Bologna"}


def scarica(url):
    r = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace")


def dati_strutturati(t):
    """url della serata -> MusicEvent dei dati schema.org della pagina."""
    out = {}
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', t, re.S):
        try:
            d = json.loads(m.group(1))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("@type") == "ItemList":
            for x in d.get("itemListElement", []):
                it = x.get("item") or {}
                if it.get("url"): out[it["url"]] = it
    return out


def nomi_dal_titolo(titolo):
    """5/12/2026: chi suona, preso dal titolo quando le schede di technoairlines non lo dicono a parte (nel titolo c'è quasi
    sempre: «Maze pres. Grem, Hugo, Nico», «ORGIA TAPES with EROB, Fera», «Eclettica Xmas: DJ Rou, Ugo Leone»,
    «Prieste5s - Gilles Barberis - Araukana»). Senza nomi la scheda diceva solo «Serata di musica elettronica.»."""
    t = re.sub(r"\s+", " ", titolo or "").strip()
    m = re.search(r"\b(?:pres\.?|presents|with|w/|feat\.?|ft\.?|b2b)\s+(.+)$", t, re.I) or re.search(r"^[^:]{2,40}:\s*(.+)$", t)
    if m:
        coda = m.group(1)
    elif t.count(" - ") >= 2 or re.search(r",\s", t):
        coda = t
    else:
        return []
    pezzi = [x.strip(" .") for x in re.split(r",|\s[-–]\s|\s+&\s+|\s+b2b\s+|\s+x\s+|\s+\+\s+|\s+e\s+", coda) if x.strip(" .")]
    vieta = re.compile(r"^(tba|tbc|special guests?|guests?|more|and more|altri|xmas|nye|party|night|club|day|warm ?up|closing)$", re.I)
    return [x for x in pezzi if 1 < len(x) <= 40 and not vieta.match(x)][:5]


def descrizione_serata(titolo, luogo, artisti, ora):
    """Descrizione della serata: chi suona (dai dati della pagina o dal titolo) e dove; mai solo «Serata di musica elettronica.»."""
    nomi = artisti or nomi_dal_titolo(titolo)
    diurno = ora != "n.d." and "05:00" <= ora < "17:00"
    testa = "Evento diurno di musica elettronica" if diurno else "Serata di musica elettronica"
    if nomi:
        return f"{testa} con {', '.join(nomi[:-1]) + ' e ' + nomi[-1] if len(nomi) > 1 else nomi[0]}."
    prep = "all'" if re.match(r"^[AEIOUaeiouÈÉ]", luogo or "") else "al "
    return f"{testa} {prep}{luogo}."   # senza nomi: schede_vuote.py la conta come vuota, da completare a mano


def leggi_pagina(t, chiave):
    _, capo, _ = CITTA[chiave]
    ld = dati_strutturati(t)
    righe = []
    for url, titolo, small in re.findall(r'<a class="tev-tt" href="(https://www\.technoairlines\.com/event/[^"]+)">(.*?)</a><small>(.*?)</small>', t):
        m = re.search(r"(\d{4}-\d{2}-\d{2})/?$", url)
        if not m: continue
        data = m.group(1)
        small = html.unescape(re.sub(r"<[^>]+>", "", small)).strip()
        mo = re.match(r"^(.*?)(?: · (\d{2}:\d{2}))?$", small)
        luogo, ora = (mo.group(1).strip(), mo.group(2) or "n.d.") if mo else (small, "n.d.")
        if not luogo or SCARTA_LUOGHI.match(luogo): continue
        titolo = html.unescape(re.sub(r"<[^>]+>", "", titolo)).strip()
        if not titolo or SCARTA_LUOGHI.match(titolo): continue  # titolo ancora "TBA"
        luogo = RINOMINA.get(luogo, luogo)
        e = ld.get(url, {})
        tutti = [p.get("name", "").strip() for p in (e.get("performer") or []) if isinstance(p, dict) and p.get("name")]
        artisti = [a for a in tutti if a.lower() not in titolo.lower()][:4]
        bigl = (e.get("offers") or {}).get("url", "") if isinstance(e.get("offers"), dict) else ""
        if "awin1.com/" in bigl or re.match(r"^https?://[^/]+/?$", bigl):   # link affiliato di altri o pagina iniziale: non porta alla serata
            bigl = ""
        loc = ((e.get("location") or {}).get("address") or {}).get("addressLocality", "")
        if chiave in COMUNI_OK and loc and loc.lower() not in COMUNI_OK[chiave]:
            continue
        citta = COMUNE.get(luogo) or (NOMI_CITTA.get(loc) or capo if loc in NOMI_CITTA else ALIAS.get(loc.lower(), loc))
        desc = descrizione_serata(titolo, luogo, tutti[:5], ora)   # 5/12: tutti i nomi, anche quelli già nel titolo
        righe.append({"id": "", "data": data, "fino": data, "ora": ora, "artista": titolo, "luogo": luogo, "citta": citta,
                      "genere": "Serate e club", "tipo": "", "rassegna": "", "descrizione": desc,
                      "fonte": url, "biglietti": bigl or url, "biglietti_tipo": "Acquista" if bigl else "Info",
                      "disp": "da verificare", "disp_nota": "", "disp_verificata": "", "sito_luogo": ""})
    return righe


def mesi(n=3):
    d = datetime.date.today().replace(day=1)
    for _ in range(n):
        yield d.strftime("%Y-%m")
        d = (d + datetime.timedelta(days=32)).replace(day=1)


def scrivi(chiave, righe):
    _, capo, file = CITTA[chiave]
    oggi = datetime.date.today().isoformat()
    vis, out = set(), []
    for r in sorted(righe, key=lambda r: (r["data"], r["ora"], r["luogo"])):
        k = r["fonte"]
        if k in vis or r["data"] < oggi: continue
        vis.add(k); out.append(r)
    pref = "s" + chiave
    for i, r in enumerate(out, 1): r["id"] = f"{pref}{i:03d}"
    d = {"aggiornato": oggi, "fonte": "technoairlines.com", "serate": out}
    open(file, "w", encoding="utf-8").write("window.SERATE_DATA=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")
    luoghi = len({r["luogo"] for r in out})
    print(f"{capo}: {len(out)} serate in {luoghi} locali -> {file}")
    return out


def programmi(ch):
    """Programmi mandati dai locali per posta (dati/programmi_inviati.json), per i prossimi 3 mesi."""
    try:
        d = json.load(open("dati/programmi_inviati.json", encoding="utf-8"))
    except Exception:
        return []
    oggi = datetime.date.today()
    fine = (oggi.replace(day=1) + datetime.timedelta(days=95)).replace(day=1)
    out = []
    for L in d.get("locali", []):
        if L.get("chiave") != ch: continue
        spec = {x["data"]: x for x in L.get("speciali", [])}
        g = oggi
        while g < fine:
            ds = g.isoformat()
            x = spec.get(ds)
            if not x and str(g.weekday()) in L.get("settimana", {}):
                t, dsc = L["settimana"][str(g.weekday())]
                x = {"artista": t, "descrizione": dsc, "ora": L.get("ora", "n.d.")}
            if x:
                out.append({"id": "", "data": ds, "fino": ds, "ora": x.get("ora") or L.get("ora", "n.d."), "artista": x["artista"],
                            "luogo": L["luogo"], "citta": L["citta"], "genere": "Serate e club", "tipo": "", "rassegna": "",
                            "descrizione": x["descrizione"], "fonte": L["sito"] + "#" + ds, "biglietti": L["sito"],
                            "biglietti_tipo": "Info", "disp": "da verificare", "disp_nota": "Programma inviato dal locale",
                            "disp_verificata": "", "sito_luogo": L["sito"], "inviato": True})
            g += datetime.timedelta(days=1)
    return out


def main():
    if "--file" in sys.argv:
        i = sys.argv.index("--file"); t = open(sys.argv[i + 1], encoding="utf-8").read(); ch = sys.argv[i + 2]
        for r in leggi_pagina(t, ch)[:5]: print(r)
        print(len(leggi_pagina(t, ch)), "serate"); return
    if "--solo-programmi" in sys.argv:   # rimette i programmi inviati senza riscaricare le serate
        for ch, (slug, capo, file) in CITTA.items():
            t = open(file, encoding="utf-8").read()
            vecchie = [r for r in json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["serate"] if not r.get("inviato")]
            scrivi(ch, vecchie + programmi(ch))
        return
    errori = 0
    for ch, (slug, capo, file) in CITTA.items():
        righe, lette = [], 0
        for m in mesi():
            url = f"https://www.technoairlines.com/events/{slug}/{m}"
            try:
                righe += leggi_pagina(scarica(url), ch); lette += 1
            except Exception as ex:
                print("errore", url, ex); errori += 1
            time.sleep(2)
        if lette == 0:
            print(f"{capo}: nessuna pagina letta, lascio il file com'è"); continue
        if not righe:
            print(f"{capo}: zero serate (pagina cambiata?), lascio il file com'è"); errori += ch not in PICCOLE; continue
        scrivi(ch, righe + programmi(ch))
    sys.exit(1 if errori else 0)


if __name__ == "__main__":
    main()
