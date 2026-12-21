# Cartelloni di Ragusa letti da GitHub — 2026-12-21 02:06 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 12, 'ricerca': "per nome «['Ragusa', 'Modica', 'Vittoria', 'Scicli', 'Pozzallo', 'Comiso']», provincia RG: 12 gruppi", 'abbinamento': "eventi con TicketOne: 9 su 10\neventi con TicketOne dopo i controlli: 9\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 2, 'Teatro/Musical': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 6, già in guida con il link: 3
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 1

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 0, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo d'Arte Contemporanea del Carmine - MACC (Scicli) – mostre | ok | no | 0 | `pagine/museo-d-arte-contemporanea-del-carmine-macc-scicli-mostre.txt` |
| Biblioteca Fulvio Stanganelli (Comiso) – incontri | ok | **sì** | 0 | `pagine/biblioteca-fulvio-stanganelli-comiso-incontri.txt` |
| Museo civico di storia naturale di Comiso (Comiso) – mostre | ok | no | 0 | `pagine/museo-civico-di-storia-naturale-di-comiso-comiso-mostre.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
