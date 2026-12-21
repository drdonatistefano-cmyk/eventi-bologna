# Cartelloni di Viterbo letti da GitHub — 2026-12-21 01:18 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 19, 'ricerca': "per nome «['Viterbo', 'Tarquinia', 'Tuscania', 'Bolsena', 'Acquapendente', 'Sutri']», provincia VT: 19 gruppi", 'abbinamento': "eventi con TicketOne: 17 su 48\neventi con TicketOne dopo i controlli: 17\nnuovi da TicketOne: 2 Counter({'Classica/': 1, 'Teatro/Comicità': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 2}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 13, già in guida con il link: 12
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 6, pagina dell'evento letta: **5** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca comunale "Domenico Mantovani" (Blera) – incontri | ok | no | 0 | `pagine/biblioteca-comunale-domenico-mantovani-blera-incontri.txt` |
| Biblioteca comunale (Soriano nel Cimino) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-soriano-nel-cimino-incontri.txt` |
| Biblioteca Comunale degli Ardenti (Viterbo) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-degli-ardenti-viterbo-incontri.txt` |
| Il Granarone (Calcata) – programma | ok | no | 0 | `pagine/il-granarone-calcata-programma.txt` |
| Museo del Fiore (Acquapendente) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://museodelfiore.it/category/eventi/ | no |  | `pagine/museo-del-fiore-acquapendente-mostre.txt` |
| Villa Giustiniani Odescalchi (Bassano Romano) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://villemonumentalituscia.cultura.gov.it/ | no |  | `pagine/villa-giustiniani-odescalchi-bassano-romano-mostre.txt` |
| Opera Bosco Museo di Arte nella Natura (Calcata) – mostre | ok | no | 0 | `pagine/opera-bosco-museo-di-arte-nella-natura-calcata-mostre.txt` |
| Palazzo dei Priori (Viterbo) – mostre | ok | no | 0 | `pagine/palazzo-dei-priori-viterbo-mostre.txt` |
| Cinema Teatro Boni (Acquapendente) – programma | ok | no | 0 | `pagine/cinema-teatro-boni-acquapendente-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
