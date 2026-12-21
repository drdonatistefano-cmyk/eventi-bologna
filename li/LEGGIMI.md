# Cartelloni di Livorno letti da GitHub — 2026-12-21 01:37 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **5** in `candidati.json`
- TicketOne: {'gruppi': 50, 'ricerca': "per nome «['Livorno', 'Collesalvetti', 'Portoferraio', 'Cecina', 'Rosignano Marittimo', 'Castagneto Carducci']», provincia LI: 50 gruppi", 'abbinamento': "eventi con TicketOne: 59 su 89\neventi con TicketOne dopo i controlli: 59\nnuovi da TicketOne: 5 Counter({'Pop e altra musica/': 3, 'Teatro/Prosa': 2})", 'link_nuovi': 1, 'spettacoli_mancanti': 5, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 36, già in guida con il link: 32
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **1** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Centro macchia verde - Sezione della Biblioteca comunale (Collesalvetti) – incontri | ok | **sì** | 0 | `pagine/centro-macchia-verde-sezione-della-biblioteca-comunale-colle.txt` |
| Museo di storia naturale del Mediterraneo (Livorno) – mostre | ok | **sì** | 0 | `pagine/museo-di-storia-naturale-del-mediterraneo-livorno-mostre.txt` |
| Mum - Museo Mineralogico e Gemmologico Luigi Celleri di San Piero In Campo (Marciana) – mostre | ok | **sì** | 0 | `pagine/mum-museo-mineralogico-e-gemmologico-luigi-celleri-di-san-pi.txt` |
| Museo archeologico nazionale di Castiglioncello (Rosignano Marittimo) – mostre | ok | **sì** | 0 | `pagine/museo-archeologico-nazionale-di-castiglioncello-rosignano-ma.txt` |
| Teatro Carlo Goldoni (Collesalvetti) – programma | ok | **sì** | 0 | `pagine/teatro-carlo-goldoni-collesalvetti-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
