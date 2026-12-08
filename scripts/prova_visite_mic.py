"""Prova (8/12/2026) di scripts/visite_mic.py senza rete, con pezzi di HTML veri di cultura.gov.it: legge le schede
dell'elenco (luogo, comune, sigla), il dettaglio (tipo, date di inizio e fine, descrizione), tiene solo le visite guidate
future delle nostre province, pulisce i titoli «Luogo | data | titolo» e si ferma quando le pagine non portano schede nuove."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_mic as M
D = []
CARD = ('<h3 class="h5 font-weight-bold card-title mb-2 line-1"> <a class="text-secondary text-decoration-none" '
        'href="https://cultura.gov.it/evento/{slug}">{tit}</a> </h3> <div class="avatar-wrapper"> <div class="extra-text ml-0"> '
        '<strong class="small d-block line-1"> {luogo} </strong> <small class="neutral-2-color-b4"> {comune} ({sig}) </small> </div></div>')
ELENCO = (CARD.format(slug="vr-1", tit="Museo Archeologico Nazionale di Verona | 18 dicembre | Una notte, migliaia di anni fa",
                      luogo="Museo archeologico nazionale di Verona", comune="Verona", sig="VR")
          + CARD.format(slug="ra-1", tit="SANTO STEFANO - Le radici pagane del Natale", luogo="Palazzo Milzetti", comune="Faenza", sig="RA")
          + CARD.format(slug="pv-1", tit="Mostra a Pavia", luogo="Biblioteca", comune="Pavia", sig="PV"))
s = M.schede_elenco(ELENCO)
if [(x["sigla"], x["comune"], x["luogo"]) for x in s] != [("vr", "Verona", "Museo archeologico nazionale di Verona"),
                                                         ("ra", "Faenza", "Palazzo Milzetti"), ("pv", "Pavia", "Biblioteca")]:
    D.append(f"elenco: {s}")


def pagina(tipo, date):
    t = "".join(f'<time datetime="{d} 00:00:00" class="card-calendar"></time>' for d in date)
    return ('<meta property="og:description" content="Visite ore 19 e 21, prenotazione obbligatoria." />'
            f'<small class="text-uppercase">Tipo Evento:</small> <strong class="d-block text-white"> {tipo} </strong>'
            '<h1 class="print-text-title">Museo Archeologico Nazionale di Verona | 18 dicembre | Una notte, migliaia di anni fa</h1>'
            f'<section id="apertura" class="it-page-section"> {t} </section> <!--EVENT-BOOKING (solo per NON big_event)-->'
            '<time datetime="2025-01-01 00:00:00"></time>')


d = M.dettaglio(pagina("Visita Guidata", ["2026-12-24", "2026-12-31"]))
if (d["tipo"], d["inizio"], d["fine"]) != ("Visita Guidata", "2026-12-24", "2026-12-31") or "prenotazione" not in d["descrizione"]:
    D.append(f"dettaglio: {d}")
v = M.visita(s[0], M.dettaglio(pagina("Visita Guidata", ["2026-12-18"])), "2026-12-08")
if not v or v["artista"] != "Una notte, migliaia di anni fa" or v["data"] != "2026-12-18" or v["citta"] != "Verona" or v["_f"] != M.NOME:
    D.append(f"visita: {v}")
if M.visita(s[0], M.dettaglio(pagina("Attività Didattica", ["2026-12-18"])), "2026-12-08"): D.append("tenuta un'attività didattica")
if M.visita(s[0], M.dettaglio(pagina("Visita Guidata", ["2026-12-01"])), "2026-12-08"): D.append("tenuta una visita passata")
lunga = M.visita(s[1], M.dettaglio(pagina("Visita Guidata", ["2026-12-01", "2026-12-31"])), "2026-12-08")
if not lunga or (lunga["data"], lunga["fino"]) != ("2026-12-08", "2026-12-31"): D.append(f"visita lunga: {lunga}")
if M.titolo_pulito("Palazzo Milzetti | Natale a palazzo", "Palazzo Milzetti") != "Natale a palazzo": D.append("titolo col luogo")

pagine = {1: ELENCO, 2: ELENCO}   # la seconda pagina ripete la prima: ci si ferma
chiamate = []


def get(u):
    chiamate.append(u)
    if "cerca-evento" in u: return u, pagine.get(int(u.rsplit("=", 1)[1]), "")
    return u, pagina("Visita Guidata" if "vr-1" in u else "Mostra", ["2026-12-18"])


out = M.leggi(get, {"vr", "ra"}, "2026-12-08", giorni=30)
if sorted(out) != ["vr"] or len(out["vr"]) != 1: D.append(f"leggi: {out}")
if sum("cerca-evento" in u for u in chiamate) != 2 or "daterange=08/12/2026%20-%2007/01/2027" not in chiamate[0]:
    D.append(f"pagine lette: {chiamate[:3]}")
if any("pv-1" in u for u in chiamate): D.append("aperta una scheda di una provincia non nostra")
m = {"pagine": []}
if M.in_mappa(["bo", "vr"], m) != 2 or M.in_mappa(["bo"], m) != 0: D.append("mappa delle fonti")
for x in D: print("FALLITA", x)
print("prova_visite_mic:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
