#!/usr/bin/env python3
"""Verifica dei link e delle date (22/12/2026, Stefano 11:22: «verificare i link, le info e fare in modo che tutto sia
perfetto ed aggiornato»). Il controllo della domenica (scripts/controlla_biglietti.py) apre i link dei biglietti e dice
«rotto», «data diversa»…, ma fino a oggi nessuno ne teneva conto: il 20/12 c'erano 23 link rotti e 47 date diverse da
quelle della biglietteria, ancora in guida. Qui i suoi esiti diventano decisioni, sempre uguali e scritte:

- ROTTI: il link non esiste più (404, «evento non disponibile») → si toglie dalla scheda. Si ricorda per 45 giorni, così
  il link non torna al giro dopo perché la fonte lo scrive ancora.
- GENERICI: lo stesso link su tre o più spettacoli diversi e la pagina parla d'altro (un abbonamento, uno spettacolo
  della stagione scorsa messo nel modello del sito) → si toglie da tutte; così anche il link che porta a una pagina con
  altre date o a una data passata.
- DATE: link di UNO spettacolo (il nome nel link è quello della scheda), la biglietteria scrive una sola data futura (o
  due-tre giorni di fila) diversa dalla nostra → vale la data di chi vende: la scheda si corregge.
- ALTRO SPETTACOLO (27/12/2026, «sistema tutti i link»): la pagina di UNO spettacolo messa anche su schede di giorni o province
  diversi (Gran Teatro Geox: sette spettacoli sul link di un festival di Reggio Emilia del 2025) → si toglie dalle schede che
  non hanno quel nome. E un link che ha nell'indirizzo un giorno lontano da quello della scheda non è il suo.
- QUARANTENA: una fonte con 5 o più schede smentite dalla biglietteria (date diverse, spettacoli non più in vendita), almeno
  la metà delle sue → il lettore si ferma finché non viene sistemato e delle sue schede resta solo ciò che la biglietteria
  conferma (data corretta con quella di chi vende, o link trovato giusto); il resto esce. Meglio niente che una data
  sbagliata (Teatro Comunale di Carpi, 20/12: 33 schede su 34 smentite; il suo sito scrive «22 Giugno» su ogni spettacolo).

Le decisioni stanno in dati/verifica_link.json; le applica aggiorna.py a ogni giro (una regola, un posto solo) e
pulisci_biglietti.py subito su tutti i dati già scritti.
uso: python3 scripts/verifica_link.py            (rifà le decisioni dall'ultimo controllo, senza rete)"""
import datetime, json, os, re, sys, unicodedata
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(RADICE, "dati", "verifica_link.json")
CONTROLLO = os.path.join(RADICE, "dati", "controllo_biglietti.json")
RICORDA_GIORNI = 45      # quanto si ricorda un link rotto o generico che non è più in guida
VALE_GIORNI = 21         # un controllo più vecchio di così non decide più niente
QUAR_MINIMO, QUAR_QUOTA = 5, 0.5
VUOTO = {"giorno": "", "rotti": {}, "generici": {}, "altri": {}, "date": {}, "quarantena": {}, "giusti": []}


def dominio(u):
    return urlparse(u or "").netloc.lower().replace("www.", "")


def parole(t):
    t = unicodedata.normalize("NFKD", (t or "").lower()).encode("ascii", "ignore").decode()
    return {w for w in re.findall(r"[a-z0-9]{4,}", t)}


