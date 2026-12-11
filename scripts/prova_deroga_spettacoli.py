"""Prova: una provincia accesa senza spettacoli è un errore, salvo la deroga di Stefano sugli spettacoli (11/12/2026)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controlla_citta as CC

D = []
t = tempfile.mkdtemp(); os.makedirs(os.path.join(t, "dati"))
def scrivi(der):
    json.dump({"attive": ["cb", "rc"], "deroghe": der}, open(os.path.join(t, "dati", "citta_attive.json"), "w"))
scrivi({"cb": "spettacoli: nessuno spettacolo; club: nessuna serata", "rc": "mostre: nessuna mostra"})
if not CC.spettacoli_in_deroga(t, "cb"): D.append("la deroga sugli spettacoli di Campobasso non è letta")
if CC.spettacoli_in_deroga(t, "rc"): D.append("una deroga sulle mostre vale anche per gli spettacoli")
if CC.spettacoli_in_deroga(t, "bo"): D.append("deroga inventata per una provincia che non ce l'ha")
os.remove(os.path.join(t, "dati", "citta_attive.json"))
if CC.spettacoli_in_deroga(t, "cb"): D.append("senza il file non ci sono deroghe")
print("\n".join(D) or "prova_deroga_spettacoli: riuscita"); sys.exit(1 if D else 0)
