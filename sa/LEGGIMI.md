# Cartelloni di Salerno letti da GitHub — 2026-12-21 02:11 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **8** in `candidati.json`
- TicketOne: {'gruppi': 30, 'ricerca': 'per nome «[\'Salerno\', \'Pagani\', "Cava de\' Tirreni", \'Agropoli\', \'Amalfi\', \'Nocera Inferiore\']», provincia SA: 30 gruppi', 'abbinamento': "eventi con TicketOne: 27 su 50\neventi con TicketOne dopo i controlli: 27\nnuovi da TicketOne: 8 Counter({'Pop e altra musica/': 8})", 'link_nuovi': 0, 'spettacoli_mancanti': 8}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 24, già in guida con il link: 19
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 13, pagina dell'evento letta: **11** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo - Itinerario della Memoria e della Pace - Centro studi Giovanni Palatucci (Campagna) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-itinerario-della-memoria-e-della-pace-centro-studi-gio.txt` |
| grotte di Castelcivita (Castelcivita) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.grottedicastelcivita.com/eventi/ | no |  | `pagine/grotte-di-castelcivita-castelcivita-mostre.txt` |
| Museo archeologico romano (Positano) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-archeologico-romano-positano-mostre.txt` |
| Museo delle erbe e delle antiche coltivazioni (Teggiano) – mostre | ok | **sì** | 0 | `pagine/museo-delle-erbe-e-delle-antiche-coltivazioni-teggiano-mostr.txt` |
| Teatro San Francesco (Scafati) – programma | ok | **sì** | 0 | `pagine/teatro-san-francesco-scafati-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