def stesso_spettacolo(titolo, link, finale=""):
    """Vero se il link (o la pagina a cui arriva) porta nel suo indirizzo il nome dello spettacolo: almeno metà delle
    parole lunghe del titolo. Così un link messo per sbaglio su un'altra scheda non ne cambia la data."""
    pt = parole(titolo)
    if not pt: return False
    pl = parole(urlparse(link).path) | parole(urlparse(finale or "").path)
    return len(pt & pl) >= max(1, (len(pt) + 1) // 2)


PAGINA_UNICA = re.compile(r"/(?:ticket|event|evento|biglietti|acquista-biglietti)/(?:[^/]+/)*[^/?#]*[a-z]{4}")


def giorno_nel_link(link):
    """Il giorno scritto nell'indirizzo («…-24-05-2025»), o ""."""
    m = re.search(r"(?<!\d)(\d{1,2})-(\d{1,2})-(20\d\d)(?!\d)", urlparse(link or "").path)
    try: return datetime.date(int(m[3]), int(m[2]), int(m[1])).isoformat() if m else ""
    except ValueError: return ""   # muto: non era una data


def lontano(link, data, fino=""):
    """Vero se il link è di un giorno distante più di una settimana dalla scheda (un rinvio o una replica restano)."""
    g = giorno_nel_link(link)
    if not g or not data: return False
    d = lambda x: datetime.date.fromisoformat(x)
    return not d(data) - datetime.timedelta(days=7) <= d(g) <= d(fino or data) + datetime.timedelta(days=7)


def di_altri(schede):
    """{link: titoli che non c'entrano}: la pagina di uno spettacolo solo, usata da schede di giorni o province diversi."""
    per, out = {}, {}
    for s in schede:
        if PAGINA_UNICA.search(urlparse(s["link"]).path): per.setdefault(s["link"], []).append(s)
    for link, sue in per.items():
        if len({(s["sigla"], s["data"]) for s in sue}) < 2 or len({" ".join(sorted(parole(s["titolo"]))) for s in sue}) < 2: continue
        no = sorted({s["titolo"] for s in sue if parole(s["titolo"]) and not parole(s["titolo"]) & parole(urlparse(link).path)})
        if no: out[link] = no
    return out


def carica(percorso=FILE):
    try: d = json.load(open(percorso, encoding="utf-8"))
    except (OSError, ValueError): d = {}   # muto: prima volta = nessuna decisione
    return {k: d.get(k, type(v)()) for k, v in VUOTO.items()}


def schede_con_link(radice=RADICE):
    """Le schede degli Spettacoli e delle Serate con un link dei biglietti: [{sigla, titolo, data, fonte, link}]."""
    import citta_cfg as CC
    out = []
    for sigla, (_, cart) in CC.TUTTE.items():
        for f, k in (("eventi.js", "eventi"), ("serate.js", "serate")):
            try:
                s = open(os.path.join(radice, cart, f), encoding="utf-8").read()
                lst = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))[k]
            except (OSError, ValueError, KeyError): continue   # muto: la provincia non ha quella sezione
            for e in lst:
                if isinstance(e, dict) and str(e.get("biglietti") or "").startswith("http"):
                    out.append({"sigla": sigla, "titolo": e.get("artista", ""), "data": e.get("data", ""), "fonte": e.get("fonte", ""), "link": e["biglietti"]})
    return out


