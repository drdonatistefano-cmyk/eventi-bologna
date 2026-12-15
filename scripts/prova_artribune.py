"""Prova (15/12/2026) della lettura delle schede delle mostre di artribune.com (regole_auto.artribune_scheda), senza rete."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA  # noqa: E402
ld = {"@context": "https://schema.org", "@graph": [{"@type": "BreadcrumbList"}, {"@type": "Event", "name": "Atlanti Babelici",
      "startDate": "2026-12-01", "endDate": "2026-12-18",
      "location": {"@type": "Place", "name": "CASA DI ORTEGA",
                   "address": {"@type": "PostalAddress", "streetAddress": "Via S. Nicola del Sole", "addressLocality": "Matera"}}}]}
s = RA.artribune_scheda(f'<script type="application/ld+json">{json.dumps(ld)}</script>')
assert s == {"titolo": "Atlanti Babelici", "inizio": "2026-12-01", "fine": "2026-12-18", "sede": "Casa di Ortega", "comune": "Matera", "testo": ""}, s
ld["@graph"][1]["location"]["name"] = "MUSMA - MUSEO DELLA SCULTURA CONTEMPORANEA"
assert RA.artribune_scheda(f'<script type="application/ld+json">{json.dumps(ld)}</script>')["sede"] == "MUSMA - Museo della Scultura Contemporanea"
ld["@graph"][1].pop("endDate")
assert RA.artribune_scheda(f'<script type="application/ld+json">{json.dumps(ld)}</script>') is None   # senza chiusura non entra
assert RA.artribune_scheda("<p>niente</p>") is None
# com'è davvero la scheda (15/12/2026): «@graph» è un solo evento, non un elenco
vero = {"@context": "https://schema.org", "@graph": {"@type": "Event", "name": "Atlanti Babelici", "startDate": "2026-12-01", "endDate": "2026-12-18",
        "location": {"@type": "Place", "name": "CASA DI ORTEGA", "address": {"@type": "PostalAddress", "addressLocality": "Matera"}}}}
assert RA.artribune_scheda(f'<script type="application/ld+json">{json.dumps(vero)}</script>')["sede"] == "Casa di Ortega"
print("prova_artribune: riuscita")
