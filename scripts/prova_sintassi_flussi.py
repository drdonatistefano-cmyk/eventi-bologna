"""Prova (6/12/2026): ogni passo «run» dei flussi GitHub e scripts/salva.sh hanno una sintassi bash valida (bash -n).
Il 6/12 nuova_provincia.py aveva scritto «firenze/x.js; rimini/x.js;» in salva.sh e versioni.yml: nessun flusso riusciva più
a salvare. Le espressioni ${{ … }} di GitHub si sostituiscono con una parola prima del controllo."""
import glob, os, re, subprocess, sys
import yaml
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = []
for f in sorted(glob.glob(os.path.join(RADICE, ".github", "workflows", "*.yml"))):
    d = yaml.safe_load(open(f, encoding="utf-8"))
    for nome, j in (d.get("jobs") or {}).items():
        for s in j.get("steps", []):
            r = s.get("run")
            if not r or (s.get("shell") and "bash" not in s["shell"]):
                continue
            p = subprocess.run(["bash", "-n"], input=re.sub(r"\$\{\{[^}]*\}\}", "X", r), text=True, capture_output=True)
            if p.returncode:
                D.append(f"{os.path.basename(f)} · {s.get('name')}: {p.stderr.strip()[:200]}")
for sh in glob.glob(os.path.join(RADICE, "scripts", "*.sh")):
    p = subprocess.run(["bash", "-n", sh], capture_output=True, text=True)
    if p.returncode:
        D.append(f"{os.path.basename(sh)}: {p.stderr.strip()[:200]}")
if D:
    print("prova_sintassi_flussi: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_sintassi_flussi: riuscita")
