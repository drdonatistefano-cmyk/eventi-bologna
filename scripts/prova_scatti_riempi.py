#!/usr/bin/env python3
"""Prova degli scatti nel caricamento dell'elenco (13/12/2026, coordinamento; Stefano «vanno a scatti, si bloccano»).
Prima ogni scorrimento aggiungeva fino a 20 pezzi da 80 eventi in un colpo: telefono fermo fino a 0,15 s (390 px, CPU x4).
Ora riempi() aggiunge al massimo 16 eventi per fotogramma (requestAnimationFrame). Controlla il modello e le pagine generate.
29/12/2026: riempi() segna anche quando si è scorso l'ultima volta (le righe si preparano a pagina ferma, prova_fluidita.py)."""
import glob, os, re, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori = []
pagine = [os.path.join(RADICE, "scorri", "index.html")] + sorted(glob.glob(os.path.join(RADICE, "*", "index.html"))) + [os.path.join(RADICE, "index.html")]
viste = 0
for f in pagine:
    if not os.path.exists(f):
        continue
    t = open(f, encoding="utf-8").read()
    if "function riempi" not in t:
        continue
    viste += 1
    nome = os.path.relpath(f, RADICE)
    if "n++<20" in t or "PEZZO*2));fatte+=PEZZO*2" in t:
        errori.append(f"{nome}: riempi() aggiunge ancora molti pezzi in un colpo")
    if not re.search(r"function riempi\(\)\{(?:fermo=performance\.now\(\);)?if\(!rq\)rq=requestAnimationFrame\(riempi1\)[;}]", t):
        errori.append(f"{nome}: riempi() non aspetta il fotogramma")
    for m in re.finditer(r"pezzo\(fatte,fatte\+(\d+)\)\);fatte\+=\1", t):
        if int(m.group(1)) > 16:
            errori.append(f"{nome}: {m.group(1)} eventi per fotogramma (al massimo 16)")
if not viste:
    errori.append("nessuna pagina con riempi(): la prova va aggiornata")
for e in errori[:20]:
    print("NO  ", e)
print(f"prova_scatti_riempi: {viste} pagine,", "riuscita" if not errori else f"{len(errori)} errori")
sys.exit(1 if errori else 0)
