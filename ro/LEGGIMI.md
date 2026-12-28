# Cartelloni di Rovigo letti da GitHub — 2026-12-28 02:47 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 13, 'ricerca': "per nome «['Rovigo', 'Adria', 'Porto Viro', 'Badia Polesine', 'Rosolina', 'Ariano nel Polesine']», provincia RO: 13 gruppi", 'abbinamento': 'eventi con TicketOne: 15 su 59', 'serie_allungate': 0, 'link_nuovi': 2, 'spettacoli_mancanti': 0, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 11, già in guida con il link: 10
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 1
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 6, pagina dell'evento letta: **6** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Pinacoteca dell'Accademia dei Concordi e del Seminario Vescovile a Roverella (Rovigo) – incontri | ok | no | 0 | `pagine/pinacoteca-dell-accademia-dei-concordi-e-del-seminario-vesco.txt` |
| Museo etnografico della civiltà e del lavoro in Polesine (Fratta Polesine) – mostre | ok | no | 0 | `pagine/museo-etnografico-della-civilta-e-del-lavoro-in-polesine-fra.txt` |
| Palazzo Roverella (Rovigo) – mostre | ok | no | 0 | `pagine/palazzo-roverella-rovigo-mostre.txt` |
| Teatro Sociale (Rovigo) – programma | ok | **sì** | 0 | `pagine/teatro-sociale-rovigo-programma.txt` |
| Polesine – eventi | non letta: pagina quasi vuota | no |  | `pagine/polesine-eventi.txt` |
| Teatro Sociale Rovigo – stagione | ok | no | 0 | `pagine/teatro-sociale-rovigo-stagione.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
