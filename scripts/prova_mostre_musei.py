"""Prova (15/12/2026) delle mostre dai calendari dei musei: elenco WordPress (tribe) e dati schema.org (percorso inverso)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA  # noqa: E402
tr = json.dumps({"events": [
    {"title": "Dadamaino. Il movimento delle cose", "start_date": "2026-12-01 10:00:00", "end_date": "2027-01-10 19:00:00", "url": "u1"},
    {"title": "Inaugurazione", "start_date": "2026-12-20 18:00:00", "end_date": "2026-12-20 20:00:00", "url": "u2"},
    {"title": "Laboratorio &amp; visita", "start_date": "2026-12-20 10:00:00", "end_date": "2026-12-20 12:00:00", "url": "u3"},
    {"title": "Mostra chiusa", "start_date": "2026-01-01 10:00:00", "end_date": "2026-02-01 10:00:00", "url": "u4"}]})
assert RA.tribe_mostre(tr, "2026-12-15") == [{"titolo": "Dadamaino. Il movimento delle cose", "inizio": "2026-12-01", "fine": "2027-01-10", "url": "u1"}]
ld = '<script type="application/ld+json">[{"@type":"ExhibitionEvent","name":"Luce","startDate":"2026-11-01","endDate":"2027-02-01","url":"x"},' \
     '{"@type":"Event","name":"Concerto","startDate":"2026-12-20T21:00"}]</script>'
assert RA.jsonld_mostre(ld, "2026-12-15") == [{"titolo": "Luce", "inizio": "2026-11-01", "fine": "2027-02-01", "url": "x"}]
assert RA.tribe_mostre("non json", "2026-12-15") == [] and RA.jsonld_mostre("", "2026-12-15") == []
assert RA.titolo_mostra('Proroga della mostra "Ornamenta. Tesori d\'eleganza"') == "Ornamenta. Tesori d'eleganza"
assert RA.titolo_mostra("Mostra: Luce del Nord") == "Luce del Nord" and RA.titolo_mostra("Mostra") == "Mostra"
assert RA.titolo_mostra("LA FORMA DEL PENSIERO") == "La forma del pensiero"
print("prova_mostre_musei: riuscita")
