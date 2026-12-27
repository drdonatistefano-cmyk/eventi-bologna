#!/usr/bin/env python3
"""Chi ha chiesto di NON comparire in guida (27/12/2026, Stefano «Sì» dopo una diffida): i suoi eventi non entrano mai più.

Il controllo sta nel punto dove passano tutti gli eventi e le mostre (aggiorna.py), quindi vale per ogni fonte: sito del
luogo, cartelloni, biglietterie, posta. Questo repository è pubblico e l'elenco non deve fare nomi: dati/non_vogliono.json
tiene solo impronte (sha256) di «luogo|comune» e del dominio del sito. Chi sono sta nel privato (coordinamento/DECISIONI.md).

  python3 scripts/non_vogliono.py --aggiungi "Nome del luogo" "Comune" dominio.it     # poi togliere le fonti e pubblicare
"""
import hashlib, json, os, re, sys, unicodedata

FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "non_vogliono.json")


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c)))
    return re.sub(r"\b(?:il|lo|la|l|di|del|dello|della|dell|dei)\b", " ", s).split()


def impronta(s):
    return hashlib.sha256(s.encode()).hexdigest()


def chiave_luogo(luogo, comune):
    return impronta("luogo:" + " ".join(norm(luogo)) + "|" + " ".join(norm(comune)))


def chiave_dominio(url):
    m = re.match(r"(?:https?://)?(?:www\.)?([^/?#:]+)", str(url or "").strip().lower())
    return impronta("dominio:" + m.group(1)) if m else ""


def leggi(file=FILE):
    # se l'elenco manca o è rotto l'errore si vede: meglio un giro fermo che rimettere chi ha chiesto di uscire
    return set(json.load(open(file, encoding="utf-8"))["impronte"])


def escluso(e, elenco):
    """Vero se la scheda (evento o mostra) è di un luogo o di un sito che non vuole comparire."""
    luogo = e.get("luogo") or e.get("sede") or e.get("nome") or ""
    if chiave_luogo(luogo, e.get("citta") or e.get("comune")) in elenco:
        return True
    return any(e.get(k) and chiave_dominio(e[k]) in elenco for k in ("fonte", "biglietti", "sito_luogo", "sito", "url"))


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] != "--aggiungi": print(__doc__); sys.exit(2)
    d = json.load(open(FILE, encoding="utf-8")) if os.path.exists(FILE) else {
        "nota": "Impronte di chi ha chiesto di non comparire in guida: scripts/non_vogliono.py. Non togliere righe senza l'OK di Stefano.",
        "impronte": []}
    d["impronte"] = sorted(set(d["impronte"]) | {chiave_luogo(sys.argv[2], sys.argv[3]), chiave_dominio(sys.argv[4])})
    open(FILE, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("impronte:", len(d["impronte"]))
