"""Prova (12/12/2026, Stefano: «metti tutto su mappa con indirizzo»): versioni.py scrive l'indirizzo noto del luogo in
ogni voce dei file dei dati (eventi, mostre con «sede», sport…) e la pagina lo porta nella scheda (campo indirizzo)."""
import json, os, sys, tempfile
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import versioni as V
I = V.indirizzi()   # 31/12/2026: l'indirizzo scritto dalla sede (dalla_posta.json) vale sopra quello preso dalla mappa
for a in json.load(open(os.path.join(R, "dati", "dalla_posta.json"), encoding="utf-8"))["mostre"]:
    n = a["mostra"]
    if n.get("indirizzo") and n.get("citta"): assert I[f"{n['sede']}|{n['citta']}".lower()] == n["indirizzo"], n["sede"]
V._IND = {"teatro prova|roma": "Via Roma 1", "museo prova|roma": "Piazza Grande 2"}
d = tempfile.mkdtemp()
open(os.path.join(d, "eventi.js"), "w").write('window.EVENTI_DATA={"eventi":[{"luogo":"Teatro Prova","citta":"Roma"},{"luogo":"Altro","citta":"Roma"}]};\n')
open(os.path.join(d, "mostre.js"), "w").write('window.MOSTRE_DATA={"mostre":[{"sede":"Museo Prova","citta":""}]};\n')
V.metti_indirizzi(d, "Roma")
e = json.loads(open(os.path.join(d, "eventi.js")).read().split("=", 1)[1].rstrip().rstrip(";"))["eventi"]
m = json.loads(open(os.path.join(d, "mostre.js")).read().split("=", 1)[1].rstrip().rstrip(";"))["mostre"]
assert e[0]["indirizzo"] == "Via Roma 1" and "indirizzo" not in e[1], e
assert m[0]["indirizzo"] == "Piazza Grande 2", m
h = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
assert 'luogo:e.luogo,citta:e.citta||citta,indirizzo:e.indirizzo||""' in h and 'indirizzo:m.indirizzo||""' in h
print("prova_indirizzi_schede: riuscita")
