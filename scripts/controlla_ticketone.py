#!/usr/bin/env python3
"""Controllo dei link TicketOne (27/12/2026, Stefano: «e perché non risolviamo»). TicketOne non fa aprire le sue pagine ai
programmi, ma il suo elenco pubblico (la stessa API che cartelloni.py legge ogni domenica) dice di ogni data: numero, giorno,
teatro, se è in vendita. Ogni link TicketOne della guida si confronta con quell'elenco, senza aprire nessuna pagina:
- giusto: il numero del link è nell'elenco, con una data dentro quella della scheda;
- data diversa: il numero c'è ma il giorno è un altro (lo corregge ticketone_ponte.controlla_date al primo giro);
- esaurito: la data esiste ma non è in vendita; non trovato: neanche cercandolo per nome;
- diretto: il link porta alla pagina dell'artista e l'elenco ha la data giusta in quel comune: si propone il link di quella data.
Scrive dati/controllo_ticketone.json. Uso: python3 scripts/controlla_ticketone.py [--git] [--senza-rete]
  --git: elenchi dal ramo origin/cartelloni della copia locale; --senza-rete: non cerca per nome ciò che manca."""
import collections, datetime, json, os, re, sys, time, urllib.parse, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC, ticketone_ponte as TP
OGGI = datetime.date.today().isoformat()
API = "https://public-api.eventim.com/websearch/search/api/exploration/v2/productGroups?webId=web__ticketone-it&language=it&page={}&search_term={}"
MASSIMO = 600   # ricerche per nome in un giro


def prodotto(p, g):
    L = (p.get("typeAttributes") or {}).get("liveEntertainment") or {}; S = L.get("location") or {}
    u = p.get("url") or {}
    return {"id": str(p.get("productId")), "gruppo": str(g.get("productGroupId")), "data": (L.get("startDate") or "")[:10], "nome": p.get("name") or g.get("name") or "",
            "gruppo_nome": g.get("name") or "", "luogo": S.get("name") or "", "citta": S.get("city") or "", "stato": p.get("status") or "", "url": (u.get("domain") or "") + (u.get("path") or "")}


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
                                "luogo": e.get("luogo", ""), "citta": e.get("citta", ""), "link": e["biglietti"], "disp": e.get("disp", "")})
    return out


def numero(u):
    m = re.search(r"ticketone\.it/(?:[a-z]{2}/)?(?:noapp/)?event/[^#?]*-(\d+)/?(?:[?#].*)?$", u or "")
    return m.group(1) if m else ""


def diretto(e, prodotti):
    """La data giusta fra quelle dell'elenco: stesso comune, stesso giorno, titolo e teatro che si somigliano. Una sola, o niente."""
    c = [p for p in prodotti if e["data"] <= p["data"] <= e["fino"] and TP._parole(p["citta"]) & TP._parole(e["citta"])
         and TP.stesso_titolo(e["titolo"], p["nome"] + " " + p["gruppo_nome"]) and p["stato"] == "Available" and p["url"]]
    c = [p for p in c if TP.stesso_titolo(e["luogo"], p["luogo"])]
    primi = [p for p in c if p["data"] == e["data"]] or c
    return primi[0] if len({p["id"] for p in primi}) == 1 else None


def giudica(e, per_id, extra=()):
    """(esito, prodotto) di una scheda; extra: i prodotti trovati cercando per nome."""
    n = numero(e["link"])
    if n:
        p = per_id.get(n) or next((x for x in extra if x["id"] == n), None)
        if not p: return "non trovato", None
        if not p["data"] or e["data"] <= p["data"] <= e["fino"]: return ("giusto" if p["stato"] == "Available" else "esaurito"), p
        return "data diversa", p
    p = diretto(e, list(per_id.values()) + list(extra))
    return ("diretto", p) if p else ("pagina dell'artista", None)


def cerca(nome, memoria={}):
    nome = " ".join(re.sub(r"[^\w\s'’&.]", " ", nome).split()[:5])
    if nome in memoria: return memoria[nome]
    out = []
    try:
        for pag in (1, 2, 3):
            r = urllib.request.Request(API.format(pag, urllib.parse.quote(nome)), headers={"User-Agent": "Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)", "Accept": "application/json", "Accept-Language": "it-IT"})
            with urllib.request.urlopen(r, timeout=40) as x: d = json.loads(x.read())
            out += [prodotto(p, g) for g in d.get("productGroups", []) for p in g.get("products", [])]
            if pag >= int(d.get("totalPages") or 1): break
            time.sleep(.5)
    except Exception as ex:
        cerca.errori.append(f"{nome}: {type(ex).__name__} {str(ex)[:80]}"); out = None
    time.sleep(.5); memoria[nome] = out
    return out


cerca.errori = []


def main():
    per_id, senza = {}, []
    for s in CC.attive(RADICE):
        G = TP.gruppi(s, "--git" in sys.argv)
        if not G: senza.append(s)
        for g in G:
            for p in g.get("products", []): x = prodotto(p, g); per_id[x["id"]] = x
    S = schede(); esiti, casi, diretti, stati = collections.Counter(), [], {}, collections.Counter(); n = 0
    for e in S:
        es, p = giudica(e, per_id)
        if es in ("non trovato", "pagina dell'artista") and "--senza-rete" not in sys.argv:
            slug = re.search(r"/(?:event|artist|eventseries)/([^/#?]+)", e["link"]); slug = re.sub(r"-?\d{5,}$", "", slug.group(1)).replace("-", " ") if slug else ""
            for q in dict.fromkeys(x for x in (re.split(r"\s+[-–|]\s+", e["titolo"])[0], slug) if x):
                if n >= MASSIMO: break
                n += 1; tr = cerca(q)
                if tr is None: es = "non letto"; continue
                es, p = giudica(e, per_id, tr)
                if es not in ("non trovato", "pagina dell'artista"): break
        esiti[es] += 1
        if p: stati[p["stato"]] += 1
        if es == "diretto": diretti["|".join((e["link"], e["data"], e["citta"]))] = p["url"]
        if es != "giusto": casi.append({"esito": es, "scheda": f'{e["sigla"]} {e["id"]} {e["data"]} {e["titolo"][:50]} @ {e["luogo"][:35]}', "link": e["link"], "disp": e["disp"],
                                        **({"ticketone": {k: p[k] for k in ("data", "nome", "luogo", "citta", "stato", "url")}} if p else {})})
    out = {"giorno": OGGI, "link": len(S), "date_in_elenco": len(per_id), "esiti": dict(esiti), "stati": dict(stati), "senza_elenco": senza, "errori": cerca.errori[:30], "diretti": diretti, "casi": casi}
    json.dump(out, open(os.path.join(RADICE, "dati", "controllo_ticketone.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("link", "date_in_elenco", "esiti", "stati", "senza_elenco", "errori")}, ensure_ascii=False), "ricerche", n)


if __name__ == "__main__": main()
