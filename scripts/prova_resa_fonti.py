"""Prova (8/12/2026) di scripts/resa_fonti.py e del salto delle fonti in pausa in scripts/locali_sito.py: 0 eventi per almeno 3 giri e 7 giorni
→ pausa; un giro con eventi → fuori dalla pausa; config() salta le fonti in pausa tranne la prima settimana del mese o con
TUTTE_LE_FONTI=1; i titoli codificati due volte (Balarm) tornano leggibili."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resa_fonti as RF, locali_sito as LS
D = []
resa = {"pa": {"Vuota": [{"data": f"2026-12-0{i}", "sul_sito": 0, "secondi": 9, "esito": "ok"} for i in (1, 4, 8)],
               "TreGiorni": [{"data": f"2026-12-0{i}", "sul_sito": 0, "secondi": 9, "esito": "ok"} for i in range(1, 4)],
               "Piena": [{"data": "2026-12-01", "sul_sito": 0, "secondi": 3, "esito": "ok"}, {"data": "2026-12-02", "sul_sito": 0, "secondi": 3, "esito": "ok"},
                         {"data": "2026-12-03", "sul_sito": 5, "secondi": 3, "esito": "ok"}],
               "Nuova": [{"data": "2026-12-03", "sul_sito": 0, "secondi": 3, "esito": "ok"}]}}
p = RF.in_pausa(resa)
if p != {"pa": ["Vuota"]}: D.append(f"pausa: {p}")
if "1 in pausa" not in RF.riassunto(resa, p): D.append("riassunto")
t, _ = LS.pulisci_titolo("&amp;quot;Himera.&amp;#x20;Dalle&amp;#x20;ceneri&amp;quot;")
if t != '"Himera. Dalle ceneri"': D.append(f"titolo: {t!r}")
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "locali_sito.py"), encoding="utf-8").read()
if "fonti_in_pausa.json" not in src or "TUTTE_LE_FONTI" not in src or "day <= 7" not in src: D.append("config non salta le fonti in pausa")
src2 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resa_fonti.py"), encoding="utf-8").read()
if '["data"][:10] == data[:10]' not in src2: D.append("più giri nello stesso giorno contano come giri diversi")
for x in D: print("FALLITA", x)
# 15/12/2026: «POSTI ESAURITI» in fondo, numeri romani, «50°»
import locali_sito as _LS
assert _LS.pulisci_titolo("Pink Floyd 50° The Dark Side of the Moon POSTI ESAURITI") == ("Pink Floyd 50° The Dark Side of the Moon", True)
assert _LS.pulisci_titolo("RICCARDO III")[0] == "Riccardo III"
assert _LS.pulisci_titolo("SOLD OUT")[0] != ""
assert _LS.altra_data("Il 16 dicembre, a Officina Pasolini, Laura Morante presenta il suo libro", "2027-01-15")
assert not _LS.altra_data("Il 15 gennaio Laura Morante porta in scena Insieme", "2027-01-15")
assert not _LS.altra_data("Uno spettacolo senza date", "2027-01-15")
assert _LS.jsonld('<script type="application/ld+json">{"@type":"Event","name":"X","startDate":"2027-02-14","description":"di e con Marco Bocci<br />regia"}</script>')[0]["descrizione"] == "di e con Marco Bocci regia"
gg = lambda sec, es: [{"data": f"2026-12-0{i}", "sul_sito": 0, "secondi": sec, "esito": es} for i in range(1, 9)]
assert RF.in_pausa({"xx": {"Nazionale": gg(0, "ok"), "Guasta": gg(4, "errore: list"), "Lenta": gg(4, "ok")}}, mai=set()) == {"xx": ["Lenta"]}, "pausa solo a chi è vuoto e costa tempo"
breve = {"pa": {"Pausa": [{"data": f"2026-12-0{i}", "sul_sito": 0, "secondi": 9, "esito": "ok"} for i in range(1, 4)]}}
assert RF.in_pausa(breve, mai=set(), gia={"pa": ["Pausa"]}) == {"pa": ["Pausa"]}, "chi è già in pausa ci resta"
breve["pa"]["Pausa"].append({"data": "2026-12-04", "sul_sito": 2, "secondi": 9, "esito": "ok"})
assert RF.in_pausa(breve, mai=set(), gia={"pa": ["Pausa"]}) == {}, "chi torna a dare eventi esce dalla pausa"
assert "weekday() in (0, 3)" in src, "la rilettura mensile di tutte le fonti si farebbe ogni giorno"
print("prova_resa_fonti:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
