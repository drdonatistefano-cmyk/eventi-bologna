"""Prova (24/12/2026) delle biglietterie e agende nazionali lette una volta sola per giro: scripts/agende_nazionali.py,
il lettore «nazionale» di scripts/locali_sito.py e la voce per provincia di scripts/fonti_standard.py. Senza rete."""
import datetime, json, os, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import agende_nazionali as AN, fonti_standard as FS, locali_sito as LS  # noqa: E402

oggi = datetime.date.today(); fra = lambda g: (oggi + datetime.timedelta(days=g)).isoformat()
ev = lambda titolo, sede, g: {"titolo": titolo, "data": fra(g), "fino": fra(g), "ora": "21:00", "fonte": "https://oooh.events/evento/x/", "biglietti": "",
                              "descrizione": "", "stato": "", "sede": sede, "artisti": []}
crema, follonica = ev("Concerto di Capodanno", "Teatro San Domenico, Via Verdelli 6, Crema", 5), ev("Ubaldo Pantani in teatro", "Teatro Fonderia Leopolda, Follonica", 7)

# 1. una lettura per fonte: restano gli eventi futuri con la sede; una fonte che cade non ferma le altre e va fra gli errori
def cade(c): raise TimeoutError("giù")
out, err = AN.leggi_fonti([{"nome": "A", "metodo": "jsonld"}, {"nome": "B", "metodo": "elenco"}, {"nome": "C", "metodo": "nazionale", "leggi_come": "jsonld"}],
                          {"jsonld": lambda c: [crema, follonica, ev("Passato", "Teatro X, Crema", -3), ev("Senza sede", "", 4)], "elenco": cade}, oggi.isoformat())
assert [e["titolo"] for e in out["A"]] == ["Concerto di Capodanno", "Ubaldo Pantani in teatro"], out
assert "B" not in out and len(err) == 1 and err[0].startswith("B: TimeoutError"), err
assert len(out["C"]) == 2, "«leggi_come» dice con quale lettore si legge la fonte"
assert AN.comuni_scritti(out["A"]) == {"Crema": 1, "Follonica": 1}

# 2. il lettore «nazionale»: dal file del giro; se il file è vecchio o manca, legge la fonte da solo (mai muta)
voce = [v for v in FS.voci("cr", json.load(open(FS.STD, encoding="utf-8"))) if v["metodo"] == "nazionale"]
accese = [f["nome"] for f in json.load(open(FS.STD, encoding="utf-8"))["nazionali"] if f.get("accesa")]
assert [v["nome"] for v in voce] == accese and accese[0] == "Oooh.events – biglietteria", "in ogni provincia entrano le fonti nazionali accese, solo quelle"
voce = voce[0]
assert voce["leggi_come"] == "jsonld" and voce["luogo_da_evento"] and voce["comune_obbligatorio"] and voce["misto"] and voce["standard"]
vero = LS.METODI["jsonld"]; chiamate = []
LS.METODI["jsonld"] = lambda c: (chiamate.append(c["url"]), [follonica])[1]
try:
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "n.json")
        json.dump({"_letto": oggi.isoformat(), "fonti": {voce["nome"]: [crema, follonica]}}, open(f, "w"))
        assert len(LS.m_nazionale(voce, f)) == 2 and not chiamate, "col file del giro la fonte non si rilegge"
        json.dump({"_letto": fra(-4), "fonti": {voce["nome"]: [crema]}}, open(f, "w"))
        assert LS.m_nazionale(voce, f) == [follonica] and chiamate == ["https://oooh.events/"], "file vecchio: si legge la fonte"
        assert LS.m_nazionale(voce, os.path.join(t, "manca.json")) == [follonica] and len(chiamate) == 2, "senza file: si legge la fonte"
        json.dump({"_letto": oggi.isoformat(), "fonti": {}}, open(f, "w"))
        assert LS.m_nazionale(voce, f) == [follonica], "fonte non nel file (caduta nel passo comune): si legge da sola"
finally: LS.METODI["jsonld"] = vero

# 3. ogni provincia tiene solo i suoi comuni: Crema a Cremona sì, Follonica no; a Grosseto il contrario
for sigla, atteso in (("cr", "Concerto di Capodanno"), ("gr", "Ubaldo Pantani in teatro")):
    v = dict(voce, citta=sigla)
    LS.METODI["nazionale"] = lambda c: [dict(crema), dict(follonica)]
    try: letti, esito = LS.leggi(v)
    finally: LS.METODI["nazionale"] = LS.m_nazionale
    assert [e["titolo"] for e in letti] == [atteso], (sigla, esito, [e["titolo"] for e in letti])

# 4. le fonti standard sono complete in tutte le province e il flusso legge le nazionali una volta sola
L = json.load(open(FS.LOC, encoding="utf-8")); cfg = json.load(open(FS.STD, encoding="utf-8"))
senza = [s for s in FS.CC.TUTTE if not any(e["nome"] == voce["nome"] and e["metodo"] == "nazionale" for e in L.get(s, []))]
assert not senza, f"province senza la biglietteria nazionale: {senza}"
y = open(os.path.join(R, ".github", "workflows", "eventi_auto.yml"), encoding="utf-8").read()
assert "scripts/agende_nazionali.py" in y and "dati/agende_nazionali.json" in y and "dati/fonti_standard.json" in y
print("prova_agende_nazionali: riuscita")
