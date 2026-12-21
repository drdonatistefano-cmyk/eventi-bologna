# Cartelloni di Caserta letti da GitHub — 2026-12-21 02:00 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 10, 'ricerca': "per nome «['Caserta', 'Aversa', 'Santa Maria Capua Vetere', 'Piedimonte Matese', 'Maddaloni', 'Capua']», provincia CE: 10 gruppi", 'abbinamento': "eventi con TicketOne: 16 su 47\neventi con TicketOne dopo i controlli: 16\nnuovi da TicketOne: 1 Counter({'Pop e altra musica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 12, già in guida con il link: 11
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **1**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 8, pagina dell'evento letta: **5** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| FromCaserta (Caserta) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.fromcaserta.it/ | no |  | `pagine/fromcaserta-caserta-programma.txt` |
| Museo Michelangelo (Caserta) – mostre | ok | **sì** | 0 | `pagine/museo-michelangelo-caserta-mostre.txt` |
| C'era Una Volta in America (Caserta) – programma | ok | **sì** | 0 | `pagine/c-era-una-volta-in-america-caserta-programma.txt` |
| Teatro Storico Ricciardi (Capua) – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-storico-ricciardi-capua-programma.txt` |
| Aperia (Caserta) – programma | ok | **sì** | 0 | `pagine/aperia-caserta-programma.txt` |
| Teatro Civico 14 (Caserta) – programma | ok | **sì** | 0 | `pagine/teatro-civico-14-caserta-programma.txt` |
| Cinema Teatro Lendi (Sant'Arpino) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://teatrolendi.it/ | no |  | `pagine/cinema-teatro-lendi-sant-arpino-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
