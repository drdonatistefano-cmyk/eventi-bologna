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
for b, t in ((ok, "Firenze: la serata al Tenax si legge, «TBA» si scarta"), (ok2, "riviera: Milano Marittima diventa Cervia, Riccione resta fuori")):
    print(("ok    " if b else "NO    ") + t)
if not (ok and ok2):
    sys.exit(1)
print("prova delle serate: riuscita")
