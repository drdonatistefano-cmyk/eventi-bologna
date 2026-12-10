"""Prova (10/12/2026): con «comune_obbligatorio» (agende di tutta Italia o del mondo, come Riviera Disco) una serata senza
comune della provincia si scarta, invece di finire nel capoluogo (AllEvents aveva messo Pittsburgh a Venezia)."""
import datetime, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import locali_sito as L
g = (datetime.date.today() + datetime.timedelta(days=5)).isoformat()
L.METODI["finto"] = lambda c: [
    {"titolo": "Christmas Bar Crawl", "data": g, "sede": "Mario's South Side Saloon", "fonte": "https://x.it/1"},
    {"titolo": "Revival Party", "data": g, "sede": "Spazio Binario, Via Nazionale 1, Zona Industriale, Trento", "fonte": "https://x.it/2"},
    {"titolo": "Noche Party", "data": g, "sede": "New Age Club, Via Tintoretto 14, Roncade", "fonte": "https://x.it/3"}]
D = []
ev, _ = L.leggi({"nome": "Prova", "metodo": "finto", "url": "https://x.it/", "citta": "tn", "luogo_da_evento": True, "comune_obbligatorio": True})
tit = sorted(e["titolo"] for e in ev)
if tit != ["Revival Party"]: D.append(f"con comune obbligatorio: {tit} (doveva restare solo Revival Party a Trento)")
ev2, _ = L.leggi({"nome": "Prova", "metodo": "finto", "url": "https://x.it/", "citta": "tn", "luogo_da_evento": True})
if "Christmas Bar Crawl" not in [e["titolo"] for e in ev2]: D.append("senza l'opzione il comportamento di prima è cambiato")
if D:
    print("prova_comune_obbligatorio: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_comune_obbligatorio: riuscita")
