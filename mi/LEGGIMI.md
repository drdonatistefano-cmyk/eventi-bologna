# Cartelloni di Milano letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **178** in `candidati.json`
- TicketOne: {'gruppi': 513, 'abbinamento': "eventi con TicketOne: 548 su 1278\neventi con TicketOne dopo i controlli: 548\nnuovi da TicketOne: 47 Counter({'Pop e altra musica/': 31, 'Teatro/Prosa': 9, 'Teatro/Musical': 2, 'Teatro/Comicità': 2, 'Jazz/': 1, 'Rock/': 1, 'Classica/': 1})", 'link_nuovi': 13, 'spettacoli_mancanti': 47, 'link_scritti': True}
- Songkick: {'pagine': 12, 'concerti': 574, 'mancanti': 144}

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 319, già in guida con il link: 202
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **3**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 5
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 4

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 40, pagina dell'evento letta: **22** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Songkick – concerti Milano | ok | **sì** |  | `pagine/songkick-concerti-milano.txt` |
| Teatro alla Scala – stagione | ok | **sì** | 0 | `pagine/teatro-alla-scala-stagione.txt` |
| Piccolo Teatro | ok | **sì** | 0 | `pagine/piccolo-teatro.txt` |
| Teatro Manzoni | ok | **sì** | 0 | `pagine/teatro-manzoni.txt` |
| Teatro Arcimboldi | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.teatroarcimboldi.it/ | no |  | `pagine/teatro-arcimboldi.txt` |
| Teatro dal Verme – I Pomeriggi Musicali | ok | **sì** | 0 | `pagine/teatro-dal-verme-i-pomeriggi-musicali.txt` |
| Teatro Franco Parenti | ok | **sì** | 0 | `pagine/teatro-franco-parenti.txt` |
| Teatro Elfo Puccini | ok | **sì** | 0 | `pagine/teatro-elfo-puccini.txt` |
| Blue Note Milano | ok | **sì** | 0 | `pagine/blue-note-milano.txt` |
| arte.it – mostre a Milano | ok | **sì** | 0 | `pagine/arte-it-mostre-a-milano.txt` |
| Mentelocale – cosa fare a Milano (aggregatore con schede JSON-LD) | ok | **sì** | 0 | `pagine/mentelocale-cosa-fare-a-milano-aggregatore-con-schede-json-l.txt` |
| Casa Occupata Gorizia (Milano) – programma | ok | **sì** | 0 | `pagine/casa-occupata-gorizia-milano-programma.txt` |
| The Club (Milano) – programma | ok | **sì** | 0 | `pagine/the-club-milano-programma.txt` |
| La Balera dell'Ortica (Segrate) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.labaleradellortica.com/eventi/ | no |  | `pagine/la-balera-dell-ortica-segrate-programma.txt` |
| Live Club (Trezzo sull'Adda) – programma | ok | **sì** | 0 | `pagine/live-club-trezzo-sull-adda-programma.txt` |
| Cinema Teatro S.Luigi (Binasco) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-s-luigi-binasco-programma.txt` |
| Teatro La Bolla (Bollate) – programma | ok | **sì** | 0 | `pagine/teatro-la-bolla-bollate-programma.txt` |
| Teatro Bruno Munari (Bresso) – programma | ok | no | 0 | `pagine/teatro-bruno-munari-bresso-programma.txt` |
| il MOSAIKO (Corbetta) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://ilmosaiko.it/eventi-3/ | no |  | `pagine/il-mosaiko-corbetta-programma.txt` |
| Cinema Teatro San Giovanni Bosco (Cusano Milanino) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-san-giovanni-bosco-cusano-milanino-programma.txt` |
| Atelier Carlo Colla & Figli (Milano) – programma | ok | **sì** | 0 | `pagine/atelier-carlo-colla-figli-milano-programma.txt` |
| Casa degli artisti (Milano) – programma | ok | no | 2 | `pagine/casa-degli-artisti-milano-programma.txt` |
| Institut Français Milano (Milano) – programma | ok | **sì** | 0 | `pagine/institut-francais-milano-milano-programma.txt` |
| Rosetum (Milano) – programma | ok | **sì** | 6 | `pagine/rosetum-milano-programma.txt` |
| Teatro Caboto (Milano) – programma | ok | no | 0 | `pagine/teatro-caboto-milano-programma.txt` |
| Teatro Degli Olivetani (Milano) – programma | ok | no | 0 | `pagine/teatro-degli-olivetani-milano-programma.txt` |
| Teatro Ringhiera (Milano) – programma | ok | **sì** | 0 | `pagine/teatro-ringhiera-milano-programma.txt` |
| Teatro del Vigentino (Milano) – programma | ok | **sì** | 0 | `pagine/teatro-del-vigentino-milano-programma.txt` |
| Teatro della Contraddizione (Milano) – programma | ok | no | 0 | `pagine/teatro-della-contraddizione-milano-programma.txt` |
| Teatro Civico Roberto De Silva (Rho) – programma | ok | no | 0 | `pagine/teatro-civico-roberto-de-silva-rho-programma.txt` |
| Museo Storico Alfa Romeo (Arese) – mostre | ok | no | 0 | `pagine/museo-storico-alfa-romeo-arese-mostre.txt` |
| Mostra permanente della vita contadina e delle fornaci (Garbagnate Milanese) – mostre | ok | **sì** | 0 | `pagine/mostra-permanente-della-vita-contadina-e-delle-fornaci-garba.txt` |
| Villa Visconti Borromeo Arese Litta (Lainate) – mostre | ok | no | 0 | `pagine/villa-visconti-borromeo-arese-litta-lainate-mostre.txt` |
| Abc-Arte One Of (Milano) – mostre | ok | **sì** | 0 | `pagine/abc-arte-one-of-milano-mostre.txt` |
| Galleria Gaburro (Milano) – mostre | ok | no | 0 | `pagine/galleria-gaburro-milano-mostre.txt` |
| Galleria Massimo De Carlo (Milano) – mostre | ok | **sì** | 0 | `pagine/galleria-massimo-de-carlo-milano-mostre.txt` |
| Memoriale della Shoah (Milano) – mostre | ok | **sì** | 0 | `pagine/memoriale-della-shoah-milano-mostre.txt` |
| Museo Somaini (Milano) – mostre | ok | **sì** | 0 | `pagine/museo-somaini-milano-mostre.txt` |
| Museo d'arte e scienza (Milano) – mostre | ok | **sì** | 0 | `pagine/museo-d-arte-e-scienza-milano-mostre.txt` |
| Museum Of The Senses (Milano) – mostre | ok | **sì** | 0 | `pagine/museum-of-the-senses-milano-mostre.txt` |
| Primo Marella Gallery Milan (Milano) – mostre | ok | no | 0 | `pagine/primo-marella-gallery-milan-milano-mostre.txt` |
| Spazio papel (Milano) – mostre | ok | **sì** | 0 | `pagine/spazio-papel-milano-mostre.txt` |
| Museo Civico Angelo Comolli (Morimondo) – mostre | ok | **sì** | 0 | `pagine/museo-civico-angelo-comolli-morimondo-mostre.txt` |
| Casa Testori (Novate Milanese) – mostre | ok | no | 0 | `pagine/casa-testori-novate-milanese-mostre.txt` |
| Laboratorio Nuova Arte di Chiara Crepaldi (Bresso) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.chiaracrepaldi.it/workshop-ed-eventi/ | no |  | `pagine/laboratorio-nuova-arte-di-chiara-crepaldi-bresso-programma.txt` |
| Noise il cinemino (Milano) – eventi dal vivo | ok | **sì** | 0 | `pagine/noise-il-cinemino-milano-eventi-dal-vivo.txt` |
| Teatro Regio Ducale (Milano) – eventi dal vivo | ok | **sì** | 0 | `pagine/teatro-regio-ducale-milano-eventi-dal-vivo.txt` |
| Raccolte d'arte dell'Ospedale Maggiore di Milano (Milano) – mostre | ok | **sì** | 0 | `pagine/raccolte-d-arte-dell-ospedale-maggiore-di-milano-milano-most.txt` |
| Santuario di Santa Maria Addolorata (Cernusco sul Naviglio) – visite guidate | ok | **sì** | 0 | `pagine/santuario-di-santa-maria-addolorata-cernusco-sul-naviglio-vi.txt` |
| MUNAF - Museo Nazionale di Fotografia (Cinisello Balsamo) – visite guidate | robots.txt vieta | no |  | `pagine/munaf-museo-nazionale-di-fotografia-cinisello-balsamo-visite.txt` |
| Villa Clerici e il Naviglio Grande a Castelletto (Cuggiono) – visite guidate | ok | **sì** | 0 | `pagine/villa-clerici-e-il-naviglio-grande-a-castelletto-cuggiono-vi.txt` |
| Basilica di Sant'Eustorgio e Cappella Portinari (Milano) – visite guidate | ok | **sì** | 0 | `pagine/basilica-di-sant-eustorgio-e-cappella-portinari-milano-visit.txt` |
| Belvedere di Palazzo Lombardia (Milano) – visite guidate | ok | **sì** | 0 | `pagine/belvedere-di-palazzo-lombardia-milano-visite-guidate.txt` |
| Biblioteca e Pinacoteca Ambrosiana (Milano) – visite guidate | ok | no | 0 | `pagine/biblioteca-e-pinacoteca-ambrosiana-milano-visite-guidate.txt` |
| Fondazione Arnaldo Pomodoro (Milano) – visite guidate | ok | **sì** | 0 | `pagine/fondazione-arnaldo-pomodoro-milano-visite-guidate.txt` |
| Fondazione Luigi Rovati – Museo d'arte (Milano) – visite guidate | ok | **sì** | 0 | `pagine/fondazione-luigi-rovati-museo-d-arte-milano-visite-guidate.txt` |
| Gallerie d'Italia (Milano) – visite guidate | ok | **sì** | 0 | `pagine/gallerie-d-italia-milano-visite-guidate.txt` |
| I Tesori della Ca' Granda (Milano) – visite guidate | ok | no | 0 | `pagine/i-tesori-della-ca-granda-milano-visite-guidate.txt` |
| MIC – Museo Interattivo del Cinema (Milano) – visite guidate | ok | **sì** | 0 | `pagine/mic-museo-interattivo-del-cinema-milano-visite-guidate.txt` |
| Mudec Museo delle Culture (Milano) – visite guidate | ok | **sì** | 0 | `pagine/mudec-museo-delle-culture-milano-visite-guidate.txt` |
| Museo Bagatti Valsecchi (Milano) – visite guidate | ok | **sì** | 0 | `pagine/museo-bagatti-valsecchi-milano-visite-guidate.txt` |
| Museo Poldi Pezzoli (Milano) – visite guidate | ok | **sì** | 0 | `pagine/museo-poldi-pezzoli-milano-visite-guidate.txt` |
| Orto botanico Città Studi (ex Cascina Rosa) (Milano) – visite guidate | ok | no | 0 | `pagine/orto-botanico-citta-studi-ex-cascina-rosa-milano-visite-guid.txt` |
| PAC – Padiglione d'Arte Contemporanea (Milano) – visite guidate | ok | **sì** | 0 | `pagine/pac-padiglione-d-arte-contemporanea-milano-visite-guidate.txt` |
| Palazzo Citterio (Milano) – visite guidate | ok | **sì** | 0 | `pagine/palazzo-citterio-milano-visite-guidate.txt` |
| Chiesa abbaziale di Santa Maria di Morimondo (Morimondo) – visite guidate | ok | **sì** | 0 | `pagine/chiesa-abbaziale-di-santa-maria-di-morimondo-morimondo-visit.txt` |
| Monastero e Museo dell'Abbazia (Morimondo) – visite guidate | ok | **sì** | 0 | `pagine/monastero-e-museo-dell-abbazia-morimondo-visite-guidate.txt` |
| Museo civico Angelo Comolli (Morimondo) – visite guidate | ok | **sì** | 0 | `pagine/museo-civico-angelo-comolli-morimondo-visite-guidate.txt` |
| Mentelocale Milano – itinerari | ok | **sì** | 0 | `pagine/mentelocale-milano-itinerari.txt` |
| Mentelocale Milano – itinerari | ok | **sì** | 0 | `pagine/mentelocale-milano-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Milano – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-milano-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Milano – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-milano-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Milano – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-milano-agenda-visite-anche-fra-le-mostre.txt` |
