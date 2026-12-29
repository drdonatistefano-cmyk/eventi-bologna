#!/usr/bin/env python3
"""Lancia TUTTE le prove di Events (scripts/prova_*.py), a gruppi, e scrive chi cade.
29/12/2026 (Stefano: «risolvi e tieni monitorato che tutto sia perfetto»): di notte ne giravano 3 su 176, quelle col browser mai;
324 film con gli orari di giorni fa sono rimasti in guida senza che nessuno se ne accorgesse. Le lancia ogni giorno il flusso
«Prove di Events» (.github/workflows/prove_events.yml).
    python3 scripts/prove_tutte.py [--gruppo 1/4] [--esito FILE.json] [NOME ...]
Una prova che cade si rifà una volta (rete lenta, macchina carica): conta solo se cade due volte. Una prova nuova entra da sola."""
import glob, json, os, signal, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMITE = 900   # secondi per prova
LENTE = {"prova_scorri_giro"}   # il giro di tutta la guida dura quasi mezz'ora: ha i suoi lavori nel flusso, divisi per schermo e città (--con)
a = sys.argv[1:]; gruppo = (1, 1); esito = None; nomi = []; con = []
while a:
    x = a.pop(0)
    if x == "--gruppo": gruppo = tuple(int(n) for n in a.pop(0).split("/"))
    elif x == "--esito": esito = a.pop(0)
    elif x == "--con": con = a.pop(0).split("|"); LIMITE = 2700   # argomenti per la prova, separati da |
    else: nomi.append(x)
tutte = sorted(glob.glob(os.path.join(R, "scripts", "prova_*.py")))
if not nomi: tutte = [p for p in tutte if os.path.basename(p)[:-3] not in LENTE]
if nomi: tutte = [p for p in tutte if any(n in os.path.basename(p) for n in nomi)]
mie = tutte[gruppo[0] - 1::gruppo[1]]


def lancia(p):
    t = time.time()
    q = subprocess.Popen([sys.executable, "-B", p, *con], cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        testo, _ = q.communicate(timeout=LIMITE)
        return q.returncode, testo.strip(), time.time() - t
    except subprocess.TimeoutExpired:
        os.killpg(q.pid, signal.SIGKILL); q.communicate()   # anche il server locale della prova: se resta, la prova dopo trova la porta occupata
        return 124, f"oltre {LIMITE} secondi", time.time() - t


cadute = []
for p in mie:
    nome = os.path.basename(p)[:-3]; c, testo, s = lancia(p)
    if c: c, testo, s = lancia(p)
    coda = " / ".join(z.strip() for z in testo.splitlines()[-3:])[:400]
    print(f"{'ok  ' if not c else 'CADE'} {nome} {s:.0f}s" + (f" | {coda}" if c else ""), flush=True)
    if c: print("\n".join(testo.splitlines()[-25:]), flush=True); cadute.append({"prova": nome, "dice": coda})
print(f"prove_tutte: {len(mie)} prove, {len(cadute)} cadute")
if esito: json.dump({"prove": len(mie), "cadute": cadute}, open(esito, "w"), ensure_ascii=False)
sys.exit(1 if cadute else 0)
