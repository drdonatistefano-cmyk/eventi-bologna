#!/usr/bin/env python3
"""Controllo dei link TicketOne (27/12/2026, Stefano: «e perché non risolviamo»). TicketOne non fa aprire le sue pagine ai
programmi, ma il suo elenco pubblico (la stessa API che cartelloni.py legge ogni domenica) dice di ogni data: numero, giorno,
teatro, se è in vendita. Ogni link TicketOne della guida si confronta con quell'elenco, senza aprire nessuna pagina:
- giusto: il numero del link è nell'elenco, con una data dentro quella della scheda;
- data diversa: il numero c'è ma il giorno è un altro (lo corregge ticketone_ponte.controlla_date al primo giro);
- esaurito: la data esiste ma non è in vendita; non trovato: neanche cercandolo per nome;
- pacchetto: il link vende il pacchetto VIP o il parcheggio: si propone il biglietto normale dello stesso giorno;
- diretto: il link porta alla pagina dell'artista e l'elenco ha la data giusta in quel comune: si propone il link di quella data.
Scrive dati/controllo_ticketone.json; «decisioni» le applica scripts/aggiorna.py a ogni giro (funzione applica) per 21 giorni.
- annullato: la scheda esce, se la fonte è TicketOne o un'agenda; se la dà il sito del teatro resta senza link («non disponibile»);
- esaurito: la scheda dice «sold out» (non se il link era di un pacchetto VIP);
- data diversa: vale la data di chi vende, se spettacolo e teatro sono gli stessi ed è l'unica; altrimenti il link si toglie;
- pagina di un altro artista («Allo Sbagliato» → Marco Mengoni): il link si toglie.
Uso: python3 scripts/controlla_ticketone.py [--git] [--senza-rete]
  --git: elenchi dal ramo origin/cartelloni della copia locale; --senza-rete: non cerca per nome ciò che manca."""
import collections, datetime, json, os, re, sys, time, urllib.parse, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC, ticketone_ponte as TP
OGGI = datetime.date.today().isoformat()
# v1/products e non v2/productGroups (27/12/2026, «sistema tutti i link»): i gruppi mostrano al massimo 5 date per artista, e delle
# tournée lunghe (Pezzali, Siani, Brachetti) 72 date vere risultavano «non trovate». Qui escono tutte, e si può chiedere un giorno.
API = "https://public-api.eventim.com/websearch/search/api/exploration/v1/products?webId=web__ticketone-it&language=it&page={}&search_term={}"
MASSIMO = 2000   # ricerche per nome in un giro


def prodotto(p, g):
    L = (p.get("typeAttributes") or {}).get("liveEntertainment") or {}; S = L.get("location") or {}
    u = p.get("url") or {}
    return {"id": str(p.get("productId")), "gruppo": str(g.get("productGroupId")), "data": (L.get("startDate") or "")[:10], "nome": p.get("name") or g.get("name") or "",
            "gruppo_nome": g.get("name") or "", "luogo": S.get("name") or "", "citta": S.get("city") or "", "provincia": S.get("state") or "", "stato": p.get("status") or "", "url": (u.get("domain") or "") + (u.get("path") or "")}


def schede(radice=RADICE):
    out = []
    for s in CC.attive(radice):
        for f, k in (("eventi.js", "eventi"), ("serate.js", "serate")):
            try:
                t = open(os.path.join(radice, CC.file_di(s, f)), encoding="utf-8").read(); lst = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))[k]
            except (OSError, ValueError, KeyError): continue   # muto: la provincia non ha quella sezione
            for e in lst:
                if "ticketone.it" in (e.get("biglietti") or "") and (e.get("fino") or e["data"]) >= OGGI:
                    out.append({"sigla": s, "id": e.get("id"), "data": e["data"], "fino": e.get("fino") or e["data"], "titolo": e.get("artista", ""),
                                "luogo": e.get("luogo", ""), "citta": e.get("citta", ""), "link": e["biglietti"], "disp": e.get("disp", ""), "fonte": e.get("fonte", "")})
    return out


def numero(u):
    m = re.search(r"ticketone\.it/(?:[a-z]{2}/)?(?:noapp/)?event/[^#?]*-(\d+)/?(?:[?#].*)?$", u or "")
    return m.group(1) if m else ""


