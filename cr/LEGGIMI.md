# Cartelloni di Cremona letti da GitHub — 2026-12-28 03:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **13** in `candidati.json`
- TicketOne: {'gruppi': 47, 'ricerca': "per nome «['Cremona', 'Crema', 'Soncino', 'Castelleone', 'Martignana di Po', 'Ostiano']», provincia CR: 47 gruppi", 'abbinamento': 'eventi con TicketOne: 52 su 117', 'serie_allungate': 0, 'link_nuovi': 7, 'spettacoli_mancanti': 0, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 46, già in guida con il link: 46
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **4** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca del Seminario Vescovile di Cremona (Cremona) – incontri | ok | **sì** | 0 | `pagine/biblioteca-del-seminario-vescovile-di-cremona-cremona-incont.txt` |
| Multisala Portanova (Crema) – eventi dal vivo | ok | **sì** | 0 | `pagine/multisala-portanova-crema-eventi-dal-vivo.txt` |
| Museo del bijou (Casalmaggiore) – mostre | ok | **sì** | 0 | `pagine/museo-del-bijou-casalmaggiore-mostre.txt` |
| Museo civico Ala Ponzone - Museo di storia naturale (Cremona) – mostre | ok | no | 0 | `pagine/museo-civico-ala-ponzone-museo-di-storia-naturale-cremona-mo.txt` |
| Palazzo Mina Bolzesi (Cremona) – mostre | ok | **sì** | 13 | `pagine/palazzo-mina-bolzesi-cremona-mostre.txt` |
| Teatro San Domenico (Crema) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://teatrosandomenico.com/ | no |  | `pagine/teatro-san-domenico-crema-programma.txt` |
| Teatro Ponchielli (Cremona) – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-ponchielli-cremona-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
