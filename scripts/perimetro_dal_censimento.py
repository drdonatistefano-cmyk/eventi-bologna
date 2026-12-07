#!/usr/bin/env python3
"""Perimetro di una provincia preparata (zone in scripts/citta_cfg.py) dai comuni ISTAT del censimento (8/12/2026).
nuova_provincia.py, se il censimento non c'è ancora, mette solo il capoluogo: dopo il censimento questo programma scrive
due zone, il capoluogo e «Provincia» con tutti gli altri comuni. Non tocca le province con zone già fatte a mano (più di 2).
Uso: python3 scripts/perimetro_dal_censimento.py vr [na rm …]"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(R, "scripts", "citta_cfg.py")


def aggiorna(sigla, testo):
    cen = json.load(open(os.path.join(R, "dati", "censimento_luoghi", f"{sigla}.json"), encoding="utf-8"))
    comuni = sorted(cen.get("comuni") or [])
    if len(comuni) < 2: return testo, f"{sigla}: comuni del censimento mancanti"
    m = re.search(r'(    "%s": \{\n(?:.*\n)*?        "zone": \{\n)((?:            .*\n)*?)(        \},\n)' % sigla, testo)
    if not m: return testo, f"{sigla}: voce non trovata"
    zone = re.findall(r'^            "([^"]+)":', m.group(2), re.M)
    if len(zone) > 2: return testo, f"{sigla}: zone fatte a mano ({len(zone)}), non tocco"
    cap = zone[0] if zone else comuni[0]
    altri = [c for c in comuni if c != cap]
    righe = f'            "{cap}": ["{cap}"],\n            "Provincia": [' + ", ".join(json.dumps(c, ensure_ascii=False) for c in altri) + "],\n"
    return testo[:m.start(2)] + righe + testo[m.end(2):], f"{sigla}: {cap} + Provincia ({len(altri)} comuni)"


if __name__ == "__main__":
    t = open(P, encoding="utf-8").read()
    for s in sys.argv[1:]:
        t, msg = aggiorna(s, t); print(msg)
    open(P, "w", encoding="utf-8").write(t)
