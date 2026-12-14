"""Prova (14/12/2026) del metodo «atcl» di locali_sito.py: le schede della pagina di una città del circuito ATCL, senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402
U = "https://www.atcllazio.it/stagione-teatrale-2026-2027/rieti/"
H = ('<article class="card" data-tags="prosa"> <div class="ph"> <span class="data">19 FEB 2027</span> <span class="gtag">Prosa</span> </div>'
     ' <div class="body"> <div class="teatro">Teatro Flavio Vespasiano</div> <h3>OTELLO</h3> <a class="more" '
     'href="https://www.atcllazio.it/stagione-teatrale-2026-2027/otello/">Scheda &amp; biglietti &rarr;</a> </div> </article>'
     '<article class="card"><span class="data">31 XYZ 2027</span><h3>Rotta</h3><a href="x">x</a></article>')
r = LS.m_atcl({"url": U}, pagine={U: H})
assert r == [{"titolo": "OTELLO", "data": "2027-02-19", "fino": "2027-02-19", "ora": "", "fonte": "https://www.atcllazio.it/stagione-teatrale-2026-2027/otello/",
              "biglietti": "", "descrizione": "", "categorie": "Prosa", "sede": "Teatro Flavio Vespasiano"}], r
print("prova_atcl: riuscita")
