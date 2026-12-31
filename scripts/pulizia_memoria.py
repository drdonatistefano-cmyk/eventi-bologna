#!/usr/bin/env python3
"""Pulizia della memoria delle pagine (22/12/2026): ogni giro salva una copia nuova della cartella .ricordo di ogni
provincia nella cache di GitHub (chiave «ricordo-<sigla>-<numero del giro>»); qui si tolgono le copie più vecchie, così
la cache non si riempie (tetto di GitHub: 10 GB per archivio, gratis). Resta la più recente di ogni provincia e ramo.
uso: python3 scripts/pulizia_memoria.py [--secco]   (serve il programma «gh» con GH_TOKEN e il permesso actions: write)"""
import json, re, subprocess, sys


def da_togliere(copie):
    """copie: [{"id", "key", "ref", "createdAt"}] → gli id da togliere: tutte tranne la più recente per (provincia, ramo)."""
    ultime, via = {}, []
    for c in sorted(copie, key=lambda c: c.get("createdAt", ""), reverse=True):
        m = re.match(r"ricordo-([a-z]{2}|nazionali)-\d+$", c.get("key", ""))
        if not m: continue   # non è una copia della memoria: non si tocca
        k = (m.group(1), c.get("ref", ""))
        if k in ultime: via.append(c["id"])
        else: ultime[k] = c["id"]
    return via


if __name__ == "__main__":
    r = subprocess.run(["gh", "cache", "list", "--key", "ricordo-", "--limit", "1000", "--json", "id,key,ref,createdAt"], capture_output=True, text=True)
    if r.returncode:
        print("pulizia della memoria: elenco non riuscito:", r.stderr.strip()[:200]); sys.exit(0)
    copie = json.loads(r.stdout or "[]")
    via = da_togliere(copie)
    print(f"memoria delle pagine: {len(copie)} copie in cache, {len(via)} vecchie da togliere")
    if "--secco" in sys.argv: sys.exit(0)
    fallite = 0
    for i in via:
        if subprocess.run(["gh", "cache", "delete", str(i)], capture_output=True, text=True).returncode: fallite += 1
    if fallite: print(f"  {fallite} copie non tolte (riprova il prossimo giro)")
