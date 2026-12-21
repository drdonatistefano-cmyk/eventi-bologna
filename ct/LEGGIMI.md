# Cartelloni di Catania letti da GitHub — 2026-12-21 02:05 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **19** in `candidati.json`
- TicketOne: {'gruppi': 74, 'ricerca': 'per nome «[\'Catania\', \'Acireale\', "Sant\'Agata li Battiati", \'Caltagirone\', \'Giarre\', \'Misterbianco\']», provincia CT: 74 gruppi', 'abbinamento': "eventi con TicketOne: 83 su 119\neventi con TicketOne dopo i controlli: 83\nnuovi da TicketOne: 11 Counter({'Pop e altra musica/': 10, 'Teatro/Musical': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 11}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 47, già in guida con il link: 40
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 2

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 16, pagina dell'evento letta: **11** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca delle Scienze dell'Antichità, Filologico-letterarie e Storico-artistiche (Catania) – incontri | ok | **sì** | 0 | `pagine/biblioteca-delle-scienze-dell-antichita-filologico-letterari.txt` |
| Teatro Massimo Vincenzo Bellini (Catania) – incontri | ok | **sì** | 0 | `pagine/teatro-massimo-vincenzo-bellini-catania-incontri.txt` |
| Teatro Metropolitan (Catania) – eventi dal vivo | ok | **sì** | 0 | `pagine/teatro-metropolitan-catania-eventi-dal-vivo.txt` |
| Galleria civica d'arte moderna e contemporanea di Caltagirone (Caltagirone) – mostre | ok | **sì** | 0 | `pagine/galleria-civica-d-arte-moderna-e-contemporanea-di-caltagiron.txt` |
| Museo Diocesano (Catania) – mostre | ok | no | 0 | `pagine/museo-diocesano-catania-mostre.txt` |
| Palazzo Biscari (Catania) – mostre | ok | no | 0 | `pagine/palazzo-biscari-catania-mostre.txt` |
| Centro culturale contemporanee Zō (Sant'Agata li Battiati) – programma | ok | **sì** | 8 | `pagine/centro-culturale-contemporanee-zo-sant-agata-li-battiati-pro.txt` |
| Officine Culturali (Sant'Agata li Battiati) – programma | ok | **sì** | 0 | `pagine/officine-culturali-sant-agata-li-battiati-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
