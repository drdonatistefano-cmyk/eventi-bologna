"""Prova di scripts/completezza.py (8/12/2026): una provincia con una sezione vuota deve risultare INCOMPLETA."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import completezza as K

D = []
with tempfile.TemporaryDirectory() as t:
    K.R = t
    os.makedirs(os.path.join(t, "zz"))
    def scrivi(nome, chiave, n, extra=None):
        righe = [dict({"id": f"x{i}", "titolo": f"t{i}", "fine": "2099-01-01", "film": [1]}, **(extra or {})) for i in range(n)]
        open(os.path.join(t, "zz", nome), "w").write("var X = " + json.dumps({chiave: righe}) + ";")
    scrivi("eventi.js", "eventi", 200); scrivi("mostre.js", "mostre", 6); scrivi("cinema.js", "sale", 4); scrivi("serate.js", "serate", 0)
    p = K.controlla("rm", "zz", sp={"rm": ["Teatro Prova"]}, fonti="teatro prova")
    if not any("club" in x for x in p): D.append("club a zero non segnalati")
    if any("cinema" in x or "mostre" in x for x in p): D.append("sezioni piene segnalate per sbaglio: %s" % p)
    scrivi("serate.js", "serate", 5)
    if K.controlla("rm", "zz", sp={"rm": ["Teatro Prova"]}, fonti="teatro prova"): D.append("provincia completa segnalata come incompleta")
    if not K.controlla("rm", "zz", sp={"rm": ["Arena di Prova"]}, fonti="teatro prova"): D.append("sala principale senza fonte non segnalata")
    scrivi("cinema.js", "sale", 0)
    if not any("cinema" in x for x in K.controlla("rm", "zz", sp={}, fonti="")): D.append("cinema a zero non segnalato")
    scrivi("cinema.js", "sale", 2); scrivi("eventi.js", "eventi", 12)
    if any("spettacoli" in x for x in K.controlla("ve", "zz", sp={}, fonti="")): D.append("12 spettacoli segnalati per una soglia numerica (Stefano 9/12: niente soglie)")
    scrivi("eventi.js", "eventi", 0)
    if not any("spettacoli" in x for x in K.controlla("ve", "zz", sp={}, fonti="")): D.append("spettacoli a zero non segnalati")
    # 10/12/2026: le deroghe di Stefano valgono solo per le province scritte in "deroghe"
    os.makedirs(os.path.join(t, "dati"), exist_ok=True)
    json.dump({"attive": ["rm"], "deroghe": {"rm": "prova"}}, open(os.path.join(t, "dati", "citta_attive.json"), "w"))
    if K.deroghe() != {"rm": "prova"}: D.append("deroghe non lette da dati/citta_attive.json")
    json.dump({"attive": ["rm"]}, open(os.path.join(t, "dati", "citta_attive.json"), "w"))
    if K.deroghe(): D.append("deroghe inventate quando non ce ne sono")
print("prova_completezza: " + ("riuscita" if not D else "FALLITA: " + "; ".join(D)))
sys.exit(1 if D else 0)
