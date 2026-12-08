#!/usr/bin/env python3
"""8/12/2026: importare eventi_auto.py da un altro programma faceva partire un giro intero sulla città di Bologna e
riscriveva dati/auto_bo.json. Ora l'import si ferma subito, senza leggere siti e senza scrivere niente."""
import os, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import eventi_auto" % QUI],
                   capture_output=True, text=True, timeout=60)
ok = r.returncode != 0 and "non si importa" in r.stderr
print("prova_eventi_auto_non_si_importa: " + ("riuscita" if ok else "FALLITA\n" + r.stdout[-300:] + r.stderr[-300:]))
sys.exit(0 if ok else 1)
