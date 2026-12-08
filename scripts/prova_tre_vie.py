"""Prova (8/12/2026) dell'unione a tre vie in scripts/unisci_auto.py: la descrizione scritta a mano dopo la partenza della
lettura resta; uno spettacolo tolto a mano non torna; gli spettacoli nuovi della lettura entrano; quelli tolti dalla lettura
escono; uno aggiunto a mano resta. Il file unito si legge come prima (window.X=…;)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unisci_auto as U
D = []
def ev(a, d="2027-01-10", luogo="Teatro Duse", desc="Spettacolo al Teatro Duse."):
    return {"id": "", "data": d, "fino": d, "artista": a, "luogo": luogo, "descrizione": desc}
base = [ev("Katia Follesa"), ev("Fuori Provincia", luogo="Teatro Sociale Rovigo"), ev("Finito", d="2026-11-01")]
cur = [ev("Katia Follesa", desc="La comica Katia Follesa con il suo spettacolo."), ev("Finito", d="2026-11-01"), ev("Aggiunto a mano", luogo="Covo")]
inc = [ev("Katia Follesa"), ev("Fuori Provincia", luogo="Teatro Sociale Rovigo"), ev("Nuovo dal Tacco", luogo="Estragon")]
u = {x["artista"]: x for x in U.tre_vie(cur, inc, base)}
if u.get("Katia Follesa", {}).get("descrizione") != "La comica Katia Follesa con il suo spettacolo.": D.append("descrizione a mano persa")
if "Fuori Provincia" in u: D.append("spettacolo tolto a mano tornato")
if "Nuovo dal Tacco" not in u: D.append("spettacolo nuovo della lettura mancante")
if "Finito" in u: D.append("spettacolo tolto dalla lettura rimasto")
if "Aggiunto a mano" not in u: D.append("spettacolo aggiunto a mano perso")
t = tempfile.mkdtemp()
for nome, l in (("cur", cur), ("inc", inc), ("base", base)):
    open(os.path.join(t, nome + ".js"), "w").write("window.EVENTI_DATA=" + json.dumps({"aggiornato": "x", "eventi": l}) + ";\n")
U.unisci_file(os.path.join(t, "cur.js"), os.path.join(t, "inc.js"), os.path.join(t, "base.js"))
_, d = U.leggi_js(os.path.join(t, "cur.js"))
if len(d["eventi"]) != 3: D.append(f"file unito: {len(d['eventi'])} eventi")
sv = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "salva.sh"), encoding="utf-8").read()
fl = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "workflows", "eventi_auto.yml"), encoding="utf-8").read()
if "RIUNISCI" not in sv or "reset -q --hard" not in sv or "RIUNISCI:" not in fl: D.append("salvataggio senza nuova unione a ogni tentativo")
for x in D: print("FALLITA", x)
print("prova_tre_vie:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
