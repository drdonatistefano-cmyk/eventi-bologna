# Cartelloni di Genova letti da GitHub — 2026-12-21 01:48 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **15** in `candidati.json`
- TicketOne: {'gruppi': 119, 'ricerca': "per nome «['Genova']», provincia GE: 119 gruppi", 'abbinamento': "eventi con TicketOne: 132 su 220\neventi con TicketOne dopo i controlli: 132\nnuovi da TicketOne: 11 Counter({'Pop e altra musica/': 6, 'Teatro/Prosa': 3, 'Teatro/Musical': 1, 'Teatro/Comicità': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 11}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 70, già in guida con il link: 66
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 1, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 25, pagina dell'evento letta: **18** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca di Mignanego (Mignanego) – incontri | ok | **sì** | 0 | `pagine/biblioteca-di-mignanego-mignanego-incontri.txt` |
| Biblioteca Giuseppe Di Vittorio (Sant'Olcese) – incontri | ok | **sì** | 0 | `pagine/biblioteca-giuseppe-di-vittorio-sant-olcese-incontri.txt` |
| Sala Diana (Genova) – eventi dal vivo | ok | **sì** | 0 | `pagine/sala-diana-genova-eventi-dal-vivo.txt` |
| Galleria d'arte moderna di Genova (Bogliasco) – mostre | ok | **sì** | 0 | `pagine/galleria-d-arte-moderna-di-genova-bogliasco-mostre.txt` |
| Museo scientifico Sanguineti-Leonardini (Chiavari) – mostre | ok | no | 0 | `pagine/museo-scientifico-sanguineti-leonardini-chiavari-mostre.txt` |
| Casa della Resistenza (Genova) – mostre | ok | **sì** | 0 | `pagine/casa-della-resistenza-genova-mostre.txt` |
| Museo Emanuele Luzzati (Genova) – mostre | ok | no | 0 | `pagine/museo-emanuele-luzzati-genova-mostre.txt` |
| Museo Gipsoteca Studio Venzano (Genova) – mostre | ok | no | 0 | `pagine/museo-gipsoteca-studio-venzano-genova-mostre.txt` |
| Museo del Jazz Gianni Dagnino - Italian Jazz Institute (Genova) – mostre | ok | **sì** | 0 | `pagine/museo-del-jazz-gianni-dagnino-italian-jazz-institute-genova-.txt` |
| Museo nazionale dell'Antartide - Sede di Genova (Genova) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-nazionale-dell-antartide-sede-di-genova-genova-mostre.txt` |
| Palazzo Carrega-Cataldi (Genova) – mostre | ok | **sì** | 0 | `pagine/palazzo-carrega-cataldi-genova-mostre.txt` |
| Musel - Museo Archeologico e della Città di Sestri Levante (Sestri Levante) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.sestri-levante.net/il-musel/ | no |  | `pagine/musel-museo-archeologico-e-della-citta-di-sestri-levante-ses.txt` |
| Teatro di Cicagna (Cicagna) – programma | ok | **sì** | 0 | `pagine/teatro-di-cicagna-cicagna-programma.txt` |
| Cinema Albatros (Genova) – programma | ok | **sì** | 0 | `pagine/cinema-albatros-genova-programma.txt` |
| Museo Contadino della Val Varenna e Archivio Storico (Genova) – programma | non letta: pagina quasi vuota | no |  | `pagine/museo-contadino-della-val-varenna-e-archivio-storico-genova-.txt` |
| Teatro Akropolis (Genova) – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-akropolis-genova-programma.txt` |
| Teatro Gustavo Modena (Genova) – programma | ok | **sì** | 0 | `pagine/teatro-gustavo-modena-genova-programma.txt` |
| Teatro dell'Ortica (Genova) – programma | ok | no | 0 | `pagine/teatro-dell-ortica-genova-programma.txt` |
| teatro dell'Arca (Genova) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.teatronecessariogenova.org/tno-tda/teatro-de | no |  | `pagine/teatro-dell-arca-genova-programma.txt` |
| Cinema teatro Verdi (Genova) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-verdi-genova-eventi-dal-vivo.txt` |
| Acquario di Genova e Biosfera (Genova) – visite guidate | ok | **sì** | 4 | `pagine/acquario-di-genova-e-biosfera-genova-visite-guidate.txt` |
| Galleria Nazionale di Palazzo Spinola (Genova) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://palazzospinola.cultura.gov.it/visita/ | no |  | `pagine/galleria-nazionale-di-palazzo-spinola-genova-visite-guidate.txt` |
| Villa del Principe (Genova) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.doriapamphilj.it/roma/la-visita/ | no |  | `pagine/villa-del-principe-genova-visite-guidate.txt` |
| Museo Scampoli Multimediali Camillo Sbarbaro (Santa Margherita Ligure) – visite guidate | non letta: pagina quasi vuota | no |  | `pagine/museo-scampoli-multimediali-camillo-sbarbaro-santa-margherit.txt` |
| Mentelocale Genova – itinerari | ok | **sì** | 0 | `pagine/mentelocale-genova-itinerari.txt` |
| Mentelocale Genova – itinerari | ok | **sì** | 0 | `pagine/mentelocale-genova-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Genova – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-genova-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Genova – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-genova-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Genova – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-genova-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Genova – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-genova-agenda-visite-anche-fra-le-mostre.txt` |
