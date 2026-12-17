"""Prova (17/12/2026): scripts/da_orchestra.py porta nella guida i punti e gli indirizzi trovati da Orchestra. Senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import da_orchestra as O

F = []
def prova(nome, ok):
    print(("ok    " if ok else "MALE  ") + nome)
    if not ok: F.append(nome)

coord = {"Teatro Savoia|Campobasso": [41.56, 14.66, "comune"],           # solo il centro del comune
         "Teatro Duse|Bologna": [44.4949, 11.3465, "luogo"]}             # già preciso
cm, im = {}, {}
risposte = [
    {"tipo": "indirizzo", "domanda": "Teatro Savoia @ Campobasso",
     "indirizzo": {"via": "Piazza Gabriele Pepe", "civico": "5", "cap": "86100", "comune": "Campobasso", "fonte": "sito ufficiale"},
     "punto": {"lat": 41.5607123, "lon": 14.6642987, "da": "indirizzo", "fonte": "Nominatim (OpenStreetMap)"}},
    {"tipo": "indirizzo", "domanda": "Teatro Duse @ Bologna",
     "indirizzo": {"via": "Via Cartoleria", "civico": "42", "cap": "40124", "comune": "Bologna"},
     "punto": {"lat": 44.49, "lon": 11.35, "da": "nome", "fonte": "OpenStreetMap"}},
    {"tipo": "indirizzo", "domanda": "Luogo Ignoto @ Enna", "indirizzo": None, "punto": None},
    {"tipo": "email", "domanda": "Teatro Savoia @ Campobasso", "email": ["teatro@fondazionecultura.eu"]},
    {"tipo": "indirizzo", "domanda": "Teatro Senza Punto @ Teramo", "indirizzo": None, "punto": None},
]
coord["Teatro Senza Punto|Teramo"] = [42.65, 13.70, "comune"]
c = O.porta(risposte, coord, cm, im, {}, oggi="2026-12-17")
prova("punto preciso per chi aveva il centro del comune", cm.get("Teatro Savoia|Campobasso") == [41.56071, 14.6643])
prova("un punto già preciso non si tocca", "Teatro Duse|Bologna" not in cm and c["punti già precisi"] == 1)
prova("indirizzo postale scritto con la fonte", im.get("Teatro Savoia|Campobasso", {}).get("via") == "Piazza Gabriele Pepe"
      and "Orchestra" in im["Teatro Savoia|Campobasso"]["fonte"] and "2026-12-17" in im["Teatro Savoia|Campobasso"]["fonte"])
prova("indirizzo anche per chi aveva il punto ma non l'indirizzo", im.get("Teatro Duse|Bologna", {}).get("civico") == "42")
prova("luoghi non nella guida: niente", c["non nella guida"] == 1 and "Luogo Ignoto|Enna" not in cm)
prova("le email non entrano nella guida", all("email" not in str(v) for v in im.values()))
prova("senza punto: si conta e basta", c["senza punto"] == 1 and "Teatro Senza Punto|Teramo" not in cm)
im2 = {"Teatro Savoia|Campobasso": {"via": "A mano", "civico": "1"}}
O.porta(risposte, coord, {}, im2, {}, oggi="2026-12-17")
prova("un indirizzo scritto a mano non si sovrascrive", im2["Teatro Savoia|Campobasso"]["via"] == "A mano")
cm3 = {"Teatro Savoia|Campobasso": [1.0, 2.0]}
O.porta(risposte, coord, cm3, {}, {}, oggi="2026-12-17")
prova("un punto scritto a mano non si sovrascrive", cm3["Teatro Savoia|Campobasso"] == [1.0, 2.0])

if F: print(f"{len(F)} prove fallite"); sys.exit(1)
print("prova_da_orchestra: riuscita")
