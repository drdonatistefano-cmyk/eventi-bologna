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
# 8/12/2026 20:48 (Stefano: «a Piacenza ho cliccato la mappa e sono finito a Bologna»): la mappa parte dalla città scelta,
# lo stesso nome si cerca solo vicino alla città, «Nuovo Jolly 2» è «Nuovo Jolly», OpenStreetMap cerca dentro la provincia
if "setView([44.4949,11.3426]" in s: D.append("la mappa parte ancora da Bologna")
if "bounded=1&viewbox=" not in s: D.append("la ricerca su OpenStreetMap non è chiusa intorno alla città")
import re, subprocess, json
f = re.search(r"var CENTRI=.*?\n", s).group(0) + re.search(r"function centroCitta.*?\n", s).group(0) + \
    re.search(r"function pianoT.*?\n", s).group(0) + re.search(r"function senzaSala.*?\n", s).group(0) + re.search(r"function vicino.*?\n", s).group(0)
js = f + 'var stato={citta:"Piacenza"};console.log(JSON.stringify([senzaSala("Cinema Nuovo Jolly 2"),senzaSala("Cinema Corso"),vicino([44.497,11.337]),vicino([45.05,9.69])]))'
try: out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30).stdout)
except Exception as e: out = str(e)
if out != ["nuovo jolly", "corso", False, True]: D.append(f"nomi o distanze sbagliati: {out}")
for x in D: print("FALLITA", x)
print("prova_mappa_luogo:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
