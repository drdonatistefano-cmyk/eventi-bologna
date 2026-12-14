# Cartelloni di Forlì-Cesena letti da GitHub — 2026-12-14 09:57 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **4** in `candidati.json`
- TicketOne: {'gruppi': 36, 'ricerca': "per nome «['Forlì', 'Cesena', 'Cesenatico']», provincia FC: 36 gruppi", 'abbinamento': "eventi con TicketOne: 33 su 47\neventi con TicketOne dopo i controlli: 33\nnuovi da TicketOne: 4 Counter({'Teatro/Prosa': 2, 'Pop e altra musica/': 2})", 'link_nuovi': 1, 'spettacoli_mancanti': 4, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 20, già in guida con il link: 18
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 6, pagina dell'evento letta: **5** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Accademia Perduta Romagna Teatri (Teatro Diego Fabbri, Forlì) | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/accademia-perduta-romagna-teatri-teatro-diego-fabbri-forli.txt` |
| ERT a Cesena (Teatro Bonci) | non letta: pagina quasi vuota | no |  | `pagine/ert-a-cesena-teatro-bonci.txt` |
| Mentelocale – cosa fare a Forlì-Cesena | ok | **sì** | 0 | `pagine/mentelocale-cosa-fare-a-forli-cesena.txt` |
| Accademia Perduta – Teatro Diego Fabbri, Forlì | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/accademia-perduta-teatro-diego-fabbri-forli.txt` |
| Songkick – concerti a Forlì e provincia | ok | no |  | `pagine/songkick-concerti-a-forli-e-provincia.txt` |
| Songkick – Vidia Rock Club (Cesena) | ok | no |  | `pagine/songkick-vidia-rock-club-cesena.txt` |
| Visit Romagna – eventi di tutta la Romagna | ok | no | 0 | `pagine/visit-romagna-eventi-di-tutta-la-romagna.txt` |
| Teatro comunale (Gambettola) – programma | ok | **sì** | 0 | `pagine/teatro-comunale-gambettola-programma.txt` |
| Teatro Errico Petrella (Longiano) – programma | ok | no | 0 | `pagine/teatro-errico-petrella-longiano-programma.txt` |
| Museo e biblioteca F. Renzi (Borghi) – mostre | ok | **sì** | 0 | `pagine/museo-e-biblioteca-f-renzi-borghi-mostre.txt` |
| Museo della Marineria di Cesenatico (Cesenatico) – mostre | ok | no | 0 | `pagine/museo-della-marineria-di-cesenatico-cesenatico-mostre.txt` |
| Museo Archeologico Civico "Tobia Aldini" (Forlimpopoli) – mostre | ok | no | 0 | `pagine/museo-archeologico-civico-tobia-aldini-forlimpopoli-mostre.txt` |
| Basilica di San Pellegrino Laziosi (Forlì) – visite guidate | ok | **sì** | 0 | `pagine/basilica-di-san-pellegrino-laziosi-forli-visite-guidate.txt` |
| Mentelocale Forlì-Cesena – itinerari | ok | no | 0 | `pagine/mentelocale-forli-cesena-itinerari.txt` |
| Mentelocale Forlì-Cesena – itinerari | ok | **sì** | 0 | `pagine/mentelocale-forli-cesena-itinerari.txt` |
| Ministero della Cultura – eventi | ok | **sì** | 0 | `pagine/ministero-della-cultura-eventi.txt` |
