# Cartelloni di Messina letti da GitHub — 2026-12-21 02:02 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 20, 'ricerca': 'per nome «[\'Messina\', \'Milazzo\', \'Taormina\', \'Barcellona Pozzo di Gotto\', "Capo d\'Orlando", \'Patti\']», provincia ME: 20 gruppi', 'abbinamento': "eventi con TicketOne: 20 su 65\neventi con TicketOne dopo i controlli: 20\nnuovi da TicketOne: 2 Counter({'Pop e altra musica/': 1, 'Teatro/Comicità': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 2}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 8, già in guida con il link: 7
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 8, pagina dell'evento letta: **7** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Parco Letterario Salvatore Quasimodo (Roccalumera) – mostre | ok | no | 0 | `pagine/parco-letterario-salvatore-quasimodo-roccalumera-mostre.txt` |
| Museo storico artistico castello comunale "Rufo Ruffo" (Scaletta Zanclea) – mostre | ok | no | 0 | `pagine/museo-storico-artistico-castello-comunale-rufo-ruffo-scalett.txt` |
| Teatro Vittorio Emanuele II (Messina) – programma | ok | no | 0 | `pagine/teatro-vittorio-emanuele-ii-messina-programma.txt` |
| area archeologica di Tindari (Patti) – programma | ok | **sì** | 0 | `pagine/area-archeologica-di-tindari-patti-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
