# Cartelloni di Agrigento letti da GitHub — 2026-12-21 01:51 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 12, 'ricerca': "per nome «['Agrigento', 'Sciacca', 'Canicattì', 'Sambuca di Sicilia', 'Licata', 'Racalmuto']», provincia AG: 12 gruppi", 'abbinamento': "eventi con TicketOne: 13 su 16\neventi con TicketOne dopo i controlli: 13\nnuovi da TicketOne: 1 Counter({'Teatro/Musical': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 11, già in guida con il link: 11
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 1, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Eplanet Le Vigne (Castrofilippo) – eventi dal vivo | ok | **sì** | 0 | `pagine/eplanet-le-vigne-castrofilippo-eventi-dal-vivo.txt` |
| Casa museo Carmelo Cammarata (Bivona) – mostre | ok | no | 0 | `pagine/casa-museo-carmelo-cammarata-bivona-mostre.txt` |
| Antiquarium di Eraclea Minoa (Cattolica Eraclea) – mostre | ok | no | 0 | `pagine/antiquarium-di-eraclea-minoa-cattolica-eraclea-mostre.txt` |
| Teatro Pirandello Agrigento | ok | no | 0 | `pagine/teatro-pirandello-agrigento.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