def stesso_posto(e, p):
    """Stesso comune; o stessa provincia e stessa sala (l'Unipol Arena è a Casalecchio, TicketOne scrive Bologna)."""
    return bool(TP._parole(p["citta"]) & TP._parole(e["citta"])) or (p.get("provincia", "").lower() == e["sigla"] and TP.stesso_titolo(e["luogo"], p["luogo"]))


def normale(e, p, prodotti):
    """Il biglietto normale di chi ha in mano il pacchetto p: stesso giorno, stessa sala, stesso nome senza «package». Anche esaurito."""
    nome = PARCHEGGIO.sub(" ", PACCHETTO.sub(" ", p["nome"])) + " " + e["titolo"]
    c = {x["id"]: x for x in prodotti if x["data"] == p["data"] and x["url"] and stesso_posto(e, x) and TP.stesso_titolo(x["luogo"], p["luogo"]) and TP.stesso_titolo(x["nome"], nome)
         and not PACCHETTO.search(x["nome"]) and not PARCHEGGIO.search(x["nome"])}
    c = [x for x in c.values() if x["stato"] == "Available"] or [x for x in c.values() if x["stato"] == "SoldOut"]
    return c[0] if len(c) == 1 else None


def diretto(e, prodotti):
    """La data giusta fra quelle dell'elenco: stesso comune, stesso giorno, titolo e teatro che si somigliano. Una sola, o niente."""
    c = [p for p in prodotti if e["data"] <= p["data"] <= e["fino"] and stesso_posto(e, p)
         and TP.stesso_titolo(e["titolo"], p["nome"] + " " + p["gruppo_nome"]) and p["stato"] == "Available" and p["url"]
         and (not PACCHETTO.search(p["nome"]) or PACCHETTO.search(e["titolo"]))]
    c = [p for p in c if TP.stesso_titolo(e["luogo"], p["luogo"]) and not PARCHEGGIO.search(p["nome"])]
    primi = [p for p in c if p["data"] == e["data"]] or c
    return primi[0] if len({p["id"] for p in primi}) == 1 else None


def altro_prodotto(e, p):
    """Il numero è giusto ma vende un'altra cosa: il pacchetto VIP o il parcheggio al posto del biglietto."""
    return any(r.search(p["nome"]) and not r.search(e["titolo"]) for r in (PACCHETTO, PARCHEGGIO))


def giudica(e, per_id, extra=()):
    """(esito, prodotto) di una scheda; extra: i prodotti trovati cercando per nome."""
    n = numero(e["link"])
    if n:
        p = per_id.get(n) or next((x for x in extra if x["id"] == n), None)
        if not p: return "non trovato", None
        if altro_prodotto(e, p) and p["stato"] == "Available": return "pacchetto", p
        if not p["data"] or e["data"] <= p["data"] <= e["fino"]: return ("giusto" if p["stato"] == "Available" else "esaurito"), p
        return "data diversa", p
    p = diretto(e, list(per_id.values()) + list(extra))
    return ("diretto", p) if p else ("pagina dell'artista", None)


DUBBI = {"22427992"}   # Capodanno all'Unipol Dome: annullato nell'elenco, ma la pagina dice solo «biglietti non disponibili»
AGENDE = re.compile(r"ticketone\.it|iltaccodibacco|mentelocale|turismo|songkick|today\.it|virgilio|zero\.eu|bolognateatro")
PARCHEGGIO = re.compile(r"(?i)^\W*(?:parcheggio|parking)\b")
PACCHETTO = re.compile(r"(?i)\bpackage|\bpack\b|\bvip\b|\bpremium\b|\bupgrade\b|early entry|meet ?(?:&|and) ?greet")


# link messi dalla ricerca di TicketOne sulla pagina di un altro artista, guardati uno per uno (27/12/2026). Una regola automatica
# sbaglierebbe: «Intanto ti calmi» sta davvero sulla pagina di Beatrice Arnera.
ALTRO_ARTISTA = (("artist/u-d-o/", "lagwagon"), ("artist/a-christmas-carol/", "lupin"), ("artist/maradona-el-diego/", "gloria"), ("artist/marco-mengoni/", "allo sbagliato"))


