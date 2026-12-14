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
assert len(v) == 1 and v[0]["rassegna"] == "Roma Volley" and v[0]["luogo"] == "PalaTiziano" and v[0]["citta"] == "Roma", v
riga2 = riga.replace("PalaTiziano Roma (RM)", "Kioene Arena Roma (RM)")
S.get = lambda u, tent=3, js=False: riga2 if "IdFase=1" in u else ""
v = S.superlega_auto()
assert v[0]["luogo"] == "Kioene Arena" and v[0]["citta"] == "Roma", v
g = (S.OGGI + datetime.timedelta(days=5)).isoformat()
def finto(u, tent=3, js=False):
    if not js: return ""
    if "t_id=" not in u: return {"matches": [{"id": 1, "h_team_id": 10, "v_team_id": 11}]}
    return {"matches": [{"id": 7, "h_team_id": 10, "h_team_name": "Roma Basket", "v_team_name": "Ospite", "plant_name": "PalaTiziano",
                         "town_name": "ROMA", "match_datetime": g + " 20:30:00", "game_status": 0, "day_name": "Giornata 9"}]}
S.get = finto
S.ora_roma = lambda s: datetime.datetime.fromisoformat(s)
b = S.lba_auto()
assert len(b) == 1 and b[0]["citta"] == "Roma", b
# 14/12/2026 (Pisa senza sport): Serie B da tuttomercatoweb quando fixturedownload e openfootball non l'hanno
d2 = S.OGGI + datetime.timedelta(days=20)
MM = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"][d2.month - 1]
tmw = (f'<a>Giornata n. 19</a><div class="row"> <div class="col-sm-7 col-8">Lazio-Pisa</div> <div class="col-sm-5 col-4 text-center">dom {d2.day} {MM}, 15:00</div></div>'
       f'<div class="row"> <div class="col-sm-7 col-8">Lazio-Bari</div> <div class="col-sm-5 col-4 text-center"><a href="x">3-3</a></div></div>')
p_ = S.tmw_partite(tmw, S.OGGI.year if S.OGGI.month >= 7 else S.OGGI.year - 1)
assert p_ == [("19", "Lazio", "Pisa", d2, "15:00")], p_
tmw2 = (f'<a>Giornata n. 19</a><div class="row"> <div class="col-sm-7 col-8">Cesena-Pisa</div> <div class="col-sm-5 col-4 text-center">'
        f'<span class="small">{d2.day:02d}/{d2.month:02d}/{d2.year % 100:02d} 17:15</span></div></div>')
assert S.tmw_partite(tmw2, 2026) == [("19", "Cesena", "Pisa", d2, "17:15")], S.tmw_partite(tmw2, 2026)
tmw3 = (f'<h3 class="fs-7">Giornata n. 1</h3><div class="row"> <div class="col-sm-6 col-6">Livorno-Torres</div> '
        f'<div class="col-sm-3 col-3 text-center"><a href="x">3-1</a></div><div class="col-sm-3 col-3 text-center">'
        f'<span class="small">{d2.day:02d}/{d2.month:02d}/{d2.year % 100:02d} 17:30</span></div></div>')
assert S.tmw_partite(tmw3, 2026) == [("20", "Torres", "Livorno", d2, "17:30")], S.tmw_partite(tmw3, 2026)
print("prova_sport_auto: riuscita")
