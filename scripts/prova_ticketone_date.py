"""Prova (27/12/2026) di scripts/ticketone_date.py: tutte le date di uno spettacolo, senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ticketone_date as T
N = [0]
def P(d, nome="Il musical", sala="Teatro Prova", citta="Roma", ora="21:00", stato="RM"):
    N[0] += 1; i = str(90000000 + N[0])
    return {"productId": i, "name": nome, "status": "Available", "url": {"domain": "https://www.ticketone.it", "path": f"/event/x-{i}/"}, "typeAttributes": {"liveEntertainment": {"startDate": f"{d}T{ora}:00+01:00", "location": {"name": sala, "city": citta, "state": stato}}}}
def G(PP, nome="Il musical", cat="Musical e varietà", n=None): return {"productGroupId": "7", "name": nome, "description": "", "productCount": n or len(PP), "products": PP, "url": {"domain": "https://www.ticketone.it", "path": "/artist/x/"}, "categories": [{"name": "Teatro"}, {"name": cat, "parentCategory": {"name": "Teatro"}}]}
def S(d, f="", nome="Il musical", luogo="Teatro Prova", **k): return {"id": "e1", "data": d, "fino": f or d, "ora": "21:00", "artista": nome, "luogo": luogo, "citta": "Roma", "biglietti": "", **k}
g = [f"2098-03-{x:02d}" for x in range(1, 31)]; O = "2098-01-01"
# 1. l'elenco intero: due pagine; se una non si legge resta quello corto
pag = {1: {"products": [P(x) for x in g[:6]], "totalPages": 2}, 2: {"products": [P(g[6])], "totalPages": 2}}
x = G([P(g[0]), P(g[1])], n=7); assert T.completa(x, leggi=lambda u: pag[int(u.rsplit("=", 1)[1])]) >= 5 and x["productCount"] == len(x["products"])
x = G([P(g[0])], n=9)
def rotto(u): raise OSError("no")
assert T.completa(x, leggi=rotto) == 0 and len(x["products"]) == 1
assert "product_group_id" in T.API and "v1/products" in T.API
# 2. repliche di fila = una scheda; con il lunedì di riposo ha i suoi giorni
n, a = T.nuove_schede([G([P(x) for x in g[:4]])], [], "rm", O); assert [(e["data"], e["fino"]) for e in n] == [(g[0], g[3])] and "date" not in n[0]
n, a = T.nuove_schede([G([P(x) for x in g[:4] + g[5:7]])], [], "rm", O); assert len(n) == 1 and len(n[0]["date"]) == 6 and g[4] not in n[0]["date"]
n, a = T.nuove_schede([G([P(x) for x in (g[0], g[1])])], [], "rm", O); assert len(n) == 2, "due sere = due schede"
n, a = T.nuove_schede([G([P(x) for x in (g[0], g[7], g[14], g[21])])], [], "rm", O); assert len(n) == 1 and len(n[0]["date"]) == 4, "ogni domenica: una scheda sola"
# 3. quella in guida si allunga, non si raddoppia
e = S(g[0], g[4]); n, a = T.nuove_schede([G([P(x) for x in g[:9]])], [e], "rm", O); assert not n and len(a) == 1 and e["fino"] == g[8]
n, a = T.nuove_schede([G([P(x) for x in g[:4]])], [S(g[0], g[3])], "rm", O); assert not n and not a
# 4. altro teatro, altra provincia, Svizzera
n, a = T.nuove_schede([G([P(g[0], sala="Teatro Diverso")])], [S(g[0], nome="Altro")], "rm", O); assert len(n) == 1
assert not T.nuove_schede([G([P(g[0], citta="Milano")])], [], "rm", O)[0] and not T.nuove_schede([G([P(g[0], citta="Locarno", stato="CH")])], [], "ch", O)[0]
# 5. pacchetti e parcheggi no; una rassegna prende il nome dello spettacolo, o non entra
assert not T.nuove_schede([G([P(g[0], nome="Il musical - VIP Package"), P(g[0], nome="PARCHEGGIO Teatro Prova")])], [], "rm", O)[0]
n, a = T.nuove_schede([G([P(g[0], nome="Barbara Foria"), P(g[8], nome="Rassegna Prova")], nome="Rassegna Prova")], [], "rm", O); assert [e["artista"] for e in n] == ["Barbara Foria"]
# 6. stessa sala e stessa ora con un altro titolo: c'è già; il pomeriggio no
assert not T.nuove_schede([G([P(g[0])])], [S(g[0], nome="Titolo diverso")], "rm", O)[0]
assert len(T.nuove_schede([G([P(g[0], ora="16:00")])], [S(g[0], nome="Titolo diverso")], "rm", O)[0]) == 1
n = T.nuove_schede([G([P(g[0])])], [], "rm", O)[0]; import descrizioni as D; assert not D.generica(n[0]["descrizione"]), n[0]["descrizione"]
print("prova_ticketone_date: riuscita")
