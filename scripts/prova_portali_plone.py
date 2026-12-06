"""Prova (6/12/2026): i portali turistici Plone (ferrarainfo, visitmodena) danno i campi in forme diverse: testo,
{"token", "title"} o lista. testo_campo() in eventi_auto.py e incontri_auto.py deve dare sempre il testo, così il comune
di una scheda di visitmodena non fa più cadere il giro (errore del 6/12: 'dict' object has no attribute 'title')."""
import ast, os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = []
casi = [("Modena", "Modena"), ({"token": "carpi", "title": "Carpi"}, "Carpi"), ([{"title": "Sassuolo"}], "Sassuolo"),
        ([], ""), (None, ""), ({"token": "vignola"}, "vignola")]
for f in ("eventi_auto.py", "incontri_auto.py"):
    albero = ast.parse(open(os.path.join(RADICE, "scripts", f), encoding="utf-8").read())
    fn = next((n for n in albero.body if isinstance(n, ast.FunctionDef) and n.name == "testo_campo"), None)
    if not fn:
        D.append(f"{f}: manca testo_campo"); continue
    spazio = {}
    exec(compile(ast.Module([fn], []), f, "exec"), spazio)
    for v, atteso in casi:
        if spazio["testo_campo"](v) != atteso:
            D.append(f"{f}: testo_campo({v!r}) = {spazio['testo_campo'](v)!r}, atteso {atteso!r}")
    testo = open(os.path.join(RADICE, "scripts", f), encoding="utf-8").read()
    if 'testo_campo(o.get("city")' not in testo:
        D.append(f"{f}: il comune del portale non passa da testo_campo")
if D:
    print("prova_portali_plone: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_portali_plone: riuscita")
