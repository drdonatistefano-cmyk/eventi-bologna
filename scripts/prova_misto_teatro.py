"""Prova (14/12/2026): nelle fonti «miste» (agende come mentelocale.it) commedie, spettacoli e balletti vanno in Teatro, non in «Pop».
Legge le regole da eventi_auto.py (che non si importa) e le applica a titoli veri visti nella prova del 14/12."""
import os, re, sys
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eventi_auto.py"), encoding="utf-8").read()
righe = [l for l in T.splitlines() if 'c.get("misto") and re.search(' in l]
regole = [(re.search(r're\.search\(r"(.+?)", low[ )]', l).group(1), re.search(r'g, t = "([^"]+)"', l).group(1)) for l in righe]
def genere(titolo):
    low = titolo.lower()
    for rx, g in regole:
        if re.search(rx, low): return g
    return "altro"
casi = {"Baby Reindeer, spettacolo con Francesco Mandelli": "Teatro", "Gli innamorati, commedia di Carlo Goldoni": "Teatro",
        "Lo schiaccianoci, balletto del Balletto di Milano": "Teatro", "Dopo la prova, di e con Gabriele Lavia": "altro",
        "Concerto per il Nuovo Anno": "Classica", "Concerto Tributo a Zucchero Fornaciari": "Pop e altra musica",
        "Il musical di Natale": "Teatro", "Brezmejni Rock": "Rock"}
casi["Alfabeto delle emozioni Lo spettacolo teatrale per famiglie"] = "Teatro"   # titolo + prima frase della scheda (14/12/2026)
assert 'e.get("descrizione") or ""' in T, "le agende miste devono guardare anche la prima frase della scheda"
sbagli = [(t, genere(t), g) for t, g in casi.items() if genere(t) != g]
for x in sbagli: print("SBAGLIATO:", x)
print("tutto giusto" if not sbagli else f"{len(sbagli)} sbagliati"); sys.exit(1 if sbagli else 0)
