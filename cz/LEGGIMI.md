# Cartelloni di Catanzaro letti da GitHub — 2026-12-21 02:00 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **7** in `candidati.json`
- TicketOne: {'gruppi': 21, 'ricerca': "per nome «['Catanzaro', 'Lamezia Terme', 'Soverato', 'Borgia', 'Tiriolo', 'Taverna']», provincia CZ: 21 gruppi", 'abbinamento': "eventi con TicketOne: 16 su 40\neventi con TicketOne dopo i controlli: 16\nnuovi da TicketOne: 7 Counter({'Pop e altra musica/': 6, 'Classica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 7}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 15, già in guida con il link: 8
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 3, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Cinema Teatro Comunale (Catanzaro) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-comunale-catanzaro-programma.txt` |
| Teatro Politeama (Catanzaro) – programma | ok | **sì** | 0 | `pagine/teatro-politeama-catanzaro-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
