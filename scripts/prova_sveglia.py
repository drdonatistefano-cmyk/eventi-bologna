"""Prova di scripts/sveglia.py (3/12/2026): sveglia solo i flussi fermi oltre la soglia e non già in corso."""
import datetime as dt, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sveglia import da_svegliare, SORVEGLIATI

ok = True
def guarda(cond, cosa):
    global ok
    print(("ok  " if cond else "NO  ") + cosa); ok = ok and cond

ora = dt.datetime(2026, 12, 3, 9, 0, tzinfo=dt.timezone.utc)
m = lambda n: ora - dt.timedelta(minutes=n)
guarda(da_svegliare(ora, {"statistiche.yml": (m(20), "completed"), "versioni.yml": (m(60), "completed")}) == [],
       "girati da poco: nessuna sveglia")
guarda(da_svegliare(ora, {"statistiche.yml": (m(18*60), "completed"), "versioni.yml": (m(60), "completed")}) == ["statistiche.yml"],
       "Statistiche ferma da 18 ore: svegliata, Versioni no")
guarda(da_svegliare(ora, {"statistiche.yml": (m(50), "in_progress"), "versioni.yml": (m(200), "queued")}) == [],
       "già in corso o in coda: non si lancia un doppione")
guarda(da_svegliare(ora, {"statistiche.yml": (None, ""), "versioni.yml": (m(121), "completed")}) == ["statistiche.yml", "versioni.yml"],
       "mai girato o oltre soglia: svegliati tutti e due")
guarda(SORVEGLIATI == {"statistiche.yml": 45, "versioni.yml": 120}, "soglie: Statistiche 45 minuti, Versioni 2 ore")
here = os.path.dirname(os.path.abspath(__file__))
for f in SORVEGLIATI:
    guarda(os.path.exists(os.path.join(here, "..", ".github", "workflows", f)), f"il flusso {f} esiste")
wf = open(os.path.join(here, "..", ".github", "workflows", "verifica.yml"), encoding="utf-8").read()
# 15/12/2026 (Cobra; Stefano «semplifica, razionalizza»): l'orologio unico è il worker (servizi/worker.js del privato:
# Statistiche ogni 2 ore, verifica subito col bottone). La Verifica non gira più ogni 10 minuti e non lancia più la
# sveglia; sveglia.py resta qui, usabile a mano, finché Stefano non dice di archiviarla.
guarda("*/10" not in wf and "scripts/sveglia.py" not in wf, "la Verifica non gira più ogni 10 minuti né lancia la sveglia")
guarda("inputs.id" in wf, "la Verifica riceve dal worker l'id della richiesta del bottone")
# 4/12/2026 (Cobra): questa prova gira dentro il lavoro «sveglia», che scarica solo alcune cartelle: se manca
# .github/workflows la prova stessa cade (dal 4/12 08:55 ogni 10 minuti: «Verifica delle guide» sempre fallita)
_sv = wf.split("  sveglia:", 1)[1].split("\n  decide:", 1)[0] if "  sveglia:" in wf else ""
guarda("sparse-checkout" not in _sv or (".github/workflows" in _sv and "scripts" in _sv),
      "la sveglia scarica anche .github/workflows (questa prova lo legge)")
print("prova_sveglia:", "TUTTO OK" if ok else "FALLITA"); sys.exit(0 if ok else 1)
