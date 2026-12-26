#!/usr/bin/env python3
"""26/12/2026: la data del «prossimo spettacolo» ripetuta in ogni pagina del sito non è la data dello spettacolo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS

def e(t, d, o, l="Teatro Garibaldi"): return {"titolo": t, "data": d, "ora": o, "luogo": l, "comune": "Figline"}

ev = [e("Amletino", "2027-01-02", "17:00"), e("Belle Ripiene", "2027-01-02", "17:00"), e("Un gioco da ragazzi", "2027-01-02", "17:00"), e("La tigre", "2027-01-16", "21:00")]
assert [x["titolo"] for x in LS.data_del_sito(ev)] == ["La tigre"], "tre titoli diversi alla stessa ora: data del sito, non dello spettacolo"
assert len(LS.data_del_sito(ev[1:])) == 3, "due titoli alla stessa ora restano"
assert len(LS.data_del_sito([e("A", "2027-01-02", "23:00"), e("B", "2027-01-02", "23:00"), e("C", "2027-01-02", "23:00")])) == 3, "serate di club in più sale: restano"
assert len(LS.data_del_sito([e("A", "2027-01-02", "17:00", "Uno"), e("B", "2027-01-02", "17:00", "Due"), e("C", "2027-01-02", "17:00", "Tre")])) == 3, "teatri diversi: restano"
for t in ("Calendario eventi", "Sold Out", "Gennaio 2027"): assert LS.GENERICI.match(t), t
for t in ("Gennaio", "Dicembre 1943", "Sold Out Tour"): assert not LS.GENERICI.match(t), t
import circuiti as CI, datetime
r = CI.modello({"modello": r"(?m)^(?P<data>\d\d \w+ 20\d\d)\n(?P<tit>[^\n]+)", "luogo": "Teatro Garibaldi", "comune": "Figline", "genere": "Teatro", "nome": "x", "url": "x"}, "<p>14 Mar\u00adzo 2027</p><p>AMLE\u00adTI\u00adNO</p>", datetime.date(2026, 12, 26))
assert [(x["titolo"], x["data"]) for x in r] == [("Amletino", "2027-03-14")], f"trattini invisibili dentro le parole: {r}"
assert LS.sede_ld({"name": "Cineteatro Erios", "address": [{"streetAddress": "Via Milano 1", "addressLocality": "Vigliano"}]}) == "Cineteatro Erios, Via Milano 1, Vigliano", "indirizzo scritto come lista"
O = datetime.date(2026, 12, 26); n = lambda s: (len(CI.date_it(s, O)), str(CI.date_it(s, O)[-1]))
assert n("3-5 febbraio") == (3, "2027-02-05") and n("12 gennaio– 7 febbraio") == (27, "2027-02-07") and n("9- 21 febbraio") == (13, "2027-02-21"), "due giorni col trattino: un periodo"
assert n("19-20-21 Febbraio 2027") == (3, "2027-02-21") and n("21-22 gennaio") == (2, "2027-01-22")
r = CI.modello({"modello": r"(?m)^(?P<data>\d\d \w+ 20\d\d)\n(?P<tit>[^\n]+)", "luogo": "Arteatro", "comune": "Solofra", "genere": "Teatro", "nome": "x", "url": "x"}, "<p>17 aprile 2027</p><p>ArTeatro</p><p>18 aprile 2027</p><p>Sogno</p>", O)
assert [x["titolo"] for x in r] == ["Sogno"], f"il nome del teatro non è un titolo: {r}"
import regole_auto as RA
assert RA.luogo_del_circuito("Teatro 7", "Roma", {("Teatro 1", "Roma"): 3}) == "Teatro 7" and RA.luogo_del_circuito("teatro 7", "Roma", {("Teatro 7", "Roma"): 3}) == "Teatro 7", "un numero diverso è un altro teatro"
import json, tempfile, unittest.mock as M
class G(datetime.date):
    @classmethod
    def today(cls): return cls(2026, 12, 26)
with tempfile.TemporaryDirectory() as d:
    os.makedirs(os.path.join(d, "dati")); os.makedirs(os.path.join(d, "scripts"))
    json.dump({"rm": [{"nome": "Teatro Sette", "metodo": "modello", "url": "x"}, {"nome": "Vuoto", "metodo": "elenco", "url": "y"}]}, open(os.path.join(d, "dati", "locali_sito.json"), "w"))
    json.dump({"rm": ["Teatro Sette", "Vuoto"]}, open(os.path.join(d, "dati", "fonti_in_pausa.json"), "w"))
    with M.patch.object(LS, "__file__", os.path.join(d, "scripts", "locali_sito.py")), M.patch.object(LS.datetime, "date", G), M.patch.dict(os.environ, {"TUTTE_LE_FONTI": ""}):
        assert [c["nome"] for c in LS.config("rm")] == ["Teatro Sette"], "una fonte a modello non resta in pausa"
print("prova_data_del_sito: riuscita")
