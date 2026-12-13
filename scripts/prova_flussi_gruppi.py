#!/usr/bin/env python3
"""Prova dei gruppi di concorrenza dei flussi (13/12/2026, Cobra).

Il 13/12 alle 14:32 «Censimento dei luoghi» è morto in 2 secondi senza nessun lavoro, anche rilanciato: una «sonda» con
molti indirizzi nel campo «citta» finiva tutta nel nome del gruppo di concorrenza. Qui: nessun flusso mette nel nome del
gruppo un campo di testo libero (citta, url, indirizzi) senza il ripiego sul numero del giro (github.run_id), e il nome
fisso che resta, con i campi brevi, sta sotto i 200 caratteri.
"""
import glob, os, re, sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBERI = re.compile(r"inputs\.(citta|url|urls|indirizzi|pagine)\b")
male = []
for f in sorted(glob.glob(os.path.join(RADICE, ".github", "workflows", "*.yml"))):
    testo = open(f, encoding="utf-8").read()
    for m in re.finditer(r"^concurrency:(.*(?:\n[ \t]+.*)*)", testo, re.M):
        blocco = m.group(1)
        if LIBERI.search(blocco) and "github.run_id" not in blocco:
            male.append(f"{os.path.relpath(f, RADICE)}: campo libero nel gruppo senza github.run_id")
        fisso = re.sub(r"\$\{\{.*?\}\}", "x" * 20, blocco)
        if len(fisso) > 200:
            male.append(f"{os.path.relpath(f, RADICE)}: nome del gruppo troppo lungo ({len(fisso)})")
c = open(os.path.join(RADICE, ".github", "workflows", "censimento_luoghi.yml"), encoding="utf-8").read()
assert "inputs.lavoro == 'sonda'" in c and "github.run_id" in c, "censimento: la sonda deve avere un gruppo per giro"
for x in male:
    print("NO   " + x)
print("ok   nessun campo libero nei gruppi di concorrenza" if not male else f"{len(male)} flussi da correggere")
sys.exit(1 if male else 0)
