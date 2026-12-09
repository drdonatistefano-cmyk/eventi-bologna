"""Prova di scripts/controlla_sezioni.py (8/12/2026): trova le schede nella sezione sbagliata e le date impossibili, e lascia
stare quelle giuste."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controlla_sezioni as C
O = "2026-12-08"
def tipi(sez, x): return {p[1] for p in C.controlla_scheda(sez, x, O)}
D = []
if "sezione" not in tipi("visite", {"artista": "Irama in concerto", "data": O, "luogo": "Unipol Arena"}): D.append("concerto fra le visite non visto")
if tipi("visite", {"artista": "Visita guidata con concerto finale", "data": O, "luogo": "Duomo"}): D.append("visita con concerto segnalata per errore")
if "sezione" not in tipi("eventi", {"artista": "Mostra fotografica di Ghirri", "data": O, "luogo": "Teatro"}): D.append("mostra fra gli spettacoli non vista")
if tipi("eventi", {"artista": "Visite Guidate", "data": O, "luogo": "Teatro Filodrammatici"}): D.append("visita fra gli spettacoli: la pagina la sposta, non è un errore")
if "date" not in tipi("incontri", {"artista": "X", "data": "2026-12-09", "fino": "2026-12-01", "luogo": "Y"}): D.append("fine prima dell'inizio non vista")
g = C.controlla_scheda("sport", {"artista": "A – B", "data": "2026-12-07"}, O)
if not g or g[0][0] != "avviso": D.append("finita ieri deve essere solo un avviso")
if [p for p in C.controlla_scheda("sport", {"artista": "A – B", "data": "2026-12-01"}, O) if p[0] == "grave"] == []: D.append("finita da una settimana deve essere grave")
if tipi("serate", {"artista": "Home", "data": O, "luogo": "Republic Milano"}): D.append("la serata «Home» del Republic non è un nome di pagina")
if "titolo" not in tipi("eventi", {"artista": "Eventi", "data": O, "luogo": "x"}): D.append("titolo «Eventi» non visto")
m = C.uniforma({"titolo": "Mostra", "sede": "Palazzo", "inizio": "2026-12-01", "fine": "2027-01-01"})
if (m["data"], m["fino"], m["luogo"]) != ("2026-12-01", "2027-01-01", "Palazzo"): D.append("mostre non uniformate")
for x in D: print("FALLITA", x)
print("prova_controlla_sezioni:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
