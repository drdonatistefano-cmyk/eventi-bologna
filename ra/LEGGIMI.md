# Cartelloni di Ravenna letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 10, 'ricerca': 'per nome «Ravenna», provincia RA: 10 gruppi', 'abbinamento': "eventi con TicketOne: 9 su 145\neventi con TicketOne dopo i controlli: 9\nnuovi da TicketOne: 2 Counter({'Pop e altra musica/': 1, 'Rock/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 2}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 5, già in guida con il link: 5
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 14, pagina dell'evento letta: **11** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Ravenna – eventi del sito turistico del Comune (Alighieri, Ravenna Festival e altri) | ok | **sì** | 0 | `pagine/ravenna-eventi-del-sito-turistico-del-comune-alighieri-raven.txt` |
| Mama's Club – eventi | ok | **sì** | 0 | `pagine/mama-s-club-eventi.txt` |
| Teatro Socjale (Piangipane) – programma | ok | **sì** | 0 | `pagine/teatro-socjale-piangipane-programma.txt` |
| Teatro Masini (Faenza) – Accademia Perduta | ok | **sì** | 0 | `pagine/teatro-masini-faenza-accademia-perduta.txt` |
| Ravenna Teatro – Teatro Rasi | ok | **sì** | 0 | `pagine/ravenna-teatro-teatro-rasi.txt` |
| Teatro Rossini (Lugo) – spettacoli | non letta: pagina quasi vuota | no |  | `pagine/teatro-rossini-lugo-spettacoli.txt` |
| Mentelocale – cosa fare a Ravenna (aggregatore con schede JSON-LD) | ok | **sì** | 0 | `pagine/mentelocale-cosa-fare-a-ravenna-aggregatore-con-schede-json-.txt` |
| Songkick – concerti a Ravenna e provincia | ok | **sì** |  | `pagine/songkick-concerti-a-ravenna-e-provincia.txt` |
| Bassa Romagna Mia – eventi e mostre dei nove comuni della Bassa Romagna (Lugo, Bagnacavallo, Massa Lombarda…) | ok | no | 0 | `pagine/bassa-romagna-mia-eventi-e-mostre-dei-nove-comuni-della-bass.txt` |
| Visit Romagna – eventi di tutta la Romagna (mostre e spettacoli dei comuni che turismo.ra.it e arte.it non coprono) | ok | **sì** | 0 | `pagine/visit-romagna-eventi-di-tutta-la-romagna-mostre-e-spettacoli.txt` |
| Museo Civico delle Cappuccine (Bagnacavallo) – mostre | ok | no | 0 | `pagine/museo-civico-delle-cappuccine-bagnacavallo-mostre.txt` |
| Teatro Comunale di Russi (Russi) – programma | ok | no | 0 | `pagine/teatro-comunale-di-russi-russi-programma.txt` |
| Museo civico Giuseppe Ugonia (Brisighella) – mostre | ok | no | 0 | `pagine/museo-civico-giuseppe-ugonia-brisighella-mostre.txt` |
| Mostra permanente Maceo Casadei (Cervia) – mostre | ok | **sì** | 0 | `pagine/mostra-permanente-maceo-casadei-cervia-mostre.txt` |
| Museo civico Luigi Varoli (Cotignola) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-civico-luigi-varoli-cotignola-mostre.txt` |
| Museo Guerrino Tramonti (Faenza) – mostre | ok | no | 0 | `pagine/museo-guerrino-tramonti-faenza-mostre.txt` |
| Museo Internazionale delle Ceramiche in Faenza (Faenza) – mostre | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/museo-internazionale-delle-ceramiche-in-faenza-faenza-mostre.txt` |
| Pinacoteca Comunale di Faenza (Faenza) – mostre | ok | no | 0 | `pagine/pinacoteca-comunale-di-faenza-faenza-mostre.txt` |
| Centro visite e museo sul carsismo e la speleologia (Brisighella) – mostre | robots.txt vieta | no |  | `pagine/centro-visite-e-museo-sul-carsismo-e-la-speleologia-brisighe.txt` |
| casa-museo Raffaele Bendandi (Faenza) – mostre | ok | **sì** | 0 | `pagine/casa-museo-raffaele-bendandi-faenza-mostre.txt` |
| CinemaCity Multiplex (Ravenna) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinemacity-multiplex-ravenna-eventi-dal-vivo.txt` |
| Arena Cinema Europa (Faenza) – eventi dal vivo | ok | no | 0 | `pagine/arena-cinema-europa-faenza-eventi-dal-vivo.txt` |
| Teatro Cinema Giardino (Brisighella) – eventi dal vivo | ok | no | 0 | `pagine/teatro-cinema-giardino-brisighella-eventi-dal-vivo.txt` |
| Palazzo Milzetti, Museo nazionale dell'età neoclassica (Faenza) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://palazzomilzetti.cultura.gov.it/events/mese/2026- | no |  | `pagine/palazzo-milzetti-museo-nazionale-dell-eta-neoclassica-faenza.txt` |
| Basilica di San Vitale (Ravenna) – visite guidate | ok | no | 0 | `pagine/basilica-di-san-vitale-ravenna-visite-guidate.txt` |
| La Casa delle Marionette (Ravenna) – visite guidate | ok | no | 0 | `pagine/la-casa-delle-marionette-ravenna-visite-guidate.txt` |
| MAR, Museo d'Arte della città (Ravenna) – visite guidate | ok | **sì** | 0 | `pagine/mar-museo-d-arte-della-citta-ravenna-visite-guidate.txt` |
| Museo Nazionale di Ravenna (Ravenna) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/evento/all-ora-del-te-sorseggiand | no |  | `pagine/museo-nazionale-di-ravenna-ravenna-visite-guidate.txt` |
| Mentelocale Ravenna – itinerari | ok | **sì** | 0 | `pagine/mentelocale-ravenna-itinerari.txt` |
| Mentelocale Ravenna – itinerari | ok | **sì** | 0 | `pagine/mentelocale-ravenna-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Ravenna – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-ravenna-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Ravenna – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-ravenna-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Ravenna – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-ravenna-agenda-visite-anche-fra-le-mostre.txt` |
