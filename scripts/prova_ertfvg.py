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
# 26/12/2026: genere e interpreti dal riquadro, frase col paese quando il teatro non c'è
assert r[0]["genere_certo"] == ("Teatro", "Prosa") and r[0]["chi"] == "", r[0]
H2 = H.replace('data-categoria="teatro"', 'data-keywords="Sette a Tebe Giulio Scarpati e Amanda Sandrelli" data-categoria="danza, treeart"')
x = LS.m_ertfvg({"url": U, "_oggi": datetime.date(2026, 12, 14)}, pagine={U: H2})[0]
assert (x["chi"], x["genere_certo"]) == ("Giulio Scarpati e Amanda Sandrelli", ("Teatro", "Danza")), x
for k in ("Molière", "Questo terribile amore per la guerra", "Paolo Maurensig"):   # autore o sottotitolo: non sono in scena
    assert LS.m_ertfvg({"url": U, "_oggi": datetime.date(2026, 12, 14)}, pagine={U: H.replace('data-categoria="teatro"', f'data-keywords="Sette a Tebe {k}" data-categoria="teatro"')})[0]["chi"] == "", k
import regole_auto as RA, descrizioni as DS  # noqa: E402
f = RA.frase_circuito({"titolo": "Falstaff", "data": "2027-01-07", "fino": "2027-01-07", "ora": "", "chi": "Emilio Solfrizzi"}, "Tolmezzo", "Tolmezzo", "Coda.")
assert f == "In scena Emilio Solfrizzi, a Tolmezzo giovedì 7 gennaio. Coda.", f
assert DS.generica("«Falstaff», serata al Tolmezzo (Tolmezzo), giovedì 7 gennaio. Spettacolo del circuito.") and not DS.generica(f)
print("prova_ertfvg: riuscita")
