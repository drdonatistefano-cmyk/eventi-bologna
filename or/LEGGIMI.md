# Cartelloni di Oristano letti da GitHub — 2026-12-21 01:23 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 1, 'ricerca': "per nome «['Oristano', 'Bosa', 'Nurachi', 'Masullas', 'Boroneddu', 'Fordongianus']», provincia OR: 1 gruppi", 'abbinamento': 'eventi con TicketOne: 1 su 15\neventi con TicketOne dopo i controlli: 1\nnuovi da TicketOne: 0 Counter()', 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 0, già in guida con il link: 0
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
| Biblioteca Sede Decentrata di Donigala Fenughedu (Oristano) – incontri | ok | no | 0 | `pagine/biblioteca-sede-decentrata-di-donigala-fenughedu-oristano-in.txt` |
| Museo dell'immagine e del design interattivo (Norbello) – mostre | ok | no | 0 | `pagine/museo-dell-immagine-e-del-design-interattivo-norbello-mostre.txt` |
| Museo archeologico comunale Giovanni Marongiu (Nurachi) – mostre | ok | no | 0 | `pagine/museo-archeologico-comunale-giovanni-marongiu-nurachi-mostre.txt` |
| Museum Antiquarium Arborese (Oristano) – mostre | ok | no | 0 | `pagine/museum-antiquarium-arborese-oristano-mostre.txt` |
| Comune di Oristano – eventi | ok | **sì** | 0 | `pagine/comune-di-oristano-eventi.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