def altro_artista(e):
    return any(l in e["link"] and t in e["titolo"].lower() for l, t in ALTRO_ARTISTA)


def chiave(link, data, citta):
    """Il numero della data su TicketOne, se c'è (lo stesso link gira con e senza codice affiliato), altrimenti il link."""
    return "|".join((numero(link) or link or "", data or "", citta or ""))


def _titoli(t):
    """Il titolo intero e, se ha un trattino, i suoi pezzi («Firenze Rocks 2027 – Placebo», «ORT – Orchestra della Toscana»)."""
    return [t] + [x for x in re.split(r"\s+[-–|]\s+|: ", t) if TP._parole(x)]


def proprio_lui(titolo, nome):
    """Più severo di stesso_titolo: tutte le parole di uno dei due (o del suo primo pezzo) stanno nell'altro."""
    n = TP._parole(nome)
    return any(x and (x <= n or n <= x) for x in (TP._parole(t) for t in _titoli(titolo)))


def senza_data(e, tutti):
    """La decisione per un link che non porta alla data della scheda (pagina dell'artista, della sala, numero sparito dall'elenco).
    27/12/2026, «sistema tutti i link»: con l'elenco intero si sa che cosa TicketOne vende quel giorno in quella sala."""
    validi = [x for x in tutti if x["url"] and x["data"] >= OGGI and stesso_posto(e, x) and not PARCHEGGIO.search(x["nome"]) and not PACCHETTO.search(x["nome"])]
    nomi = lambda x: (x["nome"], x["gruppo_nome"], re.sub(r"-?\d{5,}/?$", "", x["url"].split("/event/")[-1]).replace("-", " "))
    # per cambiare data o sala il titolo intero deve essere lo stesso («Fs: In Viaggio» non è «Il mio viaggio al fianco delle donne»)
    T0 = TP._parole(e["titolo"]); stessi = [x for x in validi if T0 and any(T0 <= TP._parole(n) or (TP._parole(n) and TP._parole(n) <= T0) for n in nomi(x)[:2])]   # non l'indirizzo: contiene anche il nome del teatro
    in_sala = lambda x: TP.stesso_titolo(x["luogo"], e["luogo"]); nei_giorni = lambda x: e["data"] <= x["data"] <= e["fino"]
    sala = [x for x in stessi if in_sala(x)]
    # nella stessa sala e nello stesso giorno basta riconoscere un pezzo del titolo, o due parole («Paolo Ruffini e Compagnia Mayor»)
    qui = [x for x in validi if in_sala(x) and nei_giorni(x) and any(proprio_lui(e["titolo"], n) or len(T0 & TP._parole(n)) > 1 for n in nomi(x) if n)]
    if not qui and e["fino"] > e["data"]: qui = [x for x in stessi if nei_giorni(x)]   # stadio con due nomi, più serate: la sala resta la nostra
    qui.sort(key=lambda x: (x["data"], x["id"]))
    aperti = [x for x in qui if x["stato"] == "Available"]
    if aperti:
        if re.search(r"/(?:artist|eventseries)/", e["link"]) and len(aperti) > 1: return None   # più repliche: la pagina le mostra tutte
        return {"fai": "link", "link": aperti[0]["url"]}
    if any(x["stato"] == "SoldOut" for x in qui): return {"fai": "esaurito", "link": next(x["url"] for x in qui if x["stato"] == "SoldOut")}
    if qui: return {"fai": "annullato" if AGENDE.search(e.get("fonte", "")) else "non disponibile"}
    if e["data"] == e["fino"]:
        altre = {x["data"]: x for x in sala if x["stato"] in ("Available", "SoldOut")}
        if len(altre) == 1: return {"fai": "data", "data": next(iter(altre)), "link": next(iter(altre.values()))["url"]}
        # stesso giorno e stessa città, ma un'altra sala (il Verdi di Firenze mette nel suo programma anche il Teatro di Fiesole)
        fuori = {x["luogo"]: x for x in stessi if x["data"] == e["data"] and x["stato"] in ("Available", "SoldOut")}
        if len(fuori) == 1:
            x = next(iter(fuori.values())); return {"fai": "sala", "sala": x["luogo"], "link": x["url"], **({"esaurito": True} if x["stato"] == "SoldOut" else {})}
    return {"fai": "togli link", "perche": "TicketOne non vende questa data"}


