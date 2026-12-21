# Cartelloni di Lucca letti da GitHub — 2026-12-21 01:51 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **11** in `candidati.json`
- TicketOne: {'gruppi': 29, 'ricerca': "per nome «['Lucca', 'Viareggio', 'Altopascio', 'Barga', 'Camaiore', 'Capannori']», provincia LU: 29 gruppi", 'abbinamento': "eventi con TicketOne: 27 su 45\neventi con TicketOne dopo i controlli: 27\nnuovi da TicketOne: 11 Counter({'Classica/Opera': 5, 'Pop e altra musica/': 3, 'Teatro/Prosa': 2, 'Classica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 11}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 30, già in guida con il link: 21
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 1, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 1, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Fondazione Centro Studi sull'arte Licia e Carlo Ludovico Ragghianti () – mostre | ok | no | 0 | `pagine/fondazione-centro-studi-sull-arte-licia-e-carlo-ludovico-rag.txt` |
| Museo Ettore Pesetti () – mostre | ok | no | 0 | `pagine/museo-ettore-pesetti-mostre.txt` |
| Museo della figurina di gesso e dell'emigrazione "Guglielmo Lera" () – mostre | ok | no | 0 | `pagine/museo-della-figurina-di-gesso-e-dell-emigrazione-guglielmo-l.txt` |
| Museo italiano dell’immaginario folklorico () – mostre | ok | **sì** | 0 | `pagine/museo-italiano-dell-immaginario-folklorico-mostre.txt` |
| Teatro dei Differenti () – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-dei-differenti-programma.txt` |
| Teatro dell'Olivo () – programma | ok | **sì** | 0 | `pagine/teatro-dell-olivo-programma.txt` |
| Teatro di San Girolamo () – programma | ok | **sì** | 0 | `pagine/teatro-di-san-girolamo-programma.txt` |
| Teatro Politeama () – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-politeama-programma.txt` |
| Teatro comunale () – programma | ok | no | 0 | `pagine/teatro-comunale-programma.txt` |
| Visit Tuscany – calendario | ok | **sì** | 0 | `pagine/visit-tuscany-calendario.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
