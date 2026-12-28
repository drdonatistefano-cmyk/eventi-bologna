# Cartelloni di Rieti letti da GitHub — 2026-12-28 03:14 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 15, 'ricerca': "per nome «['Rieti', 'Amatrice', 'Fara in Sabina', 'Leonessa', 'Poggio Mirteto', 'Antrodoco']», provincia RI: 15 gruppi", 'abbinamento': 'eventi con TicketOne: 14 su 28', 'serie_allungate': 0, 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 13, già in guida con il link: 11
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **2**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 5, pagina dell'evento letta: **3** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo della citta' Lin Delija e Carlo Cesidi Antrodoco (Antrodoco) – mostre | ok | no | 0 | `pagine/museo-della-citta-lin-delija-e-carlo-cesidi-antrodoco-antrod.txt` |
| Museo Internazionale del Presepe (Greccio) – mostre | ok | **sì** | 0 | `pagine/museo-internazionale-del-presepe-greccio-mostre.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
