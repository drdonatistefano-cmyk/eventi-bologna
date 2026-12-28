"""Prova: il giro degli incontri salva sempre ciò che ha letto, anche coi siti lenti (28/12/2026: perso il giro del 21 e del 28)."""
import os, re, subprocess, sys, hashlib
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
w = open(os.path.join(R, ".github", "workflows", "incontri.yml"), encoding="utf-8").read()
limite = int(re.search(r"timeout-minutes: (\d+)", w).group(1)) * 60
letture = int(re.search(r"date \+%s\) \+ (\d+)", w).group(1))
assert letture + 900 <= limite, "tra la fine delle letture e il limite servono 15 minuti per l'ultima provincia e il salvataggio"
assert w.index("FINE_LETTURE=") < w.index("incontri_auto.py bo"), "il tempo massimo va scritto prima delle letture"
f = os.path.join(R, "perugia", "incontri.js")
prima = hashlib.md5(open(f, "rb").read()).hexdigest()
o = subprocess.run([sys.executable, "-B", os.path.join(R, "scripts", "incontri_auto.py"), "pg"], cwd=R, timeout=60,
                   capture_output=True, text=True, env={**os.environ, "FINE_LETTURE": "1"})
assert o.returncode == 0 and "tempo finito" in o.stdout, o.stdout[-300:] + o.stderr[-300:]
assert hashlib.md5(open(f, "rb").read()).hexdigest() == prima, "una provincia saltata non deve cambiare"
print("prova_incontri_tempo: riuscita")
