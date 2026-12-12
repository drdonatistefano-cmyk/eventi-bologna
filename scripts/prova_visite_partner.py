"""Prova di scripts/visite_partner.py: visite e musei dei partner affiliati nella sezione Visite guidate (11/12/2026)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_partner as V

D = []
G = [["https://www.getyourguide.com/matera-l1/guided-visit-of-the-sassi-di-matera-t1/", "matera", "1", "guided-visit-of-the-sassi-di-matera", "1"],
     ["https://www.getyourguide.com/matera-l1/matera-homemade-ravioli-italian-cooking-class-t2/", "matera", "1", "matera-homemade-ravioli-italian-cooking-class", "2"],
     ["https://www.getyourguide.com/bologna-l2/forli-walking-tour-historic-center-t3/", "bologna", "2", "forli-walking-tour-historic-center", "3"],
     ["https://www.getyourguide.com/castro-l3/castro-penguins-in-chiloe-tour-t4/", "castro", "3", "castro-penguins-in-chiloe-tour", "4"],
     ["https://www.getyourguide.com/agra-l4/taj-mahal-guided-tour-t5/", "agra", "4", "taj-mahal-guided-tour", "5"],
     ["https://www.getyourguide.com/rome-l5/rome-colosseum-entry-ticket-t6/", "rome", "5", "rome-colosseum-entry-ticket", "6"]]
T = [["https://www.tiqets.com/it/attrazioni-matera-c1/biglietti-per-casa-noha-p1/", "attrazioni-matera-c1", "biglietti-per-casa-noha", "1"],
     ["https://www.tiqets.com/it/cose-da-fare-venezia-c2/biglietti-per-museo-ebraico-di-venezia-biglietto-d-ingresso-p2/", "cose-da-fare-venezia-c2", "biglietti-per-museo-ebraico-di-venezia-biglietto-d-ingresso", "2"],
     ["https://www.tiqets.com/it/attrazioni-londra-c3/biglietti-per-tower-of-london-p3/", "attrazioni-londra-c3", "biglietti-per-tower-of-london", "3"],
     ["https://www.tiqets.com/it/napoli-attractions-c4/biglietti-per-positano-gita-in-barca-da-napoli-p4/", "napoli-attractions-c4", "biglietti-per-positano-gita-in-barca-da-napoli", "4"]]
t = tempfile.mkdtemp(); os.makedirs(os.path.join(t, "rm"))
json.dump([{"categories": [{"name": "Mostre e Musei"}], "link": "https://www.ticketone.it/artist/museo-x/", "name": "Museo dei Cappuccini",
            "products": [{"typeAttributes": {"liveEntertainment": {"location": {"city": "Roma"}}}}]},
           {"categories": [{"name": "Concerti"}], "link": "https://www.ticketone.it/artist/y/", "name": "Concerto"}],
          open(os.path.join(t, "rm", "ticketone.json"), "w"))
d = V.filtra(G, T, t)
mt = [(r[2], r[3]) for r in d.get("mt", [])]
if ("Guided visit of the sassi di matera", "GetYourGuide") not in mt or ("Casa noha", "Tiqets") not in mt or len(mt) != 2:
    D.append(f"Matera: visita GetYourGuide e museo Tiqets, senza il corso di cucina: {mt}")
if [r[1] for r in d.get("fc", [])] != ["Forlì"] or d.get("bo"): D.append("una visita che comincia con Forlì va a Forlì-Cesena")
if "le" in d: D.append("Castro del Cile finito a Lecce")
if "ve" not in d: D.append("«cose-da-fare-venezia» di Tiqets non riconosciuta")
if "na" in d: D.append("la gita in barca da Napoli non è una visita")
rm = sorted(r[3] for r in d.get("rm", []))
if rm != ["GetYourGuide", "TicketOne"]: D.append(f"Roma: Colosseo (GetYourGuide) e museo TicketOne, non il concerto: {rm}")
s = V.schede("mt", "2026-12-11", d)
g = [x for x in s if x["biglietti_tipo"] == "GetYourGuide"][0]; q = [x for x in s if x["biglietti_tipo"] == "Tiqets"][0]
if g["fino"] != "2027-02-09" or "partner_id=Y9VWGXI" not in g["biglietti"]: D.append(f"link GetYourGuide senza codice: {g}")
if not q["biglietti"].startswith("https://www.awin1.com/cread.php?awinmid=12427&awinaffid=3146807&ued=https%3A%2F%2Fwww.tiqets.com"):
    D.append(f"link Tiqets senza Awin: {q['biglietti']}")
if "Biglietto d'ingresso" not in V.schede("rm", "2026-12-11", d)[0]["descrizione"] and "Biglietto d'ingresso" not in V.schede("rm", "2026-12-11", d)[1]["descrizione"]:
    D.append("un museo deve dire «Biglietto d'ingresso», non «Visita guidata»")
if V.pulisci("moom matera olive oil museum biglietto d ingresso", "Matera") != "Moom Matera olive oil museum biglietto d'ingresso":
    D.append(f"pulizia del titolo: {V.pulisci('moom matera olive oil museum biglietto d ingresso', 'Matera')}")
if V.pulisci("visita guidata dei sassi di matera", "Matera") != "Visita guidata dei Sassi di Matera": D.append("comune e Sassi con la maiuscola")
_a = V.filtra([], [["https://www.tiqets.com/it/attrazioni-roma-c71631/biglietti-per-altare-della-patria-ascensore-p9/", "attrazioni-roma-c71631", "biglietti-per-altare-della-patria-ascensore", "9"]], t)
if "sv" in _a or "rm" not in _a: D.append(f"l'Altare della Patria di Roma finito ad Altare (Savona): {sorted(_a)}")
# 12/12/2026: la città della scheda è il comune della visita (Stresa), non il nome della provincia: serve alla mappa
_s = V.schede("vb", "2026-12-12", {"vb": [["https://www.getyourguide.com/stresa-l2024/x-t1/", "Stresa", "Tour di Stresa", "GetYourGuide"]]})
if _s[0].get("citta") != "Stresa": D.append(f"visita a Stresa con città sbagliata: {_s[0].get('citta')}")
print("\n".join(D) or "prova_visite_partner: riuscita"); sys.exit(1 if D else 0)
