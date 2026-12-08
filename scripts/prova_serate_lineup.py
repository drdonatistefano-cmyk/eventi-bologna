#!/usr/bin/env python3
"""8/12/2026: le serate di technoairlines senza nomi nel calendario del mese prendono la lineup dalla pagina della serata
(«Lineup: DE:MA, Ireen Amnes, David August.»); senza lineup restano come sono; al massimo MAX_PAGINE_SERATA pagine per giro."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serate as S
D = []
h = '<meta name="description" content="X at Fanfulla 5/a in Rome on Thursday 17 December 2026, from 22:30. Lineup: DE:MA, Ireen Amnes, David August. 2 going.">'
if S.lineup_pagina(h) != ["DE:MA", "Ireen Amnes", "David August"]: D.append("lineup non letta")
if S.lineup_pagina('<meta name="description" content="Y at Alibi. Lineup: DEBBIE (IT). 6 going.">') != ["DEBBIE"]: D.append("sigla del paese non tolta")
if S.lineup_pagina('<meta name="description" content="Z at Cyborg in Rome, from 23:59. Tickets.">') != []: D.append("lineup inventata")
r = [{"descrizione": "Serata di musica elettronica al Fanfulla 5/a.", "fonte": "https://www.technoairlines.com/event/a", "artista": "A", "luogo": "Fanfulla 5/a", "ora": "22:30"},
     {"descrizione": "Serata di musica elettronica con Tizio.", "fonte": "https://www.technoairlines.com/event/b", "artista": "B", "luogo": "L", "ora": "22:30"}]
aperte = S.completa_nomi(r, lambda u: h, pausa=0)
if aperte != 1: D.append(f"aperte {aperte} pagine invece di 1 (solo le serate senza nomi)")
if r[0]["descrizione"] != "Serata di musica elettronica con DE:MA, Ireen Amnes e David August.": D.append(r[0]["descrizione"])
for x in D: print("FALLITA", x)
print("prova_serate_lineup: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
