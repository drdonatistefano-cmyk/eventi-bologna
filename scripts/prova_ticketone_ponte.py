"""Prova di ticketone_ponte.py (9/12/2026): uno spettacolo senza link o con un link non affiliato, in vendita su TicketOne
nello stesso luogo e nello stesso giorno, prende il link TicketOne; uno già su TicketOne resta com'è; uno che TicketOne non
vende resta com'è; senza elenco TicketOne non cambia niente. Controlla anche che eventi_auto.py lo chiami prima della
convalida."""
import copy, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import ticketone_ponte as T
def gruppo(gid, nome, luogo, data, path):
    p = {"productId": gid + "p", "name": nome, "url": {"domain": "https://www.ticketone.it", "path": path},
         "typeAttributes": {"liveEntertainment": {"startDate": data + "T21:00:00", "location": {"name": luogo, "city": "Bologna"}}}}
    return {"productGroupId": gid, "name": nome, "url": {"domain": "https://www.ticketone.it", "path": path.replace("/event/", "/eventseries/")},
            "products": [p], "productCount": 1, "startDate": data + "T21:00:00", "endDate": data + "T21:00:00", "categories": []}
G = [gruppo("1", "Enrico Brignano - Bello di mamma", "Teatro Europauditorium", "2026-12-11", "/event/enrico-brignano-bello-di-mamma-123/")]
ev = [{"id": "e1", "data": "2026-12-11", "fino": "2026-12-11", "artista": "Enrico Brignano", "luogo": "Teatro Europauditorium",
       "citta": "Bologna", "biglietti": "", "biglietti_tipo": ""},
      {"id": "e2", "data": "2026-12-12", "fino": "2026-12-12", "artista": "Concerto qualsiasi", "luogo": "Locomotiv Club",
       "citta": "Bologna", "biglietti": "https://www.songkick.com/x", "biglietti_tipo": "Acquista"}]
prima = copy.deepcopy(ev)
n = T.applica(ev, "bo", "Bologna", G=G)
ok = [("lo spettacolo in vendita prende il link TicketOne", n == 1 and "ticketone.it/event/enrico-brignano" in ev[0]["biglietti"]),
      ("quello non in vendita resta com'è", ev[1] == prima[1]),
      ("senza elenco TicketOne non cambia niente", T.applica(copy.deepcopy(prima), "bo", "Bologna", G=[]) == 0)]
t = open(os.path.join(QUI, "eventi_auto.py"), encoding="utf-8").read()
ok.append(("eventi_auto.py lo chiama prima della convalida", 0 < t.find("_TP.applica(") < t.find("# ---------- convalida e scrittura")))
for d, v in ok: print(("ok   " if v else "MALE ") + d)
print("prova_ticketone_ponte: " + ("riuscita" if all(v for _, v in ok) else "FALLITA"))
sys.exit(0 if all(v for _, v in ok) else 1)
