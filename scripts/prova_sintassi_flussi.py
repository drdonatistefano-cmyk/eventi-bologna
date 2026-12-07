"""Prova (6/12/2026): ogni passo «run» dei flussi GitHub e scripts/salva.sh hanno una sintassi bash valida (bash -n).
Il 6/12 nuova_provincia.py aveva scritto «firenze/x.js; rimini/x.js;» in salva.sh e versioni.yml: nessun flusso riusciva più
a salvare. Le espressioni ${{ … }} di GitHub si sostituiscono con una parola prima del controllo.
7/12/2026 (Stefano: «correggi l'errore del programma di prova e fai in modo che non accada più. Regola»): prova_lettori.yml
aveva «concurrency: { group: …${{ github.ref }}… }» in una riga: non è YAML valido e GitHub non ha fatto partire il flusso.
Ora ogni file dei flussi deve essere YAML valido, con «on» e «jobs», e ogni lavoro con «runs-on» e «steps»; un file rotto
viene segnalato (prima la prova si fermava con un errore di Python). Gira da sola prima di ogni commit che tocca i flussi
(.githooks/pre-commit, attivato con: git config core.hooksPath .githooks) e su GitHub (flusso controllo_flussi.yml)."""
import glob, os, re, subprocess, sys
import yaml
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = []
for f in sorted(glob.glob(os.path.join(RADICE, ".github", "workflows", "*.yml"))):
    try:
        d = yaml.safe_load(open(f, encoding="utf-8"))
    except yaml.YAMLError as ex:
        D.append(f"{os.path.basename(f)}: non è YAML valido ({str(ex).splitlines()[0][:120]} …) — attenzione alle {{ }} in una riga sola")
        continue
    if not isinstance(d, dict) or not (d.get("on") or d.get(True)) or not d.get("jobs"):
        D.append(f"{os.path.basename(f)}: mancano «on» o «jobs»")
        continue
    for nome, j in d["jobs"].items():
        if not j.get("runs-on") or not j.get("steps"):
            D.append(f"{os.path.basename(f)} · {nome}: mancano «runs-on» o «steps»")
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
