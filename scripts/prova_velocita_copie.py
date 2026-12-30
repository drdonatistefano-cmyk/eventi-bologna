#!/usr/bin/env python3
"""Prova della misura della velocità sulle copie dei siti (9/12/2026, coordinamento).

Senza rete: (1) servi_copie.py manda html/js/json compressi con gzip, come GitHub Pages, e le foto così come sono;
(2) copie() trova solo le cartelle che ci sono; (3) le condizioni della misura non aspettano più le guide di prima
(#grid, filtri.html, button.card, article.card), che dal 3/12 non sono la pagina principale: la velocità restava grigia.
"""
import os
import sys
import tempfile
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from servi_copie import servi, copie  # noqa: E402

errori = []


def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c:
        errori.append(cosa)


with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "achplaces", "_site"))
    open(os.path.join(d, "achplaces", "_site", "index.html"), "w").write("<!doctype html>" + "x" * 5000)
    open(os.path.join(d, "achplaces", "_site", "f.webp"), "wb").write(b"RIFF" + b"\0" * 100)
    ok(set(copie(d)) == {"places"}, "copie(): solo le cartelle che ci sono")
    srv, url = servi(os.path.join(d, "achplaces", "_site"))
    r = urllib.request.urlopen(urllib.request.Request(url, headers={"Accept-Encoding": "gzip"}))
    ok(r.headers.get("Content-Encoding") == "gzip" and int(r.headers["Content-Length"]) < 1000, "la pagina arriva compressa")
    r = urllib.request.urlopen(urllib.request.Request(url + "f.webp", headers={"Accept-Encoding": "gzip"}))
    ok(r.headers.get("Content-Encoding") is None, "le foto arrivano così come sono")
    srv.shutdown()

src = open(os.path.join(QUI, "velocita.py"), encoding="utf-8").read()
guide = "\n".join(l for l in src[src.index("GUIDE = {"):src.index("def contesto(")].split("\n") if not l.strip().startswith("#"))   # senza i commenti
for vecchio in ("#grid", "filtri.html", "button.card", "article.card').length"):
    ok(vecchio not in guide, f"la misura non aspetta più «{vecchio}» della guida di prima")
# 30/12/2026 (Cobra): una macchina lenta rallenta meno il browser, una svelta di più, in parte, mai del tutto
import velocita as _V
class _Pg:
    def __init__(s, ms): s.ms = ms
    def goto(s, u): pass
    def evaluate(s, x): return s.ms
class _B:
    def __init__(s, ms): s.ms = ms
    def new_context(s): return s
    def new_page(s): return _Pg(s.ms)
    def close(s): pass
_per = {}
for _ms in (10, 20, 40, 400):
    _V.tara(_B(_ms)); _per[_ms] = _V.TARA["per"]
ok(1.4 < _per[10] < 1.5 and _per[20] == 1 and .7 < _per[40] < .72 and _per[400] == .65, "la misura si tara sulla velocità della macchina")
# 29/12/2026 (Cobra): le copie si montano come le pubblicazioni vere; la ricerca si trova dov'è (su Places in alto)
cop = open(os.path.join(QUI, "copie_siti.sh"), encoding="utf-8").read()
ok(not any("istantanea.py" in r and "achplaces" in r for r in cop.splitlines() if not r.startswith("#")), "Places si misura com'è online, senza la copia inerte")
ok("nav.basso button[data-v=\"cerca\"]')\n    misura" not in src and 'button[data-v="cerca"]:visible' in src, "la ricerca si tocca dove si vede")
ok("VEL_COPIE" in src and "servi_copie" in src, "con VEL_COPIE la misura apre le copie")
print("TUTTO OK" if not errori else f"{len(errori)} prove fallite")
sys.exit(1 if errori else 0)
