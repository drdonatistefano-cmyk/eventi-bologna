"""Prova (12/12/2026): un lettore con «dai_fatti» scrive per le serate senza descrizione una frase dai soli fatti
(titolo, luogo, comune, giorno, ora) che non è tra le descrizioni generiche di descrizioni.py."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import descrizioni as DS
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "locali_sito.py"), encoding="utf-8").read()
assert 'c.get("dai_fatti")' in src and 'luogo or c.get("nome")' in src   # anche i lettori di un locale solo (Astro, Capitol)
f = "«Night Fever», serata al Soda Pops (Bologna), sabato 19 dicembre dalle 23:30. Il programma è sull'agenda ViviBO."
assert not any(re.search(g, f) for g in DS.GENERICHE), "la frase dai fatti risulta generica"
print("prova_dai_fatti: riuscita")
