"""Prova di scripts/robot_visite.py (3/12/2026): le visite finte da fuori Europa/Nord America si tolgono solo
per i contatori protetti, dal giorno della regola, mai sotto zero; Italia, USA e paese sconosciuto restano."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_visite as rv

ok = True
def guarda(cond, cosa):
    global ok
    print(("ok  " if cond else "NO  ") + cosa); ok = ok and cond

paesi = [{"id": "IT", "count": 10}, {"id": "US", "count": 3}, {"id": "BR", "count": 4}, {"id": "PK", "count": 2},
         {"id": "RU", "count": 3}, {"id": "", "count": 5}, {"id": "mx", "count": 1}]
guarda(rv.fuori_porta(paesi) == 6, "fuori porta: Brasile 4 + Pakistan 2 (Italia, USA, Russia, Messico e sconosciuto restano)")
guarda(rv.fuori_porta([]) == 0 and rv.fuori_porta(None) == 0, "nessun paese, niente da togliere")

adesso = datetime.datetime(2026, 12, 3, 9, 0, tzinfo=datetime.timezone.utc)
chiamate = []
def leggi(i, f):
    chiamate.append((i, f)); return paesi
t = rv.robot_per_giorno("achplaces", ["2026-12-01", "2026-12-02", "2026-12-03"], adesso, leggi)
guarda(abs(rv.quota_fuori(paesi) - 6/28) < 1e-9, "quota estera: 6 su 28 conteggi")
guarda(rv.quota_fuori([]) == 0, "nessun conteggio, quota zero")
guarda(t == {"2026-12-02": round(6/28, 4), "2026-12-03": round(6/28, 4)}, "Places: quota dal 2/12 in poi, non il 1/12")
guarda(chiamate[-1][1] == adesso, "oggi si legge fino all'ora attuale, non nel futuro")
guarda(rv.robot_per_giorno("achdinners", ["2026-12-02"], adesso, leggi) == {}, "Dinners: nessuna pulizia (non ha la regola)")
mezzanotte = datetime.datetime(2026, 12, 3, 0, 0, tzinfo=datetime.timezone.utc)
guarda("2026-12-03" not in rv.robot_per_giorno("achplaces", ["2026-12-03"], mezzanotte, leggi), "a mezzanotte il giorno nuovo vuoto si salta")
v = {"2026-12-02": 623, "2026-12-03": 4, "2026-12-01": 50}
tolte = rv.togli(v, {"2026-12-02": 0.8, "2026-12-03": 1.2})
guarda(v == {"2026-12-02": 125, "2026-12-03": 0, "2026-12-01": 50}, "si toglie la quota del giorno, mai sotto zero, gli altri giorni restano")
guarda(tolte == {"2026-12-02": 498, "2026-12-03": 4}, "le visite tolte si contano a parte")
print("prova_robot_visite:", "TUTTO OK" if ok else "FALLITA"); sys.exit(0 if ok else 1)
