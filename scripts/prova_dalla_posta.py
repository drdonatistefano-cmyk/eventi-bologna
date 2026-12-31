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
# 11/12/2026: rimozioni (evento non del locale) e mostre arrivate per posta
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "dalla_posta.json")
    D.salva({"rimozioni": [{"cartella": "roma", "id": "e022", "luogo": "OFF/OFF Theatre", "data": "2026-12-19",
                            "titolo": "Il mondo è ancora qui"}],
             "mostre": [{"cartella": "varese", "mostra": {"titolo": "Presepi in mostra", "sede": "Chiesa di Sant'Alessandro",
                                                          "citta": "Angera", "inizio": "2026-12-12", "fine": "2027-01-06",
                                                          "categoria": "Storia e archeologia"}}]}, f)
    rm = [{"id": "e022", "data": "2026-12-19", "artista": "Il mondo è ancora qui", "luogo": "OFF/OFF Theatre"},
          {"id": "e023", "data": "2026-12-20", "artista": "Ocean Terminal", "luogo": "OFF/OFF Theatre"}]
    D.applica(rm, os.path.join(D.CASA, "roma", "eventi.js"), f)
    ok([e["id"] for e in rm] == ["e023"], "rimozione: l'evento che il locale dice non suo esce, gli altri restano")
    rm2 = [{"id": "e510", "data": "2026-12-19", "artista": "Il mondo è ancora qui", "luogo": "OFF/OFF Theatre"}]
    D.applica(rm2, os.path.join(D.CASA, "roma", "eventi.js"), f)
    ok(rm2 == [], "rimozione: resta tolto anche se torna dalle fonti con un altro id")
    ms = []
    D.applica_mostre(ms, os.path.join(D.CASA, "varese", "mostre.js"), f)
    D.applica_mostre(ms, os.path.join(D.CASA, "varese", "mostre.js"), f)
    ok(len(ms) == 1 and ms[0]["titolo"] == "Presepi in mostra", "mostra dalla posta aggiunta una volta sola")
    ms3 = [{"id": "m1", "titolo": "Presepi in mostra", "sede": "Chiesa di Sant'Alessandro", "orari": "", "fine": "2026-12-20"},
           {"id": "m2", "titolo": "Presepi dal mondo", "sede": "Chiesa di Sant'Alessandro", "orari": "", "fine": "2026-12-20"}]
    D.applica_mostre(ms3, os.path.join(D.CASA, "varese", "mostre.js"), f)
    ok(len(ms3) == 2 and ms3[0]["id"] == "m1" and ms3[0]["fine"] == ms[0]["fine"], "mostra già in guida: prende i dati mandati dalla sede e tiene l'id")
    ok(ms3[1]["fine"] == "2026-12-20", "una mostra con un altro titolo nella stessa sede non si tocca")
    D.applica_mostre(ms2 := [], os.path.join(D.CASA, "milano", "mostre.js"), f)
    ok(ms2 == [], "la mostra di Varese non entra a Milano")
_g = os.path.join(tempfile.mkdtemp(), "p.json")
D.salva({"mostre": [{"cartella": "livorno", "mostra": {"titolo": "Cinque teste", "sede": "Rerum", "inizio": "2026-11-14", "fine": "2027-01-30"}}]}, _g)
_m = [{"id": "m3", "titolo": "Cinque teste", "sede": "Rerum", "inizio": "2026-11-14", "fine": "2027-01-16"},
      {"id": "m4", "titolo": "\"Cinque teste\", dal 14 novembre la mostra alla galleria Rerum", "sede": "Rerum", "inizio": "2026-11-14"},
      {"id": "m5", "titolo": "Altre cinque teste nuove", "sede": "Rerum", "inizio": "2027-03-01"}]
D.applica_mostre(_m, os.path.join(D.CASA, "livorno", "mostre.js"), _g)
ok([x["id"] for x in _m] == ["m3", "m5"] and _m[0]["fine"] == "2027-01-30", "mostra doppia col titolo dell'articolo: resta quella della sede, un'altra mostra non si tocca")
ok("applica_mostre" in open(os.path.join(QUI, "aggiorna.py"), encoding="utf-8").read(), "aggiorna.py applica le mostre dalla posta")
ok(D.cartella_di(os.path.join(D.CASA, "eventi.js")) == "bologna", "Bologna sta nella radice")
ok(D.cartella_di("/tmp/qualsiasi/eventi.js") == "", "un file fuori dalla copia (prove) non è di nessuna città: la posta di Bologna non ci entra")
ok("dalla_posta" in open(os.path.join(QUI, "aggiorna.py"), encoding="utf-8").read(), "aggiorna.py applica gli aggiornamenti a ogni giro")
print("TUTTO OK" if not errori else f"{len(errori)} prove fallite")
sys.exit(1 if errori else 0)
