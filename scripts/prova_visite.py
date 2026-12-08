import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite as V

mostre = [V.norm("Hokusai e il suo tempo"), V.norm("Il Medagliere si rivela. Natura in nummis")]
auto = [{"data": "2026-12-10", "ora": "10:30", "artista": "Visita guidata alla mostra Hokusai e il suo tempo", "luogo": "Palazzo dei Musei"},
        {"data": "2026-12-10", "ora": "15:00", "artista": "Bologna sotterranea", "luogo": "Piazza Maggiore", "descrizione": "Giro nei sotterranei."},
        {"data": "2026-12-01", "artista": "Visita passata", "luogo": "X"},
        {"data": "2026-12-01", "artista": "Torri a giorni", "luogo": "Torre", "date": {"2026-12-05": "10:00", "2026-12-12": "10:00", "2026-12-19": "11:00"}},
        {"data": "2026-12-10", "ora": "15:00", "artista": "Bologna Sotterranea", "luogo": "Piazza Maggiore"},
        {"data": "2026-12-11", "artista": "Natività e presepi | Eventi", "luogo": "Museo", "descrizione": "Protagonista della mostra che il museo dedica"},
        {"data": "2026-12-11", "artista": "Natura in nummis", "luogo": "Museo", "descrizione": "Visita guidata. È visitabile l'esposizione."},
        {"data": "2026-12-11", "artista": "Casa Carducci | Appuntamenti dicembre 2026", "luogo": "Casa Carducci"}]
V.a_mano = lambda s: []
V.siti = lambda s: [{"data": "2026-12-20", "ora": "11:00", "artista": "Discover Bologna", "luogo": "Piazza Maggiore", "_f": "bw"}]
out, tolte = V.prepara("bo", auto, oggi="2026-12-08", mostre=mostre)
tit = [v["artista"] for v in out]
torri = [v for v in out if v["artista"] == "Torri a giorni"]
ok = ("Discover Bologna" in tit and all("_f" not in v for v in out) and tolte == 3 and len(V.MOSTRE_MANCANTI["bo"]) == 1 and "Casa Carducci" in tit and V.MOSTRE_MANCANTI["bo"][0]["titolo"] == "Natività e presepi" and "Visita passata" not in tit and tit.count("Bologna sotterranea") + tit.count("Bologna Sotterranea") == 1
      and torri and sorted(torri[0]["date"]) == ["2026-12-12", "2026-12-19"] and torri[0]["data"] == "2026-12-12"
      and all(v["genere"] == "Visite guidate" and v["id"].startswith("v") for v in out))
print("prova_visite: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
