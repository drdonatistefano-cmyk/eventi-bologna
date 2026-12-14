"""Prova (14/12/2026) del metodo «ertfvg» di locali_sito.py: calendario del circuito ERT FVG, senza rete."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402
U = "https://ertfvg.it/calendario/"; S = "https://ertfvg.it/spettacoli/sette-a-tebe/"
H = ('<article class="item--wrapper group relative" data-categoria="teatro"> <a href="https://ertfvg.it/calendario/?genere=teatro" '
     'class="item--catbadge teatro"> Teatro </a> <h2 class="text-2xl">SETTE A TEBE</h2> <ul><li>18/12 &mdash; Lestizza</li><li>13/01 &mdash; Monfalcone</li></ul> '
     f'<a class="item--cta" href="{S}">Vedi</a></article>')
P = {U: H, S: "<ul><li>18/12 &mdash; Lestizza</li><li>13/01 &mdash; Monfalcone</li></ul>"}
r = LS.m_ertfvg({"url": U, "_oggi": datetime.date(2026, 12, 14)}, pagine=P)
assert [(x["titolo"], x["data"], x["sede"], x["categorie"]) for x in r] == [("SETTE A TEBE", "2026-12-18", "Lestizza", "Teatro"),
                                                                           ("SETTE A TEBE", "2027-01-13", "Monfalcone", "Teatro")], r
print("prova_ertfvg: riuscita")
