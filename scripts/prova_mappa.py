"""Prova della scheda «Mappa» (30/11/2026). Senza rete: guarda che la pagina di ogni città abbia la terza vista, che i
programmi della carta siano nel sito, che i punti dei luoghi siano letti bene e cadano vicino alla loro città, e che il
programma delle coordinate non accetti un punto di un altro comune.
Uso: python3 scripts/prova_mappa.py"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402
import coordinate_luoghi as CL  # noqa: E402
CL.RETE = False

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CENTRI = {"bo": (44.494, 11.343), "mi": (45.464, 9.190), "ra": (44.418, 12.203), "fe": (44.838, 11.620),
          "mo": (44.647, 10.925), "fc": (44.222, 12.041), "fi": (43.770, 11.256),
          # 8/12/2026: tutte le province (prima la prova si fermava su Rimini con KeyError)
          "rn": (44.060, 12.566), "to": (45.070, 7.686), "pr": (44.801, 10.328), "re": (44.698, 10.631), "pc": (45.052, 9.693),
          "rm": (41.903, 12.496), "vr": (45.438, 10.992), "na": (40.852, 14.268), "ve": (45.441, 12.316), "ge": (44.405, 8.946),
          "ba": (41.117, 16.872), "le": (40.352, 18.172), "pa": (38.116, 13.361)}
errori = []


def se(cond, cosa):
    if not cond:
        errori.append(cosa)


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))


for k, (capo, cart) in _CC.TUTTE.items():
    p = os.path.join(R, cart or ".", "index.html")   # 3/12/2026: la pagina nuova (la guida di prima è stata eliminata)
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    se('data-v="mappa"' in t, f"{capo}: il tasto Mappa c'è nella barra")
    se("function vistaMappa(" in t and "function disegnaPunti(" in t, f"{capo}: la pagina ha la vista Mappa")
    se("© OpenStreetMap" in t, f"{capo}: la carta cita OpenStreetMap")
    se("google" not in t[t.find("function vistaMappa("):t.find("function avvisoM(")].lower(), f"{capo}: nessun dato Google nella mappa")
    se("/dati/coordinate_luoghi.json" in t, f"{capo}: i punti dei luoghi vengono da dati/coordinate_luoghi.json")
    m = os.path.join(R, cart or ".", "mappa.js")
    if os.path.exists(m):
        d = CL.leggi_js(m)
        se(isinstance(d, dict) and d, f"{capo}: mappa.js si legge")
        lontani = [x for x, v in (d or {}).items() if k in CENTRI and km(v[:2], CENTRI[k]) > 90]   # 12/12/2026: province senza centro scritto: si salta (prima KeyError)
        se(not lontani, f"{capo}: punti a più di 90 km dalla città: {lontani[:5]}")
        se(all(v[2] in ("luogo", "comune") for v in (d or {}).values()), f"{capo}: precisione dei punti dichiarata")
# 30/11/2026: luoghi di cui si sa dov'è la porta. Un punto a più di 400 metri è un abbinamento sbagliato.
NOTI = {"Oratorio di San Filippo Neri|Bologna": (44.4972, 11.3405), "Teatro Duse|Bologna": (44.4906, 11.3513),
        "Teatro alla Scala|Milano": (45.4674, 9.1895), "Teatro Comunale|Ferrara": (44.8372, 11.6190)}
tutti = json.load(open(os.path.join(R, "dati", "coordinate_luoghi.json"), encoding="utf-8")) if os.path.exists(os.path.join(R, "dati", "coordinate_luoghi.json")) else {}
for nome, dove in NOTI.items():
    v = tutti.get(nome)
    if v and v[2] == "luogo":
        se(km(v[:2], dove) <= 0.4, f"{nome}: il punto è a {km(v[:2], dove):.1f} km da dove sta davvero")
se(CL.simile("Auditorium S.Stefano al Ponte", "Amici di Ponte Vecchio Da Stefano") == 0
   and CL.simile("Arena del Sole", "Teatro Arena del Sole") == 1, "nome: stesso nome nei due sensi, non una parola in comune")
for f in ("leaflet.js", "leaflet.css", "leaflet.markercluster.js", "MarkerCluster.css"):
    se(os.path.getsize(os.path.join(R, "lib", "mappa", f)) > 500, f"lib/mappa/{f} presente")
se(CL.stesso_comune("Bologna", "bologna") and not CL.stesso_comune("Castel Maggiore", "Castel San Pietro Terme"),
   "stesso comune: riconosce il comune giusto e scarta quello diverso")
ind = CL.indice_osm([{"nome": "Teatro Duse", "altri_nomi": [], "comune": "Bologna", "lat": 44.49, "lon": 11.35},
                     {"nome": "Teatro Duse", "altri_nomi": [], "comune": "Asolo", "lat": 45.8, "lon": 11.9}])
o = CL.dall_osm("Teatro Duse", "Bologna", ind, "Bologna")
se(o and o["comune"] == "Bologna", "abbinamento: il teatro con lo stesso nome in un altro comune non viene preso")
_rete, CL.RETE = CL.RETE, False
CL._cache = {"S2|Via Sammarina|35|Bentivoglio": [{"lat": 44.603, "lon": 11.416, "classe": "building", "nome": "",
                                                   "comuni": {"village": "Sabbiuno", "municipality": "Unione Reno Galliera"}}]}
r = CL.nominatim_strutturato("Via Sammarina", "35", "Bentivoglio") or []
se(r and CL.giusto_comune(r[0]["comuni"], "Bentivoglio"),
   "indirizzo cercato per campi: vale anche quando Nominatim dà solo la frazione")
se(not CL.giusto_comune({"town": "Trezzano sul Naviglio"}, "Milano") and CL.giusto_comune({"city": "Milano"}, "Milano"),
   "indirizzo cercato per campi: una città diversa è un altro comune")
CL.RETE, CL._cache = _rete, None
if errori:
    print("prova della mappa: NON riuscita")
    for e in errori:
        print("  -", e)
    sys.exit(1)
print("prova della mappa: riuscita")
