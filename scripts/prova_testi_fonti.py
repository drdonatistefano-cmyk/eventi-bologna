"""Prova (8/12/2026) di scripts/testi_fonti.py: dalla pagina escono titolo, og:description e paragrafi lunghi; TicketOne non si apre."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import testi_fonti as T
D = []
p = '<title>Amleto | Teatro</title><meta property="og:description" content="Il principe di Danimarca &amp; i suoi dubbi."><p>corto</p><p>' + "Un paragrafo lungo abbastanza da essere tenuto come materiale per scrivere la scheda. " + '</p>'
t = T.testo(p)
if "Amleto | Teatro" not in t or "principe di Danimarca & i suoi" not in t or "corto" in t or "paragrafo lungo" not in t: D.append(f"testo: {t}")
if "non si apre" not in T.leggi("https://www.ticketone.it/artist/x/"): D.append("TicketOne aperto")
for x in D: print("FALLITA", x)
print("prova_testi_fonti:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
