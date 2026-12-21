# Cartelloni di La Spezia letti da GitHub — 2026-12-21 01:58 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 17, 'ricerca': "per nome «['La Spezia', 'Sarzana', 'Calice al Cornoviglio', 'Lerici', 'Levanto', 'Bonassola']», provincia SP: 17 gruppi", 'abbinamento': "eventi con TicketOne: 16 su 70\neventi con TicketOne dopo i controlli: 16\nnuovi da TicketOne: 1 Counter({'Pop e altra musica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 9, già in guida con il link: 9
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
| Museo civico archeologico Ubaldo Formentini (La Spezia) – mostre | ok | **sì** | 0 | `pagine/museo-civico-archeologico-ubaldo-formentini-la-spezia-mostre.txt` |
| Oratorio della Misericordia (Sarzana) – mostre | ok | **sì** | 0 | `pagine/oratorio-della-misericordia-sarzana-mostre.txt` |
| Teatro degli Impavidi (Sarzana) – programma | ok | **sì** | 0 | `pagine/teatro-degli-impavidi-sarzana-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
