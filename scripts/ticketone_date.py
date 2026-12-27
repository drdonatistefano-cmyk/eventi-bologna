#!/usr/bin/env python3
"""Tutte le date di uno spettacolo su TicketOne (27/12/2026, Stefano: «Sì» alla correzione della raccolta).

L'elenco che cartelloni.py legge ogni domenica (v2/productGroups) mostra al massimo 5 date per artista: delle tournée lunghe la
guida conosceva solo le prime, e una serie di repliche finiva alla quinta. L'elenco dei singoli biglietti (v1/products) le dà
tutte, chiedendolo per gruppo (product_group_id, 50 per pagina).

  completa(g, provincia)  riempie g["products"] con tutte le date in quella provincia; g["productCount"] diventa il loro numero
  serie(P)                raggruppa i biglietti in schede: repliche di fila nella stessa sala = una scheda «dal… al…»
Uso: python3 scripts/ticketone_date.py --git FILE.json   tutte le date dei gruppi già raccolti (ramo cartelloni), per i confronti
Prova: scripts/prova_ticketone_date.py."""
import datetime, json, os, sys, time, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
API = "https://public-api.eventim.com/websearch/search/api/exploration/v1/products?webId=web__ticketone-it&language=it&top=50&sort=DateAsc&in_stock=true&product_group_id={}&page={}"
PAGINE = 12        # 600 date: oltre è un museo, non uno spettacolo
GIORNI_FERMI = 2   # fra due repliche della stessa serie possono passare due giorni (il lunedì di riposo)


def _le(p): return ((p.get("typeAttributes") or {}).get("liveEntertainment") or {})
def giorno(p): return (_le(p).get("startDate") or "")[:10]
def sala(p): return ((_le(p).get("location") or {}).get("name") or "").strip()
def citta(p): return ((_le(p).get("location") or {}).get("city") or "").strip()
def provincia(p): return ((_le(p).get("location") or {}).get("state") or "").strip()


def leggi(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)", "Accept": "application/json", "Accept-Language": "it-IT"})
    with urllib.request.urlopen(r, timeout=40) as x: return json.loads(x.read())


def tutte(gid, leggi=leggi, pausa=.4):
    """Tutti i biglietti di un gruppo, o None se una pagina non si legge (meglio l'elenco corto che uno a metà)."""
    out = []
    for pag in range(1, PAGINE + 1):
        try: d = leggi(API.format(gid, pag))
        except Exception as e:
            print(f"ticketone_date: gruppo {gid} p.{pag} non letto ({type(e).__name__})"); return None
        out += d.get("products") or []
        time.sleep(pausa)
        if pag >= int(d.get("totalPages") or 1): break
    return out


def mostra(g):
    return any(c.get("name", "").startswith(("Mostre", "Musei")) or (c.get("parentCategory") or {}).get("name", "").startswith("Mostre") for c in g.get("categories") or [])


def completa(g, tiene=lambda p: True, leggi=leggi):
    """Riempie il gruppo con tutte le sue date. tiene: quali restano (quelle in provincia). Restituisce quante ne ha aggiunte."""
    if mostra(g) or (g.get("productCount") or 0) <= len(g.get("products") or []): return 0
    P = tutte(g["productGroupId"], leggi)
    if P is None: return 0
    P = [p for p in P if tiene(p)]
    prima = {p.get("productId") for p in g.get("products") or []}
    P += [p for p in g.get("products") or [] if p.get("productId") not in {x.get("productId") for x in P} and tiene(p)]
    P.sort(key=lambda p: _le(p).get("startDate") or "")
    if not P: return 0
    g["products"], g["productCount"] = P, len(P)
    return len({p.get("productId") for p in P} - prima)


def serie(P):
    """I biglietti di uno spettacolo → liste, una per scheda. Stessa sala e giorni vicini: una serie sola se i giorni sono
    almeno tre; altrimenti una scheda per giorno. Due spettacoli nello stesso giorno contano una volta."""
    per_sala = {}
    for p in sorted(P, key=lambda p: _le(p).get("startDate") or ""):
        L = per_sala.setdefault((sala(p).lower(), citta(p).lower()), [])
        if not L or giorno(L[-1]) != giorno(p): L.append(p)
    out = []
    d = datetime.date.fromisoformat
    for L in per_sala.values():
        blocco = [L[0]]
        for p in L[1:] + [None]:
            if p is not None and (d(giorno(p)) - d(giorno(blocco[-1]))).days <= GIORNI_FERMI + 1: blocco.append(p); continue
            out += [blocco] if len(blocco) >= 3 else [[x] for x in blocco]
            blocco = [p]
    return sorted(out, key=lambda b: giorno(b[0]))


def main():
    import citta_cfg as CC, ticketone_ponte as TP
    G = {}
    for s in CC.attive(os.path.dirname(QUI)):
        for g in TP.gruppi(s, "--git" in sys.argv):
            if not mostra(g): G.setdefault(str(g["productGroupId"]), g)
    out, t0 = {}, time.time()
    for i, k in enumerate(G):
        P = tutte(k, pausa=.15)
        if P is not None: out[k] = [[p.get("productId"), _le(p).get("startDate", "")[:16], p.get("name", ""), sala(p), citta(p), provincia(p), p.get("status", ""), p["url"]["path"]] for p in P]
        if i % 200 == 0: print(i, len(G), round(time.time() - t0), flush=True)
    json.dump(out, open(sys.argv[-1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("gruppi", len(G), "letti", len(out), "date", sum(map(len, out.values())))


if __name__ == "__main__": main()