def decidi(casi, schede, memoria, oggi, controllati=None, giusti=None):
    """Le decisioni dal controllo dei link. casi: dal controllo (esito, link, date_pagina, finale); schede: quelle con un
    link; memoria: le decisioni di prima; controllati: i link aperti in questo controllo (None = tutti quelli delle schede)."""
    limite = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=RICORDA_GIORNI)).isoformat()
    per_link = {}
    for s in schede: per_link.setdefault(s["link"], []).append(s)
    controllati = set(per_link) if controllati is None else set(controllati)
    out = {"giorno": oggi, "rotti": {}, "generici": {}, "altri": {}, "date": {}, "quarantena": dict(memoria.get("quarantena", {})),
           "giusti": []}   # «giusti»: link che il controllo ha trovato giusti, solo quelli delle fonti in quarantena (in fondo)
    # ciò che si ricordava: resta se il link non è stato riaperto (non è più in guida perché lo abbiamo tolto) e non è scaduto
    for k in ("rotti", "generici"):
        for link, v in memoria.get(k, {}).items():
            if link not in controllati and v.get("visto", "") >= limite: out[k][link] = v
    # chi non c'entra si ricorda come i link rotti: la fonte lo riscrive a ogni giro
    for link, v in memoria.get("altri", {}).items():
        if v.get("visto", "") >= limite: out["altri"][link] = v
    for link, no in di_altri(schede).items():
        out["altri"][link] = {"dal": out["altri"].get(link, {}).get("dal", oggi), "visto": oggi, "titoli": sorted(set(no) | set(out["altri"].get(link, {}).get("titoli", [])))}
    smentite = {}   # (sigla, dominio della fonte) → schede smentite dalla biglietteria
    for c in casi:
        link, es = c.get("link", ""), c.get("esito", "")
        sue = per_link.get(link, [])
        prima = memoria.get("rotti", {}).get(link) or memoria.get("generici", {}).get(link) or {}
        if es == "rotto":
            out["rotti"][link] = {"dal": prima.get("dal", oggi), "visto": oggi, "perche": (c.get("finale") or "non esiste più")[:60]}
            for s in sue:   # conta contro la fonte solo se il link era proprio di quello spettacolo (non il link di un festival)
                if stesso_spettacolo(s["titolo"], link, c.get("finale", "")):
                    smentite.setdefault((s["sigla"], dominio(s["fonte"])), []).append(f'{s["data"]} {s["titolo"][:40]}: non più in vendita')
            continue
        if es != "data diversa": continue
        dp = sorted(d for d in c.get("date_pagina", []) if re.match(r"\d{4}-\d{2}-\d{2}$", d))
        titoli = {" ".join(sorted(parole(s["titolo"]))) for s in sue}
        di_fila = bool(dp) and (datetime.date.fromisoformat(dp[-1]) - datetime.date.fromisoformat(dp[0])).days <= 3
        if len(titoli) >= 3:
            perche = f"lo stesso link su {len(titoli)} spettacoli diversi"
        elif not dp or len(dp) > 3 or not di_fila:
            perche = "la pagina ha altre date, non la nostra"
        elif dp[-1] < oggi:
            perche = f"la pagina porta a una data passata ({dp[-1]})"
        elif not any(stesso_spettacolo(s["titolo"], link, c.get("finale", "")) for s in sue):
            perche = "il link è di un altro spettacolo"
        else:   # vale per le schede di quello spettacolo; alle altre con lo stesso link il link si toglie (applica)
            out["date"][link] = {"data": dp[0], "fino": dp[-1], "dal": oggi, "finale": c.get("finale", "")}
            for s in sue:
                if stesso_spettacolo(s["titolo"], link, c.get("finale", "")) and not dp[0] <= s["data"] <= dp[-1]:
                    smentite.setdefault((s["sigla"], dominio(s["fonte"])), []).append(f'{s["data"]} {s["titolo"][:40]}: la biglietteria dice {dp[0]}')
            continue
        out["generici"][link] = {"dal": prima.get("dal", oggi), "visto": oggi, "perche": perche}
    # quarantena: fonti smentite troppe volte
    tutte = {}
    for s in schede: tutte[(s["sigla"], dominio(s["fonte"]))] = tutte.get((s["sigla"], dominio(s["fonte"])), 0) + 1
    for (sigla, dom), el in smentite.items():
        if not dom or len(el) < QUAR_MINIMO or len(el) < QUAR_QUOTA * tutte.get((sigla, dom), 0): continue
        k = f"{sigla} {dom}"
        out["quarantena"][k] = {"dal": out["quarantena"].get(k, {}).get("dal", oggi), "visto": oggi,
                                "perche": f"{len(el)} schede su {tutte.get((sigla, dom), 0)} smentite dalla biglietteria", "esempi": sorted(el)[:5]}
    if giusti is not None:
        # 27/12/2026: «non letto» (sito lento) non è una smentita: 21 spettacoli buoni di Carpi, già corretti con la data della
        # biglietteria, stavano per uscire. Resta confermato ciò che lo era; vale anche «più date» se c'è la nostra.
        gia = set(memoria.get("giusti", [])) | set(memoria.get("date", {}))
        gs = set(giusti) | {c["link"] for c in casi if (c.get("esito") == "piu date" and set(c.get("date_guida") or []) & set(c.get("date_pagina") or []))} \
            | (gia - set(out["rotti"]) - set(out["generici"]) - set(out["date"]))   # non smentito adesso
        out["giusti"] = sorted({s["link"] for s in schede if s["link"] in gs and f'{s["sigla"]} {dominio(s["fonte"])}' in out["quarantena"]})
    else:
        out["giusti"] = [x for x in memoria.get("giusti", []) if x not in controllati]
    return out


