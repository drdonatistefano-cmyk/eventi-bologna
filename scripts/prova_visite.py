import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite as V

mostre = [V.norm("Hokusai e il suo tempo"), V.norm("Il Medagliere si rivela. Natura in nummis")]
auto = [{"data": "2026-12-10", "ora": "10:30", "artista": "Visita guidata alla mostra Hokusai e il suo tempo", "luogo": "Palazzo dei Musei"},
        {"data": "2026-12-10", "ora": "15:00", "artista": "Bologna sotterranea", "luogo": "Piazza Maggiore", "descrizione": "Giro nei sotterranei."},
        {"data": "2026-12-01", "artista": "Visita passata", "luogo": "X"},
        {"data": "2026-12-01", "artista": "Torri a giorni", "luogo": "Torre", "descrizione": "Visita guidata alle torri.", "date": {"2026-12-05": "10:00", "2026-12-12": "10:00", "2026-12-19": "11:00"}},
        {"data": "2026-12-10", "ora": "15:00", "artista": "Bologna Sotterranea", "luogo": "Piazza Maggiore"},
        {"data": "2026-12-11", "artista": "Natività e presepi | Eventi", "luogo": "Museo", "descrizione": "Visita guidata. Protagonista della mostra che il museo dedica"},
        {"data": "2026-12-11", "artista": "Natura in nummis", "luogo": "Museo", "descrizione": "Visita guidata. È visitabile l'esposizione."},
        {"data": "2026-12-11", "artista": "Casa Carducci | Appuntamenti dicembre 2026", "luogo": "Casa Carducci", "descrizione": "Visite guidate alla casa."}]
V.a_mano = lambda s: []
_da_sp = V.da_spettacoli
V.da_spettacoli = lambda s: []   # 19/12/2026: la prova non dipende dagli spettacoli veri di Bologna (ora ci sono visite segnate «sezione»: "v")
V.siti = lambda s: [{"data": "2026-12-20", "ora": "11:00", "artista": "Discover Bologna", "luogo": "Piazza Maggiore", "descrizione": "Walking tour con guida turistica.", "_f": "bw"}]
out, tolte = V.prepara("bo", auto, oggi="2026-12-08", mostre=mostre)
tit = [v["artista"] for v in out]
torri = [v for v in out if v["artista"] == "Torri a giorni"]
ok = ("Discover Bologna" in tit and all("_f" not in v for v in out) and tolte == 3 and len(V.MOSTRE_MANCANTI["bo"]) == 1 and "Casa Carducci" in tit and V.MOSTRE_MANCANTI["bo"][0]["titolo"] == "Natività e presepi" and "Visita passata" not in tit and tit.count("Bologna sotterranea") + tit.count("Bologna Sotterranea") == 1
      and torri and sorted(torri[0]["date"]) == ["2026-12-12", "2026-12-19"] and torri[0]["data"] == "2026-12-12"
      and all(v["genere"] == "Visite guidate" and v["id"].startswith("v") for v in out))
# 8/12/2026 19:42 (Estragon): criteri severi
sp = {V.norm("Estragon")}
casi = [({"artista": "Giuse The Lizia in concerto: Mdma Tour", "luogo": "Estragon", "descrizione": "visita guidata"}, False, False),
        ({"artista": "Arisa in concerto", "luogo": "Teatro EuropAuditorium"}, False, False),
        ({"artista": "Welcome Tour: la tua prima volta a Torino", "luogo": "Centro"}, False, True),
        ({"artista": "Ferrara City Tour", "luogo": "Ferrara"}, False, True),
        ({"artista": "Storie e segreti dell'Arena del Sole", "luogo": "Teatro Arena del Sole"}, False, True),
        ({"artista": "Una notte, migliaia di anni fa", "luogo": "Museo archeologico"}, True, True),
        ({"artista": "Educazione", "luogo": "MAXXI", "descrizione": "Una visita guidata"}, False, False),
        ({"artista": "Macchine per il cibo", "luogo": "Museo", "descrizione": "visita guidata. Una visita per…"}, False, True),
        ({"artista": "Caccia al tartufo e Fattoria", "luogo": "Fattoria"}, False, False)]
for v, fid, atteso in casi:
    if V.e_visita(v, sp, fid) != atteso: print("FALLITA e_visita per", v["artista"], "atteso", atteso); ok = False
# 8/12/2026 21:23: «Visite guidate» fra gli Spettacoli passa nelle Visite; la pagina usa la stessa regola
_pag = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scorri", "index.html"), encoding="utf-8").read()
if not (V.VISITA_IN_SPETTACOLI.search("Visite Guidate") and V.VISITA_IN_SPETTACOLI.search("Visita guidata al teatro")
        and not V.VISITA_IN_SPETTACOLI.search("Concerto e visita guidata") and "var VISITA_SP=/^\\s*visit[ae] guidat/i;" in _pag):
    ok = False; print("FALLITA le visite fra gli Spettacoli non passano nelle Visite")
# 19/12/2026: una visita segnata dal giro («sezione»: "v") passa nelle Visite anche in un luogo di concerti
V.da_spettacoli = lambda s: [{"data": "2026-12-20", "artista": "Musica da vedere", "luogo": "Museo della Musica", "descrizione": "propone una visita guidata", "sezione": "v"}]
_o, _ = V.prepara("bo", [], oggi="2026-12-08", mostre=[])
if not any(v["artista"] == "Musica da vedere" and "sezione" not in v for v in _o):
    ok = False; print("FALLITA una visita segnata «sezione» v non passa nelle Visite")
V.da_spettacoli = _da_sp
print("prova_visite: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
