#!/usr/bin/env python3
"""Prova sui dati veri di tutte le città (8/12/2026, Stefano: «fai in modo che non accada più»): nessuna descrizione a
metà frase, niente dati grezzi o HTML nei testi, date sane, nessun doppione, nessun riquadro con crediti non verificati.
Più i casi finti che dimostrano che il controllo se ne accorge. Elenco completo: python3 scripts/qualita_dati.py --elenco"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qualita_dati as Q

D = []
finti = [{"id": "a", "artista": "X", "data": "2026-12-10", "luogo": "L", "descrizione": "Una frase che finisce a metà con la"},
         {"id": "b", "artista": "Y", "data": "2026-12-10", "luogo": "L", "descrizione": '{ "Id": "377"'},
         {"id": "c", "artista": "Z", "data": "2026-12-10", "fino": "2026-12-01", "luogo": "L", "descrizione": "Bene."},
         {"id": "d", "artista": "W", "data": "2026-12-10", "luogo": "L", "descrizione": "Concerto &amp; festa."},
         {"id": "e", "artista": "W", "data": "2026-12-10", "luogo": "L", "descrizione": "Doppio."},
         {"id": "f", "artista": "K", "data": "2026-12-10", "luogo": "L", "descrizione": "Bene.", "fonte": "https://t.it/k", "chi": "Anna Verdi"},
         {"id": "g", "artista": "Mestre", "data": "2026-12-11", "luogo": "Teatro Toniolo", "descrizione": "Bene."}]
tipi = {t for t, g, i, x in Q.controlla(finti, {"https://t.it/k": {"chi": "Anna Verdi", "titolo": "K"}})}
# Ultimo è il cantante, non il comune di Bolzano (10/12/2026)
if any(i == "u" for t, g, i, x in Q.controlla([{"id": "u", "artista": "Ultimo", "data": "2026-12-11", "luogo": "Unipol Arena", "descrizione": "Concerto."}])):
    D.append("«Ultimo» (il cantante) scambiato per il nome di una città")
# Norma è l'opera di Bellini e Stella uno spettacolo di prosa, non i comuni di questo nome (27/12/2026)
if any(t.startswith("titolo") for t, g, i, x in Q.controlla([{"id": "n", "artista": "Norma", "data": "2027-06-11", "luogo": "Teatro Verdi", "descrizione": "Opera."}, {"id": "s", "artista": "Stella", "data": "2027-04-02", "luogo": "Teatro Sant'Antonio", "descrizione": "Prosa."}])):
    D.append("«Norma» (l'opera) o «Stella» (lo spettacolo) scambiati per il nome di una città")
# Bono è il duo krautrock (Bono/Burattini) al Biko di Milano, non il comune sardo (10/12/2026)
if any(i == "b" for t, g, i, x in Q.controlla([{"id": "b", "artista": "Bono", "data": "2027-01-15", "luogo": "Biko", "descrizione": "Serata krautrock al Biko."}])):
    D.append("«Bono» (il duo) scambiato per il nome di una città")
for atteso in ("descrizione a metà frase", "dati grezzi nel testo", "data rotta", "entità o tag HTML", "doppione", "riquadro dai crediti non verificato", "titolo = nome di una città"):
    if atteso not in tipi: D.append(f"il controllo non vede «{atteso}»")
res = Q.tutte()
gravi = [(c, i, t, x) for c, v in res.items() for t, g, i, x in v if g]
for c, i, t, x in gravi[:15]: D.append(f"{c} {i}: {t} · {x}")
if len(gravi) > 15: D.append(f"… e altri {len(gravi) - 15}")
for x in D: print("FALLITA", x)
print("prova_qualita_dati: " + ("riuscita" if not D else "FALLITA") + f" ({len(res)} città controllate)")
sys.exit(1 if D else 0)
