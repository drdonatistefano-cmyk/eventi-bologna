#!/usr/bin/env python3
"""Unisce i risultati della lettura automatica fatta in parallelo, una macchina per città (7/12/2026, Stefano: «ho bisogno di
operazioni veloci»). Uso: python3 scripts/unisci_auto.py <cartella con citta-xx/…>
- i file di una città (eventi.js, mostre.js, dati/auto_xx.json, dati/portale_xx.json) si copiano al loro posto;
- le memorie in comune (dati/generi_artisti.json, dati/visitromagna.json: dizionari) si uniscono: si tengono le voci di tutti;
- scrive /tmp/file_da_salvare.txt (per salva.sh) e /tmp/citta_fallite.txt (sigle la cui lettura non è riuscita)."""
import glob, json, os, re, shutil, sys, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN_COMUNE = {"dati/generi_artisti.json", "dati/visitromagna.json"}


# 8/12/2026 (Bologna: le descrizioni scritte a mano mentre la lettura girava sono state ricoperte dal giro): eventi.js e
# mostre.js non si copiano più sopra, si uniscono a tre vie. Base = il file da cui la lettura è partita (base/… nell'artefatto).
# Una modifica fatta a mano dopo la base vince (descrizione, genere, titolo, luogo…); uno spettacolo tolto a mano non torna;
# gli spettacoli nuovi della lettura entrano; quelli che la lettura ha tolto (finiti, fuori provincia) escono.
CAMPI = {"eventi": "eventi", "mostre": "mostre"}


def _n(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def chiave(x):
    if "titolo" in x: return ("m", _n(x.get("titolo"))[:40], _n(x.get("sede"))[:30])
    return ("e", x.get("data"), _n(x.get("luogo"))[:30], _n(x.get("artista"))[:30])


def leggi_js(p):
    t = open(p, encoding="utf-8").read()
    return t[:t.index("=") + 1], json.loads(t[t.index("=") + 1:].strip().rstrip(";"))


def elenco(d):
    if isinstance(d, list): return d, None
    k = next((k for k in ("eventi", "mostre") if isinstance(d.get(k), list)), None)
    return (d[k] if k else []), k


def tre_vie(cur, inc, base):
    """cur = file attuale del ramo, inc = file della lettura, base = file da cui la lettura è partita (liste di dizionari)."""
    mi, mb = {chiave(x): x for x in inc}, {chiave(x): x for x in base}
    out, visti = [], set()
    for c in cur:
        k = chiave(c); visti.add(k)
        if k in mi:
            i, b = mi[k], mb.get(k)
            m = dict(i)
            for f, v in c.items():
                if b is None or b.get(f) != v: m[f] = v   # cambiato a mano dopo la base: vince
            out.append(m)
        elif k not in mb: out.append(c)                    # aggiunto a mano dopo la base
    for k, i in mi.items():
        if k not in visti and k not in mb: out.append(i)  # nuovo della lettura (se era nella base e ora manca: tolto a mano)
    return out


def unisci_file(dest, nuovo, base):
    if not (os.path.exists(dest) and base and os.path.exists(base)):
        shutil.copyfile(nuovo, dest); return "copiato"
    try:
        pc, dc = leggi_js(dest); pn, dn = leggi_js(nuovo); _, db = leggi_js(base)
    except Exception:
        shutil.copyfile(nuovo, dest); return "copiato"
    lc, k = elenco(dc); ln, _ = elenco(dn); lb, _ = elenco(db)
    unito = tre_vie(lc, ln, lb)
    if k: dn[k] = unito
    else: dn = unito
    blob = json.dumps(dn, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(dest, "w", encoding="utf-8").write(pn + blob + ";\n")
    return "unito"


def unisci(arrivi, radice=R, uscita="/tmp"):
    salvare, fallite, comuni = [], [], {}
    for d in sorted(glob.glob(os.path.join(arrivi, "citta-*"))):
        for f in glob.glob(os.path.join(d, "**", "*"), recursive=True):
            if os.path.isdir(f): continue
            rel = os.path.relpath(f, d)
            if rel.startswith("base/"): continue
            if rel.startswith("esito_"):
                if open(f).read().strip() != "success": fallite.append(rel[6:-4])
                continue
            if rel in IN_COMUNE:
                try: comuni.setdefault(rel, {}).update(json.load(open(f, encoding="utf-8")))
                except Exception: pass
                continue
            dest = os.path.join(radice, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.basename(rel) in ("eventi.js", "mostre.js"):
                print(f"  {rel}: {unisci_file(dest, f, os.path.join(d, 'base', rel))}")
            else:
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
