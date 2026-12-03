#!/usr/bin/env python3
"""Sveglia dei flussi che GitHub salta (3/12/2026, Stefano: «sì» alla sveglia).

GitHub, quando è carico, non fa partire i flussi a orario frequente: «Statistiche» (ogni mezz'ora) è rimasta
ferma dal 2/12 15:18 al 3/12 mattina e «Versioni dei dati» (riserva ogni ora) dal 2/12 16:56, mentre
«Verifica delle guide» (ogni 10 minuti) ha continuato a girare. Questo programma gira dentro la Verifica:
se l'ultimo giro di un flusso sorvegliato è più vecchio della sua soglia e non ce n'è uno in corso,
lo lancia (workflow_dispatch). Non tocca dati né sito. Prova: scripts/prova_sveglia.py.
Variabili: GITHUB_TOKEN (con actions: write), GITHUB_REPOSITORY.
"""
import datetime as dt, json, os, sys, urllib.request

# file del flusso -> minuti oltre i quali va svegliato
SORVEGLIATI = {"statistiche.yml": 45, "versioni.yml": 120}


def da_svegliare(adesso, ultimi, soglie=SORVEGLIATI):
    """ultimi: {file: (creato datetime UTC o None, stato)}; stato «queued»/«in_progress» = già in corso.
    Restituisce i file da lanciare, in ordine."""
    fuori = []
    for f, minuti in soglie.items():
        creato, stato = ultimi.get(f, (None, ""))
        if stato in ("queued", "in_progress", "waiting", "requested", "pending"):
            continue
        if creato is None or adesso - creato > dt.timedelta(minutes=minuti):
            fuori.append(f)
    return fuori


def _api(metodo, percorso, corpo=None):
    tok, repo = os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"]
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}{percorso}", method=metodo,
                                 data=json.dumps(corpo).encode() if corpo is not None else None,
                                 headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
                                          "User-Agent": "ach-sveglia"})
    with urllib.request.urlopen(req, timeout=30) as r:
        b = r.read()
        return json.loads(b) if b else {}


def main():
    adesso = dt.datetime.now(dt.timezone.utc)
    ultimi = {}
    for f in SORVEGLIATI:
        try:
            runs = _api("GET", f"/actions/workflows/{f}/runs?per_page=1").get("workflow_runs", [])
        except Exception as e:
            print(f"{f}: non letto ({e}), lascio stare"); continue
        if runs:
            r = runs[0]
            ultimi[f] = (dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")), r.get("status", ""))
        else:
            ultimi[f] = (None, "")
    for f in da_svegliare(adesso, {k: v for k, v in ultimi.items()},
                          {k: v for k, v in SORVEGLIATI.items() if k in ultimi}):
        try:
            _api("POST", f"/actions/workflows/{f}/dispatches", {"ref": "main"})
            print(f"{f}: ultimo giro {ultimi[f][0]}, svegliato")
        except Exception as e:
            print(f"::warning::{f}: sveglia non riuscita ({e})")
    print("sveglia: fatto")


if __name__ == "__main__":
    main()
