"""Prova (14/12/2026): la bolla della provincia nel pulsante delle città mostra la sigla vera (Savona «SV», non «SA» di Salerno):
il modello usa sg() con window.ACH_SIGLA e ogni pagina accesa ha la sua sigla in ACH_SIGLA."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as CC  # noqa: E402
D = []
m = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
if "function sg(n){return SIG[n]||(SIGLA[n]||" not in m or "SIG[n]||n.slice(0,2)" in m: D.append("il modello non prende la sigla da ACH_SIGLA")
for s in json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]:
    if s in ("bo", "mi"): continue
    nome, cart = CC.TUTTE[s][0], CC.TUTTE[s][1]
    h = open(os.path.join(R, cart, "index.html"), encoding="utf-8").read()
    j = re.search(r"window\.ACH_SIGLA=(\{.*?\});", h)
    if not j or json.loads(j.group(1)).get(nome) != s: D.append(f"{nome}: sigla {s} assente in ACH_SIGLA")
if D:
    print("prova_sigle_bolle: DIFETTI"); [print(" -", d) for d in D[:20]]; sys.exit(1)
print("prova_sigle_bolle: riuscita")