def decide(e, es, p, tutti):
    """La decisione per una scheda, o None. tutti: i prodotti conosciuti, per sapere se la data di chi vende è una sola."""
    if es == "diretto": return {"fai": "link", "link": p["url"]}
    if altro_artista(e) and es == "pagina dell'artista": return {"fai": "togli link", "perche": "pagina di un altro artista"}
    if es in ("pagina dell'artista", "non trovato") and "biglietti.html" not in e["link"]: return senza_data(e, tutti)
    if es == "pacchetto":
        d = normale(e, p, tutti)   # il normale è esaurito e resta solo il pacchetto: la scheda lo dice
        return {"fai": "link" if d["stato"] == "Available" else "esaurito", "link": d["url"]} if d else None
    if es == "esaurito":
        if altro_prodotto(e, p):
            d = normale(e, p, tutti)
            return {"fai": "link" if d["stato"] == "Available" else "esaurito", "link": d["url"]} if d else None
        if p["stato"] == "SoldOut": return {"fai": "esaurito"}
        if p["stato"] == "Cancelled": return {"fai": "non disponibile" if p["id"] in DUBBI or not AGENDE.search(e.get("fonte", "")) else "annullato"}
    if es == "data diversa":
        stessi = {x["data"] for x in tutti if x["data"] >= OGGI and TP.stesso_titolo(x["nome"], p["nome"]) and TP.stesso_titolo(x["luogo"], p["luogo"]) and x["citta"] == p["citta"]}
        if p["stato"] == "Available" and e["data"] == e["fino"] and stessi == {p["data"]} and TP.stesso_titolo(e["titolo"], p["nome"]) and TP.stesso_titolo(e["luogo"], p["luogo"]):
            return {"fai": "data", "data": p["data"]}
        return {"fai": "togli link", "perche": f"porta al {p['data']}"}
    return None


_DEC = None


def sale_note(sigla, memoria={}):
    """{nome della sala: (luogo, citta, indirizzo)} come sono già scritti nella guida della provincia."""
    if sigla not in memoria:
        memoria[sigla] = {}
        try:
            t = open(os.path.join(RADICE, CC.file_di(sigla, "eventi.js")), encoding="utf-8").read()
            for x in json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["eventi"]:
                if x.get("indirizzo"): memoria[sigla].setdefault(x.get("luogo", ""), (x["luogo"], x.get("citta", ""), x["indirizzo"]))
        except (OSError, ValueError, KeyError, TypeError): pass   # muto: senza sale note resta la sala della scheda
    return memoria[sigla]


def applica(e, dec=None, sigla=""):
    """Applica la decisione a una scheda. Restituisce "" (niente), "annullato" (la scheda esce) o che cosa è stato fatto."""
    global _DEC
    if "rimborsi-ticketone.it" in (e.get("biglietti") or ""): return "annullato"   # la fonte rimanda ai rimborsi: quella data non si fa più
    if dec is None:
        if _DEC is None:
            try:
                d = json.load(open(os.path.join(RADICE, "dati", "controllo_ticketone.json"), encoding="utf-8"))
                _DEC = d.get("decisioni", {}) if (datetime.date.today() - datetime.date.fromisoformat(d["giorno"])).days <= 21 else {}
            except (OSError, ValueError, KeyError): _DEC = {}   # muto: senza il controllo non si decide niente
        dec = _DEC
    d = dec.get(chiave(e.get("biglietti"), e.get("data"), e.get("citta")))
    if not d: return ""
    if d["fai"] == "annullato": return "annullato"
    if d["fai"] == "link": e["biglietti"], e["biglietti_tipo"] = d["link"], "Acquista"; return "link TicketOne alla data giusta"
    if d["fai"] == "esaurito": e["disp"] = "sold out"; e["biglietti"] = d.get("link") or e["biglietti"]; return "esaurito su TicketOne"
    if d["fai"] == "data": prima = e["data"]; e["data"] = e["fino"] = d["data"]; e["biglietti"] = d.get("link") or e["biglietti"]; return f"data di TicketOne: da {prima} a {d['data']}"
    if d["fai"] == "sala":
        e["biglietti"], e["biglietti_tipo"] = d["link"], "Acquista"
        if d.get("esaurito"): e["disp"] = "sold out"
        v = sale_note(sigla).get(d["sala"])
        if v and v[0] != e["luogo"]: prima = e["luogo"]; e["luogo"], e["citta"], e["indirizzo"] = v; e.pop("luogo_anche", None); return f"sala di TicketOne: da {prima} a {v[0]}"
        return "link TicketOne alla data giusta"
    e["biglietti"] = e["biglietti_tipo"] = ""; e["disp"] = "non disponibile" if d["fai"] == "non disponibile" else "da verificare"
    return "link TicketOne tolto: " + d.get("perche", "annullato o non in vendita")


