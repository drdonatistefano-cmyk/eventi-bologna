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
for x in D: print("FALLITA", x)
print("prova_locali_agenda:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
