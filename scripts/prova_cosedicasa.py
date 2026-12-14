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
print("prova_cosedicasa: riuscita")
