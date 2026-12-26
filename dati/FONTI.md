# Registro delle fonti di Events

Lo scrive da solo `python3 scripts/fonti.py --md` dopo ogni lettura automatica (lunedì e giovedì): non si corregge a mano. Si cambiano `dati/locali_sito.json` (letture automatiche), `dati/stagioni_lette.txt` (stagioni lette in chat, da rifare a ottobre) e `dati/fonti.json` (pagine sorvegliate).

Stati: 🟢 dà spettacoli · 🟡 letta, 0 spettacoli · ⚪ in pausa · 🔴 errore · 🔵 nuova · ⛔ ferma · ✍️ letta in chat · 🔴 da rileggere. In pausa = 0 spettacoli per tre giri di fila: si rilegge da sola nella prima settimana del mese.

| Regione | Province | Fonti | Danno spettacoli | Lette in chat | Vuote | In pausa | Errori o da rileggere | Ferme |
|---|---|---|---|---|---|---|---|---|
| [Abruzzo](registro/abruzzo.md) | 4 | 70 | 16 | 11 | 5 | 38 | 0 | 0 |
| [Basilicata](registro/basilicata.md) | 2 | 26 | 13 | 1 | 3 | 9 | 0 | 0 |
| [Calabria](registro/calabria.md) | 5 | 78 | 21 | 13 | 5 | 39 | 0 | 0 |
| [Campania](registro/campania.md) | 5 | 117 | 44 | 33 | 5 | 35 | 0 | 0 |
| [Emilia-Romagna](registro/emilia-romagna.md) | 9 | 185 | 102 | 1 | 17 | 60 | 0 | 5 |
| [Friuli-Venezia Giulia](registro/friuli-venezia-giulia.md) | 4 | 69 | 33 | 0 | 5 | 29 | 0 | 2 |
| [Lazio](registro/lazio.md) | 5 | 121 | 59 | 5 | 9 | 47 | 0 | 1 |
| [Liguria](registro/liguria.md) | 4 | 76 | 30 | 8 | 4 | 33 | 0 | 1 |
| [Lombardia](registro/lombardia.md) | 12 | 307 | 144 | 7 | 28 | 125 | 0 | 3 |
| [Marche](registro/marche.md) | 5 | 85 | 37 | 1 | 5 | 41 | 0 | 1 |
| [Molise](registro/molise.md) | 2 | 26 | 4 | 3 | 2 | 17 | 0 | 0 |
| [Piemonte](registro/piemonte.md) | 8 | 159 | 77 | 17 | 10 | 54 | 1 | 0 |
| [Puglia](registro/puglia.md) | 6 | 105 | 69 | 1 | 7 | 26 | 0 | 2 |
| [Sardegna](registro/sardegna.md) | 5 | 73 | 27 | 0 | 6 | 40 | 0 | 0 |
| [Sicilia](registro/sicilia.md) | 9 | 164 | 58 | 24 | 7 | 72 | 0 | 3 |
| [Toscana](registro/toscana.md) | 10 | 204 | 76 | 31 | 12 | 81 | 0 | 4 |
| [Trentino-Alto Adige](registro/trentino-alto-adige.md) | 2 | 42 | 17 | 0 | 5 | 19 | 0 | 1 |
| [Umbria](registro/umbria.md) | 2 | 33 | 15 | 1 | 3 | 14 | 0 | 0 |
| [Valle d'Aosta](registro/valle-d-aosta.md) | 1 | 13 | 5 | 0 | 1 | 7 | 0 | 0 |
| [Veneto](registro/veneto.md) | 7 | 144 | 70 | 3 | 8 | 62 | 0 | 1 |
| **Italia** | 107 | 2097 | 917 | 160 | 147 | 848 | 1 | 24 |

## Da guardare

- 🔴 errore · Biella: [Cineteatro Erios](https://comune.vigliano.bi.it/it-it/appuntamenti) errore: 'list' object has no attribute '

## Teatri e luoghi muti (235)

Il sito si legge ma non dà date: indirizzo da cambiare, stagione non uscita o luogo senza spettacoli. Si riesplorano con `scripts/esplora_teatri.py`.

- Ancona, Fabriano: [Teatro San Giovanni Bosco](https://www.teatrosangiovannibosco.it/category/spettacoli/spettacoli-interni/stagione-di-prosa/)
- Ancona, Maiolati Spontini: [Teatro Gaspare Spontini](https://www.museospontini.it/eventi/mostre-ed-eventi-passati/)
- Ancona, Montemarciano: [Teatro Vittorio Alfieri](http://www.montemarcianoturismo.it/category/news/eventi/)
- Ancona, Sassoferrato: [Teatro del Sentino](https://www.sassoferratoturismo.it/events/?ical=1)
- Bari, Bari: [Palazzo Starita](https://www.palazzostarita.it/concerti-al-tramonto/)
- Bari, Bari: [Teatro Margherita](https://www.spaziomurat.it/)
- Bari, Castellana Grotte: [Tenuta Barberio](https://www.tenutabarberio.com)
- Barletta-Andria-Trani, Bisceglie: [Villa Ciardi](https://villaciardi.it/eventi/)
- Belluno, Setteville: [Centro culturale Bice Lazzari](https://centroculturalequero.it/evento/concerto-di-natale/)
- Bergamo, —: [Il Socco e la Maschera – prossime date](https://www.ilsoccoelamaschera.it/prossime-date/)
- Bergamo, Bergamo: [gres art 671](https://gresart671.org/2026/12/26/pinocchio-di-qua-e-di-la-teatro-allimprovviso/)
- Bergamo, Curno: [Dance Project School](https://www.danceprojectschool.it/eventi/)
- Bologna, —: [Accademia Filarmonica](https://www.accademiafilarmonica.it)
- Bologna, Bologna: [Camere D'Aria](https://cameredaria.net/calendario/?ical=1)
- Bologna, Bologna: [Dispositivo Arti Sperimentali](https://www.dasbologna.org/eventi/)
- Bologna, Bologna: [Scuola di teatro Alessandra Galante Garrone](https://www.scuoladiteatrodibologna.it/eventi/)
- Bologna, Bologna: [Teatro Dehon](https://www.teatrodehon.it/)
- Bologna, Sant'Agata Bolognese: [Teatro Comunale Ferdinando Bibiena](https://teatrobibiena.it/programmazione/)
- Bologna, Valsamoggia: [Teatro delle Ariette](https://www.teatrodelleariette.it/index.asp)
- Bolzano, Fiè allo Sciliar: [Stanglerhof](https://www.stanglerhof.bz.it/de/events)
- Brescia, Brescia: [Brixia Forum](https://brixiaforum.it/calendario/)
- Brescia, Brescia: [Teatro Sociale](https://teatrogrande.it/it)
- Brescia, Montirone: [Teatro Sicomoro](https://teatrosicomoro.it/events/?ical=1)
- Brescia, Provaglio d'Iseo: [Teatro di Psicodramma](http://www.psicosociodramma.it/teatro/)
- Brindisi, Brindisi: [0831](https://www.0831space.com/eventi-in-arrivo/)
- Cagliari, Cagliari: [Teatro Lirico di Cagliari](https://www.liricocagliari.it/archivio-stagioni/)
- Caserta, Capodrise: [Teatro Distinto](https://www.teatrodistinto.com/)
- Catania, Catania: [Mercati Generali](https://www.mercatigenerali.org/past-events/)
- Catania, Catania: [Piccolo Teatro della Città](http://piccoloteatrogiannisalvo.it/spettacoli/)
- Catanzaro, Catanzaro: [Cinema Teatro Comunale](https://www.ilcomunalecz.it/eventi/?ical=1)
- Chieti, Chieti: [New Gilda](https://www.newgilda.it/)
- Chieti, Tornareccio: [Invizin](https://invizin.it/calendar/)
- Como, Como: [Joshua Blues Club](https://www.joshuabc.it/)
- Como, Como: [Teatro Sociale di Como](https://teatrosocialecomo.it/)
- Cosenza, Cosenza: [Teatro Alfonso Rendano](https://www.teatrorendanocosenza.it/biglietteria-teatro-rendano/)
- Cremona, Bagnolo Cremasco: [Magika Disco Club](https://www.magikadisco.com/events/?ical=1)
- Cremona, Crema: [Teatro San Domenico](https://teatrosandomenico.com/concerto-di-capodanno-con-lorchestra-filarmonica-italiana-29-dicembre-ore-2100/)
- Cuneo, Bra: [Teatro Politeama Boglione](https://www.turismoinbra.it/eventi)
- Cuneo, Caraglio: [Filatoio di Caraglio](https://www.filatoiocaraglio.it/calendario/)
- Fermo, Montegranaro: [Villa Bianca](https://ristorantevillabianca.it/)
- Fermo, Porto Sant'Elpidio: [Mormora Bay](https://www.mormorabay.it/events/?ical=1)
- Ferrara, Argenta: [Teatro dei Fluttuanti](https://www.teatrodeifluttuanti.com/events/?ical=1)
- Ferrara, Ferrara: [Jazz Club Ferrara](https://www.jazzclubferrara.com)
- Ferrara, Ferrara: [Teatro Nuovo](https://www.teatronuovoferrara.com)
- Ferrara, Ferrara: [Ferrara Musica](https://ferraramusica.it/calendario/)
- Ferrara, Ferrara: [Laboratorio Aperto di Ferrara (ex Teatro Verdi)](https://laboratorioapertoferrara.it/events/?ical=1)
- Ferrara, Ferrara: [Teatro Comunale di Ferrara – calendario](https://www.teatrocomunaleferrara.it/)
- Firenze, —: [Politeama e Teatro del Popolo – stagione della Valdelsa](https://valdelsacinema.it/stagione-teatrale)
- Firenze, Bagno a Ripoli: [Nuovo Teatro Comunale](https://www.archetipoac.it/cartellone/)
- Firenze, Castelfiorentino: [Teatro C'art](https://teatrocart.com/)
- Firenze, Firenze: [Auditorium FLOG](webcal://www.flog.it/?post_type=tribe_events&#038;ical=1&#038;eventDisplay=list)
- Firenze, Firenze: [Teatro Cartiere Carrara](https://www.teatrocartierecarrara.it/eventi/)
- Firenze, Firenze: [Teatro Niccolini](https://www.teatroniccolini.com/)
- Firenze, Firenze: [Teatro dell'Affratellamento](https://www.affratellamento.it/category/eventi/)
- Genova, Genova: [Teatro della Tosse](https://teatrodellatosse.it/news/anticipazioni-spettacoli-gennaio-maggio.htm)
- Genova, Genova: [museo del convento di Santa Maria di Castello](https://www.santamariadicastello.it/eventi/?ical=1)
- Genova, Genova: [Teatro Akropolis](https://www.teatroakropolis.com)
- Genova, Genova: [Teatro dell'Ortica](https://www.teatrortica.it/stagione-bambini-26-27/)
- Gorizia, —: [Associazione Teatrale Friulana – calendario](https://associazioneteatralefriulana.com/calendario/)
- Imperia, Imperia: [Ridotto Teatro Cavour](https://www.teatrocavour.it/)
- Imperia, Sanremo: [Club Tenco](https://www.clubtenco.it/agenda/?ical=1)
- L'Aquila, San Demetrio ne' Vestini: [Spazio Nobelperlapace](https://www.artiespettacolo.org/chi-siamo/)
- La Spezia, Sarzana: [Fondazione Devlata](https://www.fondazionedevlata.eu/it/)
- Latina, Latina: [Teatro Amilcare Ponchielli](https://www.icvoltalatina.edu.it/evento/)
- Lecce, Cavallino: [Cave del Duca](https://cavedelduca.it/events/?ical=1)
- Lecce, Lecce: [Cantieri Teatrali Koreja](https://www.teatrokoreja.it/)
- Lecce, Lecce: [Teatro Politeama Greco](https://www.politeamagreco.it/)
- Lecce, Lequile: [Tenuta Caradonna](https://www.produzione.online/tenutacaradonna/eventi.html)
- Lecce, Santa Cesarea Terme: [Malè Costa del Sud](https://malediscoteca.it/)
- Lecco, Lecco: [Teatro della Società](https://teatrosocietalecco.it/)
- Lucca, —: [Teatro di San Girolamo](https://www.teatrodelgigliogiacomopuccini.it/it/cartellone/stagione/2023-2024/)
- Lucca, Forte dei Marmi: [Villa Bertelli](https://www.villabertelli.it/)
- Mantova, —: [Il Socco e la Maschera – prossime date](https://www.ilsoccoelamaschera.it/prossime-date/)
- Mantova, —: [Teatro Telaio – calendario](https://www.teatrotelaio.it/calendario/)
- Mantova, Mantova: [Vanità Club](https://rivieradisco.it/tickets/vanita-club/)
- Mantova, Mantova: [Teatro Sociale](https://www.teatrosocialemantova.it/it-it/spettacoli.aspx)
- Mantova, Poggio Rusco: [Priscilla Club](https://rivieradisco.it/tickets/priscilla-club-disco/)
- Massa-Carrara, —: [Teatro Ferdinando Quartieri](https://teatroquartieribagnone.wordpress.com/archivio/stagione-teatrale-2013-2014/)
- Matera, Matera: [Conservatorio Egidio Romualdo Duni](https://www.conservatoriomatera.it/)
- Milano, —: [Teatro Out Off](https://www.teatrooutoff.it)
- Milano, —: [BASE Milano](https://base.milano.it)
- Milano, —: [Teatro Telaio – calendario](https://www.teatrotelaio.it/calendario/)
- Milano, Assago: [Teatro Repower](https://www.teatrorepower.com)
- Milano, Bollate: [Teatro La Bolla](https://labollateatro.it/)
- Milano, Cusano Milanino: [La Cripta Club](https://www.criptaclub.com/events/?ical=1)
- Milano, Milano: [Casa Occupata Gorizia](https://puntello.org/tag/concerto)
- Milano, Milano: [Amnesia](https://amnesiamilano.com/)
- Milano, Milano: [Circolo Arci Biko](https://www.bikoclub.net/)
- Milano, Milano: [Volt Club](https://www.voltclub.it/)
- Milano, Milano: [Atelier Carlo Colla & Figli](https://marionettecolla.org/spettacolo/128/don-chisciotte/)
- Milano, Milano: [Auditorium San Fedele](https://www.sanfedele.net/sanfedele-calendario/)
- Milano, Milano: [Fabbrica dell'esperienza](https://www.fabbricaesperienza.it/)
- Milano, Milano: [Lab Arca](https://www.lab-arca.it/eventi)
- Milano, Milano: [Pacta Salone](https://www.pacta.org)
- Milano, Milano: [Palazzo Citterio - Grande Brera](https://palazzocitterio.org/stampa/rassegna-stampa/)
- Milano, Milano: [Salone Margherita](https://ambrosianeum.org)
- Milano, Milano: [Teatro Dal Verme](https://www.ipomeriggi.it/rassegna/stagione-2026-2027-prove-aperte-per-le-scuole/)
- Milano, Milano: [Teatro Nazionale](https://teatronazionale.it/rassegna-stampa/)
- Milano, Milano: [Teatro PIM OFF](http://www.pimoff.it/stagione-18)
- Milano, Milano: [Teatro San Babila](https://teatrosanbabilamilano.it/events/?ical=1)
- Milano, Milano: [Teatro del Vigentino](https://www.teatrodelvigentino.it/)
- Milano, Milano: [Teatro della Contraddizione](https://teatrodellacontraddizione.it/programma/archivio/)
- Milano, Milano: [Teatro della Memoria](https://teatrodellamemoria.it/events/?ical=1)
- Milano, Milano: [civico museo-studio Francesco Messina](https://www.piccoloteatro.org/it/calendar)
- Milano, Milano: [Zelig](https://www.areazelig.it/)
- Milano, Milano: [Extasià](https://extasiadiscotopless.com)
- Milano, Milano: [Pineta Milano](https://pinetamilano.com/events/capodanno-2027-moulin-rouge-2026-12-31/)
- Milano, Milano: [The Beach Milano](https://www.thebeachmilano.it/events)
- Milano, Milano: [Centro Ceco](https://milano.czechcentres.gov.cz/)
- Milano, Milano: [Ecomuseo della Vettabbia](https://www.mumi-ecomuseo.it/calendar/events/1)
- Milano, Milano: [Teatro Alta Luce](https://www.altaluceteatro.com/stagione/)
- Milano, Milano: [Teatro La Cucina](https://teatrolacucina.org/laboratori-teatro-milano/)
- Milano, Milano: [Teatro i](https://www.teatroi.org/stagioni/020-021/)
- Milano, San Donato Milanese: [Della Quattordicesima](https://teatrodellaquattordicesima.it/programma/)
- Milano, Segrate: [Palazzo del Ghiaccio](http://www.frigoriferimilanesi.it/it/eventi/)
- Milano, Sesto San Giovanni: [Teatro Officina](https://teatroofficina.it/eventi-spettacoli/il-comico/)
- Milano, Trezzo sull'Adda: [Le cave del ceppo](https://www.lecavedelceppo.it/it_it/eventi/)
- Milano, Trezzo sull'Adda: [Live Club](https://www.liveclub.it/tutti-gli-eventi/)
- Modena, Modena: [Museo della Società dell'Ottavo Reparto 1919](https://www.sandrone.net/evento)
- Modena, Sassuolo: [Teatro Carani](https://www.teatrocarani.it/)
- Monza e Brianza, —: [Il Socco e la Maschera – prossime date](https://www.ilsoccoelamaschera.it/prossime-date/)
- Monza e Brianza, Barlassina: [Teatro Antonio Belloni](https://www.teatrobelloni.it/)
- Monza e Brianza, Limbiate: [Teatro comunale di Limbiate](https://teatro.comune.limbiate.mb.it/stagione/)
- Monza e Brianza, Nova Milanese: [Teatro Binario Nova](https://www.teatrobinarionova.com/abbonatale-teatro-nova-milanese)
- Monza e Brianza, Seveso: [M'Ama Danza Arte Terapia](https://www.mamadanza.it/eventi/?ical=1)
- Napoli, Napoli: [Villa del Vecchio Pozzo](https://www.villadelvecchiopozzo.it/eventi/)
- Napoli, Napoli: [Terraza Flegrea](https://www.arenaflegrea.com/events/?ical=1)
- Napoli, Napoli: [Centro culturale «Domus Ars»](https://www.fondazioneilcantodivirgilio.it/spettacoli/stagione-2026)
- Napoli, Napoli: [Cinema Galleria Toledo](https://www.galleriatoledo.it/pages/biglietteria)
- Napoli, Napoli: [Teatro Troisi](https://www.teatrotroisinapoli.it/spettacoli/)
- Napoli, San Giorgio a Cremano: [Centro Teatro Spazio](https://www.centroteatrospazio.it/events/?ical=1)
- Napoli, Sorrento: [Teatro Tasso](https://www.teatrotassosorrento.it/spettacoli-2025-2026/)
- Nuoro, Nuoro: [Bocheteatro](https://www.bocheteatro.com/spettacoli/)
- Padova, —: [Teatro Da Ponte – in tour](https://teatrolorenzodaponte.it/in-tour-2/)
- Padova, Abano Terme: [CRC – Anima & Musica](https://www.animaemusica.com/events/?ical=1)
- Padova, Padova: [Centro Culturale Altinate/San Gaetano](https://www.taleateatro.eu/spettacoli/)
- Padova, Padova: [Hall Padova](https://www.hallpadova.it/eventi/)
- Padova, Padova: [Istituto di Cultura Italo Tedesco](https://www.icit.it/archivio/)
- Palermo, Cefalù: [Teatro dei pupi di Angelo Sicilia](https://fondazionemandralisca.it/rassegna-stampa/)
- Palermo, Palermo: [Circ'Opificio](https://www.circopificio.it/rassegna-stampa/)
- Palermo, Palermo: [Teatro AppArte](https://www.teatroapparte.com)
- Parma, Parma: [Corale G. Verdi](https://www.coraleverdiparma.it/it/)
- Perugia, Perugia: [Teatro Morlacchi](https://www.teatrostabile.umbria.it/)
- Pesaro e Urbino, Gabicce Mare: [Baia Imperiale](https://baiaimperiale.net/)
- Pescara, Cepagatti: [Il Dollaro](https://discotecaildollaro.it/eventi/)
- Pescara, Pescara: [Spazio Matta](https://www.spaziomatta.it/matta-in-scena-2023/)
- Pisa, Pisa: [Borderline Club](https://www.borderlineclubpisa.it/programma_del_mese.php)
- Pisa, San Miniato: [Teatro di Quaranthana](https://www.teatrinodeifondi.it/)
- Pistoia, Montecatini Terme: [Teatro Verdi](http://www.teatroverdimontecatini.it/programma.aspx)
- Pistoia, Pescia: [Fondazione nazionale "Carlo Collodi"](https://www.pomaliberatutti.it)
- Pordenone, Chions: [Multi-Purpose P. A. S. (The old barn)](https://artaiafvg.wordpress.com/)
- Potenza, Potenza: [Cineteatro Don Bosco](http://www.cineteatrodonbosco.com/?ical=1)
- Potenza, Potenza: [Cineteatro Don Bosco di Potenza – teatro](https://www.cineteatrodonbosco.com/teatro/)
- Prato, Carmignano: [Polisportiva Bacchereto](https://www.bacchereto.it/)
- Prato, Prato: [Teatro Fabbrichino](https://www.metastasio.it/it/teatri)
- Ravenna, —: [Teatro Telaio – calendario](https://www.teatrotelaio.it/calendario/)
- Ravenna, Faenza: [Sala Fellini Faenza](https://compagniadellefeste.it/category/spettacoli/)
- Reggio Calabria, Reggio di Calabria: [Arena dello Stretto](https://turismo.reggiocal.it/eventi/cultura-musica-e-teatro)
- Reggio Emilia, Correggio: [teatrino del Convitto Nazionale Rinaldo Corso](https://www.convittocorreggio.edu.it/evento/)
- Reggio Emilia, Gualtieri: [Teatro Sociale](https://www.teatrosocialegualtieri.it/biglietteria/)
- Reggio Emilia, Reggio Emilia: [Teatro Municipale Valli](https://www.iteatri.re.it/rassegna/stagione-2026-2027/?month=all)
- Reggio Emilia, Rubiera: [Teatro Herberia](https://corteospitale.org/site/it/il-teatro/)
- Rimini, Mondaino: [Teatro dimora dell‘Arboreto](https://www.arboreto.org/programma/)
- Rimini, Pennabilli: [Teatro Vittoria](http://www.teatrivalmarecchia.it/stagione.asp?tea=3&sta=4)
- Rimini, San Giovanni in Marignano: [Casa Motus](https://www.casamotus.com/eventi)
- Roma, Ciampino: [Orion](https://www.orionliveclub.com/storico-eventi/)
- Roma, Ladispoli: [Olimpo Club](https://www.olimpoclub.com)
- Roma, Roma: [Teatro Brancaccio](https://teatrobrancaccio.it/stagione-sezione/stagione-2026-2027/)
- Roma, Roma: [Il fantastico mondo del fantastico](https://www.fantasticomondo.it/)
- Roma, Roma: [Largo Venue](https://largovenue.com/)
- Roma, Roma: [Relevé Danza](https://www.relevedanza.it/events/?ical=1)
- Roma, Roma: [Trenta Formiche](http://www.30formiche.it/events)
- Roma, Roma: [Amici Del Teatro Di Documenti](https://www.teatrodidocumenti.org/stagione-2026-2027-2/)
- Roma, Roma: [Galleria Umberto Mastroianni](https://salaumberto.com/stagione-sezione/stagione-2026-2027/)
- Roma, Roma: [Il Mitreo - Arte contemporanea](https://www.mitreoiside.com/wp-content/uploads/2022/05/eventi-2021.pdf)
- Roma, Roma: [Motori... Ciak, Azione !](https://www.teatrociakroma.it/le-stagioni-passate/stagione-2023-24.html)
- Roma, Roma: [Museo Nazionale Romano - Terme di Diocleziano](https://villamedici.it/programme/francois-morellet/)
- Roma, Roma: [Tavola Rotonda](https://www.tavolarotonda.org/category/per-stare-insieme/eventi/)
- Roma, Roma: [Teatro Ambra Jovinelli](https://www.ambrajovinelli.org/)
- Roma, Roma: [Teatro Eduardo De Filippo](https://officinapasolini.it/eventi/)
- Roma, Roma: [Teatro Garbatella](https://www.teatrogarbatella.it/events/?ical=1)
- Roma, Roma: [Teatro Le Maschere](https://www.teatrolemaschere.it/)
- Roma, Roma: [Teatro Palladium](https://teatropalladium.uniroma3.it/stagione/accordi/)
- Roma, Roma: [Teatro Sette](https://www.teatro7.it/spettacoli/)
- Roma, Roma: [Teatro Sistina](https://ilsistina.it/)
- Roma, Roma: [Teatro de' Servi](https://teatroservi.it/eventi/show-26-27)
- Roma, Roma: [basilica sotterranea di Porta Maggiore](https://soprintendenzaspecialeroma.it/luoghi/basilica-sotterranea-di-porta-maggiore/)
- Roma, Valmontone: [Baia incantata](https://magicland.it/it/eventi)
- Salerno, Pagani: [Teatro Centro Sociale](https://www.casababylon.it/)
- Siena, Chiusi: [Teatro Mascagni](http://www.fondazioneorizzonti.it/events/?ical=1)
- Siracusa, Noto: [Tenuta San Marco](https://www.tenutasanmarco.com/it/location-eventi-noto-sicilia)
- Sud Sardegna, Genoni: [Museo del Cavallino della Giara](https://museocavallinodellagiara.it/?ical=1)
- Taranto, Statte: [TaTà](https://www.teatrocrest.it/)
- Terni, Calvi dell'Umbria: [Teatro degli occhi](https://teatrodegliocchi.com/spettacoli/)
- Torino, Sant'Ambrogio di Torino: [Lago dei Camosci](https://www.lagodeicamosci.it/eventi/)
- Torino, Torino: [sPAZIO211](https://www.spazio211.com/)
- Torino, Torino: [Officine Grandi Riparazioni di Torino](https://www.officinecaos.net/index.php/events/?ical=1)
- Torino, Torino: [Teatro Piccolo Valdocco](https://teatrovaldocco.it/events/?ical=1)
- Trapani, Mazara del Vallo: [Dance Works](https://www.danceworks.it/category/spettacoli/)
- Trento, Borgo Valsugana: [Arte Sella](https://artesella.it/calendario/)
- Trento, Levico Terme: [PalaLevico](https://www.palalevico.com/eventi-valsugana-trentino-2025.htm)
- Trento, Rovereto: [Teatro-oratorio parrocchiale](https://parrocchielizzanamarco.diocesitn.it/category/appuntamenti/)
- Trento, Rovereto: [Museo di arte moderna e contemporanea di Trento e Rovereto](https://www.mart.tn.it/mostre-eventi)
- Trento, Trento: [Palazzo della Filarmonica](https://www.filarmonica-trento.it/concerti-2/)
- Trento, Trento: [Teatro San Marco](https://teatrosanmarco.it/calendario/)
- Trento, Trento: [Spazio PierA](https://spaziopiera.com/home/mostre/)
- Treviso, Salgareda: [Casa di Cultura Goffredo Parise](https://www.goffredoparise.it/index.php?area=66&amp;menu=30)
- Trieste, Trieste: [Slovensko stalno gledališče / Teatro Stabile Sloveno](https://www.teaterssg.com/)
- Trieste, Trieste: [Teatro Lirico Giuseppe Verdi](https://www.teatroverdi-trieste.com/it/spettacoli)
- Trieste, Trieste: [Teatro Miela Bonawentura](https://www.icsufficiorifugiati.org/)
- Trieste, Trieste: [Teatro Rojan](https://parrocchiaroiano.it/calendario/gruppo-adolescenti-gr-ado-1)
- Varese, Cadegliano-Viconago: [Teatro Blu](https://www.teatroblu.it/events/?ical=1)
- Varese, Cassano Valcuvia: [Teatro Comunale](https://teatroperiferico.it/programmazione/)
- Varese, Uboldo: [Cine-Teatro Sala della Comunità San Pio](https://teatrosanpio.uboldo.info)
- Varese, Vergiate: [Discoteca Picasso](https://discotecapicasso.it/)
- Venezia, Jesolo: [King's Club](https://www.kingsclubjesolo.it/eventi/)
- Venezia, Venezia: [Teatro La Fenice](https://www.teatrolafenice.it/calendario/)
- Venezia, Venezia: [Teatro Goldoni](https://www.teatrostabileveneto.it/)
- Venezia, Venezia: [Teatro Corso](https://www.teatrocorso.it/)
- Venezia, Venezia: [Teatro Toniolo](https://www.culturavenezia.it/toniolo)
- Venezia, Venezia: [C.T.R. (centro teatrale di ricerca)](https://www.ctrteatro.it/news/)
- Venezia, Venezia: [Museo della Musica](https://www.museodellamusica.com/i-tours/xxxv-stagione-concertistica-interpreti-veneziani)
- Venezia, Venezia: [Fortuny Showroom and Factory](https://fortuny.visitmuve.it/evento/)
- Verbano-Cusio-Ossola, Verbania: [Teatro Il Maggiore](https://ilmaggioreverbania.it/eventi/)
- Verbano-Cusio-Ossola, Verbania: [Centro Eventi Multifunzionale "Il Maggiore"](https://ilmaggioreverbania.it/)
- Vercelli, —: [Il Contato del Canavese – prossimamente in scena](https://www.ilcontato.it/)
- Vercelli, Vercelli: [Studio 10](https://studiodiecivercelli.org/eventi/)
- Verona, Grezzana: [CEA - centro educazione artistica](https://prolocogrezzana.it/2026/09/07/spettacolo-pirotecnico-annullato-sagra-grezzana-2026-stasera-si-balla-con-larry-band/)
- Verona, Grezzana: [ValART - Valpantena arts centre](https://www.valart.it/eventi-valart)
- Verona, Verona: [Arena di Verona](https://www.arena.it/it/arena-di-verona-opera-festival)
- Verona, Verona: [Teatro Nuovo](https://www.teatronuovoverona.it/)
- Verona, Verona: [Teatro Santa Teresa](https://www.teatrosantateresa.org/teatro-aperto-2026.html)
- Vicenza, —: [Teatro Da Ponte – in tour](https://teatrolorenzodaponte.it/in-tour-2/)
- Viterbo, Viterbo: [Teatro dell'Unione](http://www.teatrounioneviterbo.it/la-stagione/)
- Viterbo, Viterbo: [area archeologica antica città di Ferento](https://www.teatroferento.it/)

## Fonti per tutta Italia

- [arte.it – calendario mostre del mese](https://www.arte.it/calendario-arte/{arte}/{aaaa}/{mm}/) (mostre)
- [Cose di Casa – mostre del mese in provincia](https://www.cosedicasa.com/mostre/provincia/{provincia}/mese/{mese_nome}-{aaaa}) (mostre)
- [CineMap – cinema del comune](https://www.cinemap.it/{comune}/cinema) (cinema)
- [movieplayer – cinema della provincia](https://movieplayer.it/cinema/{movieplayer}/) (cinema)
- [Songkick – concerti per locale (orario di apertura porte)](https://www.songkick.com/) (concerti)

## Flussi automatici

| flusso | quando | città | fonti |
|---|---|---|---|
| `eventi_auto.yml` | lunedì e giovedì 6:23 | tutte | DICE (solo Bologna e Milano: le altre città danno 404); arte.it (mostre del mese e del prossimo); portali turistici: ferrarainfo.com (Ferrara), turismo.ra.it (Ravenna); Galleria Wikiarte (Bologna); Ticketmaster solo con la chiave TICKETMASTER_KEY (oggi assente) |
| `cartelloni.yml` | domenica sera, dopo la sentinella | tutte | le pagine «sorveglia» di questa mappa, aperte con un browser vero; API Eventim/TicketOne (id città o ricerca per nome e provincia); Songkick (Milano) |
| `sentinella.yml` | domenica e mercoledì 21:17 | tutte | le pagine «sorveglia»: dice quali sono cambiate e quali link sono comparsi |
| `cinema.yml` | ogni giorno | tutte | movieplayer.it (orari di oggi); cinemap.it (prossimi giorni, link d'acquisto); Cineteca di Bologna |
| `incontri.yml` | lunedì e giovedì | bo mi ra fe (e le nuove quando avranno fonti) | culturabologna.it; ferrarainfo.com; Casa della Cultura, BookCity, Fondazione Feltrinelli (Milano); portale di Ravenna |
| `serate.yml` | lunedì e giovedì 6:23 | bo mi | technoairlines.com (calendari mensili) |
| `protagonisti.yml` | lunedì e giovedì 7:23 | tutte | la pagina fonte di ogni spettacolo senza nomi (mai TicketOne né DICE) |
| `visite_siti.yml` | lunedì e giovedì 6:23 | tutte | le pagine con copre «visite» di questa mappa (dati/visite_fonti.json): portali turistici, Mentelocale Itinerari, Balarm, Visit Verona; le visite guidate dei portali letti dagli incontri (incontri_auto.py); dati/visite_a_mano.json |
| `visite_places.yml` | il 2 di ogni mese | tutte | i siti ufficiali dei luoghi di Ach's Places nelle province di Events: le pagine con un calendario di visite entrano in questa mappa |

## Buchi noti

- **Modena**: Vox Club (Nonantola): il sito voxclub.it è fermo al 2024; i concerti si prendono da Songkick e da «Altri eventi Vox Club» nelle pagine HappyTicket (mentelocale ne mostra solo alcuni)
- **Forlì-Cesena**: Vidia (Cesena): vidiaclub.it e vidiaclub.com non rispondono; i concerti si prendono da Songkick (pagina del Vidia)
- **Forlì-Cesena**: Sport: il Cesena gioca in Serie B, che le fonti del flusso non leggono
- **Modena**: Sport: il Sassuolo gioca al Mapei Stadium (provincia di Reggio Emilia), fuori perimetro
- **tutte le città**: DICE non ha pagine per Ravenna, Ferrara, Modena, Forlì-Cesena, Firenze
- **tutte le città**: TicketOne: il sito vieta i programmi; si usa solo la sua API pubblica dal flusso Cartelloni
- **Firenze**: Teatro Verdi (teatroverdifirenze.it) e Mandela Forum (mandelaforum.it) non si lasciano leggere dai programmi: date da Bit Concerti, HappyTicket e Songkick
- **Ravenna**: Bassa Romagna (Lugo, Bagnacavallo, Massa Lombarda, Cotignola, Fusignano, Alfonsine, Conselice, Bagnara, Sant'Agata): turismo.ra.it e arte.it non la coprono (6/12/2026: mancava «In ponta d'pì» a Bagnacavallo). Ora in sorveglianza bassaromagnamia.it e visitromagna.it; cinema estivo all'Arena del Carmine di Lugo (giugno-settembre, Cinemaincentro) e Sala del Carmine di Massa Lombarda (un giorno al mese) da cercare lì.
