# Cartelloni di Padova letti da GitHub — 2026-12-28 02:31 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 92, 'ricerca': "per nome «['Padova', 'Abano Terme', 'Montagnana', 'Piove di Sacco', 'Cittadella', 'Monselice']», provincia PD: 92 gruppi", 'abbinamento': 'eventi con TicketOne: 105 su 225', 'serie_allungate': 0, 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 57, già in guida con il link: 56
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 1
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 16, pagina dell'evento letta: **11** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Cinema Teatro Bellini (Montagnana) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-bellini-montagnana-eventi-dal-vivo.txt` |
| Biblioteca Comunale (Bovolenta) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-bovolenta-incontri.txt` |
| Biblioteca Comunale (Conselve) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-conselve-incontri.txt` |
| Biblioteca didattica (Galzignano Terme) – incontri | robots.txt vieta | no |  | `pagine/biblioteca-didattica-galzignano-terme-incontri.txt` |
| Cinema Marconi (Piove di Sacco) – eventi dal vivo | non letta: pagina quasi vuota | no |  | `pagine/cinema-marconi-piove-di-sacco-eventi-dal-vivo.txt` |
| Fiera di Padova (Padova) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://padovahall.com/calendario-eventi/ | no |  | `pagine/fiera-di-padova-padova-programma.txt` |
| Museo Internazionale della Maschera "Amleto e Donato Sartori" (Abano Terme) – mostre | ok | no | 0 | `pagine/museo-internazionale-della-maschera-amleto-e-donato-sartori-.txt` |
| Museo del fiume Bacchiglione (Cervarese Santa Croce) – mostre | ok | **sì** | 0 | `pagine/museo-del-fiume-bacchiglione-cervarese-santa-croce-mostre.txt` |
| Museo del Pre Cinema (Padova) – mostre | ok | no | 0 | `pagine/museo-del-pre-cinema-padova-mostre.txt` |
| Museo di Scienze Archeologiche e d'Arte (Padova) – mostre | ok | no | 0 | `pagine/museo-di-scienze-archeologiche-e-d-arte-padova-mostre.txt` |
| Museo di arte medioevale e moderna agli Eremitani (Padova) – mostre | ok | **sì** | 0 | `pagine/museo-di-arte-medioevale-e-moderna-agli-eremitani-padova-mos.txt` |
| Museo diocesano di Padova (Padova) – mostre | ok | no | 0 | `pagine/museo-diocesano-di-padova-padova-mostre.txt` |
| museo del Risorgimento e dell'età contemporanea (Padova) – mostre | ok | no | 0 | `pagine/museo-del-risorgimento-e-dell-eta-contemporanea-padova-mostr.txt` |
| Esapolis (Selvazzano Dentro) – mostre | ok | no | 0 | `pagine/esapolis-selvazzano-dentro-mostre.txt` |
| Teatro Carlo Goldoni (Bagnoli di Sopra) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.feboteatro.it/ | no |  | `pagine/teatro-carlo-goldoni-bagnoli-di-sopra-programma.txt` |
| Centro Culturale Altinate/San Gaetano (Padova) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://carichisospesi.com/eventi/ | no |  | `pagine/centro-culturale-altinate-san-gaetano-padova-programma.txt` |
| Hall Padova (Padova) – programma | ok | **sì** | 0 | `pagine/hall-padova-padova-programma.txt` |
| Istituto di Cultura Italo Tedesco (Padova) – programma | ok | **sì** | 0 | `pagine/istituto-di-cultura-italo-tedesco-padova-programma.txt` |
| Teatro Giuseppe Verdi (Padova) – programma | ok | no | 0 | `pagine/teatro-giuseppe-verdi-padova-programma.txt` |
| Teatro Filarmonico Comunale (Piove di Sacco) – programma | ok | no | 0 | `pagine/teatro-filarmonico-comunale-piove-di-sacco-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
