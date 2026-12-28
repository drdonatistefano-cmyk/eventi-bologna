# Cartelloni di Caserta letti da GitHub — 2026-12-28 02:59 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 10, 'ricerca': "per nome «['Caserta', 'Aversa', 'Santa Maria Capua Vetere', 'Piedimonte Matese', 'Maddaloni', 'Capua']», provincia CE: 10 gruppi", 'abbinamento': 'eventi con TicketOne: 33 su 98', 'serie_allungate': 0, 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 24, già in guida con il link: 21
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **3**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 18, pagina dell'evento letta: **10** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| FromCaserta (Caserta) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.fromcaserta.it/ | no |  | `pagine/fromcaserta-caserta-programma.txt` |
| Museo Michelangelo (Caserta) – mostre | ok | no | 0 | `pagine/museo-michelangelo-caserta-mostre.txt` |
| C'era Una Volta in America (Caserta) – programma | ok | **sì** | 0 | `pagine/c-era-una-volta-in-america-caserta-programma.txt` |
| Teatro Storico Ricciardi (Capua) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://teatroricciardi.it/programma/ | no |  | `pagine/teatro-storico-ricciardi-capua-programma.txt` |
| Aperia (Caserta) – programma | ok | no | 0 | `pagine/aperia-caserta-programma.txt` |
| Teatro Civico 14 (Caserta) – programma | ok | no | 0 | `pagine/teatro-civico-14-caserta-programma.txt` |
| Cinema Teatro Lendi (Sant'Arpino) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://teatrolendi.it/ | no |  | `pagine/cinema-teatro-lendi-sant-arpino-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
