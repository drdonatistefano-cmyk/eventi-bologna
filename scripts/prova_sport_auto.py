"""Prova del modo automatico dello sport (12/12/2026): una provincia senza squadre scritte a mano prende le partite in casa
giocate nei suoi comuni (calcio dal comune della squadra, SuperLega dalla sigla accanto al palazzetto), e non quelle fuori."""
import datetime, os, subprocess, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["sport_auto.py", "rm", "--prova"]
sys.path.insert(0, QUI)
import sport_auto as S

assert S.AUTO, "Roma non ha squadre scritte a mano: deve andare in automatico"
assert S._nel_perimetro("Roma") and not S._nel_perimetro("Napoli")
dom = (S.OGGI + datetime.timedelta(days=10)).isoformat()
fxd = [{"HomeTeam": "Lazio", "AwayTeam": "Napoli", "DateUtc": dom + " 19:45:00Z", "Location": "Stadio Olimpico", "RoundNumber": 18, "HomeTeamScore": None},
       {"HomeTeam": "Napoli", "AwayTeam": "Roma", "DateUtc": dom + " 19:45:00Z", "Location": "Stadio Diego Armando Maradona", "RoundNumber": 18, "HomeTeamScore": None}]
S.get = lambda u, tent=3, js=False: fxd if "serie-a" in u else ([] if js else "")
out = S.serie_a_auto()
assert len(out) == 1 and out[0]["artista"] == "Lazio – Napoli" and out[0]["citta"] == "Roma" and out[0]["luogo"] == "Stadio Olimpico", out
d = S.OGGI + datetime.timedelta(days=12)
riga = (f'<table id="GareGiornata"><tr><td>1ª Giornata Andata - Domenica {d.day} dicembre {d.year}</td></tr>'
        f'<tr><td>1</td><td>{d.day}/{d.month}/{d.year} Ore 18:00</td><td>Roma Volley</td><td>-</td><td>Modena</td><td>0-0</td><td>PalaTiziano Roma (RM)</td></tr>'
        f'<tr><td>2</td><td>{d.day}/{d.month}/{d.year} Ore 18:00</td><td>Modena</td><td>-</td><td>Roma Volley</td><td>0-0</td><td>PalaPanini Modena (MO)</td></tr></table>')
S.get = lambda u, tent=3, js=False: riga if "IdFase=1" in u else ""
v = S.superlega_auto()
assert len(v) == 1 and v[0]["rassegna"] == "Roma Volley", v
print("prova_sport_auto: riuscita")
