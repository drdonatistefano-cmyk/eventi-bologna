#!/usr/bin/env python3
"""Prova delle prove nel browser sulle copie dei siti (9/12/2026, coordinamento).

Bot Fight Mode di Cloudflare ferma il browser di GitHub sui siti veri: con VER_COPIE la Verifica apre le copie servite in
locale. Qui, senza rete: (1) con VER_COPIE e le cartelle presenti, tutte le prove nel browser puntano a indirizzi locali;
(2) senza VER_COPIE puntano ai siti veri; (3) Events non aspetta più #list article.card (la pagina è Scorri dal 4/12);
(4) l'elenco del modulo delle correzioni si conta nella pagina del servizio (select id="sl"), non nel browser.
"""
import importlib
import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
errori = []


def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c:
        errori.append(cosa)


def carica(copie):
    for k in ("VER_COPIE", "VER_PLACES", "VER_DINNERS", "VER_EVENTS"):
        os.environ.pop(k, None)
    if copie:
        os.environ["VER_COPIE"] = copie
    sys.argv = [sys.argv[0]]
    return importlib.reload(sys.modules["verifica"]) if "verifica" in sys.modules else importlib.import_module("verifica")


with tempfile.TemporaryDirectory() as d:
    for c in ("achplaces/_site", "achdinners.com/_site", "eventi-bologna"):
        os.makedirs(os.path.join(d, c))
        open(os.path.join(d, c, "index.html"), "w").write("<!doctype html><title>copia</title>")
    V = carica(d)
    serviti = V.servi_copie()
    P = V.prove_browser()
    ok(set(serviti) == {"places", "dinners", "events"}, "con VER_COPIE si servono le tre copie")
    ok(all(p["url"].startswith("http://localhost:") for p in P.values()), "con VER_COPIE il browser apre solo indirizzi locali")
    for s, _ in serviti.values():
        s.shutdown()

V = carica("")
P = V.prove_browser()
ok(P["places"]["url"].startswith("https://achplaces.com") and P["events"]["url"].startswith("https://achevents.com"),
   "senza VER_COPIE il browser apre i siti veri")
ok(all("#list" not in p["pronto"] for k, p in P.items() if k.startswith("events")), "Events non aspetta più #list article.card")
pag = '<select id="c" name="chi"><option>a</option><option>b</option><option>c</option></select>' \
      '<select name="luogo" id="sl">' + "".join(f'<option value="m#{i}">L{i}</option>' for i in range(9)) + "</select>"
ok(V.voci_modulo(pag) == 9, "il modulo conta solo l'elenco dei luoghi (9, non 12)")
ok(V.voci_modulo("<html>Just a moment...</html>") == 0, "pagina senza elenco: 0 voci")
print("TUTTO OK" if not errori else f"{len(errori)} prove fallite")
sys.exit(1 if errori else 0)
