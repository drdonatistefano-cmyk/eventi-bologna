# Cartelloni di Asti letti da GitHub — 2026-12-21 01:54 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 20, 'ricerca': 'per nome «[\'Asti\', \'Castelnuovo Don Bosco\', \'Nizza Monferrato\', \'Canelli\', "Costigliole d\'Asti", \'Monastero Bormida\']», provincia AT: 20 gruppi', 'abbinamento': "eventi con TicketOne: 20 su 41\neventi con TicketOne dopo i controlli: 20\nnuovi da TicketOne: 1 Counter({'Pop e altra musica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 10, già in guida con il link: 9
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 2, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca del Seminario Vescovile di Asti (Asti) – incontri | ok | **sì** | 0 | `pagine/biblioteca-del-seminario-vescovile-di-asti-asti-incontri.txt` |
| Istituto per la Storia della Resistenza (Asti) – incontri | ok | **sì** | 0 | `pagine/istituto-per-la-storia-della-resistenza-asti-incontri.txt` |
| Museo Diocesano San Giovanni (Asti) – eventi dal vivo | ok | **sì** | 0 | `pagine/museo-diocesano-san-giovanni-asti-eventi-dal-vivo.txt` |
| Torre Troyana (Asti) – mostre | ok | **sì** | 0 | `pagine/torre-troyana-asti-mostre.txt` |
| Teatro Vittorio Alfieri (Asti) – programma | ok | **sì** | 10 | `pagine/teatro-vittorio-alfieri-asti-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
