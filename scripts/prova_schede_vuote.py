"""Prova di schede_vuote.py (5/12/2026): riconosce le schede vuote in ogni sezione e lascia stare quelle buone;
conta i film una volta sola anche se sono in più sale; salta le schede già finite; verifica.py e aggiorna.py lo usano."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schede_vuote as SV

D = []
VUOTE = [("Spettacoli", {"descrizione": "Spettacolo di prosa."}), ("Spettacoli", {"descrizione": "Concerto rock."}),
         ("Spettacoli", {"descrizione": "Monologo comico."}), ("Spettacoli", {"descrizione": ""}),
         ("Spettacoli", {"descrizione": "Serata nel club Covo Club."}), ("Club", {"descrizione": "Serata di musica elettronica."}), ("Club", {"descrizione": "Serata di musica elettronica al DumBO."}),
         ("Incontri", {"descrizione": "Talk"}), ("Mostre", {"descrizione": "Mostra fotografica"}),
         ("Mostre", {"descrizione": "Mostra d'arte contemporanea"}), ("Mostre", {"descrizione": "Mostra a Palazzo Fava."}),
         ("Mostre", {"descrizione": "Mostra di illustrazioni e figurine"}), ("Sport", {"descrizione": ""}),
         ("Cinema", {"titolo": "È andata così"})]
BUONE = [("Spettacoli", {"descrizione": "Il trio indie milanese presenta il nuovo disco."}),
         ("Club", {"descrizione": "Serata di musica elettronica con Goon e MMELL."}),
         ("Mostre", {"descrizione": "Settanta fotografie di Robert Doisneau sulla Parigi del dopoguerra."}),
         ("Incontri", {"descrizione": "Mostra a cura di Lorenzo Balbi e Fulvio Chimento: incontro con i curatori."}),
         ("Sport", {"descrizione": "Coppa Italia."}), ("Cinema", {"titolo": "X", "regia": "Ficarra e Picone"}),
         ("Cinema", {"titolo": "Y", "genere": "Commedia"})]
for s, e in VUOTE:
    if not SV.vuota(s, e): D.append(f"non riconosciuta vuota: {s} {e}")
for s, e in BUONE:
    if SV.vuota(s, e): D.append(f"buona segnata vuota: {s} {e} → {SV.vuota(s, e)}")

with tempfile.TemporaryDirectory() as tmp:
    SV.RADICE = tmp
    os.makedirs(os.path.join(tmp, "ravenna"))
    def scrivi(p, nome, d): open(os.path.join(tmp, p), "w", encoding="utf-8").write(f"window.{nome}=" + json.dumps(d) + ";")
    scrivi("eventi.js", "EVENTI_DATA", {"eventi": [{"id": "e1", "data": "2026-12-10", "descrizione": "Spettacolo di prosa."},
                                                   {"id": "e2", "data": "2026-11-01", "descrizione": ""}]})
    scrivi("ravenna/eventi.js", "EVENTI_DATA", {"eventi": []})
    scrivi("ravenna/cinema.js", "CINEMA_DATA", {"sale": [
        {"nome": "CinemaCity", "film": [{"titolo": "È andata così", "giorni": {"2026-12-05": ["15:20"]}}]},
        {"nome": "Astoria", "film": [{"titolo": "È andata così", "giorni": {"2026-12-06": ["18:00"]}},
                                     {"titolo": "Vecchio", "giorni": {"2026-11-20": ["18:00"]}}]}]})
    c = SV.conta("2026-12-05")
    if len(c["bologna"]["Spettacoli"]["vuote"]) != 1 or c["bologna"]["Spettacoli"]["tot"] != 1:
        D.append(f"Spettacoli: attesa 1 vuota su 1 (la finita non conta): {c['bologna']['Spettacoli']}")
    r = c["ravenna"]["Cinema"]
    if r["tot"] != 1 or len(r["vuote"]) != 1: D.append(f"Cinema Ravenna: atteso 1 film vuoto su 1 (stesso film in due sale, il vecchio no): {r}")
    if SV.giudizio({"tot": 10, "vuote": [1] * 5})[1] is not True: D.append("5 su 10: doveva essere errore")
    if SV.giudizio({"tot": 100, "vuote": [1] * 4})[1] is not False: D.append("4 su 100: doveva essere solo avviso")

for f in ("verifica.py", "aggiorna.py"):
    if "schede_vuote" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), encoding="utf-8").read():
        D.append(f"{f} non usa schede_vuote")

import re as _re
_pr = _re.compile(r"^\s*(serata|evento|festa|cena)\s+privat[ao]\s*$", _re.I)
if not _pr.match("Serata Privata") or _pr.match("Serata privé con DJ X"): D.append("filtro delle serate private sbagliato")
if "privati += 1" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aggiorna.py"), encoding="utf-8").read():
    D.append("aggiorna.py non toglie le serate private")

if D:
    print("prova_schede_vuote: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_schede_vuote: riuscita")
