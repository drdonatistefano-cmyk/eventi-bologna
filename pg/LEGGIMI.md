# Cartelloni di Perugia letti da GitHub — 2026-12-21 01:48 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **5** in `candidati.json`
- TicketOne: {'gruppi': 76, 'ricerca': "per nome «['Perugia', 'Spoleto', 'Città di Castello', 'Assisi', 'Gubbio', 'Todi']», provincia PG: 76 gruppi", 'abbinamento': "eventi con TicketOne: 93 su 114\neventi con TicketOne dopo i controlli: 93\nnuovi da TicketOne: 5 Counter({'Pop e altra musica/': 3, 'Jazz/': 2})", 'link_nuovi': 1, 'spettacoli_mancanti': 5, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 40, già in guida con il link: 39
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 2

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 5, pagina dell'evento letta: **3** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| PostModernissimo (Perugia) – eventi dal vivo | ok | no | 0 | `pagine/postmodernissimo-perugia-eventi-dal-vivo.txt` |
| Villa Taticchi (Perugia) – programma | ok | no | 0 | `pagine/villa-taticchi-perugia-programma.txt` |
| Museo del Tesoro della Basilica di San Francesco e Collezione Perkins (Assisi) – mostre | ok | **sì** | 0 | `pagine/museo-del-tesoro-della-basilica-di-san-francesco-e-collezion.txt` |
| Museo di San Pietro e cripta di San Vittorino (Assisi) – mostre | ok | no | 0 | `pagine/museo-di-san-pietro-e-cripta-di-san-vittorino-assisi-mostre.txt` |
| Museo missionario multimediale d'Europa (Assisi) – mostre | ok | **sì** | 0 | `pagine/museo-missionario-multimediale-d-europa-assisi-mostre.txt` |
| circuito museale aperto: Palazzo della Corgna e fortezza medievale (Castiglione del Lago) – mostre | ok | **sì** | 0 | `pagine/circuito-museale-aperto-palazzo-della-corgna-e-fortezza-medi.txt` |
| Museo delle Tradizioni Popolari (Città di Castello) – mostre | ok | no | 0 | `pagine/museo-delle-tradizioni-popolari-citta-di-castello-mostre.txt` |
| Pinacoteca comunale di Città di Castello (Città di Castello) – mostre | ok | no | 0 | `pagine/pinacoteca-comunale-di-citta-di-castello-citta-di-castello-m.txt` |
| raccolta fermodellistica Gioacchino Capelletti (Città di Castello) – mostre | ok | **sì** | 0 | `pagine/raccolta-fermodellistica-gioacchino-capelletti-citta-di-cast.txt` |
| Museo della Pievania "Giuseppe Laudati" (Corciano) – mostre | ok | **sì** | 0 | `pagine/museo-della-pievania-giuseppe-laudati-corciano-mostre.txt` |
| Fondazione ceramica contemporanea d'autore "Alviero Moretti" (Deruta) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museoceramicadideruta.it/it/eventi-museo-cer | no |  | `pagine/fondazione-ceramica-contemporanea-d-autore-alviero-moretti-d.txt` |
| Casa di Sant'Ubaldo (Gubbio) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.palazzodeiconsoli.it/news-eventi/ | no |  | `pagine/casa-di-sant-ubaldo-gubbio-mostre.txt` |
| Collezione Etnografica Sulle Americhe "Gerardo Bamonte" (Perugia) – mostre | ok | no | 0 | `pagine/collezione-etnografica-sulle-americhe-gerardo-bamonte-perugi.txt` |
| Museo del Vetro (Glass) (Piegaro) – mostre | ok | no | 0 | `pagine/museo-del-vetro-glass-piegaro-mostre.txt` |
| Museo delle Scienze e del Territorio (Spoleto) – mostre | ok | no | 0 | `pagine/museo-delle-scienze-e-del-territorio-spoleto-mostre.txt` |
| Museo Comunale di Santa Croce (Umbertide) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/luogo/museo-civico-di-santa-croce | no |  | `pagine/museo-comunale-di-santa-croce-umbertide-mostre.txt` |
| Teatro Excelsior (Bettona) – programma | ok | no | 0 | `pagine/teatro-excelsior-bettona-programma.txt` |
| Teatro Luca Ronconi (Gubbio) – programma | ok | **sì** | 0 | `pagine/teatro-luca-ronconi-gubbio-programma.txt` |
| Teatro Morlacchi (Perugia) – programma | ok | **sì** | 0 | `pagine/teatro-morlacchi-perugia-programma.txt` |
| Teatro Subasio (Spello) – programma | ok | no | 0 | `pagine/teatro-subasio-spello-programma.txt` |
| teatro comunale Giuseppe Manini (Spoleto) – programma | ok | **sì** | 0 | `pagine/teatro-comunale-giuseppe-manini-spoleto-programma.txt` |
| Teatro Comunale (Todi) – programma | ok | **sì** | 0 | `pagine/teatro-comunale-todi-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
