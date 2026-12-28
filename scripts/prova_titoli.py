"""Prova di scripts/titoli.py: titoli maiuscoli, sigle, orari impossibili; il resto del file non cambia (28/12/2026)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import titoli as T
C = {"IL SINDACO DEL RIONE SANITA'": "Il Sindaco del Rione Sanita'", "V SINFONIA: LA CONSACRAZIONE": "V Sinfonia: La Consacrazione", "L’OPERA DI ROMA": "L’Opera di Roma",
     "NEW YEAR’S EVE AT TUNNEL CLUB": "New Year’s Eve at Tunnel Club", "PASSIONI D’OPERA – GRAN GALA": "Passioni d’Opera – Gran Gala", "OUTCAST 14TH BIRTHDAY": "Outcast 14th Birthday",
     "STADI 2027 “PER SEMPRE NOI”": "Stadi 2027 “Per Sempre Noi”", "WTF — FLUO FIESTA": "WTF — Fluo Fiesta", "RKOMI LIVE 2027": "Rkomi Live 2027", "ABBAdream": "ABBAdream", "U2": "U2", "FJORD": "FJORD",
     "Slava's Snowshow": "Slava's Snowshow", "IX SINFONIA": "IX Sinfonia"}
for a, b in C.items():
    assert T.titolo_leggibile(a) == b, (a, T.titolo_leggibile(a)); assert T.titolo_leggibile(b) == b, ("non è stabile", b)
E = lambda i, o, l, d="2027-02-03": '{"id":"%s","data":"%s","ora":"%s","artista":"Tape","luogo":"%s"}' % (i, d, o, l)
F = 'window.X={"eventi":[' + ",".join([E("a", "03:28", "Teatro Filodrammatici"), E("b", "01:45", "Tunnel Club"), E("c", "20:30", "Teatro Duse"), E("d", "03:00", "Teatro Duse", "2027-01-01"), E("e", "04:00", "Club Modà")]) + "]};\n"
x, a, b = T.sistema(F)
assert (a, b) == (0, 2) and x == F.replace(E("e", "04:00", "Club Modà"), E("e", "n.d.", "Club Modà")).replace(E("a", "03:28", "Teatro Filodrammatici"), E("a", "n.d.", "Teatro Filodrammatici")), x
assert T.sistema(x) == (x, 0, 0)
print("prova_titoli: riuscita")
