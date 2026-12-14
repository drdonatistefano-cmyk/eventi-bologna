"""Prova (14/12/2026, Stefano: «Pisa non ha serate»): le province senza pagina technoairlines leggono la pagina della loro
zona (central-italy per la Toscana …) ma tengono solo le serate col comune scritto e della provincia; la pagina di zona si
scarica una volta sola per giro."""
import os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import serate as S  # noqa: E402
D = []
if "central-italy" not in S.pagine_extra("pi"): D.append(f"Pisa non legge la pagina della sua zona: {S.pagine_extra('pi')}")
if "lucca" not in S.pagine_extra("lu"): D.append("Lucca non legge la sua pagina di località")
if "sicily" not in S.pagine_extra("ct"): D.append("Catania non legge la pagina della Sicilia")


def ev(n, luogo, loc):
    u = f"https://www.technoairlines.com/event/{n}-2099-01-0{n}"
    it = f'{{"@type":"MusicEvent","url":"{u}","location":{{"address":{{"addressLocality":"{loc}"}}}}}}'
    ld = f'{{"@type":"ItemList","itemListElement":[{{"item":{it}}}]}}' if loc is not None else ""   # così technoairlines
    return (f'<a class="tev-tt" href="{u}">Notte {n}</a><small>{luogo} · 23:00</small>'
            + (f'<script type="application/ld+json">{ld}</script>' if ld else ""))


pag = ev(1, "Lumiere", "Pisa") + ev(2, "Tenax", "Firenze") + ev(3, "Senza Dati", None) + ev(4, "Cantiere", "San Giuliano Terme")
r = S.leggi_pagina(pag, "pi", severo=True)
if sorted(x["luogo"] for x in r) != ["Cantiere", "Lumiere"]:
    D.append(f"pagina di zona: dovevano restare solo le serate dei comuni di Pisa, non {[x['luogo'] for x in r]}")
chiamate = []
S.scarica = lambda u: chiamate.append(u) or "x"
S._CACHE.clear(); S.scarica_una_volta("https://www.technoairlines.com/events/central-italy/2099-01"); S.scarica_una_volta("https://www.technoairlines.com/events/central-italy/2099-01")
if len(chiamate) != 1: D.append(f"la pagina di zona si scarica più volte: {chiamate}")
if S.NOMI_EN.get("florence") != "firenze": D.append("nomi inglesi delle città non tradotti")
if D:
    print("prova_serate_zone: DIFETTI"); [print(" -", d) for d in D]; sys.exit(1)
print("prova_serate_zone: riuscita")
