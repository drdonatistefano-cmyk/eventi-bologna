# Cartelloni di La Spezia letti da GitHub — 2026-12-28 03:13 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 16, 'ricerca': "per nome «['La Spezia', 'Sarzana', 'Calice al Cornoviglio', 'Lerici', 'Levanto', 'Bonassola']», provincia SP: 16 gruppi", 'abbinamento': 'eventi con TicketOne: 16 su 67', 'serie_allungate': 0, 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 12, già in guida con il link: 12
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 9, pagina dell'evento letta: **9** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo civico archeologico Ubaldo Formentini (La Spezia) – mostre | ok | no | 0 | `pagine/museo-civico-archeologico-ubaldo-formentini-la-spezia-mostre.txt` |
| Oratorio della Misericordia (Sarzana) – mostre | ok | **sì** | 0 | `pagine/oratorio-della-misericordia-sarzana-mostre.txt` |
| Teatro degli Impavidi (Sarzana) – programma | ok | **sì** | 0 | `pagine/teatro-degli-impavidi-sarzana-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
