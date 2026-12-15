"""Prova (15/12/2026) della lettura della ricerca eventi del Ministero della Cultura (regole_auto.mic_risultati e mic_date)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA  # noqa: E402
card = ('<div class="category-top mb-3 text-truncate"> <span class="category text-muted line-1">Mostra</span> </div> '
        '<h3 class="h5 font-weight-bold card-title mb-2 line-1"> <a class="text-secondary text-decoration-none" '
        'href="https://cultura.gov.it/evento/musei-nazionali-di-matera-a-ci-appartjn-vicinati">Musei nazionali di Matera - A cì appartjn? Vicinati</a> </h3>'
        ' <div class="extra-text ml-0"> <strong class="small d-block line-1 font-italic neutral-2-color-b4 font-weight-semibold"> '
        'Musei nazionali di Matera - Ex Ospedale San Rocco </strong> <small class="neutral-2-color-b4 font-italic font-weight-light"> Matera (MT) </small>')
r = RA.mic_risultati("<html>" + card + card.replace("Mostra", "Convegno/conferenza").replace("Matera (MT)", "Potenza (PZ)") + "</html>")
assert len(r) == 2 and r[0] == {"categoria": "Mostra", "url": "https://cultura.gov.it/evento/musei-nazionali-di-matera-a-ci-appartjn-vicinati",
                                 "titolo": "Musei nazionali di Matera - A cì appartjn? Vicinati",
                                 "sede": "Musei nazionali di Matera - Ex Ospedale San Rocco", "comune": "Matera", "sigla": "mt"}, r
assert r[1]["sigla"] == "pz" and r[1]["categoria"] == "Convegno/conferenza"
pag = ('<time datetime="2026-06-20 00:00:00" class="card-calendar"><span>20</span></time> <div><h5>Inizio evento</h5></div>'
       '<time datetime="2026-09-20 00:00:00" class="card-calendar"><span>20</span></time> <div><h5>Fine evento</h5></div>')
assert RA.mic_date(pag) == ("2026-06-20", "2026-09-20"), RA.mic_date(pag)
assert RA.mic_date("<p>niente</p>") == ("", "")
print("prova_mic_mostre: riuscita")
