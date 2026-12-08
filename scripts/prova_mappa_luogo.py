"""Prova (8/12/2026 19:47, Stefano: dal bottone «Mappa» di un luogo si deve vedere quel luogo) del codice della mappa in
scorri/index.html: con il luogo scelto si disegna solo quel luogo, anche se la striscia della mappa è su «Oggi» o «In corso»;
senza coordinate si chiede la posizione a OpenStreetMap e, se non c'è, si dà il link per cercarlo invece della città intera."""
import os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
D = []
if "if(f){P.l=[f];if(!puntoDi(f)){trovaLuogo(f);return}}" not in s: D.append("il luogo scelto non vince sui filtri della mappa")
if "function trovaLuogo(f)" not in s or "nominatim.openstreetmap.org/search" not in s: D.append("manca la ricerca della posizione")
if "openstreetmap.org/search?query=" not in s: D.append("manca il link per cercare il luogo")
if "google" in s[s.index("function trovaLuogo"):s.index("function avvisoM")].lower(): D.append("dati Google nella mappa")
for x in D: print("FALLITA", x)
print("prova_mappa_luogo:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
