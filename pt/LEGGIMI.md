# Cartelloni di Pistoia letti da GitHub — 2026-12-21 01:27 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **55** in `candidati.json`
- TicketOne: {'gruppi': 54, 'ricerca': "per nome «['Pistoia', 'Montecatini Terme', 'Pescia', 'San Marcello Piteglio', 'Monsummano Terme', 'Quarrata']», provincia PT: 54 gruppi", 'abbinamento': "eventi con TicketOne: 4 su 48\neventi con TicketOne dopo i controlli: 4\nnuovi da TicketOne: 55 Counter({'Teatro/Prosa': 25, 'Pop e altra musica/': 11, 'Teatro/Musical': 10, 'Teatro/Comicità': 5, 'Teatro/Danza': 3, 'Teatro/Incontro': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 55}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 41, già in guida con il link: 1
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 3
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 2, pagina dell'evento letta: **1** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca della Camera di Commercio, Industria Artigianato e Agricoltura di Pistoia (Pistoia) – incontri | ok | **sì** | 0 | `pagine/biblioteca-della-camera-di-commercio-industria-artigianato-e.txt` |
| Ecomuseo della Montagna Pistoiese - Polo Didattico Naturalistico di Fontana Vaccaia (Abetone Cutigliano) – mostre | ok | **sì** | 0 | `pagine/ecomuseo-della-montagna-pistoiese-polo-didattico-naturalisti.txt` |
| Casa-Studio Fernando Melani (Pistoia) – mostre | ok | no | 0 | `pagine/casa-studio-fernando-melani-pistoia-mostre.txt` |
| Palazzo e Collezione De' Rossi e Palazzo Buontalenti (Pistoia) – mostre | ok | no | 0 | `pagine/palazzo-e-collezione-de-rossi-e-palazzo-buontalenti-pistoia-.txt` |
| Ecomuseo della Montagna Pistoiese - Museo Diocesano d'Arte Sacra e Polo Didattico della Religiosità Popolare di Popiglio (San Marcello Piteglio) – mostre | ok | no | 0 | `pagine/ecomuseo-della-montagna-pistoiese-museo-diocesano-d-arte-sac.txt` |
| Fondazione nazionale "Carlo Collodi" (Pescia) – programma | ok | **sì** | 0 | `pagine/fondazione-nazionale-carlo-collodi-pescia-programma.txt` |
| Piccolo Teatro Mauro Bolognini (Pistoia) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.teatridipistoia.it/luoghi/teatro-bolognini/ | no |  | `pagine/piccolo-teatro-mauro-bolognini-pistoia-programma.txt` |
| Teatro Nazionale (Quarrata) – programma | ok | **sì** | 0 | `pagine/teatro-nazionale-quarrata-programma.txt` |
| Tenuta di Groppoli (Pistoia) – programma | non letta: Error: Page.goto: net::ERR_CERT_COMMON_NAME_INVALID at https://www.groppoli.com/ | no |  | `pagine/tenuta-di-groppoli-pistoia-programma.txt` |
| Teatrino Gatteschi (Pistoia) – programma | ok | no | 0 | `pagine/teatrino-gatteschi-pistoia-programma.txt` |
| Teatro Verdi (Montecatini Terme) – programma | ok | **sì** | 0 | `pagine/teatro-verdi-montecatini-terme-programma.txt` |
| Visit Tuscany – calendario | ok | **sì** | 0 | `pagine/visit-tuscany-calendario.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
