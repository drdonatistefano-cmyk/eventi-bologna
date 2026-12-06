"""Prova (6/12/2026): le serate dei club si accendono da sole per ogni città di citta_cfg.py con il codice «techno»
(senza toccare serate.py); i comuni ammessi sono quelli della provincia e le frazioni vanno al loro comune."""
import os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import citta_cfg as CC  # noqa: E402
D = []
k = next(iter(CC.CITTA))
vecchio = dict(CC.CITTA[k])
CC.CITTA["zz"] = {**vecchio, "nome": "Zeta", "cartella": "zeta", "techno": "zeta",
                  "zone": {"Zeta": ["Zeta", "Borgo Zeta"]}, "alias": {"lido di zeta": "Zeta"}}
import serate as S  # noqa: E402
if S.CITTA.get("zz") != ("zeta", "Zeta", "zeta/serate.js"):
    D.append(f"la città con «techno» non entra in serate.CITTA: {S.CITTA.get('zz')}")
if "borgo zeta" not in S.COMUNI_OK.get("zz", set()) or "lido di zeta" not in S.COMUNI_OK.get("zz", set()):
    D.append("comuni ammessi della città nuova incompleti")
if S.ALIAS.get("lido di zeta") != "Zeta":
    D.append("la frazione non va al suo comune")
if "zz" not in S.PICCOLE:
    D.append("una città nuova senza serate deve essere normale (PICCOLE)")
pag = ('<a class="tev-tt" href="https://www.technoairlines.com/event/x-2099-01-02">Notte</a><small>Club Zeta · 23:00</small>'
       '<script type="application/ld+json">{"@type":"MusicEvent","url":"https://www.technoairlines.com/event/x-2099-01-02",'
       '"location":{"address":{"addressLocality":"Lido di Zeta"}}}</script>')
r = S.leggi_pagina(pag, "zz")
if not r or r[0]["citta"] != "Zeta":
    D.append(f"serata della frazione non portata a Zeta: {r}")
for kk in ("bo", "mi", "fi", "ra"):
    if kk not in S.CITTA:
        D.append(f"{kk} sparita dalle città delle serate")
if D:
    print("prova_serate_citta: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_serate_citta: riuscita")
