#!/usr/bin/env python3
"""26/12/2026 (Stefano: «organizzazione puntuale delle fonti»): il registro contiene ogni lettura automatica e ogni stagione letta
in chat, con lo stato giusto, e nessuna pagina è letta due volte nella stessa provincia senza un perché scritto."""
import datetime, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC, fonti as F

voci = F.letture()
conf = json.load(open(os.path.join(F.RADICE, "dati", "locali_sito.json"), encoding="utf-8"))
assert len([x for x in voci if x["gruppo"] != F.GRUPPI[3]]) == sum(1 for v in conf.values() if isinstance(v, list) for c in v if c.get("circuito") != "letti"), "ogni lettura automatica sta nel registro"
testate = sum(1 for r in open(os.path.join(F.RADICE, "dati", "stagioni_lette.txt"), encoding="utf-8") if r.startswith("# "))
lette = [x for x in voci if x["gruppo"] == F.GRUPPI[3]]
assert len(lette) == testate, (len(lette), testate)
assert not [x["comune"] for x in lette if not x["citta"]], "ogni stagione letta in chat ha un comune con la sua provincia"
assert F.doppie(voci) == [], F.doppie(voci)
fogli = F.registro(F.carica(), voci)
assert len(fogli) == 21 and all("](" in t for t in fogli.values()), "l'indice e venti regioni"
righe = sum(t.count("\n| ") for t in fogli.values()); assert righe >= len(voci), "una riga per fonte"
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "dati")); j = lambda n, x: json.dump(x, open(os.path.join(d, "dati", n), "w"))
    j("locali_sito.json", {"bo": [{"nome": n, "url": "https://" + u, "metodo": "elenco", **k} for n, u, k in (("Viva", "a.it", {}), ("Vuota", "b.it", {}), ("Pausa", "c.it", {}), ("Guasta", "d.it", {}), ("Nuova", "e.it", {}), ("Ferma", "a.it", {"ferma": "vecchia"}), ("Doppia", "a.it/", {}))]})
    g = lambda n, e="ok": [{"data": "2026-12-26T10:00", "sul_sito": n, "secondi": 1, "esito": e}]
    j("resa_fonti.json", {"bo": {"Viva": g(4), "Vuota": g(0), "Pausa": g(0), "Guasta": g(0, "errore: x")}}); j("fonti_in_pausa.json", {"bo": ["Pausa"]})
    open(os.path.join(d, "dati", "stagioni_lette.txt"), "w").write("# Teatro A | Bologna | https://x.it | 2026-12-26\n2027-01-30+31 | 21:00 | Uno\n# Teatro B | Bologna | https://y.it | 2026-12-26\n2026-01-01 | 21:00 | Due\n")
    v = F.letture(d, datetime.date(2026, 12, 26)); s = {x["nome"]: x["stato"] for x in v}
    assert s == {"Viva": "viva", "Vuota": "vuota", "Pausa": "pausa", "Guasta": "guasta", "Nuova": "nuova", "Ferma": "ferma", "Doppia": "nuova", "Teatro A": "a mano", "Teatro B": "scaduta"}, s
    assert next(x for x in v if x["nome"] == "Teatro A")["spettacoli"] == 2
    assert len(F.doppie(v)) == 1, "la pagina doppia si vede, quella ferma non conta"
print("prova_registro_fonti: riuscita")
