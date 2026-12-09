#!/usr/bin/env python3
"""Prova dei salvataggi ripetuti nei flussi (9/12/2026, coordinamento).

Su GitHub i passi «run:» girano con «bash -e»: un comando che fallisce fuori da una catena && / || chiude il passo.
«git rebase --abort» senza un rebase in corso esce con 128: dopo un salvataggio rifiutato (altro salvataggio nello stesso
momento) il ciclo dei tentativi si chiudeva al primo giro. È successo a «Versioni dei dati» di Events il 9/12 alle 16:31.
Qui: in ogni flusso di questo repository, un «git rebase --abort» da solo su una riga o seguito da «;» deve avere «|| true».
"""
import glob
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
male = []
for f in sorted(glob.glob(os.path.join(RADICE, ".github", "workflows", "*.yml"))):
    for n, riga in enumerate(open(f, encoding="utf-8"), 1):
        codice = riga.split(" #")[0]
        for m in re.finditer(r"git rebase --abort", codice):
            dopo = re.sub(r"^\s*((\d?>&\d|\d?>\s*/dev/null)\s*)*", "", codice[m.end():])   # senza i rimandi dell'output
            if not (dopo.startswith("||") or dopo.startswith("}") or dopo.startswith("&&")):
                male.append(f"{os.path.relpath(f, RADICE)}:{n}: {riga.strip()[:110]}")
for x in male:
    print("NO   " + x)
print("ok   ogni «git rebase --abort» dei flussi ha «|| true»" if not male else f"{len(male)} flussi da correggere (aggiungere «|| true»)")
sys.exit(1 if male else 0)