def cerca(nome, dal="", al="", memoria={}):
    """Tutte le date con quel nome; con dal e al, solo quelle di quei giorni."""
    nome = " ".join(re.sub(r"[^\w\s'’&.]", " ", nome).split()[:5]); k = (nome, dal, al)
    if k in memoria: return memoria[k]
    out = []
    try:
        for pag in range(1, 9):
            r = urllib.request.Request(API.format(pag, urllib.parse.quote(nome)) + (f"&date_from={dal}&date_to={al}" if dal else ""), headers={"User-Agent": "Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)", "Accept": "application/json", "Accept-Language": "it-IT"})
            with urllib.request.urlopen(r, timeout=40) as x: d = json.loads(x.read())
            out += [prodotto(p, {}) for p in d.get("products", [])]
            if pag >= int(d.get("totalPages") or 1): break
            time.sleep(.5)
    except Exception as ex:
        cerca.errori.append(f"{nome}: {type(ex).__name__} {str(ex)[:80]}"); out = None
    time.sleep(.5); memoria[k] = out
    return out


cerca.errori = []


DA_CERCARE = ("non trovato", "pagina dell'artista", "pacchetto")


def main():
    per_id, senza = {}, []
    for s in CC.attive(RADICE):
        G = TP.gruppi(s, "--git" in sys.argv)
        if not G: senza.append(s)
        for g in G:
            for p in g.get("products", []): x = prodotto(p, g); per_id[x["id"]] = x
    tutti, dec = dict(per_id), {}
    S = schede(); esiti, casi, coda, stati = collections.Counter(), [], [], collections.Counter(); n = 0
    for e in S:
        es, p = giudica(e, per_id)
        if es in DA_CERCARE and "--senza-rete" not in sys.argv:
            slug = re.search(r"/(?:event|artist|eventseries)/([^/#?]+)", e["link"]); slug = re.sub(r"-?\d{5,}$", "", slug.group(1)).replace("-", " ") if slug else ""
            lordo, intero = [], True; nomi = list(dict.fromkeys(x for x in (re.split(r"\s+[-–|]\s+", e["titolo"])[0], slug) if x))
            # prima il giorno della scheda (per nome, poi per sala), poi tutte le date con quel nome: dicono se è stata spostata
            for q, giorni in [(x, (e["data"], e["fino"])) for x in nomi + [e["luogo"]] if x] + [(x, ()) for x in nomi]:
                if n >= MASSIMO: intero = False; break
                n += 1; tr = cerca(q, *giorni)
                if tr is None: intero = False; continue
                tutti.update({x["id"]: x for x in tr}); lordo += tr
                es, p = giudica(e, per_id, tr)
                if es == "pacchetto" and not normale(e, p, list(per_id.values()) + tr): continue
                if es not in ("non trovato", "pagina dell'artista"): break
            if not intero and es in ("non trovato", "pagina dell'artista"): es = "non letto"   # una ricerca mancata non toglie niente
        esiti[es] += 1
        if p: stati[p["stato"]] += 1
        coda.append((e, es, p))
        vicini = {}
        if es in ("non trovato", "pagina dell'artista") and "--senza-rete" not in sys.argv:
            nome = lambda x: f'{x["data"]} {x["nome"][:60]} @ {x["luogo"][:30]}, {x["citta"]} ({x["stato"]}) {x["url"].rstrip("/").split("-")[-1]}'
            qui = [x for x in {x["id"]: x for x in lordo}.values() if stesso_posto(e, x) and not PARCHEGGIO.search(x["nome"])]
            vicini = {"quel_giorno": [nome(x) for x in qui if e["data"] <= x["data"] <= e["fino"]][:8], "altri_giorni": sorted(nome(x) for x in qui if TP.stesso_titolo(e["titolo"], x["nome"]) and not e["data"] <= x["data"] <= e["fino"])[:6]}
        if es != "giusto": casi.append({**vicini, "esito": es, "scheda": f'{e["sigla"]} {e["id"]} {e["data"]} {e["titolo"][:50]} @ {e["luogo"][:35]}', "link": e["link"], "disp": e["disp"],
                                        **({"ticketone": {k: p[k] for k in ("data", "nome", "luogo", "citta", "stato", "url")}} if p else {})})
    for e, es, p in coda:   # alla fine, quando si conoscono tutte le date
        d = decide(e, es, p, list(tutti.values())) if es != "giusto" else None
        if d: dec[chiave(e["link"], e["data"], e["citta"])] = d
    # ciò che era annullato, o con la data o il link corretto (27/12/2026), resta deciso finché quel giorno non passa: la scheda non è più in guida (o ha già
    # la data giusta) e il controllo non la rivede, ma la fonte che la dava sbagliata può riproporla al giro dopo
    try: prima = json.load(open(os.path.join(RADICE, "dati", "controllo_ticketone.json"), encoding="utf-8")).get("decisioni", {})
    except (OSError, ValueError): prima = {}   # muto: primo controllo
    for k, d in prima.items():
        n_, giorno = k.split("|")[0], k.split("|")[1]
        if d["fai"] in ("annullato", "data", "link", "togli link", "sala") and giorno >= OGGI and k not in dec and (tutti.get(n_) or {}).get("stato") != ("Available" if d["fai"] == "annullato" else "-"): dec[k] = d
    fatti = collections.Counter(d["fai"] for d in dec.values())
    out = {"giorno": OGGI, "link": len(S), "date_in_elenco": len(per_id), "esiti": dict(esiti), "stati": dict(stati), "senza_elenco": senza, "errori": cerca.errori[:30], "fatti": dict(fatti), "decisioni": dec, "casi": casi}
    json.dump(out, open(os.path.join(RADICE, "dati", "controllo_ticketone.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("link", "date_in_elenco", "esiti", "stati", "senza_elenco", "errori", "fatti")}, ensure_ascii=False), "ricerche", n)


def applica_a_tutto():
    n = collections.Counter()
    for s in CC.attive(RADICE):
        for f, k in (("eventi.js", "eventi"), ("serate.js", "serate")):
            pf = os.path.join(RADICE, CC.file_di(s, f))
            try: t = open(pf, encoding="utf-8").read()
            except OSError: continue   # muto: la provincia non ha quella sezione
            i = t.index("="); d = json.loads(t[i + 1:].rstrip().rstrip(";")); tieni, cambiato = [], False
            for e in d[k]:
                x = applica(e, sigla=s)
                # la data o la sala giusta c'era già con lo stesso biglietto: questa è un doppione
                if x.startswith(("data di", "sala di")) and any(y is not e and y["data"] == e["data"] and numero(y.get("biglietti")) == numero(e["biglietti"]) for y in d[k]): x = "annullato"; n["doppioni della data giusta"] += 1; print("  doppione:", s, e.get("id"), e["data"], e.get("artista", "")[:45])
                if x: n[x.split(":")[0]] += 1; cambiato = True; print(" ", s, e.get("id"), e["data"], e.get("artista", "")[:45], "→", x)
                if x != "annullato": tieni.append(e)
            if cambiato: d[k] = tieni; open(pf, "w", encoding="utf-8").write(t[:i + 1] + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
    print(dict(n))


if __name__ == "__main__": applica_a_tutto() if "--applica" in sys.argv else main()
