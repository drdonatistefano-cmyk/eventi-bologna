"""Prova di scripts/serate.py: lettura di una pagina di technoairlines (Firenze e riviera di Ravenna, 30/11/2026)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serate as S

PAG = ('<a class="tev-tt" href="https://www.technoairlines.com/event/x-tenax-2026-12-05">Notte X</a><small>Tenax · 23:30</small>'
       '<a class="tev-tt" href="https://www.technoairlines.com/event/y-2026-12-06">Serata Y</a><small>TBA · 23:00</small>')
r = S.leggi_pagina(PAG, "fi")
ok = len(r) == 1 and r[0]["luogo"] == "Tenax" and r[0]["citta"] == "Firenze" and r[0]["data"] == "2026-12-05" and r[0]["genere"] == "Serate e club"
LD = ('<script type="application/ld+json">{"@type":"ItemList","itemListElement":[{"item":{"url":"https://www.technoairlines.com/event/a-2026-12-05",'
      '"location":{"address":{"addressLocality":"Milano Marittima"}}}},{"item":{"url":"https://www.technoairlines.com/event/b-2026-12-05",'
      '"location":{"address":{"addressLocality":"Riccione"}}}}]}</script>'
      '<a class="tev-tt" href="https://www.technoairlines.com/event/a-2026-12-05">A</a><small>Pineta · 23:00</small>'
      '<a class="tev-tt" href="https://www.technoairlines.com/event/b-2026-12-05">B</a><small>Altro · 23:00</small>')
r2 = S.leggi_pagina(LD, "ra")
ok2 = len(r2) == 1 and r2[0]["citta"] == "Cervia"
# 3/12/2026: una data speciale di un programma inviato può dire il suo genere (concerto jazz da comunicato); senza, resta «Serate e club»
import json, tempfile, datetime
_cwd = os.getcwd(); _d = tempfile.mkdtemp(); os.makedirs(os.path.join(_d, "dati"))
_g = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
json.dump({"locali": [{"luogo": "Club X", "citta": "Ferrara", "chiave": "fe", "sito": "https://x.it/", "ora": "21:30", "settimana": {},
           "speciali": [{"data": _g, "artista": "Duo", "genere": "Jazz", "tipo": "Concerto jazz", "descrizione": "d"},
                        {"data": (datetime.date.today() + datetime.timedelta(days=4)).isoformat(), "artista": "Notte", "descrizione": "d"}]}]},
          open(os.path.join(_d, "dati", "programmi_inviati.json"), "w"))
os.chdir(_d)
try:
    _p = S.programmi("fe")
finally:
    os.chdir(_cwd)
ok3 = [(x["genere"], x["tipo"]) for x in _p] == [("Jazz", "Concerto jazz"), ("Serate e club", "")]
for b, t in ((ok, "Firenze: la serata al Tenax si legge, «TBA» si scarta"), (ok2, "riviera: Milano Marittima diventa Cervia, Riccione resta fuori"),
             (ok3, "programmi inviati: il genere della data speciale vale, senza resta «Serate e club»")):
    print(("ok    " if b else "NO    ") + t)
if not (ok and ok2 and ok3):
    sys.exit(1)
print("prova delle serate: riuscita")
