"""Prova (9/12/2026) della strada Overture Maps per i punti della mappa (scripts/overture_luoghi.py e overture() in
coordinate_luoghi.py): un luogo col nome uguale nel comune giusto prende il punto; nome diverso, comune diverso o due posti
lontani con lo stesso nome → nessun punto (meglio il centro del comune che un punto sbagliato)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coordinate_luoghi as CL
import overture_luoghi as OL

D = []
CL.dentro = lambda p, comune, prov: True
CL._OVT["zz"] = [
    {"nome": "Revolver Club", "lat": 45.63, "lon": 12.56, "comune": "San Donà di Piave", "via": "Via Kennedy 39"},
    {"nome": "Bar Centrale", "lat": 45.1, "lon": 12.1, "comune": "Mestre", "via": ""},
    {"nome": "Bar Centrale", "lat": 45.5, "lon": 12.5, "comune": "Mestre", "via": ""},
    {"nome": "Teatro Momo", "lat": 45.49, "lon": 12.24, "comune": "", "via": "Via Dante 81"},
]
if CL.overture("Revolver Club", "San Donà di Piave", "Venezia", "zz") != [45.63, 12.56, "luogo"]: D.append("nome e comune giusti: niente punto")
if CL.overture("Revolver Club", "Jesolo", "Venezia", "zz"): D.append("comune diverso accettato")
if CL.overture("Bar Centrale", "Mestre", "Venezia", "zz"): D.append("due posti lontani con lo stesso nome: scelto uno")
if CL.overture("Teatro Momo", "Venezia", "Venezia", "zz") != [45.49, 12.24, "luogo"]: D.append("senza comune scritto ma dentro: niente punto")
if CL.overture("Momo Bar", "Venezia", "Venezia", "zz"): D.append("nome diverso accettato")
f = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [12.5, 45.6]},
     "properties": {"names": {"primary": "Argo16"}, "addresses": [{"locality": "Marghera", "freeform": "Via delle Industrie 27"}]}}
if OL.riduci(f) != {"nome": "Argo16", "lon": 12.5, "lat": 45.6, "comune": "Marghera", "via": "Via delle Industrie 27"}: D.append("riduci")
# 11/12/2026: una provincia con gli stessi luoghi cercati del giro prima non riscarica Overture (per 7 giorni)
import datetime, tempfile
_oggi = datetime.date(2026, 12, 11)
_v = [("Revolver Club", "San Donà di Piave")]
_imp = OL.impronta(_v, (12.0, 45.0, 13.0, 46.0))
if _imp != OL.impronta(list(reversed(_v)), (12.0, 45.0, 13.0, 46.0)): D.append("impronta non stabile")
if _imp == OL.impronta(_v + [("Teatro Momo", "Venezia")], (12.0, 45.0, 13.0, 46.0)): D.append("impronta uguale con luoghi diversi")
_vecchia = OL.DATI
with tempfile.TemporaryDirectory() as _t:
    OL.DATI = _t
    open(os.path.join(_t, "overture_zz.json"), "w").write("[]")
    if not OL.gia_letto({"zz": {"impronta": _imp, "data": "2026-12-10"}}, "zz", _imp, _oggi): D.append("giro recente uguale riletto")
    if OL.gia_letto({"zz": {"impronta": _imp, "data": "2026-12-01"}}, "zz", _imp, _oggi): D.append("giro vecchio non riletto")
    if OL.gia_letto({"zz": {"impronta": "altro", "data": "2026-12-10"}}, "zz", _imp, _oggi): D.append("luoghi cambiati non riletti")
    if OL.gia_letto({"yy": {"impronta": _imp, "data": "2026-12-10"}}, "yy", _imp, _oggi): D.append("file mancante non riletto")
OL.DATI = _vecchia
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "coordinate_luoghi.py"), encoding="utf-8").read()
if "p = overture(luogo, comune, prov, k)" not in src: D.append("overture() non è nella catena")
wf = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "workflows", "coordinate_luoghi.yml"), encoding="utf-8").read()
if "overture_luoghi.py" not in wf or "dati/overture_" not in wf: D.append("il flusso non scarica o non salva Overture")
print("prova_overture: " + ("riuscita" if not D else "FALLITA: " + "; ".join(D)))
sys.exit(1 if D else 0)