def applica(e, sigla, decisioni):
    """Applica le decisioni a UNA scheda (e la cambia). Restituisce "" (niente), "quarantena" (la scheda esce dalla guida)
    oppure la frase di che cosa è stato fatto."""
    b = e.get("biglietti") or ""
    if f"{sigla} {dominio(e.get('fonte'))}" in decisioni.get("quarantena", {}):
        # di una fonte smentita resta solo ciò che la biglietteria conferma: la scheda con la data di chi vende (qui sotto)
        # o con il link già trovato giusto dal controllo; tutto il resto esce (22/12/2026: il sito del Teatro di Carpi
        # scrive «22 Giugno» su ogni spettacolo; le date vere sono solo sulla pagina dei biglietti)
        d = decisioni.get("date", {}).get(b)
        confermata = bool(d) and not e.get("date") and stesso_spettacolo(e.get("artista", ""), b, d.get("finale", ""))
        if not confermata and b not in decisioni.get("giusti", ()): return "quarantena"
    if not b: return ""
    for k, frase in (("rotti", "link dei biglietti rotto, tolto"), ("generici", "link dei biglietti che non porta a questa data, tolto")):
        if b in decisioni.get(k, {}):
            e["biglietti"] = ""; e["biglietti_tipo"] = ""
            if (e.get("disp") or "").lower() == "disponibile": e["disp"] = "da verificare"
            return f"{frase} ({decisioni[k][b].get('perche', '')})"
    # 27/12/2026: il sito scrive «19 dicembre» senza anno e il giorno dopo il lettore lo prende per l'anno prossimo (Teatro degli
    # Impavidi di Sarzana, cinque spettacoli del Natale 2026 messi al 2027): se il link porta l'anno prima, vale quello
    g = giorno_nel_link(b)
    if g and e.get("data") and 300 <= (datetime.date.fromisoformat(e["data"]) - datetime.date.fromisoformat(g)).days <= 430 and e.get("fino", e["data"]) == e["data"]:
        prima = e["data"]
        e["data"] = e["fino"] = f"{int(prima[:4]) - 1}{prima[4:]}" if prima[5:] != "02-29" else g
        return f"anno corretto con quello del link: da {prima} a {e['data']}"
    if e.get("artista", "") in decisioni.get("altri", {}).get(b, {}).get("titoli", ()) or lontano(b, e.get("data"), e.get("fino")):
        e["biglietti"] = ""; e["biglietti_tipo"] = ""
        if (e.get("disp") or "").lower() == "disponibile": e["disp"] = "da verificare"
        return "link dei biglietti di un altro spettacolo, tolto"
    d = decisioni.get("date", {}).get(b)
    if d and not e.get("date"):   # le schede con più date sparse («date») non si toccano
        if not stesso_spettacolo(e.get("artista", ""), b, d.get("finale", "")):   # il link è di un altro spettacolo: via il link, la data resta
            e["biglietti"] = ""; e["biglietti_tipo"] = ""
            if (e.get("disp") or "").lower() == "disponibile": e["disp"] = "da verificare"
            return "link dei biglietti di un altro spettacolo, tolto"
        # 27/12/2026: una scheda di più giorni non si riduce alla prima data in vendita («Al Cavallino Bianco», 7-8 maggio)
        if (e.get("fino") or e.get("data")) > (e.get("data") or ""): return ""
        if not d["data"] <= (e.get("data") or "") <= d["fino"]:
            prima = e.get("data"); e["data"], e["fino"] = d["data"], d["fino"]
            return f"data corretta con quella della biglietteria: da {prima} a {d['data']}"
    return ""


def in_quarantena(url, sigla, decisioni):
    """Vero se il lettore di quel sito è fermo per quella provincia (locali_sito.config lo salta)."""
    u = url if isinstance(url, str) else (url or [""])[0]
    return f"{sigla} {dominio(u)}" in decisioni.get("quarantena", {})


def aggiorna_file(controllo=None, oggi=None, radice=RADICE):
    """Rifà dati/verifica_link.json dall'ultimo controllo dei link. Restituisce le decisioni."""
    oggi = oggi or datetime.date.today().isoformat()
    try: c = controllo or json.load(open(CONTROLLO, encoding="utf-8"))
    except (OSError, ValueError): return carica()
    if not c.get("giorno") or (datetime.date.fromisoformat(oggi) - datetime.date.fromisoformat(c["giorno"])).days > VALE_GIORNI:
        return carica()   # controllo troppo vecchio: valgono le decisioni di prima
    d = decidi(c.get("casi", []), schede_con_link(radice), carica(), c["giorno"], giusti=c.get("giusti"))
    json.dump(d, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(FILE, "a").write("\n")
    return d


if __name__ == "__main__":
    d = aggiorna_file()
    print(f"verifica dei link ({d['giorno']}): {len(d['rotti'])} link rotti, {len(d['generici'])} che non portano alla data, "
          f"{len(d['date'])} date da correggere con quella della biglietteria, {len(d['quarantena'])} fonti in quarantena")
    for k, v in d["quarantena"].items(): print(f"  quarantena {k}: {v['perche']} — es. {v['esempi'][0]}")
