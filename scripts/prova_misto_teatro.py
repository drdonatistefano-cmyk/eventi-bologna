"""Prova (14/12/2026, aggiornata il 17/12 alle regole in regole_auto.genere_evento): nelle fonti «miste» (agende come mentelocale.it) commedie, spettacoli e balletti vanno in Teatro, non in «Pop».
Legge le regole da eventi_auto.py (che non si importa) e le applica a titoli veri visti nella prova del 14/12."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "regole_auto.py"), encoding="utf-8").read()
# 17/12/2026: dal 16/12 le regole stanno in regole_auto.genere_evento (prima erano righe di eventi_auto.py che questa prova
# leggeva come testo): la prova chiama la funzione vera; ciò che non è riconoscibile in un'agenda mista resta fuori («altro»)
TIPO_G = {"Rock": "Concerto rock", "Jazz": "Concerto jazz", "Classica": "Concerto di musica classica", "Pop e altra musica": "Concerto"}
def genere(titolo):
    r = RA.genere_evento({"misto": True}, {"titolo": titolo, "descrizione": "", "ora": "21:00"}, TIPO_G, lambda n: None)
    return "altro" if isinstance(r, str) else r[0]
casi = {"Baby Reindeer, spettacolo con Francesco Mandelli": "Teatro", "Gli innamorati, commedia di Carlo Goldoni": "Teatro",
        "Lo schiaccianoci, balletto del Balletto di Milano": "Teatro", "Dopo la prova, di e con Gabriele Lavia": "altro",
        "Concerto per il Nuovo Anno": "Classica", "Concerto Tributo a Zucchero Fornaciari": "Pop e altra musica",
        "Il musical di Natale": "Teatro", "Brezmejni Rock": "Rock"}
casi["Alfabeto delle emozioni Lo spettacolo teatrale per famiglie"] = "Teatro"   # titolo + prima frase della scheda (14/12/2026)
assert '(e.get("descrizione") or "")[:200]' in T, "le agende miste devono guardare anche la prima frase della scheda"
sbagli = [(t, genere(t), g) for t, g in casi.items() if genere(t) != g]
for x in sbagli: print("SBAGLIATO:", x)
# 27/12/2026: chi suona nelle altre schede suona anche in un teatro (Teatro Galleria di Legnano)
import regole_auto as _R  # noqa: E402
_pop = {"artista": "I Nomadi di prova", "genere": "Rock"}; _tea = {"artista": "I Nomadi di prova", "genere": "Teatro"}
if _R.musicista_noto("I Nomadi di prova", [_pop] * 3 + [_tea]) != "Rock" or _R.musicista_noto("I Nomadi di prova", [_pop] * 2) or _R.musicista_noto("I Nomadi di prova", [_pop] * 3 + [_tea] * 2):
    sbagli.append(("musicista_noto", "", "Rock"))
print("tutto giusto" if not sbagli else f"{len(sbagli)} sbagliati"); sys.exit(1 if sbagli else 0)
