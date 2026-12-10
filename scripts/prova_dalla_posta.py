#!/usr/bin/env python3
"""Prova di scripts/dalla_posta.py (10/12/2026): le correzioni arrivate per posta trovano l'evento per id o per luogo, data
e titolo, valgono solo nella loro città, restano anche quando l'evento torna dalle fonti con l'ora «n.d.», e le aggiunte
non fanno doppioni."""
import json
import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import dalla_posta as D  # noqa: E402

errori = []


def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c:
        errori.append(cosa)


with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "dalla_posta.json")
    D.salva({"correzioni": [
        {"cartella": "ferrara", "id": "e194", "luogo": "Jazz Club Ferrara", "data": "2026-12-12", "titolo": "Nils Wogram Root 70",
         "campi": {"ora": "21:30"}},
        {"cartella": "milano", "id": "e999", "luogo": "Teatro Carcano", "data": "2026-12-17", "titolo": "C'è chi dice no",
         "campi": {"fino": "2026-12-20"}}],
        "aggiunte": [{"cartella": "ferrara", "evento": {"data": "2026-12-11", "artista": "Giuditta Franco Quintet",
                                                         "luogo": "Jazz Club Ferrara", "citta": "Ferrara", "ora": "21:30"}}]}, f)
    fe = [{"id": "e194", "data": "2026-12-12", "ora": "n.d.", "artista": "Nils Wogram Root 70", "luogo": "Jazz Club Ferrara"}]
    D.applica(fe, os.path.join(D.CASA, "ferrara", "eventi.js"), f)
    ok(fe[0]["ora"] == "21:30", "correzione per id: l'ora del comunicato resta anche se la fonte dice «n.d.»")
    ok(len(fe) == 2 and fe[1]["artista"] == "Giuditta Franco Quintet", "aggiunta di un evento che mancava")
    D.applica(fe, os.path.join(D.CASA, "ferrara", "eventi.js"), f)
    ok(len(fe) == 2, "l'aggiunta non fa doppioni al giro dopo")
    mi = [{"id": "e1558", "data": "2026-12-17", "fino": "2026-12-18", "artista": "C'è chi dice no: Renzo, Lucia, i giovani",
           "luogo": "Teatro Carcano"}]
    D.applica(mi, os.path.join(D.CASA, "milano", "eventi.js"), f)
    ok(mi[0]["fino"] == "2026-12-20", "id cambiato: l'evento si trova per luogo, data e titolo")
    bo = [{"id": "e194", "data": "2026-12-12", "ora": "n.d.", "artista": "Altro", "luogo": "Cantina Bentivoglio"}]
    D.applica(bo, os.path.join(D.CASA, "eventi.js"), f)
    ok(bo[0]["ora"] == "n.d." and len(bo) == 1, "le correzioni di Ferrara non toccano Bologna")
ok(D.cartella_di(os.path.join(D.CASA, "eventi.js")) == "bologna", "Bologna sta nella radice")
ok("dalla_posta" in open(os.path.join(QUI, "aggiorna.py"), encoding="utf-8").read(), "aggiorna.py applica gli aggiornamenti a ogni giro")
print("TUTTO OK" if not errori else f"{len(errori)} prove fallite")
sys.exit(1 if errori else 0)
