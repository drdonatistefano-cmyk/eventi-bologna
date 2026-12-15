"""Prova (6/12/2026): catalogo delle fonti e tabella della copertura (scripts/copertura.py, dati/catalogo_fonti.json).
Il catalogo deve essere completo (ogni famiglia con sezioni, ambito, province, programma e accensione; ogni sezione della
guida coperta da almeno una famiglia nazionale o regionale, così una provincia nuova parte già con qualcosa) e la tabella
deve dare una riga per città con le cinque sezioni e segnare vuote e deboli."""
import re, json, os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import copertura as K  # noqa: E402
import citta_cfg as CC  # noqa: E402
D = []
cat = json.load(open(os.path.join(RADICE, "dati", "catalogo_fonti.json"), encoding="utf-8"))
for f in cat["famiglie"]:
    for c in ("id", "nome", "sezioni", "ambito", "province", "programma", "accensione"):
        if not f.get(c):
            D.append(f"famiglia {f.get('id')}: manca «{c}»")
    prog = f["programma"].split()[0]
    if prog.endswith(".py") and not os.path.exists(os.path.join(RADICE, "scripts", prog)):
        D.append(f"famiglia {f['id']}: il programma {prog} non esiste")
for sez in ("spettacoli", "mostre", "cinema", "club"):
    if not any(sez in f["sezioni"] and f["province"].startswith("tutte") for f in cat["famiglie"]):
        D.append(f"nessuna famiglia valida per tutte le province copre «{sez}»: una provincia nuova partirebbe vuota")
righe = K.tabella()
if len(righe) != len(CC.TUTTE):
    D.append(f"righe {len(righe)} invece di {len(CC.TUTTE)}")
for r in righe:
    if set(r["celle"]) != {"spettacoli", "mostre", "incontri", "club", "cinema"}:
        D.append(f"{r['nome']}: sezioni sbagliate {list(r['celle'])}")
    for s, c in r["celle"].items():
        atteso = "vuota" if c["voci"] == 0 else "debole" if c["voci"] < K.SOGLIA[s] else "ok"
        if c["stato"] != atteso:
            D.append(f"{r['nome']} {s}: stato {c['stato']} invece di {atteso}")
# 14/12/2026: le dieci ottiche finiscono nel quadro, l'ultima è la posta
if len(K.OTTICHE) < 10 or K.OTTICHE[-1][0] != "posta": D.append("le ottiche devono essere almeno dieci e finire con la posta")
# 15/12/2026: per le mostre almeno dieci canali con meccanismi diversi, e ogni «acceso» nomina una funzione che c'è davvero
if len(K.OTTICHE_MOSTRE) < 10: D.append("le ottiche delle mostre devono essere almeno dieci")
_ea = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eventi_auto.py"), encoding="utf-8").read()
for n, d, s in K.OTTICHE_MOSTRE:
    for f in re.findall(r"acceso: ([a-z_, ]+)$", s)[:1]:
        for g in [x.strip() for x in f.split(",") if x.strip()]:
            if f"def {g}(" not in _ea: D.append(f"ottica delle mostre «{n}»: la funzione {g} non c'è in eventi_auto.py")
if D:
    print("prova_copertura: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_copertura: riuscita")
