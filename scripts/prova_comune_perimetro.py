"""Prova (8/12/2026): nelle agende con il luogo nell'evento (Tacco di Bacco, vivipiacenza, Xceed) Bologna e Milano sono
riconosciute come comuni della propria provincia (prima tutto il Tacco di Bologna finiva «fuori provincia»), e una città di
un'altra provincia resta fuori."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as L
D = []
for sede, s, att in [("Teatro Duse, Via Cartoleria 42, Bologna", "bo", "Bologna"), ("Teatro Comunale, Imola", "bo", "Imola"),
                     ("Arcimboldi, Milano", "mi", "Milano"), ("Teatro Alighieri, Ravenna", "bo", "FUORI"), ("Teatro Duse, Bologna", "fe", "FUORI"),
                     ("Teatro Regio, Torino", "to", "Torino")]:
    r = L.luogo_comune(sede, {"citta": s})[1]
    if r != att: D.append(f"{sede} ({s}) → {r}, atteso {att}")
for x in D: print("FALLITA", x)
print("prova_comune_perimetro:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
