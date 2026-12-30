"""Prova (26/12/2026) del registro dei circuiti teatrali (dati/catalogo_fonti.json, voce «circuiti»): venti regioni su venti,
ognuna con uno stato; un circuito «letto» ha davvero il lettore in tutte le sue province; le regioni ancora aperte possono solo
diminuire; i circuiti non vanno in pausa; un circuito caduto a zero si vede."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as CC, copertura as K, resa_fonti as F  # noqa: E402,E401

TETTO_APERTE = 1   # 26/12/2026: si abbassa quando una regione si chiude, non si alza mai
D, V = [], ("letto", "a mano", "per teatri") + K.APERTI
cat = json.load(open(os.path.join(R, "dati", "catalogo_fonti.json"), encoding="utf-8"))
conf = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
reg = cat["circuiti"]["regioni"]
manca = {CC.regione(s) for s in CC.TUTTE} - {r["regione"] for r in reg}
if manca: D.append(f"regioni senza riga: {sorted(manca)}")
if len({r["regione"] for r in reg}) != len(reg): D.append("una regione è scritta due volte")
for r in reg:
    if r["stato"] not in V: D.append(f"{r['regione']}: stato «{r['stato']}» sconosciuto")
    if r["stato"] != "da cercare" and not (r["nome"] and r["sito"].startswith("https://") and r["guardato"]): D.append(f"{r['regione']}: mancano nome, sito o data")
    if r["stato"] in ("da fare", "chiuso", "a mano") and not r["nota"]: D.append(f"{r['regione']}: manca il perché")
    if r["stato"] in ("letto", "a mano", "per teatri") and not r["province"]: D.append(f"{r['regione']}: mancano le province")
    for s in r["province"].split():
        if CC.regione(s) != r["regione"]: D.append(f"{r['regione']}: la provincia {s} è di un'altra regione")
        sito = r["sito"].split("//")[1].split("/")[0].replace("www.", "")
        if r["stato"] == "letto" and not any(sito in str(c["url"]) and not c.get("ferma") for c in conf.get(s, [])): D.append(f"{r['regione']}: a {s} il circuito è «letto» ma non c'è il lettore")
aperte = [r["regione"] for r in reg if r["stato"] in K.APERTI]
if len(aperte) > TETTO_APERTE: D.append(f"{len(aperte)} regioni aperte, il tetto è {TETTO_APERTE}: {aperte}")
finto = {"circuiti": {"regioni": [dict(regione="A", nome="a", stato="letto"), dict(regione="B", nome="b", stato="letto"), dict(regione="C", nome="c", stato="da fare")]}}
if [c["caduto"] for c in K.circuiti(finto, lambda r: 0 if r["regione"] == "A" else 7)] != [True, False, False]: D.append("il circuito caduto a zero non si vede")
zero = [{"data": f"2026-12-0{g}", "sul_sito": 0, "secondi": 2, "esito": "ok"} for g in (1, 4, 8)]   # 28/12/2026: come li scrive resa_fonti.aggiorna
if F.in_pausa({"bl": {"Circuito": zero, "Teatro": zero}}, {"Circuito"}) != {"bl": ["Teatro"]}: D.append("un circuito finisce in pausa")
for x in D: print("FALLITA", x)
print("prova_registro_circuiti:", "riuscita" if not D else f"{len(D)} problemi", f"· regioni aperte {len(aperte)} su {len(reg)}")
sys.exit(1 if D else 0)
