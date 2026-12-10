"""Elenco unico delle città della guida (dal 15/11/2026, con Ravenna e Ferrara).

Bologna e Milano restano configurate anche nei singoli script come prima; Ravenna e Ferrara
prendono tutto da qui. Perimetro: il comune capoluogo e tutta la sua provincia.
"""

# "dice": codice della pagina dice.fm/browse/<codice>; vuoto dove DICE non ha la città (6/12/2026: 404 per Ravenna, Ferrara,
# Modena, Forlì e Firenze; la sonda del censimento lo riprova per le province nuove)
CITTA = {
    "ra": {
        "cartella": "ravenna", "nome": "Ravenna", "minimo": 5,
        "dice": "", "arte": "ravenna", "tm": "Ravenna", "movieplayer": "ravenna", "mymovies": "ravenna",
        "zone": {
            "Ravenna": ["Ravenna"],
            "Costa e Russi": ["Cervia", "Russi"],
            "Bassa Romagna": ["Lugo", "Alfonsine", "Bagnacavallo", "Bagnara di Romagna", "Conselice", "Cotignola", "Fusignano",
                              "Massa Lombarda", "Sant'Agata sul Santerno"],
            "Faentino": ["Faenza", "Brisighella", "Casola Valsenio", "Castel Bolognese", "Riolo Terme", "Solarolo"],
        },
        "alias": {"milano marittima": "Cervia", "pinarella": "Cervia", "tagliata": "Cervia", "marina di ravenna": "Ravenna",
                  "lido adriano": "Ravenna", "punta marina": "Ravenna", "marina romea": "Ravenna", "madonna dell'albero": "Ravenna",
                  "sant'alberto": "Ravenna", "lido di classe": "Ravenna", "lido di savio": "Ravenna", "classe": "Ravenna",
                  "porto corsini": "Ravenna", "casalborsetti": "Ravenna", "san zaccaria": "Ravenna", "granarolo faentino": "Faenza"},
    },
    "fe": {
        "cartella": "ferrara", "nome": "Ferrara", "minimo": 5,
        "dice": "", "arte": "ferrara", "tm": "Ferrara", "movieplayer": "ferrara", "mymovies": "ferrara",
        "zone": {
            "Ferrara": ["Ferrara"],
            "Alto Ferrarese": ["Cento", "Bondeno", "Terre del Reno", "Poggio Renatico", "Vigarano Mainarda"],
            "Copparese e Po": ["Copparo", "Riva del Po", "Tresignana", "Jolanda di Savoia"],
            "Delta e costa": ["Comacchio", "Codigoro", "Goro", "Mesola", "Lagosanto", "Fiscaglia", "Ostellato"],
            "Argentano": ["Argenta", "Portomaggiore", "Masi Torello", "Voghiera"],
        },
        "alias": {"lido degli estensi": "Comacchio", "lido di spina": "Comacchio", "porto garibaldi": "Comacchio",
                  "lido delle nazioni": "Comacchio", "lido di pomposa": "Comacchio", "lido degli scacchi": "Comacchio",
                  "lido di volano": "Codigoro", "pomposa": "Codigoro", "ro": "Riva del Po", "berra": "Riva del Po",
                  "mirabello": "Terre del Reno", "sant'agostino": "Terre del Reno", "migliarino": "Fiscaglia",
                  "massa fiscaglia": "Fiscaglia", "migliaro": "Fiscaglia", "formignana": "Tresignana", "tresigallo": "Tresignana",
                  "ferrara (fe)": "Ferrara"},
    },
    # 28/11/2026 (Stefano: «Preparati per inserire Modena Forlì e Firenze»): preparate, si accendono in dati/citta_attive.json (fino al 3/12/2026 CITTA_ATTIVE nella guida di prima)
    "mo": {
        "cartella": "modena", "nome": "Modena", "minimo": 5,
        "dice": "", "arte": "modena", "tm": "Modena", "movieplayer": "modena", "mymovies": "modena",
        "zone": {
            "Modena": ["Modena"],
            "Carpi e Bassa": ["Carpi", "Campogalliano", "Novi di Modena", "Soliera", "Mirandola", "Camposanto", "Cavezzo",
                              "Concordia sulla Secchia", "Finale Emilia", "Medolla", "San Felice sul Panaro", "San Possidonio",
                              "San Prospero"],
            "Castelfranco e Sorbara": ["Castelfranco Emilia", "Bastiglia", "Bomporto", "Nonantola", "Ravarino", "San Cesario sul Panaro"],
            "Sassuolo e Ceramiche": ["Sassuolo", "Fiorano Modenese", "Formigine", "Maranello", "Frassinoro", "Montefiorino", "Palagano",
                                     "Prignano sulla Secchia"],
            "Vignola e Castelli": ["Vignola", "Castelnuovo Rangone", "Castelvetro di Modena", "Guiglia", "Marano sul Panaro",
                                   "Savignano sul Panaro", "Spilamberto", "Zocca", "Montese"],
            "Frignano": ["Pavullo nel Frignano", "Fanano", "Fiumalbo", "Lama Mocogno", "Montecreto", "Pievepelago", "Polinago",
                         "Riolunato", "Serramazzoni", "Sestola"],
        },
        "alias": {"modena (mo)": "Modena", "massa finalese": "Finale Emilia", "marzaglia": "Modena", "baggiovara": "Modena",
                  "sorbara": "Bomporto", "piumazzo": "Castelfranco Emilia", "manzolino": "Castelfranco Emilia",
                  "magreta": "Formigine", "casinalbo": "Formigine", "ubersetto": "Fiorano Modenese", "spezzano": "Fiorano Modenese",
                  "levizzano": "Castelvetro di Modena", "montale": "Castelnuovo Rangone", "fossoli": "Carpi", "limidi": "Soliera",
                  "pavullo": "Pavullo nel Frignano", "castelfranco": "Castelfranco Emilia"},
    },
    "fc": {
        "cartella": "forli-cesena", "nome": "Forlì-Cesena", "capo": "Forlì", "minimo": 5,
        "dice": "", "arte": "forli-cesena", "tm": "Forlì", "movieplayer": "forli", "mymovies": "forlicesena",
        "zone": {
            "Forlì": ["Forlì"],
            "Cesena": ["Cesena"],
            "Forlivese e Appennino": ["Forlimpopoli", "Bertinoro", "Castrocaro Terme e Terra del Sole", "Civitella di Romagna", "Dovadola",
                                      "Galeata", "Meldola", "Modigliana", "Portico e San Benedetto", "Predappio", "Premilcuore",
                                      "Rocca San Casciano", "Santa Sofia", "Tredozio"],
            "Valle del Savio": ["Bagno di Romagna", "Mercato Saraceno", "Montiano", "Sarsina", "Verghereto"],
            "Rubicone e costa": ["Cesenatico", "Gambettola", "Gatteo", "Longiano", "Roncofreddo", "San Mauro Pascoli",
                                 "Savignano sul Rubicone", "Sogliano al Rubicone", "Borghi"],
        },
        "alias": {"forli": "Forlì", "forlì (fc)": "Forlì", "forli (fc)": "Forlì", "cesena (fc)": "Cesena",
                  "castrocaro terme": "Castrocaro Terme e Terra del Sole", "castrocaro": "Castrocaro Terme e Terra del Sole",
                  "terra del sole": "Castrocaro Terme e Terra del Sole", "san piero in bagno": "Bagno di Romagna",
                  "gatteo a mare": "Gatteo", "valverde": "Cesenatico", "villamarina": "Cesenatico", "zadina": "Cesenatico",
                  "san mauro mare": "San Mauro Pascoli", "savignano": "Savignano sul Rubicone", "sogliano": "Sogliano al Rubicone",
                  "fratta terme": "Bertinoro", "santa maria nuova": "Bertinoro"},
    },
    "fi": {
        "cartella": "firenze", "nome": "Firenze", "minimo": 5,
        "dice": "", "arte": "firenze", "tm": "Firenze", "movieplayer": "firenze", "mymovies": "firenze",
        "zone": {
            "Firenze": ["Firenze"],
            "Piana e Colline": ["Sesto Fiorentino", "Calenzano", "Campi Bisenzio", "Signa", "Lastra a Signa", "Scandicci", "Fiesole",
                                "Vaglia"],
            "Chianti": ["Bagno a Ripoli", "Impruneta", "Greve in Chianti", "San Casciano in Val di Pesa", "Barberino Tavarnelle"],
            "Valdarno e Valdisieve": ["Figline e Incisa Valdarno", "Reggello", "Rignano sull'Arno", "Pontassieve", "Pelago", "Rufina",
                                      "Londa", "San Godenzo"],
            "Mugello": ["Borgo San Lorenzo", "Barberino di Mugello", "Scarperia e San Piero", "Vicchio", "Dicomano", "Firenzuola",
                        "Marradi", "Palazzuolo sul Senio"],
            "Empolese Valdelsa": ["Empoli", "Capraia e Limite", "Castelfiorentino", "Cerreto Guidi", "Certaldo", "Fucecchio",
                                  "Gambassi Terme", "Montaione", "Montelupo Fiorentino", "Montespertoli", "Vinci"],
        },
        "alias": {"florence": "Firenze", "firenze (fi)": "Firenze", "figline valdarno": "Figline e Incisa Valdarno",
                  "incisa in val d'arno": "Figline e Incisa Valdarno", "scarperia": "Scarperia e San Piero",
                  "san piero a sieve": "Scarperia e San Piero", "tavarnelle val di pesa": "Barberino Tavarnelle",
                  "barberino val d'elsa": "Barberino Tavarnelle", "settignano": "Firenze", "galluzzo": "Firenze",
                  "san casciano": "San Casciano in Val di Pesa", "limite sull'arno": "Capraia e Limite",
                  "capraia fiorentina": "Capraia e Limite", "montelupo": "Montelupo Fiorentino", "greve": "Greve in Chianti"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-06: perimetro dal censimento (OpenStreetMap)
    "rn": {
        "cartella": "rimini", "nome": "Rimini", "minimo": 5,
        "dice": "", "arte": "rimini", "tm": "Rimini", "movieplayer": "rimini", "mymovies": "rimini", "techno": "rimini",
        "zone": {
            "Rimini": ["Rimini"],
            "Riviera nord e Santarcangelo": ["Bellaria-Igea Marina", "Santarcangelo di Romagna", "Poggio Torriana",
                          "Verucchio"],
            "Riviera sud": ["Riccione", "Misano Adriatico", "Cattolica", "San Giovanni in Marignano", "Coriano"],
            "Valconca": ["Montescudo-Monte Colombo", "Morciano di Romagna", "San Clemente", "Saludecio", "Mondaino",
                          "Montegridolfo", "Montefiore Conca", "Gemmano", "Sassofeltrio"],
            "Valmarecchia": ["Novafeltria", "Pennabilli", "San Leo", "Sant'Agata Feltria", "Talamello", "Maiolo",
                          "Casteldelci", "Montecopiolo"],
        },
        "alias": {"rimini (rn)": "Rimini", "miramare": "Rimini", "viserba": "Rimini", "viserbella": "Rimini", "torre pedrera": "Rimini",
                  "rivabella": "Rimini", "rivazzurra": "Rimini", "marebello": "Rimini", "bellariva": "Rimini", "marina centro": "Rimini",
                  "san giuliano mare": "Rimini", "bellaria": "Bellaria-Igea Marina", "igea marina": "Bellaria-Igea Marina",
                  "misano": "Misano Adriatico", "portoverde": "Misano Adriatico", "santarcangelo": "Santarcangelo di Romagna",
                  "torriana": "Poggio Torriana", "poggio berni": "Poggio Torriana", "montescudo": "Montescudo-Monte Colombo",
                  "monte colombo": "Montescudo-Monte Colombo", "morciano": "Morciano di Romagna"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-06: perimetro dal censimento (OpenStreetMap)
    "to": {
        "cartella": "torino", "nome": "Torino", "minimo": 5,
        "dice": "", "arte": "torino", "tm": "Torino", "movieplayer": "torino", "mymovies": "torino", "techno": "turin",
        "zone": {
            "Torino": ["Torino"],
            "Provincia": ["Agliè", "Airasca", "Ala di Stura", "Albiano d'Ivrea", "Almese", "Alpette", "Alpignano",
                          "Andezeno", "Andrate", "Angrogna", "Arignano", "Avigliana", "Azeglio", "Bairo",
                          "Balangero", "Baldissero Canavese", "Baldissero Torinese", "Balme", "Banchette",
                          "Barbania", "Bardonecchia", "Barone Canavese", "Beinasco", "Bibiana", "Bobbio Pellice",
                          "Bollengo", "Borgaro Torinese", "Borgiallo", "Borgofranco d'Ivrea", "Borgomasino",
                          "Borgone Susa", "Bosconero", "Brandizzo", "Bricherasio", "Brosso", "Brozolo", "Bruino",
                          "Brusasco", "Bruzolo", "Buriasco", "Burolo", "Busano", "Bussoleno", "Buttigliera Alta",
                          "Cafasse", "Caluso", "Cambiano", "Campiglione Fenile", "Candia Canavese", "Candiolo",
                          "Canischio", "Cantalupa", "Cantoira", "Caprie", "Caravino", "Carema", "Carignano",
                          "Carmagnola", "Casalborgone", "Cascinette d'Ivrea", "Caselette", "Caselle Torinese",
                          "Castagneto Po", "Castagnole Piemonte", "Castellamonte", "Castelnuovo Nigra",
                          "Castiglione Torinese", "Cavagnolo", "Cavour", "Cercenasco", "Ceres", "Ceresole Reale",
                          "Cesana Torinese", "Chialamberto", "Chianocco", "Chiaverano", "Chieri", "Chiesanuova",
                          "Chiomonte", "Chiusa di San Michele", "Chivasso", "Ciconio", "Cintano", "Cinzano", "Ciriè",
                          "Claviere", "Coassolo Torinese", "Coazze", "Collegno", "Colleretto Castelnuovo",
                          "Colleretto Giacosa", "Condove", "Corio", "Cossano Canavese", "Cuceglio", "Cumiana",
                          "Cuorgnè", "Druento", "Exilles", "Favria", "Feletto", "Fenestrelle", "Fiano",
                          "Fiorano Canavese", "Foglizzo", "Forno Canavese", "Frassinetto", "Front", "Frossasco",
                          "Garzigliana", "Gassino Torinese", "Germagnano", "Giaglione", "Giaveno", "Givoletto",
                          "Gravere", "Groscavallo", "Grosso", "Grugliasco", "Ingria", "Inverso Pinasca",
                          "Isolabella", "Issiglio", "Ivrea", "La Cassa", "La Loggia", "Lanzo Torinese", "Lauriano",
                          "Leini", "Lemie", "Lessolo", "Levone", "Locana", "Lombardore", "Lombriasco", "Loranzè",
                          "Luserna San Giovanni", "Lusernetta", "Lusigliè", "Macello", "Maglione", "Mappano",
                          "Marentino", "Massello", "Mathi", "Mattie", "Mazzè", "Meana di Susa", "Mercenasco",
                          "Mezzenile", "Mombello di Torino", "Mompantero", "Monastero di Lanzo", "Moncalieri",
                          "Moncenisio", "Montaldo Torinese", "Montalenghe", "Montalto Dora", "Montanaro",
                          "Monteu da Po", "Moriondo Torinese", "Nichelino", "Noasca", "Nole", "Nomaglio", "None",
                          "Novalesa", "Oglianico", "Orbassano", "Orio Canavese", "Osasco", "Osasio", "Oulx",
                          "Ozegna", "Palazzo Canavese", "Pancalieri", "Parella", "Pavarolo", "Pavone Canavese",
                          "Pecetto Torinese", "Perosa Argentina", "Perosa Canavese", "Perrero", "Pertusio",
                          "Pessinetto", "Pianezza", "Pinasca", "Pinerolo", "Pino Torinese", "Piobesi Torinese",
                          "Piossasco", "Piscina", "Piverone", "Poirino", "Pomaretto", "Pont Canavese", "Porte",
                          "Pragelato", "Prali", "Pralormo", "Pramollo", "Prarostino", "Prascorsano", "Pratiglione",
                          "Quagliuzzo", "Quassolo", "Quincinetto", "Reano", "Ribordone", "Riva presso Chieri",
                          "Rivalba", "Rivalta di Torino", "Rivara", "Rivarolo Canavese", "Rivarossa", "Rivoli",
                          "Robassomero", "Rocca Canavese", "Roletto", "Romano Canavese", "Ronco Canavese",
                          "Rondissone", "Rorà", "Rosta", "Roure", "Rubiana", "Rueglio", "Salassa", "Salbertrand",
                          "Salerano Canavese", "Salza di Pinerolo", "Samone", "San Benigno Canavese",
                          "San Carlo Canavese", "San Colombano Belmonte", "San Didero", "San Francesco al Campo",
                          "San Germano Chisone", "San Gillio", "San Giorgio Canavese", "San Giorio di Susa",
                          "San Giusto Canavese", "San Martino Canavese", "San Maurizio Canavese",
                          "San Mauro Torinese", "San Pietro Val Lemina", "San Ponso", "San Raffaele Cimena",
                          "San Sebastiano da Po", "San Secondo di Pinerolo", "Sangano", "Sant'Ambrogio di Torino",
                          "Sant'Antonino di Susa", "Santena", "Sauze d'Oulx", "Sauze di Cesana", "Scalenghe",
                          "Scarmagno", "Sciolze", "Sestriere", "Settimo Rottaro", "Settimo Torinese",
                          "Settimo Vittone", "Sparone", "Strambinello", "Strambino", "Susa", "Tavagnasco",
                          "Torrazza Piemonte", "Torre Canavese", "Torre Pellice", "Trana", "Traversella", "Traves",
                          "Trofarello", "Usseaux", "Usseglio", "Vaie", "Val della Torre", "Val di Chy", "Valchiusa",
                          "Valgioie", "Vallo Torinese", "Valperga", "Valprato Soana", "Varisella", "Vauda Canavese",
                          "Venaria Reale", "Venaus", "Verolengo", "Verrua Savoia", "Vestignè", "Vialfrè", "Vidracco",
                          "Vigone", "Villafranca Piemonte", "Villanova Canavese", "Villar Dora", "Villar Focchiardo",
                          "Villar Pellice", "Villar Perosa", "Villarbasse", "Villareggia", "Villastellone", "Vinovo",
                          "Virle Piemonte", "Vische", "Vistrorio", "Viù", "Volpiano", "Volvera"],
        },
        "alias": {"torino (to)": "Torino", "turin": "Torino", "venaria": "Venaria Reale", "lingotto": "Torino", "mirafiori": "Torino",
                  "san salvario": "Torino", "vanchiglia": "Torino", "borgo dora": "Torino", "stupinigi": "Nichelino", "sestriere": "Sestriere",
                  "bardonecchia": "Bardonecchia", "ivrea": "Ivrea", "pinerolo": "Pinerolo", "chieri": "Chieri", "rivoli": "Rivoli"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-06: perimetro dal censimento (OpenStreetMap)
    "pr": {
        "cartella": "parma", "nome": "Parma", "minimo": 5,
        "dice": "", "arte": "parma", "tm": "Parma", "movieplayer": "parma", "mymovies": "parma",
        "zone": {
            "Parma": ["Parma"],
            "Pedemontana e Food Valley": ["Collecchio", "Felino", "Sala Baganza", "Langhirano", "Lesignano de' Bagni",
                          "Montechiarugolo", "Traversetolo", "Calestano", "Neviano degli Arduini", "Noceto", "Medesano",
                          "Fornovo di Taro"],
            "Bassa e Verdi": ["Busseto", "Colorno", "Fontanellato", "Fontevivo", "Polesine Zibello", "Roccabianca",
                          "San Secondo Parmense", "Sissa Trecasali", "Soragna", "Sorbolo Mezzani", "Torrile"],
            "Fidenza e Salsomaggiore": ["Fidenza", "Salsomaggiore Terme", "Pellegrino Parmense", "Varano de' Melegari"],
            "Appennino": ["Albareto", "Bardi", "Bedonia", "Berceto", "Bore", "Borgo Val di Taro", "Compiano", "Corniglio",
                          "Monchio delle Corti", "Palanzano", "Solignano", "Terenzo", "Tizzano Val Parma", "Tornolo",
                          "Valmozzola", "Varsi"],
        },
        "alias": {"parma (pr)": "Parma", "salsomaggiore": "Salsomaggiore Terme", "trecasali": "Sissa Trecasali", "sissa": "Sissa Trecasali",
                  "zibello": "Polesine Zibello", "polesine parmense": "Polesine Zibello", "sorbolo": "Sorbolo Mezzani", "mezzani": "Sorbolo Mezzani",
                  "borgotaro": "Borgo Val di Taro", "fornovo": "Fornovo di Taro"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-06: perimetro dal censimento (OpenStreetMap)
    "re": {
        "cartella": "reggio-emilia", "nome": "Reggio Emilia", "minimo": 5,
        "dice": "", "arte": "reggio-emilia", "tm": "Reggio Emilia", "movieplayer": "reggio-emilia", "mymovies": "reggioemilia",
        "zone": {
            "Reggio Emilia": ["Reggio nell'Emilia"],
            "Val d'Enza": ["Bibbiano", "Campegine", "Canossa", "Cavriago", "Gattatico", "Montecchio Emilia",
                          "San Polo d'Enza", "Sant'Ilario d'Enza", "Quattro Castella"],
            "Bassa e Po": ["Boretto", "Brescello", "Gualtieri", "Guastalla", "Luzzara", "Novellara", "Poviglio", "Reggiolo",
                          "Cadelbosco di Sopra", "Castelnovo di Sotto", "Bagnolo in Piano"],
            "Correggio e Pianura": ["Correggio", "Fabbrico", "Campagnola Emilia", "Rio Saliceto", "Rolo",
                          "San Martino in Rio", "Rubiera"],
            "Scandiano e Colline": ["Scandiano", "Casalgrande", "Castellarano", "Albinea", "Vezzano sul Crostolo", "Viano",
                          "Baiso"],
            "Appennino": ["Castelnovo ne' Monti", "Carpineti", "Casina", "Toano", "Ventasso", "Vetto", "Villa Minozzo"],
        },
        "alias": {"reggio emilia (re)": "Reggio nell'Emilia", "reggio emilia": "Reggio nell'Emilia", "taneto": "Gattatico",
                  "castelnovo monti": "Castelnovo ne' Monti", "sant'ilario": "Sant'Ilario d'Enza", "montecchio": "Montecchio Emilia"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-06: perimetro dal censimento (OpenStreetMap)
    "pc": {
        "cartella": "piacenza", "nome": "Piacenza", "minimo": 5,
        "dice": "", "arte": "piacenza", "tm": "Piacenza", "movieplayer": "piacenza", "mymovies": "piacenza",
        "zone": {
            "Piacenza": ["Piacenza"],
            "Val Tidone": ["Alta Val Tidone", "Borgonovo Val Tidone", "Castel San Giovanni", "Pianello Val Tidone",
                          "Ziano Piacentino", "Sarmato", "Rottofreno", "Calendasco", "Agazzano", "Gragnano Trebbiense",
                          "Piozzano"],
            "Val Trebbia e Valli": ["Bobbio", "Cerignale", "Coli", "Corte Brugnatella", "Ottone", "Zerba", "Travo",
                          "Rivergaro", "Gossolengo", "Gazzola", "Farini", "Ferriere", "Bettola", "Ponte dell'Olio",
                          "Vigolzone", "Podenzano"],
            "Val d'Arda": ["Fiorenzuola d'Arda", "Castell'Arquato", "Lugagnano Val d'Arda", "Vernasca", "Morfasso",
                          "Gropparello", "Carpaneto Piacentino", "Alseno", "Cadeo", "San Giorgio Piacentino", "Pontenure"],
            "Bassa e Po": ["Caorso", "Monticelli d'Ongina", "Castelvetro Piacentino", "Villanova sull'Arda",
                          "San Pietro in Cerro", "Cortemaggiore", "Besenzone"],
        },
        "alias": {"piacenza (pc)": "Piacenza", "fiorenzuola": "Fiorenzuola d'Arda", "castelsangiovanni": "Castel San Giovanni",
                  "borgonovo": "Borgonovo Val Tidone", "nibbiano": "Alta Val Tidone", "pecorara": "Alta Val Tidone", "caminata": "Alta Val Tidone",
                  "grazzano visconti": "Vigolzone", "lugagnano": "Lugagnano Val d'Arda"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "rm": {
        "cartella": "roma", "nome": "Roma", "minimo": 5,
        "dice": "", "arte": "roma", "tm": "Roma", "movieplayer": "roma", "mymovies": "roma", "techno": "rome",
        "zone": {
            "Roma": ["Roma"],
            "Provincia": ["Affile", "Agosta", "Albano Laziale", "Allumiere", "Anguillara Sabazia", "Anticoli Corrado", "Anzio", "Arcinazzo Romano", "Ardea", "Ariccia", "Arsoli", "Artena", "Bellegra", "Bracciano", "Camerata Nuova", "Campagnano di Roma", "Canale Monterano", "Canterano", "Capena", "Capranica Prenestina", "Carpineto Romano", "Casape", "Castel Gandolfo", "Castel Madama", "Castel San Pietro Romano", "Castelnuovo di Porto", "Cave", "Cerreto Laziale", "Cervara di Roma", "Cerveteri", "Ciampino", "Ciciliano", "Cineto Romano", "Civitavecchia", "Civitella San Paolo", "Colleferro", "Colonna", "Fiano Romano", "Filacciano", "Fiumicino", "Fonte Nuova", "Formello", "Frascati", "Gallicano nel Lazio", "Gavignano", "Genazzano", "Genzano di Roma", "Gerano", "Gorga", "Grottaferrata", "Guidonia Montecelio", "Jenne", "Labico", "Ladispoli", "Lanuvio", "Lariano", "Licenza", "Magliano Romano", "Mandela", "Manziana", "Marano Equo", "Marcellina", "Marino", "Mazzano Romano", "Mentana", "Monte Compatri", "Monte Porzio Catone", "Monteflavio", "Montelanico", "Montelibretti", "Monterotondo", "Montorio Romano", "Moricone", "Morlupo", "Nazzano", "Nemi", "Nerola", "Nettuno", "Olevano Romano", "Palestrina", "Palombara Sabina", "Percile", "Pisoniano", "Poli", "Pomezia", "Ponzano Romano", "Riano", "Rignano Flaminio", "Riofreddo", "Rocca Canterano", "Rocca Priora", "Rocca Santo Stefano", "Rocca di Cave", "Rocca di Papa", "Roccagiovine", "Roiate", "Roviano", "Sacrofano", "Sambuci", "San Cesareo", "San Gregorio da Sassola", "San Polo dei Cavalieri", "San Vito Romano", "Sant'Angelo Romano", "Sant'Oreste", "Santa Marinella", "Saracinesco", "Segni", "Subiaco", "Tivoli", "Tolfa", "Torrita Tiberina", "Trevignano Romano", "Vallepietra", "Vallinfreda", "Valmontone", "Velletri", "Vicovaro", "Vivaro Romano", "Zagarolo"],
        },
        "alias": {"roma (rm)": "Roma"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "vr": {
        "cartella": "verona", "nome": "Verona", "minimo": 5,
        "dice": "", "arte": "verona", "tm": "Verona", "movieplayer": "verona", "mymovies": "verona", "techno": "verona",
        "zone": {
            "Verona": ["Verona"],
            "Provincia": ["Affi", "Albaredo d'Adige", "Angiari", "Arcole", "Badia Calavena", "Bardolino", "Belfiore", "Bevilacqua", "Bonavigo", "Boschi Sant'Anna", "Bosco Chiesanuova", "Bovolone", "Brentino Belluno", "Brenzone sul Garda", "Bussolengo", "Buttapietra", "Caldiero", "Caprino Veronese", "Casaleone", "Castagnaro", "Castel d'Azzano", "Castelnuovo del Garda", "Cavaion Veronese", "Cazzano di Tramigna", "Cerea", "Cerro Veronese", "Cologna Veneta", "Colognola ai Colli", "Concamarise", "Costermano sul Garda", "Dolcè", "Erbezzo", "Erbè", "Ferrara di Monte Baldo", "Fumane", "Garda", "Gazzo Veronese", "Grezzana", "Illasi", "Isola Rizza", "Isola della Scala", "Lavagno", "Lazise", "Legnago", "Malcesine", "Marano di Valpolicella", "Mezzane di Sotto", "Minerbe", "Montecchia di Crosara", "Monteforte d'Alpone", "Mozzecane", "Negrar di Valpolicella", "Nogara", "Nogarole Rocca", "Oppeano", "Palù", "Pastrengo", "Pescantina", "Peschiera del Garda", "Povegliano Veronese", "Pressana", "Rivoli Veronese", "Ronco all'Adige", "Roncà", "Roverchiara", "Roveredo di Guà", "Roverè Veronese", "Salizzole", "San Bonifacio", "San Giovanni Ilarione", "San Giovanni Lupatoto", "San Martino Buon Albergo", "San Mauro di Saline", "San Pietro di Morubio", "San Pietro in Cariano", "San Zeno di Montagna", "Sanguinetto", "Sant'Ambrogio di Valpolicella", "Sant'Anna d'Alfaedo", "Selva di Progno", "Soave", "Sommacampagna", "Sona", "Sorgà", "Terrazzo", "Torri del Benaco", "Tregnago", "Trevenzuolo", "Valeggio sul Mincio", "Velo Veronese", "Veronella", "Vestenanova", "Vigasio", "Villa Bartolomea", "Villafranca di Verona", "Zevio", "Zimella"],
        },
        "alias": {"verona (vr)": "Verona"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "na": {
        "cartella": "napoli", "nome": "Napoli", "minimo": 5,
        "dice": "", "arte": "napoli", "tm": "Napoli", "movieplayer": "napoli", "mymovies": "napoli", "techno": "naples",
        "zone": {
            "Napoli": ["Napoli"],
            "Provincia": ["Acerra", "Afragola", "Agerola", "Anacapri", "Arzano", "Bacoli", "Barano d'Ischia", "Boscoreale", "Boscotrecase", "Brusciano", "Caivano", "Calvizzano", "Camposano", "Capri", "Carbonara di Nola", "Cardito", "Casalnuovo di Napoli", "Casamarciano", "Casamicciola Terme", "Casandrino", "Casavatore", "Casola di Napoli", "Casoria", "Castellammare di Stabia", "Castello di Cisterna", "Cercola", "Cicciano", "Cimitile", "Comiziano", "Crispano", "Ercolano", "Forio", "Frattamaggiore", "Frattaminore", "Giugliano in Campania", "Gragnano", "Grumo Nevano", "Ischia", "Lacco Ameno", "Lettere", "Liveri", "Marano di Napoli", "Mariglianella", "Marigliano", "Massa Lubrense", "Massa di Somma", "Melito di Napoli", "Meta", "Monte di Procida", "Mugnano di Napoli", "Nola", "Ottaviano", "Palma Campania", "Piano di Sorrento", "Pimonte", "Poggiomarino", "Pollena Trocchia", "Pomigliano d'Arco", "Pompei", "Portici", "Pozzuoli", "Procida", "Qualiano", "Quarto", "Roccarainola", "San Gennaro Vesuviano", "San Giorgio a Cremano", "San Giuseppe Vesuviano", "San Paolo Bel Sito", "San Sebastiano al Vesuvio", "San Vitaliano", "Sant'Agnello", "Sant'Anastasia", "Sant'Antimo", "Sant'Antonio Abate", "Santa Maria la Carità", "Saviano", "Scisciano", "Serrara Fontana", "Somma Vesuviana", "Sorrento", "Striano", "Terzigno", "Torre Annunziata", "Torre del Greco", "Trecase", "Tufino", "Vico Equense", "Villaricca", "Visciano", "Volla"],
        },
        "alias": {"napoli (na)": "Napoli"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "ve": {
        "cartella": "venezia", "nome": "Venezia", "minimo": 5,
        "dice": "", "arte": "venezia", "tm": "Venezia", "movieplayer": "venezia", "mymovies": "venezia", "techno": "venice",
        "zone": {
            "Venezia": ["Venezia"],
            "Provincia": ["Annone Veneto", "Campagna Lupia", "Campolongo Maggiore", "Camponogara", "Caorle", "Cavallino-Treporti", "Cavarzere", "Ceggia", "Chioggia", "Cinto Caomaggiore", "Cona", "Concordia Sagittaria", "Dolo", "Eraclea", "Fiesso d'Artico", "Fossalta di Piave", "Fossalta di Portogruaro", "Fossò", "Gruaro", "Jesolo", "Marcon", "Martellago", "Meolo", "Mira", "Mirano", "Musile di Piave", "Noale", "Noventa di Piave", "Pianiga", "Portogruaro", "Pramaggiore", "Quarto d'Altino", "Salzano", "San Donà di Piave", "San Michele al Tagliamento", "San Stino di Livenza", "Santa Maria di Sala", "Scorzè", "Spinea", "Stra", "Teglio Veneto", "Torre di Mosto", "Vigonovo"],
        },
        "alias": {"venezia (ve)": "Venezia"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "ge": {
        "cartella": "genova", "nome": "Genova", "minimo": 5,
        "dice": "", "arte": "genova", "tm": "Genova", "movieplayer": "genova", "mymovies": "genova", "techno": "genoa",
        "zone": {
            "Genova": ["Genova"],
            "Provincia": ["Arenzano", "Avegno", "Bargagli", "Bogliasco", "Borzonasca", "Busalla", "Camogli", "Campo Ligure", "Campomorone", "Carasco", "Casarza Ligure", "Casella", "Castiglione Chiavarese", "Ceranesi", "Chiavari", "Cicagna", "Cogoleto", "Cogorno", "Coreglia Ligure", "Crocefieschi", "Davagna", "Fascia", "Favale di Malvaro", "Fontanigorda", "Gorreto", "Isola del Cantone", "Lavagna", "Leivi", "Lorsica", "Lumarzo", "Masone", "Mele", "Mezzanego", "Mignanego", "Moconesi", "Moneglia", "Montebruno", "Montoggio", "Ne", "Neirone", "Orero", "Pieve Ligure", "Portofino", "Propata", "Rapallo", "Recco", "Rezzoaglio", "Ronco Scrivia", "Rondanina", "Rossiglione", "Rovegno", "San Colombano Certenoli", "Sant'Olcese", "Santa Margherita Ligure", "Santo Stefano d'Aveto", "Savignone", "Serra Riccò", "Sestri Levante", "Sori", "Tiglieto", "Torriglia", "Tribogna", "Uscio", "Valbrevenna", "Vobbia", "Zoagli"],
        },
        "alias": {"genova (ge)": "Genova"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "ba": {
        "cartella": "bari", "nome": "Bari", "minimo": 5,
        "dice": "", "arte": "bari", "tm": "Bari", "movieplayer": "bari", "mymovies": "bari", "techno": "bari",
        "zone": {
            "Bari": ["Bari"],
            "Provincia": ["Acquaviva delle Fonti", "Adelfia", "Alberobello", "Altamura", "Binetto", "Bitetto", "Bitonto", "Bitritto", "Capurso", "Casamassima", "Cassano delle Murge", "Castellana Grotte", "Cellamare", "Conversano", "Corato", "Gioia del Colle", "Giovinazzo", "Gravina in Puglia", "Grumo Appula", "Locorotondo", "Modugno", "Mola di Bari", "Molfetta", "Monopoli", "Noci", "Noicattaro", "Palo del Colle", "Poggiorsini", "Polignano a Mare", "Putignano", "Rutigliano", "Ruvo di Puglia", "Sammichele di Bari", "Sannicandro di Bari", "Santeramo in Colle", "Terlizzi", "Toritto", "Triggiano", "Turi", "Valenzano"],
        },
        "alias": {"bari (ba)": "Bari"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "le": {
        "cartella": "lecce", "nome": "Lecce", "minimo": 5,
        "dice": "", "arte": "lecce", "tm": "Lecce", "movieplayer": "lecce", "mymovies": "lecce", "techno": "lecce",
        "zone": {
            "Lecce": ["Lecce"],
            "Provincia": ["Alessano", "Alezio", "Alliste", "Andrano", "Aradeo", "Arnesano", "Bagnolo del Salento", "Botrugno", "Calimera", "Campi Salentina", "Cannole", "Caprarica di Lecce", "Carmiano", "Carpignano Salentino", "Casarano", "Castri di Lecce", "Castrignano de' Greci", "Castrignano del Capo", "Castro", "Cavallino", "Collepasso", "Copertino", "Corigliano d'Otranto", "Corsano", "Cursi", "Cutrofiano", "Diso", "Gagliano del Capo", "Galatina", "Galatone", "Gallipoli", "Giuggianello", "Giurdignano", "Guagnano", "Lequile", "Leverano", "Lizzanello", "Maglie", "Martano", "Martignano", "Matino", "Melendugno", "Melissano", "Melpignano", "Miggiano", "Minervino di Lecce", "Monteroni di Lecce", "Montesano Salentino", "Morciano di Leuca", "Muro Leccese", "Nardò", "Neviano", "Nociglia", "Novoli", "Ortelle", "Otranto", "Palmariggi", "Parabita", "Patù", "Poggiardo", "Porto Cesareo", "Presicce-Acquarica", "Racale", "Ruffano", "Salice Salentino", "Salve", "San Cassiano", "San Cesario di Lecce", "San Donato di Lecce", "San Pietro in Lama", "Sanarica", "Sannicola", "Santa Cesarea Terme", "Scorrano", "Seclì", "Sogliano Cavour", "Soleto", "Specchia", "Spongano", "Squinzano", "Sternatia", "Supersano", "Surano", "Surbo", "Taurisano", "Taviano", "Tiggiano", "Trepuzzi", "Tricase", "Tuglie", "Ugento", "Uggiano la Chiesa", "Veglie", "Vernole", "Zollino"],
        },
        "alias": {"lecce (le)": "Lecce"},
    },
    # preparata con scripts/nuova_provincia.py il giorno del censimento: perimetro dal censimento (OpenStreetMap)
    "pa": {
        "cartella": "palermo", "nome": "Palermo", "minimo": 5,
        "dice": "", "arte": "palermo", "tm": "Palermo", "movieplayer": "palermo", "mymovies": "palermo", "techno": "palermo",
        "zone": {
            "Palermo": ["Palermo"],
            "Provincia": ["Alia", "Alimena", "Aliminusa", "Altavilla Milicia", "Altofonte", "Bagheria", "Balestrate", "Baucina", "Belmonte Mezzagno", "Bisacquino", "Blufi", "Bolognetta", "Bompietro", "Borgetto", "Caccamo", "Caltavuturo", "Campofelice di Fitalia", "Campofelice di Roccella", "Campofiorito", "Camporeale", "Capaci", "Carini", "Castelbuono", "Casteldaccia", "Castellana Sicula", "Castronovo di Sicilia", "Cefalà Diana", "Cefalù", "Cerda", "Chiusa Sclafani", "Ciminna", "Cinisi", "Collesano", "Contessa Entellina", "Corleone", "Ficarazzi", "Gangi", "Geraci Siculo", "Giardinello", "Giuliana", "Godrano", "Gratteri", "Isnello", "Isola delle Femmine", "Lascari", "Lercara Friddi", "Marineo", "Mezzojuso", "Misilmeri", "Monreale", "Montelepre", "Montemaggiore Belsito", "Palazzo Adriano", "Partinico", "Petralia Soprana", "Petralia Sottana", "Piana degli Albanesi", "Polizzi Generosa", "Pollina", "Prizzi", "Roccamena", "Roccapalumba", "San Cipirello", "San Giuseppe Jato", "San Mauro Castelverde", "Santa Cristina Gela", "Santa Flavia", "Sciara", "Scillato", "Sclafani Bagni", "Termini Imerese", "Terrasini", "Torretta", "Trabia", "Trappeto", "Ustica", "Valledolmo", "Ventimiglia di Sicilia", "Vicari", "Villabate", "Villafrati"],
        },
        "alias": {"palermo (pa)": "Palermo"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "mn": {
        "cartella": "mantova", "nome": "Mantova", "minimo": 5,
        "dice": "", "arte": "mantova", "tm": "Mantova", "movieplayer": "mantova", "mymovies": "mantova",
        "zone": {
            "Mantova": ["Mantova"],
            "Provincia": ["Acquanegra sul Chiese", "Asola", "Bagnolo San Vito", "Borgo Mantovano", "Borgo Virgilio",
                          "Borgocarbonara", "Bozzolo", "Canneto sull'Oglio", "Casalmoro", "Casaloldo", "Casalromano",
                          "Castel d'Ario", "Castel Goffredo", "Castelbelforte", "Castellucchio",
                          "Castiglione delle Stiviere", "Cavriana", "Ceresara", "Commessaggio", "Curtatone",
                          "Dosolo", "Gazoldo degli Ippoliti", "Gazzuolo", "Goito", "Gonzaga", "Guidizzolo",
                          "Magnacavallo", "Marcaria", "Mariana Mantovana", "Marmirolo", "Medole", "Moglia",
                          "Monzambano", "Motteggiana", "Ostiglia", "Pegognaga", "Piubega", "Poggio Rusco",
                          "Pomponesco", "Ponti sul Mincio", "Porto Mantovano", "Quingentole", "Quistello",
                          "Redondesco", "Rivarolo Mantovano", "Rodigo", "Roncoferraro", "Roverbella", "Sabbioneta",
                          "San Benedetto Po", "San Giacomo delle Segnate", "San Giorgio Bigarello",
                          "San Giovanni del Dosso", "San Martino dall'Argine", "Schivenoglia", "Sermide e Felonica",
                          "Serravalle a Po", "Solferino", "Sustinente", "Suzzara", "Viadana", "Villimpenta",
                          "Volta Mantovana"],
        },
        "alias": {"mantova (mn)": "Mantova"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "pd": {
        "cartella": "padova", "nome": "Padova", "minimo": 5,
        "dice": "", "arte": "padova", "tm": "Padova", "movieplayer": "padova", "mymovies": "padova",
        "zone": {
            "Padova": ["Padova"],
            "Provincia": ["Abano Terme", "Agna", "Albignasego", "Anguillara Veneta", "Arquà Petrarca", "Arre",
                          "Arzergrande", "Bagnoli di Sopra", "Baone", "Barbona", "Battaglia Terme", "Boara Pisani",
                          "Borgo Veneto", "Borgoricco", "Bovolenta", "Brugine", "Cadoneghe", "Campo San Martino",
                          "Campodarsego", "Campodoro", "Camposampiero", "Candiana", "Carmignano di Brenta",
                          "Cartura", "Casale di Scodosia", "Casalserugo", "Castelbaldo", "Cervarese Santa Croce",
                          "Cinto Euganeo", "Cittadella", "Codevigo", "Conselve", "Correzzola", "Curtarolo",
                          "Due Carrare", "Este", "Fontaniva", "Galliera Veneta", "Galzignano Terme", "Gazzo",
                          "Grantorto", "Granze", "Legnaro", "Limena", "Loreggia", "Lozzo Atestino",
                          "Maserà di Padova", "Masi", "Massanzago", "Megliadino San Vitale", "Merlara", "Mestrino",
                          "Monselice", "Montagnana", "Montegrotto Terme", "Noventa Padovana", "Ospedaletto Euganeo",
                          "Pernumia", "Piacenza d'Adige", "Piazzola sul Brenta", "Piombino Dese", "Piove di Sacco",
                          "Polverara", "Ponso", "Ponte San Nicolò", "Pontelongo", "Pozzonovo", "Rovolon", "Rubano",
                          "Saccolongo", "San Giorgio delle Pertiche", "San Giorgio in Bosco",
                          "San Martino di Lupari", "San Pietro in Gu", "San Pietro Viminario",
                          "Sant'Angelo di Piove di Sacco", "Sant'Elena", "Sant'Urbano", "Santa Caterina d'Este",
                          "Santa Giustina in Colle", "Saonara", "Selvazzano Dentro", "Solesino", "Stanghella",
                          "Teolo", "Terrassa Padovana", "Tombolo", "Torreglia", "Trebaseleghe", "Tribano", "Urbana",
                          "Veggiano", "Vescovana", "Vigodarzere", "Vigonza", "Villa del Conte", "Villa Estense",
                          "Villafranca Padovana", "Villanova di Camposampiero", "Vo'"],
        },
        "alias": {"padova (pd)": "Padova"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "ca": {
        "cartella": "cagliari", "nome": "Cagliari", "minimo": 5,
        "dice": "", "arte": "cagliari", "tm": "Cagliari", "movieplayer": "cagliari", "mymovies": "cagliari",
        "zone": {
            "Cagliari": ["Cagliari"],
            "Provincia": ["Assemini", "Capoterra", "Decimomannu", "Elmas", "Maracalagonis", "Monserrato", "Pula",
                          "Quartu Sant'Elena", "Quartucciu", "Sarroch", "Selargius", "Sestu", "Settimo San Pietro",
                          "Sinnai", "Uta", "Villa San Pietro"],
        },
        "alias": {"cagliari (ca)": "Cagliari"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "bz": {
        "cartella": "bolzano", "nome": "Bolzano", "minimo": 5,
        "alias": {"bolzano (bz)": "Bolzano", "abtei": "Badia", "aldein": "Aldino", "algund": "Lagundo", "altrei": "Anterivo", "andrian": "Andriano", "anterselva": "Rasun-Anterselva", "antholz": "Rasun-Anterselva", "auer": "Ora", "barbian": "Barbiano", "bozen": "Bolzano", "branzoll": "Bronzolo", "brenner": "Brennero", "brixen": "Bressanone", "bruneck": "Brunico", "burgstall": "Postal", "castelbello": "Castelbello-Ciardes", "ciardes": "Castelbello-Ciardes", "deutschnofen": "Nova Ponente", "enneberg": "Marebbe", "eppan an der weinstraße": "Appiano sulla strada del vino", "feldthurns": "Velturno", "franzensfeste": "Fortezza", "freienfeld": "Campo di Trens", "gargazon": "Gargazzone", "glurns": "Glorenza", "graun": "Curon Venosta", "hafling": "Avelengo", "innichen": "San Candido", "jenesien": "San Genesio Atesino", "kaltern an der weinstraße": "Caldaro sulla strada del vino", "karneid": "Cornedo all'Isarco", "kastelbell": "Castelbello-Ciardes", "kastelruth": "Castelrotto", "kiens": "Chienes", "klausen": "Chiusa", "kuens": "Caines", "kurtatsch an der weinstraße": "Cortaccia sulla strada del vino", "kurtinig an der weinstraße": "Cortina sulla strada del vino", "la val": "La Valle", "laas": "Lasa", "lajen": "Laion", "latsch": "Laces", "laurein": "Lauregno", "leifers": "Laives", "lüsen": "Luson", "mals": "Malles Venosta", "margreid an der weinstraße": "Magrè sulla strada del vino", "marling": "Marlengo", "martell": "Martello", "marèo": "Marebbe", "meran": "Merano", "monguelfo": "Monguelfo-Tesido", "montan an der weinstraße": "Montagna sulla strada del vino", "moos in passeier": "Moso in Passiria", "mölten": "Meltina", "mühlbach": "Rio di Pusteria", "mühlwald": "Selva dei Molini", "nals": "Nalles", "naturns": "Naturno", "natz": "Naz-Sciaves", "naz": "Naz-Sciaves", "neumarkt": "Egna", "niederdorf": "Villabassa", "olang": "Valdaora", "partschins": "Parcines", "percha": "Perca", "pfalzen": "Falzes", "pfatten": "Vadena", "pfitsch": "Val di Vizze", "prags": "Braies", "prettau": "Predoi", "proveis": "Proves", "rasen": "Rasun-Anterselva", "rasun": "Rasun-Anterselva", "ratschings": "Racines", "riffian": "Rifiano", "ritten": "Renon", "rodeneck": "Rodengo", "salurn an der weinstraße": "Salorno sulla strada del vino", "san felice": "Senale-San Felice", "sand in taufers": "Campo Tures", "sankt pankraz": "San Pancrazio", "santa cristina gherdëina": "Santa Cristina Valgardena", "sarntal": "Sarentino", "schabs": "Naz-Sciaves", "schenna": "Scena", "schlanders": "Silandro", "schluderns": "Sluderno", "schnals": "Senales", "sciaves": "Naz-Sciaves", "senale": "Senale-San Felice", "sexten": "Sesto", "st. christina in gröden": "Santa Cristina Valgardena", "st. felix": "Senale-San Felice", "st. leonhard in passeier": "San Leonardo in Passiria", "st. lorenzen": "San Lorenzo di Sebato", "st. martin in passeier": "San Martino in Passiria", "st. ulrich": "Ortisei", "sterzing": "Vipiteno", "stilfs": "Stelvio", "sëlva": "Selva di Val Gardena", "taisten": "Monguelfo-Tesido", "taufers im münstertal": "Tubre", "terenten": "Terento", "terlan": "Terlano", "tesido": "Monguelfo-Tesido", "tiers": "Tires", "tirol": "Tirolo", "tisens": "Tesimo", "toblach": "Dobbiaco", "tramin an der weinstraße": "Termeno sulla strada del vino", "truden im naturpark": "Trodena nel parco naturale", "tschars": "Castelbello-Ciardes", "tscherms": "Cermes", "ulten": "Ultimo", "unsere liebe frau im walde": "Senale-San Felice", "urtijëi": "Ortisei", "vahrn": "Varna", "villanders": "Villandro", "villnöß": "Funes", "vintl": "Vandoies", "völs am schlern": "Fiè allo Sciliar", "vöran": "Verano", "waidbruck": "Ponte Gardena", "welsberg": "Monguelfo-Tesido", "welschnofen": "Nova Levante", "wengen": "La Valle", "wolkenstein": "Selva di Val Gardena"},   # 9/12/2026: nomi tedeschi dei comuni (Bozen, Meran, Brixen…), dal censimento ISTAT
        "dice": "", "arte": "bolzano", "tm": "Bolzano", "movieplayer": "bolzano", "mymovies": "bolzano",
        "zone": {
            "Bolzano": ["Bolzano"],
            "Provincia": ["Aldino", "Andriano", "Anterivo", "Appiano sulla strada del vino", "Avelengo", "Badia",
                          "Barbiano", "Braies", "Brennero", "Bressanone", "Bronzolo", "Brunico", "Caines",
                          "Caldaro sulla strada del vino", "Campo di Trens", "Campo Tures", "Castelbello-Ciardes",
                          "Castelrotto", "Cermes", "Chienes", "Chiusa", "Cornedo all'Isarco",
                          "Cortaccia sulla strada del vino", "Cortina sulla strada del vino", "Corvara in Badia",
                          "Curon Venosta", "Dobbiaco", "Egna", "Falzes", "Fiè allo Sciliar", "Fortezza", "Funes",
                          "Gais", "Gargazzone", "Glorenza", "La Valle", "Laces", "Lagundo", "Laion", "Laives",
                          "Lana", "Lasa", "Lauregno", "Luson", "Magrè sulla strada del vino", "Malles Venosta",
                          "Marebbe", "Marlengo", "Martello", "Meltina", "Merano", "Monguelfo-Tesido",
                          "Montagna sulla strada del vino", "Moso in Passiria", "Nalles", "Naturno", "Naz-Sciaves",
                          "Nova Levante", "Nova Ponente", "Ora", "Ortisei", "Parcines", "Perca", "Plaus",
                          "Ponte Gardena", "Postal", "Prato allo Stelvio", "Predoi", "Proves", "Racines",
                          "Rasun-Anterselva", "Renon", "Rifiano", "Rio di Pusteria", "Rodengo",
                          "Salorno sulla strada del vino", "San Candido", "San Genesio Atesino",
                          "San Leonardo in Passiria", "San Lorenzo di Sebato", "San Martino in Badia",
                          "San Martino in Passiria", "San Pancrazio", "Santa Cristina Valgardena", "Sarentino",
                          "Scena", "Selva dei Molini", "Selva di Val Gardena", "Senale-San Felice", "Senales",
                          "Sesto", "Silandro", "Sluderno", "Stelvio", "Terento", "Terlano",
                          "Termeno sulla strada del vino", "Tesimo", "Tires", "Tirolo", "Trodena nel parco naturale",
                          "Tubre", "Ultimo", "Vadena", "Val di Vizze", "Valdaora", "Valle Aurina", "Valle di Casies",
                          "Vandoies", "Varna", "Velturno", "Verano", "Villabassa", "Villandro", "Vipiteno"],
        },
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "tn": {
        "cartella": "trento", "nome": "Trento", "minimo": 5,
        "dice": "", "arte": "trento", "tm": "Trento", "movieplayer": "trento", "mymovies": "trento",
        "zone": {
            "Trento": ["Trento"],
            "Provincia": ["Ala", "Albiano", "Aldeno", "Altavalle", "Altopiano della Vigolana", "Amblar-Don",
                          "Andalo", "Arco", "Avio", "Baselga di Pinè", "Bedollo", "Besenello", "Bieno",
                          "Bleggio Superiore", "Bocenago", "Bondone", "Borgo Chiese", "Borgo d'Anaunia",
                          "Borgo Lares", "Borgo Valsugana", "Brentonico", "Bresimo", "Caderzone Terme",
                          "Calceranica al Lago", "Caldes", "Caldonazzo", "Calliano", "Campitello di Fassa",
                          "Campodenno", "Canal San Bovo", "Canazei", "Capriana", "Carisolo", "Carzano",
                          "Castel Condino", "Castel Ivano", "Castello-Molina di Fiemme", "Castello Tesino",
                          "Castelnuovo", "Cavalese", "Cavareno", "Cavedago", "Cavedine", "Cavizzana",
                          "Cembra Lisignago", "Cimone", "Cinte Tesino", "Cis", "Civezzano", "Cles", "Comano Terme",
                          "Commezzadura", "Contà", "Croviana", "Dambel", "Denno", "Dimaro Folgarida", "Drena", "Dro",
                          "Fai della Paganella", "Fiavè", "Fierozzo", "Folgaria", "Fornace", "Frassilongo",
                          "Garniga Terme", "Giovo", "Giustino", "Grigno", "Imer", "Isera", "Lavarone", "Lavis",
                          "Ledro", "Levico Terme", "Livo", "Lona-Lases", "Luserna", "Madruzzo", "Malé", "Massimeno",
                          "Mazzin", "Mezzana", "Mezzano", "Mezzocorona", "Mezzolombardo", "Moena", "Molveno", "Mori",
                          "Nago-Torbole", "Nogaredo", "Nomi", "Novaledo", "Novella", "Ospedaletto", "Ossana",
                          "Palù del Fersina", "Panchià", "Peio", "Pellizzano", "Pelugo", "Pergine Valsugana",
                          "Pieve di Bono-Prezzo", "Pieve Tesino", "Pinzolo", "Pomarolo", "Porte di Rendena",
                          "Predaia", "Predazzo", "Primiero San Martino di Castrozza", "Rabbi", "Riva del Garda",
                          "Romeno", "Roncegno Terme", "Ronchi Valsugana", "Ronzo-Chienis", "Ronzone",
                          "Roverè della Luna", "Rovereto", "Ruffrè-Mendola", "Rumo", "Sagron Mis", "Samone",
                          "San Giovanni di Fassa", "San Lorenzo Dorsino", "San Michele all'Adige",
                          "Sant'Orsola Terme", "Sanzeno", "Sarnonico", "Scurelle", "Segonzano", "Sella Giudicarie",
                          "Sfruz", "Soraga di Fassa", "Sover", "Spiazzo", "Spormaggiore", "Sporminore", "Stenico",
                          "Storo", "Strembo", "Telve", "Telve di Sopra", "Tenna", "Tenno", "Terragnolo",
                          "Terre d'Adige", "Terzolas", "Tesero", "Tione di Trento", "Ton", "Torcegno", "Trambileno",
                          "Tre Ville", "Valdaone", "Valfloriana", "Vallarsa", "Vallelaghi", "Vermiglio",
                          "Vignola-Falesina", "Villa Lagarina", "Ville d'Anaunia", "Ville di Fiemme", "Volano",
                          "Ziano di Fiemme"],
        },
        "alias": {"trento (tn)": "Trento"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "ts": {
        "cartella": "trieste", "nome": "Trieste", "minimo": 5,
        "dice": "", "arte": "trieste", "tm": "Trieste", "movieplayer": "trieste", "mymovies": "trieste",
        "zone": {
            "Trieste": ["Trieste"],
            "Provincia": ["Duino Aurisina", "Monrupino", "Muggia", "San Dorligo della Valle", "Sgonico"],
        },
        "alias": {"trieste (ts)": "Trieste"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "va": {
        "cartella": "varese", "nome": "Varese", "minimo": 5,
        "dice": "", "arte": "varese", "tm": "Varese", "movieplayer": "varese", "mymovies": "varese",
        "zone": {
            "Varese": ["Varese"],
            "Provincia": ["Agra", "Albizzate", "Angera", "Arcisate", "Arsago Seprio", "Azzate", "Azzio", "Barasso",
                          "Bardello con Malgesso e Bregano", "Bedero Valcuvia", "Besano", "Besnate", "Besozzo",
                          "Biandronno", "Bisuschio", "Bodio Lomnago", "Brebbia", "Brenta", "Brezzo di Bedero",
                          "Brinzio", "Brissago-Valtravaglia", "Brunello", "Brusimpiano", "Buguggiate",
                          "Busto Arsizio", "Cadegliano-Viconago", "Cadrezzate con Osmate", "Cairate", "Cantello",
                          "Caravate", "Cardano al Campo", "Carnago", "Caronno Pertusella", "Caronno Varesino",
                          "Casale Litta", "Casalzuigno", "Casciago", "Casorate Sempione", "Cassano Magnago",
                          "Cassano Valcuvia", "Castellanza", "Castello Cabiaglio", "Castelseprio", "Castelveccana",
                          "Castiglione Olona", "Castronno", "Cavaria con Premezzo", "Cazzago Brabbia", "Cislago",
                          "Cittiglio", "Clivio", "Cocquio-Trevisago", "Comabbio", "Comerio", "Cremenaga",
                          "Crosio della Valle", "Cuasso al Monte", "Cugliate-Fabiasco", "Cunardo",
                          "Curiglia con Monteviasco", "Cuveglio", "Cuvio", "Daverio", "Dumenza", "Duno",
                          "Fagnano Olona", "Ferno", "Ferrera di Varese", "Gallarate", "Galliate Lombardo",
                          "Gavirate", "Gazzada Schianno", "Gemonio", "Gerenzano", "Germignaga", "Golasecca",
                          "Gorla Maggiore", "Gorla Minore", "Gornate Olona", "Grantola", "Inarzo", "Induno Olona",
                          "Ispra", "Jerago con Orago", "Lavena Ponte Tresa", "Laveno-Mombello", "Leggiuno",
                          "Lonate Ceppino", "Lonate Pozzolo", "Lozza", "Luino", "Luvinate",
                          "Maccagno con Pino e Veddasca", "Malnate", "Marchirolo", "Marnate", "Marzio",
                          "Masciago Primo", "Mercallo", "Mesenzana", "Montegrino Valtravaglia", "Monvalle",
                          "Morazzone", "Mornago", "Oggiona con Santo Stefano", "Olgiate Olona", "Origgio", "Orino",
                          "Porto Ceresio", "Porto Valtravaglia", "Rancio Valcuvia", "Ranco", "Saltrio", "Samarate",
                          "Sangiano", "Saronno", "Sesto Calende", "Solbiate Arno", "Solbiate Olona",
                          "Somma Lombardo", "Sumirago", "Taino", "Ternate", "Tradate", "Travedona-Monate",
                          "Tronzano Lago Maggiore", "Uboldo", "Valganna", "Varano Borghi", "Vedano Olona",
                          "Venegono Inferiore", "Venegono Superiore", "Vergiate", "Viggiù", "Vizzola Ticino"],
        },
        "alias": {"varese (va)": "Varese"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "pi": {
        "cartella": "pisa", "nome": "Pisa", "minimo": 5,
        "dice": "", "arte": "pisa", "tm": "Pisa", "movieplayer": "pisa", "mymovies": "pisa",
        "zone": {
            "Pisa": ["Pisa"],
            "Provincia": ["Bientina", "Buti", "Calci", "Calcinaia", "Capannoli", "Casale Marittimo",
                          "Casciana Terme Lari", "Cascina", "Castelfranco di Sotto", "Castellina Marittima",
                          "Castelnuovo di Val di Cecina", "Chianni", "Crespina Lorenzana", "Fauglia", "Guardistallo",
                          "Lajatico", "Montecatini Val di Cecina", "Montescudaio", "Monteverdi Marittimo",
                          "Montopoli in Val d'Arno", "Orciano Pisano", "Palaia", "Peccioli", "Pomarance", "Ponsacco",
                          "Pontedera", "Riparbella", "San Giuliano Terme", "San Miniato", "Santa Croce sull'Arno",
                          "Santa Luce", "Santa Maria a Monte", "Terricciola", "Vecchiano", "Vicopisano", "Volterra"],
        },
        "alias": {"pisa (pi)": "Pisa"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "li": {
        "cartella": "livorno", "nome": "Livorno", "minimo": 5,
        "dice": "", "arte": "livorno", "tm": "Livorno", "movieplayer": "livorno", "mymovies": "livorno",
        "zone": {
            "Livorno": ["Livorno"],
            "Provincia": ["Bibbona", "Campiglia Marittima", "Campo nell'Elba", "Capoliveri", "Capraia Isola",
                          "Castagneto Carducci", "Cecina", "Collesalvetti", "Marciana", "Marciana Marina",
                          "Piombino", "Porto Azzurro", "Portoferraio", "Rio", "Rosignano Marittimo", "San Vincenzo",
                          "Sassetta", "Suvereto"],
        },
        "alias": {"livorno (li)": "Livorno"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "si": {
        "cartella": "siena", "nome": "Siena", "minimo": 5,
        "dice": "", "arte": "siena", "tm": "Siena", "movieplayer": "siena", "mymovies": "siena",
        "zone": {
            "Siena": ["Siena"],
            "Provincia": ["Abbadia San Salvatore", "Asciano", "Buonconvento", "Casole d'Elsa",
                          "Castellina in Chianti", "Castelnuovo Berardenga", "Castiglione d'Orcia", "Cetona",
                          "Chianciano Terme", "Chiusdino", "Chiusi", "Colle di Val d'Elsa", "Gaiole in Chianti",
                          "Montalcino", "Montepulciano", "Monteriggioni", "Monteroni d'Arbia", "Monticiano", "Murlo",
                          "Piancastagnaio", "Pienza", "Poggibonsi", "Radda in Chianti", "Radicofani", "Radicondoli",
                          "Rapolano Terme", "San Casciano dei Bagni", "San Gimignano", "San Quirico d'Orcia",
                          "Sarteano", "Sinalunga", "Sovicille", "Torrita di Siena", "Trequanda"],
        },
        "alias": {"siena (si)": "Siena", "colle val d'elsa": "Colle di Val d'Elsa", "colle val d’elsa": "Colle di Val d'Elsa"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-09: perimetro dal censimento (OpenStreetMap)
    "ar": {
        "cartella": "arezzo", "nome": "Arezzo", "minimo": 5,
        "dice": "", "arte": "arezzo", "tm": "Arezzo", "movieplayer": "arezzo", "mymovies": "arezzo",
        "zone": {
            "Arezzo": ["Arezzo"],
            "Provincia": ["Anghiari", "Badia Tedalda", "Bibbiena", "Bucine", "Capolona", "Caprese Michelangelo",
                          "Castel Focognano", "Castel San Niccolò", "Castelfranco Piandiscò", "Castiglion Fibocchi",
                          "Castiglion Fiorentino", "Cavriglia", "Chitignano", "Chiusi della Verna",
                          "Civitella in Val di Chiana", "Cortona", "Foiano della Chiana",
                          "Laterina Pergine Valdarno", "Loro Ciuffenna", "Lucignano", "Marciano della Chiana",
                          "Monte San Savino", "Montemignaio", "Monterchi", "Montevarchi", "Ortignano Raggiolo",
                          "Pieve Santo Stefano", "Poppi", "Pratovecchio Stia", "San Giovanni Valdarno",
                          "Sansepolcro", "Sestino", "Subbiano", "Talla", "Terranuova Bracciolini"],
        },
        "alias": {"arezzo (ar)": "Arezzo"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "ss": {
        "cartella": "sassari", "nome": "Sassari", "minimo": 5,
        "dice": "", "arte": "sassari", "tm": "Sassari", "movieplayer": "sassari", "mymovies": "sassari",
        "zone": {
            "Sassari": ["Sassari"],
            "Provincia": ["Aggius", "Aglientu", "Alà dei Sardi", "Alghero", "Anela", "Ardara", "Arzachena", "Badesi",
                          "Banari", "Benetutti", "Berchidda", "Bessude", "Bonnanaro", "Bono", "Bonorva",
                          "Bortigiadas", "Borutta", "Bottidda", "Buddusò", "Budoni", "Bultei", "Bulzi", "Burgos",
                          "Calangianus", "Cargeghe", "Castelsardo", "Cheremule", "Chiaramonti", "Codrongianos",
                          "Cossoine", "Erula", "Esporlatu", "Florinas", "Giave", "Golfo Aranci", "Illorai",
                          "Ittireddu", "Ittiri", "La Maddalena", "Laerru", "Loiri Porto San Paolo", "Luogosanto",
                          "Luras", "Mara", "Martis", "Monteleone Rocca Doria", "Monti", "Mores", "Muros",
                          "Nughedu San Nicolò", "Nule", "Nulvi", "Olbia", "Olmedo", "Oschiri", "Osilo", "Ossi",
                          "Ozieri", "Padria", "Padru", "Palau", "Pattada", "Perfugas", "Ploaghe", "Porto Torres",
                          "Pozzomaggiore", "Putifigari", "Romana", "San Teodoro", "Sant'Antonio di Gallura",
                          "Santa Maria Coghinas", "Santa Teresa Gallura", "Sedini", "Semestene", "Sennori", "Siligo",
                          "Sorso", "Stintino", "Telti", "Tempio Pausania", "Tergu", "Thiesi", "Tissi", "Torralba",
                          "Trinità d'Agultu e Vignola", "Tula", "Uri", "Usini", "Valledoria", "Viddalba",
                          "Villanova Monteleone"],
        },
        "alias": {"sassari (ss)": "Sassari"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "br": {
        "cartella": "brindisi", "nome": "Brindisi", "minimo": 5,
        "dice": "", "arte": "brindisi", "tm": "Brindisi", "movieplayer": "brindisi", "mymovies": "brindisi",
        "zone": {
            "Brindisi": ["Brindisi"],
            "Provincia": ["Carovigno", "Ceglie Messapica", "Cellino San Marco", "Cisternino", "Erchie", "Fasano",
                          "Francavilla Fontana", "Latiano", "Mesagne", "Oria", "Ostuni", "San Donaci",
                          "San Michele Salentino", "San Pancrazio Salentino", "San Pietro Vernotico",
                          "San Vito dei Normanni", "Torchiarolo", "Torre Santa Susanna", "Villa Castelli"],
        },
        "alias": {"brindisi (br)": "Brindisi"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "pg": {
        "cartella": "perugia", "nome": "Perugia", "minimo": 5,
        "dice": "", "arte": "perugia", "tm": "Perugia", "movieplayer": "perugia", "mymovies": "perugia",
        "zone": {
            "Perugia": ["Perugia"],
            "Provincia": ["Assisi", "Bastia Umbra", "Bettona", "Bevagna", "Campello sul Clitunno", "Cannara",
                          "Cascia", "Castel Ritaldi", "Castiglione del Lago", "Cerreto di Spoleto", "Citerna",
                          "Città della Pieve", "Città di Castello", "Collazzone", "Corciano", "Costacciaro",
                          "Deruta", "Foligno", "Fossato di Vico", "Fratta Todina", "Giano dell'Umbria",
                          "Gualdo Cattaneo", "Gualdo Tadino", "Gubbio", "Lisciano Niccone", "Magione", "Marsciano",
                          "Massa Martana", "Monte Castello di Vibio", "Monte Santa Maria Tiberina", "Montefalco",
                          "Monteleone di Spoleto", "Montone", "Nocera Umbra", "Norcia", "Paciano", "Panicale",
                          "Passignano sul Trasimeno", "Piegaro", "Pietralunga", "Poggiodomo", "Preci",
                          "San Giustino", "Sant'Anatolia di Narco", "Scheggia e Pascelupo", "Scheggino", "Sellano",
                          "Sigillo", "Spello", "Spoleto", "Todi", "Torgiano", "Trevi", "Tuoro sul Trasimeno",
                          "Umbertide", "Valfabbrica", "Vallo di Nera", "Valtopina"],
        },
        "alias": {"perugia (pg)": "Perugia"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "co": {
        "cartella": "como", "nome": "Como", "minimo": 5,
        "dice": "", "arte": "como", "tm": "Como", "movieplayer": "como", "mymovies": "como",
        "zone": {
            "Como": ["Como"],
            "Provincia": ["Albavilla", "Albese con Cassano", "Albiolo", "Alserio", "Alta Valle Intelvi",
                          "Alzate Brianza", "Anzano del Parco", "Appiano Gentile", "Argegno", "Arosio", "Asso",
                          "Barni", "Bellagio", "Bene Lario", "Beregazzo con Figliaro", "Binago", "Bizzarone",
                          "Blessagno", "Blevio", "Bregnano", "Brenna", "Brienno", "Brunate", "Bulgarograsso",
                          "Cabiate", "Cadorago", "Caglio", "Campione d'Italia", "Cantù", "Canzo",
                          "Capiago Intimiano", "Carate Urio", "Carbonate", "Carimate", "Carlazzo", "Carugo",
                          "Caslino d'Erba", "Casnate con Bernate", "Cassina Rizzardi", "Castelmarte",
                          "Castelnuovo Bozzente", "Cavargna", "Centro Valle Intelvi", "Cerano d'Intelvi",
                          "Cermenate", "Cernobbio", "Cirimido", "Claino con Osteno", "Colonno", "Colverde",
                          "Corrido", "Cremia", "Cucciago", "Cusino", "Dizzasco", "Domaso", "Dongo", "Dosso del Liro",
                          "Erba", "Eupilio", "Faggeto Lario", "Faloppio", "Fenegrò", "Figino Serenza",
                          "Fino Mornasco", "Garzeno", "Gera Lario", "Grandate", "Grandola ed Uniti",
                          "Gravedona ed Uniti", "Griante", "Guanzate", "Inverigo", "Laglio", "Laino", "Lambrugo",
                          "Lasnigo", "Lezzeno", "Limido Comasco", "Lipomo", "Livo", "Locate Varesino", "Lomazzo",
                          "Longone al Segrino", "Luisago", "Lurago d'Erba", "Lurago Marinone", "Lurate Caccivio",
                          "Magreglio", "Mariano Comense", "Maslianico", "Menaggio", "Merone", "Moltrasio",
                          "Monguzzo", "Montano Lucino", "Montemezzo", "Montorfano", "Mozzate", "Musso", "Nesso",
                          "Novedrate", "Olgiate Comasco", "Oltrona di San Mamette", "Orsenigo", "Peglio",
                          "Pianello del Lario", "Pigra", "Plesio", "Pognana Lario", "Ponna", "Ponte Lambro",
                          "Porlezza", "Proserpio", "Pusiano", "Rezzago", "Rodero", "Rovellasca", "Rovello Porro",
                          "Sala Comacina", "San Bartolomeo Val Cavargna", "San Fermo della Battaglia",
                          "San Nazzaro Val Cavargna", "San Siro", "Schignano", "Senna Comasco", "Solbiate con Cagno",
                          "Sorico", "Sormano", "Stazzona", "Tavernerio", "Torno", "Tremezzina", "Trezzone", "Turate",
                          "Uggiate con Ronago", "Val Rezzo", "Valbrona", "Valmorea", "Valsolda", "Veleso", "Veniano",
                          "Vercana", "Vertemate con Minoprio", "Villa Guardia", "Zelbio"],
        },
        "alias": {"como (co)": "Como"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "im": {
        "cartella": "imperia", "nome": "Imperia", "minimo": 5,
        "dice": "", "arte": "imperia", "tm": "Imperia", "movieplayer": "imperia", "mymovies": "imperia",
        "zone": {
            "Imperia": ["Imperia"],
            "Provincia": ["Airole", "Apricale", "Aquila d'Arroscia", "Armo", "Aurigo", "Badalucco", "Bajardo",
                          "Bordighera", "Borghetto d'Arroscia", "Borgomaro", "Camporosso", "Caravonica",
                          "Castel Vittorio", "Castellaro", "Ceriana", "Cervo", "Cesio", "Chiusanico",
                          "Chiusavecchia", "Cipressa", "Civezza", "Cosio d'Arroscia", "Costarainera",
                          "Diano Arentino", "Diano Castello", "Diano Marina", "Diano San Pietro", "Dolceacqua",
                          "Dolcedo", "Isolabona", "Lucinasco", "Mendatica", "Molini di Triora", "Montalto Carpasio",
                          "Montegrosso Pian Latte", "Olivetta San Michele", "Ospedaletti", "Perinaldo",
                          "Pietrabruna", "Pieve di Teco", "Pigna", "Pompeiana", "Pontedassio", "Pornassio", "Prelà",
                          "Ranzo", "Rezzo", "Riva Ligure", "Rocchetta Nervina", "San Bartolomeo al Mare",
                          "San Biagio della Cima", "San Lorenzo al Mare", "Sanremo", "Santo Stefano al Mare",
                          "Seborga", "Soldano", "Taggia", "Terzorio", "Triora", "Vallebona", "Vallecrosia", "Vasia",
                          "Ventimiglia", "Vessalico", "Villa Faraldi"],
        },
        "alias": {"imperia (im)": "Imperia"},
    },
    # preparata con scripts/nuova_provincia.py il 2026-12-10: perimetro dal censimento (OpenStreetMap)
    "mt": {
        "cartella": "matera", "nome": "Matera", "minimo": 5,
        "dice": "", "arte": "matera", "tm": "Matera", "movieplayer": "matera", "mymovies": "matera",
        "zone": {
            "Matera": ["Matera"],
            "Provincia": ["Accettura", "Aliano", "Bernalda", "Calciano", "Cirigliano", "Colobraro", "Craco",
                          "Ferrandina", "Garaguso", "Gorgoglione", "Grassano", "Grottole", "Irsina", "Miglionico",
                          "Montalbano Jonico", "Montescaglioso", "Nova Siri", "Oliveto Lucano", "Pisticci",
                          "Policoro", "Pomarico", "Rotondella", "Salandra", "San Giorgio Lucano", "San Mauro Forte",
                          "Scanzano Jonico", "Stigliano", "Tricarico", "Tursi", "Valsinni"],
        },
        "alias": {"matera (mt)": "Matera"},
    },
}


def comuni(k):
    return [c for cs in CITTA[k]["zone"].values() for c in cs]


# 28/11/2026: tutte le città in un posto solo, così una città nuova si aggiunge qui e gli script la trovano da soli.
# sigla -> (nome, cartella; "" per Bologna). Le città preparate ma spente stanno qui; quelle visibili sono in dati/citta_attive.json.
TUTTE = {"bo": ("Bologna", ""), "mi": ("Milano", "milano"),
         **{k: (v["nome"], v["cartella"]) for k, v in CITTA.items()}}


def attive(rad=None):
    """Le città accese: dati/citta_attive.json (3/12/2026; prima CITTA_ATTIVE nella guida di prima, che non c'è più).
    rad: la cartella del repository (predefinita: questa). Se il file non si legge, Bologna e Milano."""
    import json
    import os
    if rad and rad.endswith((".html", ".json")):   # vecchie chiamate con il percorso di un file: si usa la sua cartella
        rad = os.path.dirname(rad) or "."
    rad = rad or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    try:
        return list(json.load(open(os.path.join(rad, "dati", "citta_attive.json"), encoding="utf-8"))["attive"])
    except (OSError, ValueError, KeyError):
        return ["bo", "mi"]


def file_di(k, nome):
    """Percorso di un file di dati della città k (es. file_di("fe", "eventi.js") -> "ferrara/eventi.js")."""
    c = TUTTE[k][1]
    return f"{c}/{nome}" if c else nome


# 6/12/2026: la regione di ogni provincia italiana (sigla), per il foglio delle città raggruppato per regione: una provincia
# nuova la trova qui senza scriverla a mano.
REGIONE_SIGLA = {
    **dict.fromkeys("bo fe fc mo pr pc ra re rn".split(), "Emilia-Romagna"),
    **dict.fromkeys("mi bg bs co cr lc lo mn mb pv so va".split(), "Lombardia"),
    **dict.fromkeys("fi ar gr li lu ms pi pt po si".split(), "Toscana"),
    **dict.fromkeys("to al at bi cn no vb vc".split(), "Piemonte"),
    **dict.fromkeys("ve bl pd ro tv vr vi".split(), "Veneto"),
    **dict.fromkeys("go pn ts ud".split(), "Friuli-Venezia Giulia"),
    **dict.fromkeys("bz tn".split(), "Trentino-Alto Adige"),
    "ao": "Valle d'Aosta",
    **dict.fromkeys("ge im sp sv".split(), "Liguria"),
    **dict.fromkeys("an ap fm mc pu".split(), "Marche"),
    **dict.fromkeys("pg tr".split(), "Umbria"),
    **dict.fromkeys("rm fr lt ri vt".split(), "Lazio"),
    **dict.fromkeys("aq ch pe te".split(), "Abruzzo"),
    **dict.fromkeys("cb is".split(), "Molise"),
    **dict.fromkeys("na av bn ce sa".split(), "Campania"),
    **dict.fromkeys("ba bt br fg le ta".split(), "Puglia"),
    **dict.fromkeys("pz mt".split(), "Basilicata"),
    **dict.fromkeys("cz cs kr rc vv".split(), "Calabria"),
    **dict.fromkeys("pa ag cl ct en me rg sr tp".split(), "Sicilia"),
    **dict.fromkeys("ca nu or ss su".split(), "Sardegna"),
}


def regione(k):
    """La regione della provincia k (sigla), o "" se sconosciuta."""
    return REGIONE_SIGLA.get(k, "")
