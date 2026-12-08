"""Prova (7/12/2026) del lettore delle agende con un .ics per evento (locali_sito.py, metodo ics_pagine, vivipiacenza.it):
link delle pagine evento dall'elenco, calendario di ogni evento, luogo e comune dal campo LOCATION, eventi senza luogo saltati."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as L
import datetime
G = (datetime.date.today() + datetime.timedelta(days=30)).strftime("%Y%m%d")
D = []
PAG = {"https://x.it/agenda/musica": '<a href="/eventi/mogol-politeama">a</a><a href="/eventi/festa-bobbio">b</a><a href="/agenda/teatro">c</a>',
       "https://x.it/eventi/mogol-politeama.ics": "BEGIN:VEVENT\nDTSTART:" + G + "T210000\nSUMMARY:Mogol racconta\nLOCATION:Teatro Politeama\\, Via Manfredi 41\\, Piacenza\nEND:VEVENT",
       "https://x.it/eventi/festa-bobbio.ics": "BEGIN:VEVENT\nDTSTART:" + G + "T150000\nSUMMARY:Festa\nLOCATION:Piazza Duomo\\, Bobbio\nEND:VEVENT"}
L.get = lambda u, n=0: (u, PAG.get(u, ""))
L.permesso = lambda u: True
c = {"nome": "agenda", "comune": "Piacenza", "citta": "pc", "metodo": "ics_pagine", "url": ["https://x.it/agenda/musica"], "luogo_da_evento": True}
ev, esito = L.leggi(c)
if len(ev) != 1 or ev[0]["luogo"] != "Teatro Politeama" or ev[0]["comune"] != "Piacenza" or ev[0]["ora"] != "21:00":
    D.append(f"letti: {ev} {esito}")
if L.luogo_comune("Milestone Live Club - Via Musso 5 - 29122 Piacenza", {"citta": "pc"}) != ("Milestone Live Club", "Piacenza"):
    D.append("luogo e comune dall'indirizzo")
z = L.m_ics.__wrapped__ if hasattr(L.m_ics, "__wrapped__") else None
PAG["https://x.it/z.ics"] = "BEGIN:VEVENT\nDTSTART:20270115T200000Z\nSUMMARY:Michael\nEND:VEVENT"
r = L.m_ics({"url": "https://x.it/z.ics"})
if not r or r[0]["ora"] != "21:00": D.append(f"ora UTC non passata all'ora italiana: {r}")
if L.luogo_comune("Teatro Luigi Rasi, Via di Roma 39, Ravenna", {"citta": "fc"})[1] != "FUORI": D.append("un teatro di Ravenna è finito fra gli eventi di Forlì-Cesena")
PAG["https://y.it/t/"] = '<script type="application/ld+json">{"@type":"Event","name":"Piacenza | Vincenzo Schettini - Viaggio al centro della fisica","startDate":"' + G[:4] + "-" + G[4:6] + "-" + G[6:] + '","location":{"name":"Cinema Politeama Multisala","address":{"addressLocality":"Piacenza","streetAddress":"Via San Siro, 7"}}}</script>'
ev2, _ = L.leggi({"nome": "t", "citta": "pc", "metodo": "jsonld", "url": "https://y.it/t/", "luogo_da_evento": True, "titolo_dopo_barra": True})
if not ev2 or not ev2[0]["titolo"].startswith("Vincenzo Schettini") or ev2[0]["luogo"] != "Cinema Politeama Multisala": D.append(f"Tacco di Bacco: {ev2}")
import time as _t
_vec = L.leggi
L.leggi = lambda c: (_t.sleep(0.3), ([{"x": c["nome"]}], "ok"))[1]
_t0 = _t.time(); r = L.leggi_tutti([{"nome": str(i)} for i in range(8)])
L.leggi = _vec
if [x[0][0]["x"] for x in r] != [str(i) for i in range(8)] or _t.time() - _t0 > 1.5: D.append(f"lettura insieme: ordine o tempo sbagliati ({_t.time()-_t0:.1f}s)")
# 8/12/2026: pagina della stagione passata (Teatro Massimo) e titoli «Cancellato» non entrano
_vec2 = L.METODI.get("jsonld")
L.METODI["prova_anno"] = lambda c: [
    {"titolo": "Invito all'ascolto", "data": "2026-12-10", "fino": "2026-12-10", "ora": "18:00", "fonte": "", "biglietti": "", "descrizione": "10 Dicembre 18:00 Sala Onu Informazioni Mercoledì 10 dicembre 2025, ore 18", "stato": ""},
    {"titolo": "Cancellato", "data": "2027-02-14", "fino": "2027-02-14", "ora": "", "fonte": "", "biglietti": "", "descrizione": "", "stato": ""},
    {"titolo": "Concerto buono", "data": "2027-02-15", "fino": "2027-02-15", "ora": "", "fonte": "", "biglietti": "", "descrizione": "Stagione 2026-2027.", "stato": ""}]
_r, _ = L.leggi({"nome": "x", "metodo": "prova_anno", "url": "https://x.it/"})
if [e["titolo"] for e in _r] != ["Concerto buono"]: D.append(f"pagina vecchia o cancellato: {[e['titolo'] for e in _r]}")
for x in D: print("FALLITA", x)
print("prova_locali_agenda:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
