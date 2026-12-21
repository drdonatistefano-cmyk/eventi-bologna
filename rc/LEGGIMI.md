# Cartelloni di Reggio Calabria letti da GitHub — 2026-12-21 01:13 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 23, 'ricerca': "per nome «['Reggio Calabria', 'Reggio di Calabria', 'Palmi', 'Locri', 'Cittanova', 'Melito di Porto Salvo', 'Polistena']», provincia RC: 23 gruppi", 'abbinamento': "eventi con TicketOne: 23 su 54\neventi con TicketOne dopo i controlli: 23\nnuovi da TicketOne: 3 Counter({'Jazz/': 1, 'Teatro/Comicità': 1, 'Pop e altra musica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 11, già in guida con il link: 10
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 6, pagina dell'evento letta: **6** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo e parco archeologico Archeoderi (Bova Marina) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/museo-e-parco-archeologico-archeoderi-bova-marina-mostre.txt` |
| parco museo Santa Barbara (Mammola) – mostre | ok | no | 0 | `pagine/parco-museo-santa-barbara-mammola-mostre.txt` |
| Museo didattico della civiltà contadina e artigiana (Oppido Mamertina) – mostre | ok | **sì** | 0 | `pagine/museo-didattico-della-civilta-contadina-e-artigiana-oppido-m.txt` |
| Biblioteca Comunale Domenico Topa (Palmi) – mostre | ok | **sì** | 0 | `pagine/biblioteca-comunale-domenico-topa-palmi-mostre.txt` |
| Museo Archeologico Nazionale di Reggio Calabria (Reggio di Calabria) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museoarcheologicoreggiocalabria.cultura.gov.it/ | no |  | `pagine/museo-archeologico-nazionale-di-reggio-calabria-reggio-di-ca.txt` |
| Museo diocesano monsignor Aurelio Sorrentino (Reggio di Calabria) – mostre | ok | **sì** | 0 | `pagine/museo-diocesano-monsignor-aurelio-sorrentino-reggio-di-calab.txt` |
| Cinema Teatro Nuovo (Siderno) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-nuovo-siderno-programma.txt` |
