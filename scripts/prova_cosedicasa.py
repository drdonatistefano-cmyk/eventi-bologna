"""Prova (14/12/2026) della lettura delle schede delle mostre di cosedicasa.com (regole_auto.cosedicasa_scheda), senza rete."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA  # noqa: E402
ld = {"@context": "https://schema.org", "@type": "ExhibitionEvent",
      "name": "Mostra Geografie della Presenza – medullastudiomedulla. Fotografia, corpo e architettura - San Miniato",
      "startDate": "2026-12-11", "endDate": "2027-01-14",
      "location": {"@type": "Place", "name": "Palazzo Grifoni, piazza Grifoni 12, , San Miniato (, Toscana), Toscana",
                   "address": {"@type": "PostalAddress", "addressLocality": "San Miniato (Pisa)", "streetAddress": "piazza Grifoni 12"}}}
s = RA.cosedicasa_scheda(f'<script type="application/ld+json">{json.dumps(ld)}</script>')
assert s == {"titolo": "Geografie della Presenza – medullastudiomedulla. Fotografia, corpo e architettura", "inizio": "2026-12-11",
             "fine": "2027-01-14", "sede": "Palazzo Grifoni", "comune": "San Miniato"}, s
ld.pop("endDate")
assert RA.cosedicasa_scheda(f'<script type="application/ld+json">{json.dumps(ld)}</script>') is None   # senza chiusura non entra
assert RA.cosedicasa_scheda("<p>niente</p>") is None
# 24/12/2026: niente falsi errori a ogni giro. (1) arte.it: nelle province piccole le mostre lette sono solo quelle nazionali
assert RA.arte_da_controllare(455, 0, {"fuori perimetro": 455}, 455) is False
assert RA.arte_da_controllare(456, 0, {"fuori perimetro": 456}, 455) is False
assert RA.arte_da_controllare(470, 0, {"fuori perimetro": 470}, 455) is True      # la pagina della provincia ha mostre sue e nessuna entra
assert RA.arte_da_controllare(455, 0, {"fuori perimetro": 400, "data illeggibile": 55}, 455) is True
assert RA.arte_da_controllare(455, 2, {"fuori perimetro": 453}, 455) is False
assert RA.arte_da_controllare(455, 0, {"fuori perimetro": 440, "già in guida": 15}, 455) is False
# (2) cosedicasa: il 404 della pagina per provincia è atteso (si passa alla regione) e non va fra gli errori; gli altri sì
import os, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eventi_auto.py"), encoding="utf-8").read()
assert 'get(u, tent=1, manca_va_bene=True)' in src and 'manca_va_bene and getattr(ex, "code", 0) == 404' in src
assert len(re.findall(r"manca_va_bene=True", src)) == 2, "il silenzio sul 404 vale solo per le due pagine del mese di cosedicasa (provincia e regione)"
assert 'get(f"https://www.cosedicasa.com/mostre/regione/{reg}", tent=1)' in src, "l'ultima strada (la regione senza mese) resta fra gli errori se manca"
pagina = ('<a href="https://www.cosedicasa.com/mostre/regione/lombardia">Lombardia</a> <a href="https://www.cosedicasa.com/mostre/provincia/varese/mese/gennaio-2027">gen</a>'
          '<a href="https://www.cosedicasa.com/mostre/geografie-della-presenza/">x</a> <a href=https://www.cosedicasa.com/mostre/monet-a-varese>y</a>'
          '<a href="https://www.cosedicasa.com/mostre/geografie-della-presenza">x</a> <a href="https://www.cosedicasa.com/mostre/mese/gennaio-2027">m</a>')
assert RA.cosedicasa_link(pagina) == ["https://www.cosedicasa.com/mostre/geografie-della-presenza", "https://www.cosedicasa.com/mostre/monet-a-varese"], RA.cosedicasa_link(pagina)
assert "RA.cosedicasa_link(h)" in src
print("prova_cosedicasa: riuscita")
