#!/usr/bin/env python3
"""Unisce i risultati della lettura automatica fatta in parallelo, una macchina per città (7/12/2026, Stefano: «ho bisogno di
operazioni veloci»). Uso: python3 scripts/unisci_auto.py <cartella con citta-xx/…>
- i file di una città (eventi.js, mostre.js, dati/auto_xx.json, dati/portale_xx.json) si copiano al loro posto;
- le memorie in comune (dati/generi_artisti.json, dati/visitromagna.json: dizionari) si uniscono: si tengono le voci di tutti;
- scrive /tmp/file_da_salvare.txt (per salva.sh) e /tmp/citta_fallite.txt (sigle la cui lettura non è riuscita)."""
import glob, json, os, shutil, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN_COMUNE = {"dati/generi_artisti.json", "dati/visitromagna.json"}


def unisci(arrivi, radice=R, uscita="/tmp"):
    salvare, fallite, comuni = [], [], {}
    for d in sorted(glob.glob(os.path.join(arrivi, "citta-*"))):
        for f in glob.glob(os.path.join(d, "**", "*"), recursive=True):
            if os.path.isdir(f): continue
            rel = os.path.relpath(f, d)
            if rel.startswith("esito_"):
                if open(f).read().strip() != "success": fallite.append(rel[6:-4])
                continue
            if rel in IN_COMUNE:
                try: comuni.setdefault(rel, {}).update(json.load(open(f, encoding="utf-8")))
                except Exception: pass
                continue
            dest = os.path.join(radice, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(f, dest)
            salvare.append(rel)
    for rel, nuovo in comuni.items():
        dest = os.path.join(radice, rel)
        vecchio = json.load(open(dest, encoding="utf-8")) if os.path.exists(dest) else {}
        vecchio.update(nuovo)
        json.dump(vecchio, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        salvare.append(rel)
    open(os.path.join(uscita, "file_da_salvare.txt"), "w").write(" ".join(sorted(set(salvare))) + "\n")
    open(os.path.join(uscita, "citta_fallite.txt"), "w").write(" ".join(fallite) + ("\n" if fallite else ""))
    print(f"unisci_auto: {len(set(salvare))} file da salvare; letture non riuscite: {' '.join(fallite) or 'nessuna'}")
    return sorted(set(salvare)), fallite


if __name__ == "__main__":
    unisci(sys.argv[1])
