# Cartelloni di Foggia letti da GitHub — 2026-12-21 02:02 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 5, 'ricerca': 'per nome «[\'Foggia\', \'San Severo\', \'Manfredonia\', \'Cerignola\', \'Lucera\', "Monte Sant\'Angelo"]», provincia FG: 5 gruppi', 'abbinamento': 'eventi con TicketOne: 7 su 72\neventi con TicketOne dopo i controlli: 7\nnuovi da TicketOne: 0 Counter()', 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 2, già in guida con il link: 2
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **7** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo dell'Arte e delle Tradizioni Popolari (San Giovanni Rotondo) – mostre | ok | no | 0 | `pagine/museo-dell-arte-e-delle-tradizioni-popolari-san-giovanni-rot.txt` |
| Teatro comunale Umberto Giordano (Foggia) – programma | ok | **sì** | 0 | `pagine/teatro-comunale-umberto-giordano-foggia-programma.txt` |
| Anfiteatro Marina Del Gargano (Manfredonia) – programma | ok | no | 0 | `pagine/anfiteatro-marina-del-gargano-manfredonia-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
