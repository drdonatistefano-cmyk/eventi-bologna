#!/usr/bin/env python3
"""8/12/2026 (Stefano: «velocizza il sito»): eventi-presto.js ed eventi-resto.js arrivano senza campi vuoti e senza i campi
che la pagina non legge; insieme hanno sempre tutti gli eventi di eventi.js con tutti i loro valori pieni. La pagina legge
ogni campo con un valore di riserva (e.campo||""), quindi un campo assente vale come vuoto."""
import json, os, sys, tempfile
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import versioni as V

D = []
if V.per_pagina({"a": "x", "b": "", "c": None, "d": [], "disp_verificata": "2026-12-01", "e": 0}) != {"a": "x", "e": 0}:
    D.append("per_pagina sbagliata")
modello = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
for k in ("rassegna", "disp_nota", "sito_luogo", "biglietti_tipo", "tipo"):
    if f"e.{k}||" not in modello: D.append(f"la pagina non legge e.{k} con un valore di riserva: togliere i vuoti la romperebbe")
if "disp_verificata" in modello: D.append("la pagina usa disp_verificata: non va tolto")
with tempfile.TemporaryDirectory() as tmp:
    ev = [{"id": "e1", "data": "2000-01-01", "fino": "2999-01-01", "artista": "A", "rassegna": "", "disp_verificata": "x"},
          {"id": "e2", "data": "2999-01-01", "artista": "B", "chi": "Anna Verdi", "biglietti": ""}]
    open(os.path.join(tmp, "eventi.js"), "w").write("const EVENTI_DATA = " + json.dumps({"aggiornato": "oggi", "eventi": ev}) + ";")
    V.dividi_eventi(tmp)
    def leggi(n):
        t = open(os.path.join(tmp, n)).read(); return json.loads(t[t.index("{"):t.rindex("}") + 1])["eventi"]
    p, r = leggi("eventi-presto.js"), leggi("eventi-resto.js")
    if [e["id"] for e in p] != ["e1"] or [e["id"] for e in r] != ["e2"]: D.append("divisione sbagliata")
    if p[0] != {"id": "e1", "data": "2000-01-01", "fino": "2999-01-01", "artista": "A"}: D.append(f"presto: {p[0]}")
    if r[0] != {"id": "e2", "data": "2999-01-01", "artista": "B", "chi": "Anna Verdi"}: D.append(f"resto: {r[0]}")
for x in D: print("FALLITA", x)
print("prova_dati_snelli: " + ("riuscita" if not D else "FALLITA"))
sys.exit(1 if D else 0)
