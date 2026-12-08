"""Prova (8/12/2026) di scripts/ticketone_abbina.py: le date di TicketOne fuori dai comuni della provincia non entrano
(Venezia: «Verona»), le frazioni note diventano il loro comune («Bibione» → San Michele al Tagliamento)."""
import json, os, subprocess, sys, tempfile
QUI = os.path.dirname(os.path.abspath(__file__))
D = []
t = tempfile.mkdtemp(); c = os.path.join(t, "venezia"); os.makedirs(c)
json.dump([], open(os.path.join(c, "eventi.json"), "w"))
def prod(pid, citta, luogo):
    return {"productId": pid, "link": "https://www.ticketone.it/event/x-%s/" % pid, "url": {"domain": "https://www.ticketone.it", "path": "/event/x-%s/" % pid},
            "typeAttributes": {"liveEntertainment": {"startDate": "2027-06-0%sT21:00:00+02:00" % pid, "location": {"name": luogo, "city": citta}}}}
G = [{"productGroupId": "1", "name": "Concerto Prova", "description": "", "productCount": 3, "url": {"domain": "https://www.ticketone.it", "path": "/artist/prova/"},
      "categories": [{"name": "Pop & Rock", "parentCategory": {"name": "Concerti"}}],
      "products": [prod("1", "Verona", "Arena di Verona"), prod("2", "Bibione", "Arena Bibione"), prod("3", "Venezia", "Teatro Malibran")]}]
json.dump(G, open(os.path.join(t, "g.json"), "w"))
subprocess.run([sys.executable, os.path.join(QUI, "ticketone_abbina.py"), c, os.path.join(t, "g.json"), "Venezia", "--aggiungi"], capture_output=True, text=True)
ev = json.load(open(os.path.join(c, "eventi.json")))
citta = sorted(e["citta"] for e in ev)
if citta != ["San Michele al Tagliamento", "Venezia"]: D.append(f"comuni: {citta}")
for x in D: print("FALLITA", x)
print("prova_ticketone_provincia:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
