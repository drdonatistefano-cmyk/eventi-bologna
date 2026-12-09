"""Prova (9/12/2026) di scripts/cerca_mappa.py e di punto_cercato() in coordinate_luoghi.py, senza rete: lettura del punto
dall'indirizzo della scheda, nomi uguali e diversi, punto fuori comune scartato, catena delle coordinate."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cerca_mappa as M
import coordinate_luoghi as CL

D = []
if not M.stesso_nome("Teatro a LAvogaria", "Teatro a l'Avogaria"): D.append("apostrofo: stesso teatro non riconosciuto")
if not M.stesso_nome("Revolver Club", "Revolver Club"): D.append("nome uguale non riconosciuto")
if M.stesso_nome("Teatro Corso", "Bar Corso Italia"): D.append("nomi diversi presi per uguali")
for a_, b_, c_ in [("Tuxedo", "Tuxedo Torino", "Torino"), ("Kora", "Kora - Contemporary Arts Center", "Lecce"),
                   ("Cafè44", "Cafè 44", "Rimini"), ("Zampanó", "Zampanò | Bar Caffè e Bistrò a Cesena", "Cesena")]:
    if not M.stesso_nome(a_, b_, c_): D.append(f"{a_} = {b_} non riconosciuti")
for a_, b_ in [("Teatro Concordia", "Teatro Vittoria"), ("Rebel Pub & Garage", "Red Devil Pub"), ("Sala Verdi", "Risultati")]:
    if M.stesso_nome(a_, b_): D.append(f"{a_} = {b_} presi per uguali")
if M.stesso_nome("Cinema Duecento", ""): D.append("nome vuoto accettato")
u = "https://www.google.com/maps/place/X/@45.4,12.3,17z/data=!4m6!3m5!1s0x0:0x0!8m2!3d45.43243!4d12.3214!16s"
m = M.RE_PUNTO.search(u)
if not m or (m.group(1), m.group(2)) != ("45.43243", "12.3214"): D.append("punto non letto dall'indirizzo della scheda")
CL._CERCATI[:] = [{"Teatro X|Venezia": {"lat": 45.43, "lon": 12.32}, "Teatro Y|Venezia": {"quando": "2026-12-09"}}]
vero = CL.dentro
CL.dentro = lambda p, c, pr: True
if CL.punto_cercato("Teatro X|Venezia", "Venezia", "Venezia") != [45.43, 12.32, "luogo"]: D.append("punto cercato non usato")
if CL.punto_cercato("Teatro Y|Venezia", "Venezia", "Venezia"): D.append("un «non trovato» ha dato un punto")
CL.dentro = lambda p, c, pr: False
if CL.punto_cercato("Teatro X|Venezia", "Venezia", "Venezia"): D.append("punto fuori comune accettato")
CL.dentro = vero
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "coordinate_luoghi.py"), encoding="utf-8").read()
if "p = punto_cercato(chiave, comune, prov)" not in src: D.append("punto_cercato() non è nella catena")
s2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cerca_mappa.py"), encoding="utf-8").read()
for vietato in ("rating", "review", "recension", "stelle", "orari"):
    if re.search(vietato, s2.split('"""', 2)[2], re.I) if False else (vietato in s2.split('"""', 2)[2].lower()):
        D.append(f"il programma legge «{vietato}»")
print("prova_cerca_mappa: " + ("riuscita" if not D else "FALLITA: " + "; ".join(D)))
sys.exit(1 if D else 0)
