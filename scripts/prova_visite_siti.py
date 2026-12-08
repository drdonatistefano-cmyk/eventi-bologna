import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_siti as VS

c = {"nome": "Bologna Welcome", "url": "https://www.bolognawelcome.com/it/eventi/visite-guidate", "comune": "Bologna"}
ev = [{"titolo": "Discover Bologna - Visita guidata del centro storico", "data": "2026-12-12", "ora": "11:00", "fonte": "https://x/1", "luogo": None, "comune": None},
      {"titolo": "Concerto di Natale", "data": "2026-12-12", "fonte": "https://x/2"},
      {"titolo": "Le torri", "descrizione": "Un tour fra le torri medievali.", "data": "2026-12-13", "fonte": "https://x/3", "luogo": "Torre Asinelli", "comune": "Bologna"}]
v = VS.schede(c, ev, "Bologna")
ok = [x["artista"] for x in v] == ["Discover Bologna - Visita guidata del centro storico", "Le torri"] and v[0]["luogo"] == "Bologna Welcome" \
     and v[1]["luogo"] == "Torre Asinelli" and v[0]["_f"] == "Bologna Welcome" and v[0]["biglietti"] == "https://x/1"
v2 = VS.schede(dict(c, solo_visite=False, luogo="Centro storico"), ev, "Bologna")
ok = ok and len(v2) == 3 and v2[1]["luogo"] == "Centro storico"
print("prova_visite_siti: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
