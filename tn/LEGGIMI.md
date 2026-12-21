# Cartelloni di Trento letti da GitHub — 2026-12-21 01:14 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **5** in `candidati.json`
- TicketOne: {'gruppi': 55, 'ricerca': "per nome «['Trento', 'Rovereto', 'Riva del Garda', 'Pergine Valsugana', 'Borgo Valsugana', 'Levico Terme']», provincia TN: 55 gruppi", 'abbinamento': "eventi con TicketOne: 59 su 86\neventi con TicketOne dopo i controlli: 59\nnuovi da TicketOne: 5 Counter({'Pop e altra musica/': 3, 'Teatro/Musical': 1, 'Teatro/Comicità': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 5}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 38, già in guida con il link: 33
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 1
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **7** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca della Fondazione - Museo Storico del Trentino (Trento) – incontri | ok | **sì** | 0 | `pagine/biblioteca-della-fondazione-museo-storico-del-trentino-trent.txt` |
| PalaLevico (Levico Terme) – programma | ok | no | 0 | `pagine/palalevico-levico-terme-programma.txt` |
| Casa della Musica (Madruzzo) – programma | ok | **sì** | 0 | `pagine/casa-della-musica-madruzzo-programma.txt` |
| Castel Caldes (Caldes) – mostre | ok | **sì** | 0 | `pagine/castel-caldes-caldes-mostre.txt` |
| Museo storico e pinacoteca della Magnifica Comunità Cavalese (Cavalese) – mostre | ok | no | 0 | `pagine/museo-storico-e-pinacoteca-della-magnifica-comunita-cavalese.txt` |
| Palazzo Assessorile (Cles) – mostre | ok | no | 0 | `pagine/palazzo-assessorile-cles-mostre.txt` |
| Accesso Parco Archeo Natura (Palafitte di Fiavé) (Fiavé) – mostre | ok | no | 0 | `pagine/accesso-parco-archeo-natura-palafitte-di-fiave-fiave-mostre.txt` |
| La Gran Vera: museo prima guerra mondiale (Moena) – mostre | ok | no | 0 | `pagine/la-gran-vera-museo-prima-guerra-mondiale-moena-mostre.txt` |
| Ecomuseo del Tesino terra di viaggiatori (Ospedaletto) – mostre | ok | **sì** | 0 | `pagine/ecomuseo-del-tesino-terra-di-viaggiatori-ospedaletto-mostre.txt` |
| Museo Casa De Gasperi (Pieve Tesino) – mostre | ok | no | 0 | `pagine/museo-casa-de-gasperi-pieve-tesino-mostre.txt` |
| Reptiland - Galleria di Scienze Naturali e Centro Erpetologico (Riva del Garda) – mostre | ok | no | 0 | `pagine/reptiland-galleria-di-scienze-naturali-e-centro-erpetologico.txt` |
| Museo Storico Italiano della Guerra (Rovereto) – mostre | ok | **sì** | 0 | `pagine/museo-storico-italiano-della-guerra-rovereto-mostre.txt` |
| Museo civico di Rovereto (Rovereto) – mostre | ok | **sì** | 0 | `pagine/museo-civico-di-rovereto-rovereto-mostre.txt` |
| Centro glaciologico Julius Pajer (Spiazzo) – mostre | ok | **sì** | 0 | `pagine/centro-glaciologico-julius-pajer-spiazzo-mostre.txt` |
| Gallerie di Piedicastello (Trento) – mostre | ok | no | 0 | `pagine/gallerie-di-piedicastello-trento-mostre.txt` |
| Palazzo delle Albere (Trento) – mostre | ok | **sì** | 0 | `pagine/palazzo-delle-albere-trento-mostre.txt` |
| Vigilianum - Polo Culturale Diocesano (Trento) – mostre | ok | **sì** | 0 | `pagine/vigilianum-polo-culturale-diocesano-trento-mostre.txt` |
| Ideadanza (Cles) – programma | ok | no | 0 | `pagine/ideadanza-cles-programma.txt` |
| Centro culturale di Locca (Ledro) – programma | ok | **sì** | 0 | `pagine/centro-culturale-di-locca-ledro-programma.txt` |
| Teatro comunale Riccardo Zandonai (Rovereto) – programma | ok | **sì** | 0 | `pagine/teatro-comunale-riccardo-zandonai-rovereto-programma.txt` |
| Spazio PierA (Trento) – programma | ok | **sì** | 0 | `pagine/spazio-piera-trento-programma.txt` |
| Teatro Benvenuto Cuminetti (Trento) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.centrosantachiara.it/spettacoli/calendariospettaco | no |  | `pagine/teatro-benvenuto-cuminetti-trento-programma.txt` |
| Teatro di Meano (Trento) – programma | ok | **sì** | 1 | `pagine/teatro-di-meano-trento-programma.txt` |
| Cinema Teatro Concordia (Volano) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.cinemavolano.com/ | no |  | `pagine/cinema-teatro-concordia-volano-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
