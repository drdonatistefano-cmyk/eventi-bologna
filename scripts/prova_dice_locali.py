"""Prova (10/12/2026): il lettore delle pagine dei locali DICE (scripts/eventi_auto.py: dice_trova, dice_cat) trova gli eventi
dentro i dati della pagina, ovunque stiano, e dà il genere giusto; dati/dice_locali.json si legge e ha sigle vere."""
import ast, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
src = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
alb = ast.parse(src)
ns = {"json": json, "re": re}
for n in alb.body:
    if isinstance(n, ast.FunctionDef) and n.name in ("dice_trova", "dice_cat"):
        exec(compile(ast.Module([n], []), "eventi_auto", "exec"), ns)
D = []
pagina = {"props": {"pageProps": {"venue": {"name": "Hall", "sections": [{"items": [
    {"id": "a1", "name": "Notte techno", "dates": {"event_start_date": "2026-12-19T23:00:00+01:00"}, "tags_types": [{"value": "music:party"}]},
    {"id": "a2", "name": "Giorgio Poi", "dates": {"event_start_date": "2027-03-11T19:30:00+01:00"}, "tags_types": [{"value": "music:gig"}]},
    {"id": "a3", "name": "Comedy Rendez-Vous", "dates": {"event_start_date": "2026-12-17T21:00:00+01:00"}}]}]}}}}
ev = ns["dice_trova"](pagina, lambda d: isinstance(d.get("dates"), dict) and d.get("id") and d.get("name") and d["dates"].get("event_start_date"))
if sorted(x["id"] for x in ev) != ["a1", "a2", "a3"]: D.append(f"eventi trovati: {[x['id'] for x in ev]}")
g = {x["id"]: ns["dice_cat"](x) for x in ev}
if g != {"a1": "music:party", "a2": "music:gig", "a3": "culture:comedy"}: D.append(f"generi: {g}")
import citta_cfg as C
d = json.load(open(os.path.join(R, "dati", "dice_locali.json"), encoding="utf-8"))
for k, v in d.items():
    if k.startswith("_"): continue
    if k not in C.TUTTE: D.append(f"sigla sconosciuta {k}")
    if not all(re.match(r"^[a-z0-9-]+$", x) for x in v): D.append(f"codice strano in {k}: {v}")
if "def dice_locali" not in src or "dice_locali," not in src: D.append("dice_locali non è fra le fonti di eventi_auto")
if D:
    print("prova_dice_locali: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_dice_locali: riuscita")
