"""Prova (12/12/2026, Stefano 18:34: «tutto mettilo come primo e attiva e filtra la guida su tutto, in automatico per tutti
all'interno di ogni provincia»): nel modello e in ogni pagina generata il periodo «Tutto» è il primo e quello dell'apertura,
anche per le mostre («Tutte»)."""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as C
D = []
pagine = ["scorri/index.html", "italia/index.html"] + [os.path.join(c or ".", "index.html") for n, c in C.TUTTE.values()]
for p in pagine:
    f = os.path.join(R, p)
    if not os.path.exists(f): continue
    t = open(f, encoding="utf-8").read()
    if 'stato={sez:"s",citta:"Bologna",quando:"tutto"' not in t: D.append(f"{p}: all'apertura il periodo non è «Tutto»")
    if 'var QUANDO=Object.assign({tutto:"Tutto",' not in t: D.append(f"{p}: «Tutto» non è il primo periodo")
    if 'var QUANDO_M=Object.assign({tutto:"Tutte",' not in t: D.append(f"{p}: «Tutte» non è il primo periodo delle mostre")
for d in D[:20]: print("FALLITA", d)
print("prova_periodo_tutto: " + ("riuscita" if not D else f"{len(D)} problemi")); sys.exit(1 if D else 0)
