#!/usr/bin/env python3
"""Prova dello snellimento delle pagine (8/12/2026, Stefano: «velocizza il sito»): pagine_scorri.snella() toglie commenti
e rientri dalla pagina pubblicata. Ogni script deve restare codice valido (Node lo legge senza errori), la pagina deve
pesare meno del modello e non deve restare un commento a blocco nel codice o nello stile."""
import gzip, os, re, subprocess, sys, tempfile, shutil
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import pagine_scorri as PS

D = []
modello = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
s = PS.snella(modello)
script_m = re.findall(r"(?s)<script>(.*?)</script>", modello)
script_s = re.findall(r"(?s)<script>(.*?)</script>", s)
if len(script_m) != len(script_s): D.append("cambiato il numero degli script")
node = shutil.which("node")
if node:
    with tempfile.TemporaryDirectory() as tmp:
        for i, js in enumerate(script_s):
            f = os.path.join(tmp, f"s{i}.js"); open(f, "w", encoding="utf-8").write(js)
            r = subprocess.run([node, "--check", f], capture_output=True, text=True)
            if r.returncode: D.append(f"script {i} non è più codice valido: {r.stderr.strip()[:200]}")
else:
    print("(node non c'è: controllo della sintassi saltato)")
for js in script_s:
    if re.search(r"(?m)^\s*/\*|^\s*//", js): D.append("resta un commento a inizio riga nel codice")
for css in re.findall(r"(?s)<style[^>]*>(.*?)</style>", s):
    if "/*" in css: D.append("resta un commento nello stile")
gm, gs = len(gzip.compress(modello.encode())), len(gzip.compress(s.encode()))
if gs > gm * 0.92: D.append(f"la pagina non è dimagrita abbastanza: {gm} → {gs} byte compressi")
for k in ("window.ACH_PAGINA", "window.ACH_CITTA", "<!DOCTYPE html>", "</body>"):
    if k not in s: D.append(f"sparito {k}")
if PS.snella("<script>\nvar a=\"http://x/*y\";//no\n  /* via */\nvar b=1;\n</script>") != "<script>\nvar a=\"http://x/*y\";//no\nvar b=1;\n</script>":
    D.append("toccato un «/*» dentro una stringa o un commento a fine riga")
for x in D: print("FALLITA", x)
print(f"prova_pagine_snelle: {'riuscita' if not D else 'FALLITA'} (compressa {gm} → {gs} byte, -{100 - 100 * gs // gm}%)")
sys.exit(1 if D else 0)
