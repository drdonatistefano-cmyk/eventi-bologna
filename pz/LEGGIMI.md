# Cartelloni di Potenza letti da GitHub — 2026-12-21 02:15 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 4, 'ricerca': "per nome «['Potenza', 'Moliterno', 'Melfi', 'San Severino Lucano', 'Tito', 'Latronico']», provincia PZ: 4 gruppi", 'abbinamento': "eventi con TicketOne: 3 su 17\neventi con TicketOne dopo i controlli: 3\nnuovi da TicketOne: 1 Counter({'Pop e altra musica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 3, già in guida con il link: 2
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 1, pagina dell'evento letta: **1** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Cineteatro Don Bosco (Potenza) – eventi dal vivo | ok | **sì** | 0 | `pagine/cineteatro-don-bosco-potenza-eventi-dal-vivo.txt` |
| Biblioteca centralizzata CNR dell'Area della ricerca di Potenza (Tito) – incontri | ok | **sì** | 0 | `pagine/biblioteca-centralizzata-cnr-dell-area-della-ricerca-di-pote.txt` |
| Museo archeologico nazionale del melfese (Melfi) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://melfivenosa.cultura.gov.it/eventi/ | no |  | `pagine/museo-archeologico-nazionale-del-melfese-melfi-mostre.txt` |
| Casa delle Muse di Sinisgalli - Fondazione Leonardo Sinisgalli (Montemurro) – mostre | ok | **sì** | 0 | `pagine/casa-delle-muse-di-sinisgalli-fondazione-leonardo-sinisgalli.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
