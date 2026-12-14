"""Prova (14/12/2026): il menu delle province.
- la mappa e «vicino a me» conoscono il capoluogo di OGNI provincia accesa (prima solo 37 su 107: le altre non avevano la bolla);
- ogni capoluogo cade dentro l'Italia (niente coordinate sbagliate);
- le tre prove del menu più semplice (?menu=a, b, c) ci sono e la mappa resta quella di sempre."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as CC  # noqa: E402
D = []
m = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
blocco = re.search(r"  var LL=\{(.*?)\};\n", m, re.S)
LL = dict((k, (float(a), float(b))) for k, a, b in re.findall(r'"([^"]+)":\[([0-9.]+),([0-9.]+)\]', blocco.group(1))) if blocco else {}
for s in json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]:
    nome = CC.TUTTE[s][0]
    if nome not in LL: D.append(f"{nome}: manca il capoluogo nella mappa del menu")
    elif not (35.4 < LL[nome][0] < 47.2 and 6.5 < LL[nome][1] < 18.6): D.append(f"{nome}: capoluogo fuori dall'Italia {LL[nome]}")
for v in ("a", "b", "c"):
    if f'MV==="{v}"' not in m and not (v == "c" and "}else{\n      if(!passo)" in m): D.append(f"manca la prova del menu ?menu={v}")
if "function carta()" not in m: D.append("la mappa del menu non c'è più")
if D:
    print("prova_menu_province: DIFETTI"); [print(" -", d) for d in D[:20]]; sys.exit(1)
print(f"prova_menu_province: riuscita ({len(LL)} capoluoghi)")
