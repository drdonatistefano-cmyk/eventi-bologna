#!/usr/bin/env python3
"""Prova (13/12/2026, Cobra): la verifica non dà errori falsi. Il 12/12 sera era rossa con 36 errori, ma 8 erano schede
di province spente (che nessuno vede) e 11 erano club o mostre mancanti in province accese in deroga da Stefano, che
completezza.deroghe() dice di segnalare «come avviso»."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verifica as V

ev = [("", "Bologna"), ("arezzo/", "Arezzo"), ("viterbo/", "Viterbo")]
conta = {"bologna": {"Spettacoli": 1}, "arezzo": {"Spettacoli": 2}, "asti": {"Spettacoli": 3}, "savona": {}}
assert set(V.solo_accese(conta, ev)) == {"bologna", "arezzo"}, V.solo_accese(conta, ev)

club = "club: nessuna serata invernale trovata (ricerca del 10/12/2026)"
assert V.problema_in_deroga("club: nessuna serata", club)
assert not V.problema_in_deroga("mostre: sezione vuota", club)                       # altra sezione: resta errore
assert V.problema_in_deroga("mappa: 3 schede su 50 senza punto (Spettacoli 3)", "punti in arrivo dal giro delle coordinate")
assert not V.problema_in_deroga("mappa: 20 schede su 146 senza punto", club)         # Pordenone: la deroga è sui club
assert not V.problema_in_deroga("club: nessuna serata", "")                           # senza deroga: errore
print("prova_verifica_deroghe: 6 su 6 riuscite")
