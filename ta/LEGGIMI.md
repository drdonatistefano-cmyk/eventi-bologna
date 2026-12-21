# Cartelloni di Taranto letti da GitHub — 2026-12-21 02:06 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **11** in `candidati.json`
- TicketOne: {'gruppi': 71, 'ricerca': "per nome «['Taranto', 'Grottaglie', 'Martina Franca', 'Manduria', 'Castellaneta', 'Massafra']», provincia TA: 71 gruppi", 'abbinamento': "eventi con TicketOne: 67 su 225\neventi con TicketOne dopo i controlli: 67\nnuovi da TicketOne: 10 Counter({'Pop e altra musica/': 10})", 'link_nuovi': 0, 'spettacoli_mancanti': 10}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 47, già in guida con il link: 41
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **1**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 40, pagina dell'evento letta: **38** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca comunale "Gaspare Pignatelli" (Grottaglie) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-gaspare-pignatelli-grottaglie-incontri.txt` |
| Biblioteca Civica Pietro Acclavio (Taranto) – incontri | ok | **sì** | 0 | `pagine/biblioteca-civica-pietro-acclavio-taranto-incontri.txt` |
| Cinema Teatro Orfeo (Taranto) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-orfeo-taranto-eventi-dal-vivo.txt` |
| Museo della ceramica di Grottaglie (Grottaglie) – mostre | ok | **sì** | 0 | `pagine/museo-della-ceramica-di-grottaglie-grottaglie-mostre.txt` |
| Museo dell'Archeoplastica (Maruggio) – mostre | ok | no | 0 | `pagine/museo-dell-archeoplastica-maruggio-mostre.txt` |
| Casablanca Multicinema (San Giorgio Ionico) – mostre | ok | **sì** | 0 | `pagine/casablanca-multicinema-san-giorgio-ionico-mostre.txt` |
| TaTà (Statte) – programma | ok | **sì** | 0 | `pagine/tata-statte-programma.txt` |
| Teatro comunale Fusco (Taranto) – programma | ok | no | 0 | `pagine/teatro-comunale-fusco-taranto-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
