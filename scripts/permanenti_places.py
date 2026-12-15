#!/usr/bin/env python3
"""Esposizioni permanenti per Ach's Places (15/12/2026, Stefano: «le esposizioni permanenti devono andare in places»).
Il giro degli eventi non mette in Events le mostre permanenti, di anni o i nuovi allestimenti stabili: le annota nel resoconto
di ogni provincia (dati/auto_xx.json, voce «permanenti»). Qui si raccolgono in dati/permanenti_places.json, per provincia, con
titolo, sede, comune, date e fonte: la chat Places le legge da lì (richiesta in coordinamento/PASSAGGIO-CONSEGNE.md)."""
import datetime, glob, json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def raccogli(resoconti, oggi):
    """resoconti: {sigla: dict del resoconto}. Restituisce {sigla: [permanenti non chiuse, senza doppioni, in ordine]}."""
    out = {}
    for s, r in sorted(resoconti.items()):
        visti, el = set(), []
        for p in (r.get("permanenti") or []):
            k = (p.get("titolo", "").lower(), p.get("sede", "").lower())
            if k in visti or (p.get("fine") or "9999") < oggi: continue
            visti.add(k); el.append(p)
        if el: out[s] = sorted(el, key=lambda p: (p.get("comune", ""), p.get("sede", ""), p.get("titolo", "")))
    return out


if __name__ == "__main__":
    oggi = datetime.date.today().isoformat()
    res = {}
    for f in glob.glob(os.path.join(R, "dati", "auto_*.json")):
        s = re.search(r"auto_([a-z]{2})\.json$", f)
        if not s: continue
        try: res[s.group(1)] = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError): pass
    out = raccogli(res, oggi)
    json.dump({"_nota": "Esposizioni permanenti trovate dal giro degli eventi e tenute fuori da Events: sono per Ach's Places "
                        "(Stefano 15/12/2026). Scritto da scripts/permanenti_places.py.",
               "_aggiornato": oggi, "province": out}, open(os.path.join(R, "dati", "permanenti_places.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"permanenti per Places: {sum(len(v) for v in out.values())} in {len(out)} province")
