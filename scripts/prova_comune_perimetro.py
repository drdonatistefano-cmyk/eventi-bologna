"""Prova (8/12/2026): nelle agende con il luogo nell'evento (Tacco di Bacco, vivipiacenza, Xceed) Bologna e Milano sono
riconosciute come comuni della propria provincia (prima tutto il Tacco di Bologna finiva «fuori provincia»), e una città di
un'altra provincia resta fuori."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as L
D = []
for sede, s, att in [("Teatro Duse, Via Cartoleria 42, Bologna", "bo", "Bologna"), ("Teatro Comunale, Imola", "bo", "Imola"),
                     ("Arcimboldi, Milano", "mi", "Milano"), ("Teatro Alighieri, Ravenna", "bo", "FUORI"), ("Teatro Duse, Bologna", "fe", "FUORI"),
                     ("Teatro Regio, Torino", "to", "Torino")]:
    r = L.luogo_comune(sede, {"citta": s})[1]
    if r != att: D.append(f"{sede} ({s}) → {r}, atteso {att}")
for n, s, att in [("Rovigo", "fe", ""), ("Viadana", "pr", ""), ("San Marino", "rn", ""), ("Milano Marittima", "ra", "Cervia"), ("Riccione", "rn", "Riccione")]:
    if L.comune_perimetro(n, s) != att: D.append(f"comune_perimetro({n}, {s}) → {L.comune_perimetro(n, s)!r}")
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "locali_sito.py"), encoding="utf-8").read()
if "comune_perimetro(citta_barra" not in src: D.append("la città davanti alla barra del Tacco non viene controllata")
if not L.fuori_regione_tacco("https://iltaccodibacco.it/veneto/eventi/338504.html", "fe") or L.fuori_regione_tacco("https://iltaccodibacco.it/emiliaromagna/eventi/1.html", "fe"):
    D.append("regione del Tacco")
import citta_cfg as _C
if set(_C.TUTTE) - set(L.REGIONE_TACCO): D.append(f"province senza regione del Tacco: {sorted(set(_C.TUTTE) - set(L.REGIONE_TACCO))}")
if not L.fuori_regione_tacco("https://iltaccodibacco.it/calabria/eventi/341961.html", "me") or L.fuori_regione_tacco("https://iltaccodibacco.it/calabria/eventi/341961.html", "rc"):
    D.append("Gambarie (Reggio Calabria) tenuta a Messina")
if L.comune_perimetro("Santo Stefano di Aspromonte", "rc") != "Santo Stefano in Aspromonte": D.append("Santo Stefano di/in Aspromonte")
# 9/12/2026: un comune di una provincia NON nostra (Treviso, Roncade nella pagina Veneto del Tacco) è fuori anche per Venezia;
# una frazione nota col nome di un comune altrove (Montale, frazione di Castelnuovo Rangone) resta dentro.
if L.luogo_comune("Alcuni Teatro Sant’Anna, Viale Brigata Treviso 18, Treviso", {"citta": "ve"})[1] != "FUORI": D.append("Treviso dentro Venezia")
if L.luogo_comune("New Age Club, Via Tiepolo 7, Roncade", {"citta": "ve"})[1] != "FUORI": D.append("Roncade dentro Venezia")
if L.luogo_comune("Palazzo del Turismo, Piazza Brescia 11, Jesolo", {"citta": "ve"}) != ("Palazzo del Turismo", "Jesolo"): D.append("Jesolo escluso")
if L.luogo_comune("Circolo, Via Roma 1, Montale", {"citta": "mo"})[1] == "FUORI": D.append("frazione Montale esclusa da Modena")
if not L.testo_di_altro_posto("La Stagione 2025/2026 del Teatro Cavour di Imperia, con la direzione artistica di Sergio Maifredi", "ca"):
    D.append("testo del Teatro Cavour di Imperia tenuto per uno spettacolo a Cagliari")
if L.testo_di_altro_posto("Il Teatro Massimo di Cagliari presenta Ale e Franz", "ca"): D.append("testo giusto di Cagliari tolto")
if "testo_di_altro_posto(d, c[\"citta\"])" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "locali_sito.py"), encoding="utf-8").read():
    D.append("leggi() non controlla il testo")
for x in D: print("FALLITA", x)
print("prova_comune_perimetro:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
