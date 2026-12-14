"""Prova (14/12/2026) di descrizioni.dai_fatti: la frase delle schede generiche si fa solo con i fatti della scheda."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import descrizioni as D  # noqa: E402
f = D.dai_fatti({"artista": "Aida", "luogo": "Teatro Vittorio Alfieri", "citta": "Asti", "data": "2027-02-06", "ora": "21:00", "genere": "Teatro"})
assert f == "«Aida» al Teatro Vittorio Alfieri (Asti), sabato 6 febbraio alle 21.", f
s = D.dai_fatti({"artista": "Kvlto", "luogo": "Jimmy's Club", "citta": "Biella", "data": "2026-12-26", "ora": "23:30", "fonte": "https://xceed.me/it/x"})
assert s == "Serata «Kvlto» al Jimmy's Club (Biella), sabato 26 dicembre alle 23.30; biglietti su Xceed.", s
assert D.dai_fatti({"artista": "X", "luogo": "", "data": "2026-12-26"}) == ""   # senza luogo niente frase
assert not D.generica(f) and not D.generica(s), "la frase dai fatti non deve risultare generica"
print("prova_descrizioni_dai_fatti: riuscita")
