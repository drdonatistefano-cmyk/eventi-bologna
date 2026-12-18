"""Prova (17/12/2026): scripts/da_orchestra.py porta nella guida i punti e gli indirizzi trovati da Orchestra. Senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import da_orchestra as O

F = []
def prova(nome, ok):
    print(("ok    " if ok else "MALE  ") + nome)
    if not ok: F.append(nome)

coord = {"Teatro Savoia|Campobasso": [41.56, 14.66, "comune"],           # solo il centro del comune
         "Teatro Duse|Bologna": [44.4949, 11.3465, "luogo"]}             # già preciso
cm, im = {}, {}
risposte = [
    {"tipo": "indirizzo", "domanda": "Teatro Savoia @ Campobasso",
     "indirizzo": {"via": "Piazza Gabriele Pepe", "civico": "5", "cap": "86100", "comune": "Campobasso", "fonte": "sito ufficiale"},
     "punto": {"lat": 41.5607123, "lon": 14.6642987, "da": "indirizzo", "fonte": "Nominatim (OpenStreetMap)"}},
    {"tipo": "indirizzo", "domanda": "Teatro Duse @ Bologna",
     "indirizzo": {"via": "Via Cartoleria", "civico": "42", "cap": "40124", "comune": "Bologna"},
     "punto": {"lat": 44.49, "lon": 11.35, "da": "nome", "fonte": "OpenStreetMap"}},
    {"tipo": "indirizzo", "domanda": "Luogo Ignoto @ Enna", "indirizzo": None, "punto": None},
    {"tipo": "email", "domanda": "Teatro Savoia @ Campobasso", "email": ["teatro@fondazionecultura.eu"]},
    {"tipo": "indirizzo", "domanda": "Teatro Senza Punto @ Teramo", "indirizzo": None, "punto": None},
]
coord["Teatro Senza Punto|Teramo"] = [42.65, 13.70, "comune"]
c = O.porta(risposte, coord, cm, im, {}, oggi="2026-12-17")
prova("punto preciso per chi aveva il centro del comune", cm.get("Teatro Savoia|Campobasso") == [41.56071, 14.6643])
prova("un punto già preciso non si tocca", "Teatro Duse|Bologna" not in cm and c["punti già precisi"] == 1)
prova("indirizzo postale scritto con la fonte", im.get("Teatro Savoia|Campobasso", {}).get("via") == "Piazza Gabriele Pepe"
      and "Orchestra" in im["Teatro Savoia|Campobasso"]["fonte"] and "2026-12-17" in im["Teatro Savoia|Campobasso"]["fonte"])
prova("indirizzo anche per chi aveva il punto ma non l'indirizzo", im.get("Teatro Duse|Bologna", {}).get("civico") == "42")
prova("luoghi non nella guida: niente", c["non nella guida"] == 1 and "Luogo Ignoto|Enna" not in cm)
prova("le email non entrano nella guida", all("email" not in str(v) for v in im.values()))
prova("senza punto: si conta e basta", c["senza punto"] == 1 and "Teatro Senza Punto|Teramo" not in cm)
im2 = {"Teatro Savoia|Campobasso": {"via": "A mano", "civico": "1"}}
O.porta(risposte, coord, {}, im2, {}, oggi="2026-12-17")
prova("un indirizzo scritto a mano non si sovrascrive", im2["Teatro Savoia|Campobasso"]["via"] == "A mano")
cm3 = {"Teatro Savoia|Campobasso": [1.0, 2.0]}
O.porta(risposte, coord, cm3, {}, {}, oggi="2026-12-17")
prova("un punto scritto a mano non si sovrascrive", cm3["Teatro Savoia|Campobasso"] == [1.0, 2.0])

# CAP di un'altra provincia (prima passata reale del 17/12: Santa Cecilia a Roma con 24122 di Bergamo)
comuni = {"Roma": "RM", "Noceto": "PR", "Bologna": "BO"}
pref = O.prefissi_cap({"X|Roma": {"cap": "00186", "comune": "Roma"}, "Y|Bologna": {"cap": "40124", "comune": "Bologna"}}, comuni=comuni)
prova("prefissi dei CAP per provincia", pref == {"RM": {"00"}, "BO": {"40"}})
rr = [{"tipo": "indirizzo", "domanda": "Accademia di Santa Cecilia @ Roma", "indirizzo": {"via": "Via S. Alessandro", "civico": "49", "cap": "24122", "comune": "Roma"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Spazio Rossellini @ Roma", "indirizzo": {"via": "Via della Vasca Navale", "civico": "58", "cap": "00146", "comune": "Roma"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Bagno Mundial @ Bologna", "indirizzo": {"via": "Viale dei pini", "civico": "57", "cap": "47042", "comune": "Bologna"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Teatro Moruzzi @ Noceto", "indirizzo": {"via": "Viale dei Salesiani", "civico": "12a", "cap": "00175", "comune": "Noceto"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Altro @ Roma", "indirizzo": {"via": "Via X", "civico": "1", "cap": "", "comune": "Fiumicino"}, "punto": None}]
co = {"Accademia di Santa Cecilia|Roma": [41.9, 12.5, "comune"], "Spazio Rossellini|Roma": [41.9, 12.5, "comune"],
      "Bagno Mundial|Bologna": [44.5, 11.3, "comune"], "Teatro Moruzzi|Noceto": [44.8, 10.2, "comune"], "Altro|Roma": [41.9, 12.5, "comune"]}
im4 = {}
O.porta(rr, co, {}, im4, {}, oggi="2026-12-17", prefissi=pref, comuni=comuni)
prova("CAP di un'altra provincia: scartato (Santa Cecilia, Bagno Mundial)", "Accademia di Santa Cecilia|Roma" not in im4 and "Bagno Mundial|Bologna" not in im4)
prova("CAP giusto: tenuto (Spazio Rossellini)", "Spazio Rossellini|Roma" in im4)
pref["PR"] = {"43"}
im5 = {}
O.porta(rr, co, {}, im5, {}, oggi="2026-12-17", prefissi=pref, comuni=comuni)
prova("CAP di Roma per un teatro di Noceto (Parma): scartato", "Teatro Moruzzi|Noceto" not in im5)
prova("comune diverso da quello del luogo: scartato", "Altro|Roma" not in im4)

# seconda passata reale del 17/12: luoghi generici, CAP di un altro comune, provincia senza CAP noti
co6 = {"Borghi e chiese dei Municipi di Milano|Milano": [45.46, 9.19, "comune"], "Abbazia dei Benedettini|Palermo": [38.1, 13.3, "comune"],
       "ANTEAS OdV|Martina Franca": [40.7, 17.3, "comune"]}
r6 = [{"tipo": "indirizzo", "domanda": "Borghi e chiese dei Municipi di Milano @ Milano", "indirizzo": {"via": "Via Solferino", "civico": "28", "cap": "", "comune": "Milano"},
       "punto": {"lat": 45.476, "lon": 9.187}},
      {"tipo": "indirizzo", "domanda": "Abbazia dei Benedettini @ Palermo", "indirizzo": {"via": "Piazza Platani", "civico": "11", "cap": "90046", "comune": "Palermo"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "ANTEAS OdV @ Martina Franca", "indirizzo": {"via": "Via Firenze", "civico": "38", "cap": "80142", "comune": "Martina Franca"}, "punto": None}]
cm6, im6 = {}, {}
O.porta(r6, co6, cm6, im6, {}, oggi="2026-12-17", prefissi={"PA": {"90"}, "MI": {"20"}}, comuni={"Palermo": "PA", "Milano": "MI", "Martina Franca": "TA"},
        capc={"90046": {"monreale"}})
prova("luogo generico: niente punto né indirizzo", not cm6 and "Borghi e chiese dei Municipi di Milano|Milano" not in im6)
prova("CAP di un altro comune (90046 Monreale): scartato", "Abbazia dei Benedettini|Palermo" not in im6)
prova("provincia senza CAP noti: si aspetta", "ANTEAS OdV|Martina Franca" not in im6)

# terza passata (17/12 sera): un CAP di un paese della provincia dato a un luogo del capoluogo
co7 = {"Chiesa di San Martino di Tours|Verona": [45.4, 11.0, "comune"], "Cinema Kappa Due|Verona": [45.4, 11.0, "comune"]}
r7 = [{"tipo": "indirizzo", "domanda": "Chiesa di San Martino di Tours @ Verona", "indirizzo": {"via": "Via Don A. Sempreboni", "civico": "6", "cap": "37024", "comune": "Verona"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Cinema Kappa Due @ Verona", "indirizzo": {"via": "Via Sabotino", "civico": "2/B", "cap": "37124", "comune": "Verona"}, "punto": None}]
im7 = {}
O.porta(r7, co7, {}, im7, {}, oggi="2026-12-17", prefissi={"VR": {"37"}}, comuni={"Verona": "VR"},
        capc={"37121": {"verona"}, "37122": {"verona"}, "37124": {"verona"}, "37135": {"verona"}})
prova("CAP non del comune (37024 Negrar per Verona): scartato", "Chiesa di San Martino di Tours|Verona" not in im7)
prova("CAP del comune: tenuto", "Cinema Kappa Due|Verona" in im7)

# quinta passata: tolti a mano, nome uguale al comune, via che è una frase
r8 = [{"tipo": "indirizzo", "domanda": "Musei Civici di Roma @ Roma", "indirizzo": {"via": "Piazza di Porta Capena", "civico": "", "cap": "", "comune": "Roma"}, "punto": {"lat": 41.88, "lon": 12.49}},
      {"tipo": "indirizzo", "domanda": "Museo X @ Gallipoli", "indirizzo": None, "punto": {"lat": 40.0, "lon": 18.0}},
      {"tipo": "indirizzo", "domanda": "Trapani @ Trapani", "indirizzo": {"via": "Piazza del Municipio", "civico": "1", "cap": "", "comune": "Trapani"}, "punto": {"lat": 38.0, "lon": 12.5}},
      {"tipo": "indirizzo", "domanda": "Torre Piezometrica @ Pisa", "indirizzo": {"via": "Piazza dei Miracoli. Biglietti a", "civico": "10", "cap": "", "comune": "Pisa"}, "punto": None}]
co8 = {"Musei Civici di Roma|Roma": [41.9, 12.5, "comune"], "Museo X|Gallipoli": [40.05, 17.99, "comune"], "Trapani|Trapani": [37.9, 12.7, "comune"], "Torre Piezometrica|Pisa": [43.7, 10.4, "comune"]}
cm8, im8 = {}, {}
O.porta(r8, co8, cm8, im8, {}, oggi="2026-12-17", prefissi={}, comuni={}, capc={}, esclusi={"Museo X|Gallipoli"})
prova("tolti a mano: non tornano", "Museo X|Gallipoli" not in cm8)
prova("generici (Musei Civici, nome uguale al comune): niente", not any(k in cm8 or k in im8 for k in ("Musei Civici di Roma|Roma", "Trapani|Trapani")))
prova("via che è una frase: scartata", "Torre Piezometrica|Pisa" not in im8)

# sesta passata (18/12): città con un solo CAP, via con a capo o parentesi
r9 = [{"tipo": "indirizzo", "domanda": "Fortezza di Montalcino @ Siena", "indirizzo": {"via": "Piazzale Fortezza", "civico": "9", "cap": "53024", "comune": "Siena"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Cinema Arena Corso @ Latina", "indirizzo": {"via": "Corso\nCorso della Repubblica", "civico": "148", "cap": "04100", "comune": "Latina"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Parrocchia @ Taranto", "indirizzo": {"via": "Via Santissimi Angeli Custodi (pista ciclabile)", "civico": "", "cap": "74123", "comune": "Taranto"}, "punto": None},
      {"tipo": "indirizzo", "domanda": "Teatro dei Rinnovati @ Siena", "indirizzo": {"via": "Piazza del Campo", "civico": "1", "cap": "53100", "comune": "Siena"}, "punto": None}]
co9 = {k: [0, 0, "comune"] for k in ("Fortezza di Montalcino|Siena", "Cinema Arena Corso|Latina", "Parrocchia|Taranto", "Teatro dei Rinnovati|Siena")}
im9 = {}
O.porta(r9, co9, {}, im9, {}, oggi="2026-12-18", prefissi={"SI": {"53"}, "LT": {"04"}, "TA": {"74"}}, comuni={"Siena": "SI", "Latina": "LT", "Taranto": "TA"},
        capc={"53100": {"siena"}, "04100": {"latina"}, "74123": {"taranto"}}, quanti={"siena": 40, "latina": 20, "taranto": 30})
prova("CAP mai visto in un comune con molti indirizzi (Montalcino sotto Siena): scartato", "Fortezza di Montalcino|Siena" not in im9)
prova("via con a capo o parentesi: scartata", "Cinema Arena Corso|Latina" not in im9 and "Parrocchia|Taranto" not in im9)
prova("CAP del comune: tenuto", "Teatro dei Rinnovati|Siena" in im9)

if F: print(f"{len(F)} prove fallite"); sys.exit(1)
print("prova_da_orchestra: riuscita")
