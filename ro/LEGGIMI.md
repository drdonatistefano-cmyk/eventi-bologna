# Cartelloni di Rovigo letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 11, 'ricerca': "per nome «['Rovigo', 'Adria', 'Porto Viro', 'Badia Polesine', 'Rosolina', 'Ariano nel Polesine']», provincia RO: 11 gruppi", 'abbinamento': "eventi con TicketOne: 12 su 58\neventi con TicketOne dopo i controlli: 12\nnuovi da TicketOne: 1 Counter({'Teatro/Musical': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 8, già in guida con il link: 8
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **6** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Pinacoteca dell'Accademia dei Concordi e del Seminario Vescovile a Roverella (Rovigo) – incontri | ok | no | 0 | `pagine/pinacoteca-dell-accademia-dei-concordi-e-del-seminario-vesco.txt` |
| Museo etnografico della civiltà e del lavoro in Polesine (Fratta Polesine) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-etnografico-della-civilta-e-del-lavoro-in-polesine-fra.txt` |
| Palazzo Roverella (Rovigo) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.palazzoroverella.com/ | no |  | `pagine/palazzo-roverella-rovigo-mostre.txt` |
| Teatro Sociale (Rovigo) – programma | ok | **sì** | 0 | `pagine/teatro-sociale-rovigo-programma.txt` |
| Polesine – eventi | non letta: pagina quasi vuota | no |  | `pagine/polesine-eventi.txt` |
| Teatro Sociale Rovigo – stagione | ok | **sì** | 0 | `pagine/teatro-sociale-rovigo-stagione.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
