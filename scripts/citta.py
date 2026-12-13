"""Le città di Events: i testi di ogni città (per Google e WhatsApp) e i file dei dati vuoti delle città preparate.

Uso: python3 scripts/citta.py
3/12/2026 (Stefano: «la vecchia non si può eliminare? Ok procedi»): la guida di prima non c'è più. Le pagine del sito
(index.html di Bologna e di ogni città) le fa scripts/pagine_scorri.py dal modello scorri/index.html, con i testi di CITTA
qui sotto; le città accese stanno in dati/citta_attive.json. Questo programma crea solo i file dei dati vuoti di una città
preparata (milano/eventi.js, …), così la sua pagina si apre anche prima che arrivino i dati.
"""
import os

CITTA = {
    "milano": {
        "nome": "Milano",
        "area": "a Milano e nei grandi luoghi dell’area metropolitana",
        "meta": "Milano e area metropolitana",
        "url": "https://achevents.com/milano/",
    },
    "ravenna": {
        "nome": "Ravenna",
        "area": "a Ravenna e in tutta la provincia",
        "meta": "Ravenna e provincia",
        "url": "https://achevents.com/ravenna/",
    },
    "ferrara": {
        "nome": "Ferrara",
        "area": "a Ferrara e in tutta la provincia",
        "meta": "Ferrara e provincia",
        "url": "https://achevents.com/ferrara/",
    },
    # 28/11/2026: preparate (Stefano: «Preparati per inserire Modena Forlì e Firenze»); finché non sono in dati/citta_attive.json
    # la pagina c'è ma non compare nel selettore né nella mappa del sito e dice ai motori di ricerca di non indicizzarla
    "modena": {
        "nome": "Modena",
        "area": "a Modena e in tutta la provincia",
        "meta": "Modena e provincia",
        "url": "https://achevents.com/modena/",
    },
    "forli-cesena": {
        "nome": "Forlì-Cesena",
        "area": "a Forlì, a Cesena e in tutta la provincia",
        "meta": "Forlì, Cesena e provincia",
        "url": "https://achevents.com/forli-cesena/",
    },
    "firenze": {
        "nome": "Firenze",
        "area": "a Firenze e in tutta la Città metropolitana",
        "meta": "Firenze e Città metropolitana",
        "url": "https://achevents.com/firenze/",
    },
    "rimini": {
        "nome": "Rimini",
        "area": "a Rimini e in tutta la provincia",
        "meta": "Rimini e provincia",
        "url": "https://achevents.com/rimini/",
    },
    "torino": {
        "nome": "Torino",
        "area": "a Torino e in tutta la Città metropolitana",
        "meta": "Torino e Città metropolitana",
        "url": "https://achevents.com/torino/",
    },
    "parma": {
        "nome": "Parma",
        "area": "a Parma e in tutta la provincia",
        "meta": "Parma e provincia",
        "url": "https://achevents.com/parma/",
    },
    "reggio-emilia": {
        "nome": "Reggio Emilia",
        "area": "a Reggio Emilia e in tutta la provincia",
        "meta": "Reggio Emilia e provincia",
        "url": "https://achevents.com/reggio-emilia/",
    },
    "piacenza": {
        "nome": "Piacenza",
        "area": "a Piacenza e in tutta la provincia",
        "meta": "Piacenza e provincia",
        "url": "https://achevents.com/piacenza/",
    },
    "roma": {
        "nome": "Roma",
        "area": "a Roma e in tutta la provincia",
        "meta": "Roma e provincia",
        "url": "https://achevents.com/roma/",
    },
    "verona": {
        "nome": "Verona",
        "area": "a Verona e in tutta la provincia",
        "meta": "Verona e provincia",
        "url": "https://achevents.com/verona/",
    },
    "napoli": {
        "nome": "Napoli",
        "area": "a Napoli e in tutta la provincia",
        "meta": "Napoli e provincia",
        "url": "https://achevents.com/napoli/",
    },
    "venezia": {
        "nome": "Venezia",
        "area": "a Venezia e in tutta la provincia",
        "meta": "Venezia e provincia",
        "url": "https://achevents.com/venezia/",
    },
    "genova": {
        "nome": "Genova",
        "area": "a Genova e in tutta la provincia",
        "meta": "Genova e provincia",
        "url": "https://achevents.com/genova/",
    },
    "bari": {
        "nome": "Bari",
        "area": "a Bari e in tutta la provincia",
        "meta": "Bari e provincia",
        "url": "https://achevents.com/bari/",
    },
    "lecce": {
        "nome": "Lecce",
        "area": "a Lecce e in tutta la provincia",
        "meta": "Lecce e provincia",
        "url": "https://achevents.com/lecce/",
    },
    "palermo": {
        "nome": "Palermo",
        "area": "a Palermo e in tutta la provincia",
        "meta": "Palermo e provincia",
        "url": "https://achevents.com/palermo/",
    },
    "mantova": {
        "nome": "Mantova",
        "area": "a Mantova e in tutta la provincia",
        "meta": "Mantova e provincia",
        "url": "https://achevents.com/mantova/",
    },
    "padova": {
        "nome": "Padova",
        "area": "a Padova e in tutta la provincia",
        "meta": "Padova e provincia",
        "url": "https://achevents.com/padova/",
    },
    "cagliari": {
        "nome": "Cagliari",
        "area": "a Cagliari e in tutta la provincia",
        "meta": "Cagliari e provincia",
        "url": "https://achevents.com/cagliari/",
    },
    "bolzano": {
        "nome": "Bolzano",
        "area": "a Bolzano e in tutta la provincia",
        "meta": "Bolzano e provincia",
        "url": "https://achevents.com/bolzano/",
    },
    "trento": {
        "nome": "Trento",
        "area": "a Trento e in tutta la provincia",
        "meta": "Trento e provincia",
        "url": "https://achevents.com/trento/",
    },
    "trieste": {
        "nome": "Trieste",
        "area": "a Trieste e in tutta la provincia",
        "meta": "Trieste e provincia",
        "url": "https://achevents.com/trieste/",
    },
    "varese": {
        "nome": "Varese",
        "area": "a Varese e in tutta la provincia",
        "meta": "Varese e provincia",
        "url": "https://achevents.com/varese/",
    },
    "pisa": {
        "nome": "Pisa",
        "area": "a Pisa e in tutta la provincia",
        "meta": "Pisa e provincia",
        "url": "https://achevents.com/pisa/",
    },
    "livorno": {
        "nome": "Livorno",
        "area": "a Livorno e in tutta la provincia",
        "meta": "Livorno e provincia",
        "url": "https://achevents.com/livorno/",
    },
    "siena": {
        "nome": "Siena",
        "area": "a Siena e in tutta la provincia",
        "meta": "Siena e provincia",
        "url": "https://achevents.com/siena/",
    },
    "arezzo": {
        "nome": "Arezzo",
        "area": "a Arezzo e in tutta la provincia",
        "meta": "Arezzo e provincia",
        "url": "https://achevents.com/arezzo/",
    },
    "sassari": {
        "nome": "Sassari",
        "area": "a Sassari e in tutta la provincia",
        "meta": "Sassari e provincia",
        "url": "https://achevents.com/sassari/",
    },
    "brindisi": {
        "nome": "Brindisi",
        "area": "a Brindisi e in tutta la provincia",
        "meta": "Brindisi e provincia",
        "url": "https://achevents.com/brindisi/",
    },
    "perugia": {
        "nome": "Perugia",
        "area": "a Perugia e in tutta la provincia",
        "meta": "Perugia e provincia",
        "url": "https://achevents.com/perugia/",
    },
    "como": {
        "nome": "Como",
        "area": "a Como e in tutta la provincia",
        "meta": "Como e provincia",
        "url": "https://achevents.com/como/",
    },
    "imperia": {
        "nome": "Imperia",
        "area": "a Imperia e in tutta la provincia",
        "meta": "Imperia e provincia",
        "url": "https://achevents.com/imperia/",
    },
    "matera": {
        "nome": "Matera",
        "area": "a Matera e in tutta la provincia",
        "meta": "Matera e provincia",
        "url": "https://achevents.com/matera/",
    },
    "brescia": {
        "nome": "Brescia",
        "area": "a Brescia e in tutta la provincia",
        "meta": "Brescia e provincia",
        "url": "https://achevents.com/brescia/",
    },
    "bergamo": {
        "nome": "Bergamo",
        "area": "a Bergamo e in tutta la provincia",
        "meta": "Bergamo e provincia",
        "url": "https://achevents.com/bergamo/",
    },
    "treviso": {
        "nome": "Treviso",
        "area": "a Treviso e in tutta la provincia",
        "meta": "Treviso e provincia",
        "url": "https://achevents.com/treviso/",
    },
    "pordenone": {
        "nome": "Pordenone",
        "area": "a Pordenone e in tutta la provincia",
        "meta": "Pordenone e provincia",
        "url": "https://achevents.com/pordenone/",
    },
    "udine": {
        "nome": "Udine",
        "area": "a Udine e in tutta la provincia",
        "meta": "Udine e provincia",
        "url": "https://achevents.com/udine/",
    },
    "viterbo": {
        "nome": "Viterbo",
        "area": "a Viterbo e in tutta la provincia",
        "meta": "Viterbo e provincia",
        "url": "https://achevents.com/viterbo/",
    },
    "campobasso": {
        "nome": "Campobasso",
        "area": "a Campobasso e in tutta la provincia",
        "meta": "Campobasso e provincia",
        "url": "https://achevents.com/campobasso/",
    },
    "benevento": {
        "nome": "Benevento",
        "area": "a Benevento e in tutta la provincia",
        "meta": "Benevento e provincia",
        "url": "https://achevents.com/benevento/",
    },
    "reggio-calabria": {
        "nome": "Reggio Calabria",
        "area": "a Reggio di Calabria e in tutta la provincia",
        "meta": "Reggio Calabria e provincia",
        "url": "https://achevents.com/reggio-calabria/",
    },
    "alessandria": {
        "nome": "Alessandria",
        "area": "a Alessandria e in tutta la provincia",
        "meta": "Alessandria e provincia",
        "url": "https://achevents.com/alessandria/",
    },
    "asti": {
        "nome": "Asti",
        "area": "a Asti e in tutta la provincia",
        "meta": "Asti e provincia",
        "url": "https://achevents.com/asti/",
    },
    "biella": {
        "nome": "Biella",
        "area": "a Biella e in tutta la provincia",
        "meta": "Biella e provincia",
        "url": "https://achevents.com/biella/",
    },
    "verbania": {
        "nome": "Verbano-Cusio-Ossola",
        "area": "a Verbania e in tutta la provincia",
        "meta": "Verbano-Cusio-Ossola e provincia",
        "url": "https://achevents.com/verbania/",
    },
    "la-spezia": {
        "nome": "La Spezia",
        "area": "a La Spezia e in tutta la provincia",
        "meta": "La Spezia e provincia",
        "url": "https://achevents.com/la-spezia/",
    },
    "savona": {
        "nome": "Savona",
        "area": "a Savona e in tutta la provincia",
        "meta": "Savona e provincia",
        "url": "https://achevents.com/savona/",
    },
    "cuneo": {
        "nome": "Cuneo",
        "area": "a Cuneo e in tutta la provincia",
        "meta": "Cuneo e provincia",
        "url": "https://achevents.com/cuneo/",
    },
    "novara": {
        "nome": "Novara",
        "area": "a Novara e in tutta la provincia",
        "meta": "Novara e provincia",
        "url": "https://achevents.com/novara/",
    },
    "vercelli": {
        "nome": "Vercelli",
        "area": "a Vercelli e in tutta la provincia",
        "meta": "Vercelli e provincia",
        "url": "https://achevents.com/vercelli/",
    },
    "frosinone": {
        "nome": "Frosinone",
        "area": "a Frosinone e in tutta la provincia",
        "meta": "Frosinone e provincia",
        "url": "https://achevents.com/frosinone/",
    },
    "latina": {
        "nome": "Latina",
        "area": "a Latina e in tutta la provincia",
        "meta": "Latina e provincia",
        "url": "https://achevents.com/latina/",
    },
    "rieti": {
        "nome": "Rieti",
        "area": "a Rieti e in tutta la provincia",
        "meta": "Rieti e provincia",
        "url": "https://achevents.com/rieti/",
    },
    "avellino": {
        "nome": "Avellino",
        "area": "a Avellino e in tutta la provincia",
        "meta": "Avellino e provincia",
        "url": "https://achevents.com/avellino/",
    },
    "caserta": {
        "nome": "Caserta",
        "area": "a Caserta e in tutta la provincia",
        "meta": "Caserta e provincia",
        "url": "https://achevents.com/caserta/",
    },
    "salerno": {
        "nome": "Salerno",
        "area": "a Salerno e in tutta la provincia",
        "meta": "Salerno e provincia",
        "url": "https://achevents.com/salerno/",
    },
    "chieti": {
        "nome": "Chieti",
        "area": "a Chieti e in tutta la provincia",
        "meta": "Chieti e provincia",
        "url": "https://achevents.com/chieti/",
    },
    "l-aquila": {
        "nome": "L'Aquila",
        "area": "a L'Aquila e in tutta la provincia",
        "meta": "L'Aquila e provincia",
        "url": "https://achevents.com/l-aquila/",
    },
    "pescara": {
        "nome": "Pescara",
        "area": "a Pescara e in tutta la provincia",
        "meta": "Pescara e provincia",
        "url": "https://achevents.com/pescara/",
    },
    "teramo": {
        "nome": "Teramo",
        "area": "a Teramo e in tutta la provincia",
        "meta": "Teramo e provincia",
        "url": "https://achevents.com/teramo/",
    },
    "vicenza": {
        "nome": "Vicenza",
        "area": "a Vicenza e in tutta la provincia",
        "meta": "Vicenza e provincia",
        "url": "https://achevents.com/vicenza/",
    },
    "rovigo": {
        "nome": "Rovigo",
        "area": "a Rovigo e in tutta la provincia",
        "meta": "Rovigo e provincia",
        "url": "https://achevents.com/rovigo/",
    },
    "belluno": {
        "nome": "Belluno",
        "area": "a Belluno e in tutta la provincia",
        "meta": "Belluno e provincia",
        "url": "https://achevents.com/belluno/",
    },
    "pistoia": {
        "nome": "Pistoia",
        "area": "a Pistoia e in tutta la provincia",
        "meta": "Pistoia e provincia",
        "url": "https://achevents.com/pistoia/",
    },
    "prato": {
        "nome": "Prato",
        "area": "a Prato e in tutta la provincia",
        "meta": "Prato e provincia",
        "url": "https://achevents.com/prato/",
    },
    "ancona": {
        "nome": "Ancona",
        "area": "a Ancona e in tutta la provincia",
        "meta": "Ancona e provincia",
        "url": "https://achevents.com/ancona/",
    },
    "pesaro-urbino": {
        "nome": "Pesaro e Urbino",
        "area": "a Pesaro e in tutta la provincia",
        "meta": "Pesaro e Urbino e provincia",
        "url": "https://achevents.com/pesaro-urbino/",
    },
    "macerata": {
        "nome": "Macerata",
        "area": "a Macerata e in tutta la provincia",
        "meta": "Macerata e provincia",
        "url": "https://achevents.com/macerata/",
    },
    "ascoli-piceno": {
        "nome": "Ascoli Piceno",
        "area": "a Ascoli Piceno e in tutta la provincia",
        "meta": "Ascoli Piceno e provincia",
        "url": "https://achevents.com/ascoli-piceno/",
    },
    "fermo": {
        "nome": "Fermo",
        "area": "a Fermo e in tutta la provincia",
        "meta": "Fermo e provincia",
        "url": "https://achevents.com/fermo/",
    },
    "lucca": {
        "nome": "Lucca",
        "area": "a Lucca e in tutta la provincia",
        "meta": "Lucca e provincia",
        "url": "https://achevents.com/lucca/",
    },
    "grosseto": {
        "nome": "Grosseto",
        "area": "a Grosseto e in tutta la provincia",
        "meta": "Grosseto e provincia",
        "url": "https://achevents.com/grosseto/",
    },
    "massa-carrara": {
        "nome": "Massa-Carrara",
        "area": "a Massa e in tutta la provincia",
        "meta": "Massa-Carrara e provincia",
        "url": "https://achevents.com/massa-carrara/",
    },
    "nuoro": {
        "nome": "Nuoro",
        "area": "a Nuoro e in tutta la provincia",
        "meta": "Nuoro e provincia",
        "url": "https://achevents.com/nuoro/",
    },
    "oristano": {
        "nome": "Oristano",
        "area": "a Oristano e in tutta la provincia",
        "meta": "Oristano e provincia",
        "url": "https://achevents.com/oristano/",
    },
    "sud-sardegna": {
        "nome": "Sud Sardegna",
        "area": "a Carbonia e in tutta la provincia",
        "meta": "Sud Sardegna e provincia",
        "url": "https://achevents.com/sud-sardegna/",
    },
    "gorizia": {
        "nome": "Gorizia",
        "area": "a Gorizia e in tutta la provincia",
        "meta": "Gorizia e provincia",
        "url": "https://achevents.com/gorizia/",
    },
    "aosta": {
        "nome": "Aosta",
        "area": "a Aosta e in tutta la provincia",
        "meta": "Aosta e provincia",
        "url": "https://achevents.com/aosta/",
    },
    "terni": {
        "nome": "Terni",
        "area": "a Terni e in tutta la provincia",
        "meta": "Terni e provincia",
        "url": "https://achevents.com/terni/",
    },
    "agrigento": {
        "nome": "Agrigento",
        "area": "a Agrigento e in tutta la provincia",
        "meta": "Agrigento e provincia",
        "url": "https://achevents.com/agrigento/",
    },
    "caltanissetta": {
        "nome": "Caltanissetta",
        "area": "a Caltanissetta e in tutta la provincia",
        "meta": "Caltanissetta e provincia",
        "url": "https://achevents.com/caltanissetta/",
    },
    "enna": {
        "nome": "Enna",
        "area": "a Enna e in tutta la provincia",
        "meta": "Enna e provincia",
        "url": "https://achevents.com/enna/",
    },
    "catania": {
        "nome": "Catania",
        "area": "a Catania e in tutta la provincia",
        "meta": "Catania e provincia",
        "url": "https://achevents.com/catania/",
    },
    "ragusa": {
        "nome": "Ragusa",
        "area": "a Ragusa e in tutta la provincia",
        "meta": "Ragusa e provincia",
        "url": "https://achevents.com/ragusa/",
    },
    "siracusa": {
        "nome": "Siracusa",
        "area": "a Siracusa e in tutta la provincia",
        "meta": "Siracusa e provincia",
        "url": "https://achevents.com/siracusa/",
    },
    "trapani": {
        "nome": "Trapani",
        "area": "a Trapani e in tutta la provincia",
        "meta": "Trapani e provincia",
        "url": "https://achevents.com/trapani/",
    },
    "messina": {
        "nome": "Messina",
        "area": "a Messina e in tutta la provincia",
        "meta": "Messina e provincia",
        "url": "https://achevents.com/messina/",
    },
    "cosenza": {
        "nome": "Cosenza",
        "area": "a Cosenza e in tutta la provincia",
        "meta": "Cosenza e provincia",
        "url": "https://achevents.com/cosenza/",
    },
    "crotone": {
        "nome": "Crotone",
        "area": "a Crotone e in tutta la provincia",
        "meta": "Crotone e provincia",
        "url": "https://achevents.com/crotone/",
    },
    "catanzaro": {
        "nome": "Catanzaro",
        "area": "a Catanzaro e in tutta la provincia",
        "meta": "Catanzaro e provincia",
        "url": "https://achevents.com/catanzaro/",
    },
    "vibo-valentia": {
        "nome": "Vibo Valentia",
        "area": "a Vibo Valentia e in tutta la provincia",
        "meta": "Vibo Valentia e provincia",
        "url": "https://achevents.com/vibo-valentia/",
    },
    "foggia": {
        "nome": "Foggia",
        "area": "a Foggia e in tutta la provincia",
        "meta": "Foggia e provincia",
        "url": "https://achevents.com/foggia/",
    },
    "barletta-andria-trani": {
        "nome": "Barletta-Andria-Trani",
        "area": "a Barletta e in tutta la provincia",
        "meta": "Barletta-Andria-Trani e provincia",
        "url": "https://achevents.com/barletta-andria-trani/",
    },
    "taranto": {
        "nome": "Taranto",
        "area": "a Taranto e in tutta la provincia",
        "meta": "Taranto e provincia",
        "url": "https://achevents.com/taranto/",
    },
    "potenza": {
        "nome": "Potenza",
        "area": "a Potenza e in tutta la provincia",
        "meta": "Potenza e provincia",
        "url": "https://achevents.com/potenza/",
    },
    "isernia": {
        "nome": "Isernia",
        "area": "a Isernia e in tutta la provincia",
        "meta": "Isernia e provincia",
        "url": "https://achevents.com/isernia/",
    },
    "cremona": {
        "nome": "Cremona",
        "area": "a Cremona e in tutta la provincia",
        "meta": "Cremona e provincia",
        "url": "https://achevents.com/cremona/",
    },
    "lodi": {
        "nome": "Lodi",
        "area": "a Lodi e in tutta la provincia",
        "meta": "Lodi e provincia",
        "url": "https://achevents.com/lodi/",
    },
    "pavia": {
        "nome": "Pavia",
        "area": "a Pavia e in tutta la provincia",
        "meta": "Pavia e provincia",
        "url": "https://achevents.com/pavia/",
    },
    "lecco": {
        "nome": "Lecco",
        "area": "a Lecco e in tutta la provincia",
        "meta": "Lecco e provincia",
        "url": "https://achevents.com/lecco/",
    },
    "sondrio": {
        "nome": "Sondrio",
        "area": "a Sondrio e in tutta la provincia",
        "meta": "Sondrio e provincia",
        "url": "https://achevents.com/sondrio/",
    },
    "monza-brianza": {
        "nome": "Monza e Brianza",
        "area": "a Monza e in tutta la provincia",
        "meta": "Monza e Brianza e provincia",
        "url": "https://achevents.com/monza-brianza/",
    },
}
VUOTI = {
    "eventi.js": 'window.EVENTI_DATA={"aggiornato":"","eventi":[]};\n',
    "mostre.js": 'window.MOSTRE_DATA={"aggiornato":"","mostre":[]};\n',
    "cinema.js": 'window.CINEMA_DATA={"aggiornato":"","giorno_orari":"","sale":[]};\n',
    "incontri.js": 'window.INCONTRI_DATA={"aggiornato":"","incontri":[]};\n',
    "visite.js": 'window.VISITE_DATA={"aggiornato":"","visite":[]};\n',
    "sport.js": 'window.SPORT_DATA={"aggiornato":"","eventi":[]};\n',
    "serate.js": 'window.SERATE_DATA={"aggiornato":"","serate":[]};\n',
}


def main():
    for cartella in CITTA:
        os.makedirs(cartella, exist_ok=True)
        for f, v in VUOTI.items():  # dati vuoti finché la città non è caricata
            p = os.path.join(cartella, f)
            if not os.path.exists(p):
                open(p, "w", encoding="utf-8").write(v)
                print(f"Scritto {p} (vuoto)")


if __name__ == "__main__":
    main()
