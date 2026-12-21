# Cartelloni di Pesaro e Urbino letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 11, 'ricerca': "per nome «['Pesaro e Urbino', 'Pesaro', 'Fano', 'Urbino', 'Acqualagna', 'Gradara', 'Colli al Metauro']», provincia PU: 11 gruppi", 'abbinamento': "eventi con TicketOne: 9 su 46\neventi con TicketOne dopo i controlli: 9\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 3})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 6, già in guida con il link: 5
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 0, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca comunale Federiciana (Fano) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-federiciana-fano-incontri.txt` |
| Biblioteca Archivio "Vittorio Bobbato" (Pesaro) – incontri | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.comune.pesaro.pu.it/novita-in-comune/eventi/ | no |  | `pagine/biblioteca-archivio-vittorio-bobbato-pesaro-incontri.txt` |
| Museo Diocesano di Fano (Fano) – mostre | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/museo-diocesano-di-fano-fano-mostre.txt` |
| MARV - Museo d'arte Rubini Vesin (Gradara) – mostre | ok | no | 0 | `pagine/marv-museo-d-arte-rubini-vesin-gradara-mostre.txt` |
| Museo dei Bronzi Dorati e della Città di Pergola (Pergola) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-dei-bronzi-dorati-e-della-citta-di-pergola-pergola-mos.txt` |
| Museo della marineria Washington Patrignani (Pesaro) – mostre | ok | **sì** | 0 | `pagine/museo-della-marineria-washington-patrignani-pesaro-mostre.txt` |
| area archeologica di via dell'Abbondanza (Pesaro) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://pesaromusei.it/mostre/ | no |  | `pagine/area-archeologica-di-via-dell-abbondanza-pesaro-mostre.txt` |
| Teatro della Fortuna (Fano) – programma | ok | no | 0 | `pagine/teatro-della-fortuna-fano-programma.txt` |
| Conventino di Gradara (Gradara) – programma | non letta: pagina quasi vuota | no |  | `pagine/conventino-di-gradara-gradara-programma.txt` |
| Cinema Teatro Santa Caterina (Mondavio) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-santa-caterina-mondavio-programma.txt` |
| Maxi Dancing Tris (Sant'Ippolito) – programma | non letta: pagina quasi vuota | no |  | `pagine/maxi-dancing-tris-sant-ippolito-programma.txt` |
| Teatro Comunale (Cagli) – programma | ok | no | 0 | `pagine/teatro-comunale-cagli-programma.txt` |
| Baia Imperiale (Gabicce Mare) – programma | ok | no | 0 | `pagine/baia-imperiale-gabicce-mare-programma.txt` |
| Teatro comunale Angelo Battelli (Macerata Feltria) – programma | ok | no | 0 | `pagine/teatro-comunale-angelo-battelli-macerata-feltria-programma.txt` |
| Teatro sperimentale "Odoardo Giansanti" (Pesaro) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.comune.pesaro.pu.it/cultura/teatri-arene-e-s | no |  | `pagine/teatro-sperimentale-odoardo-giansanti-pesaro-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
