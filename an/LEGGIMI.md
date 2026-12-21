# Cartelloni di Ancona letti da GitHub — 2026-12-21 01:38 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **4** in `candidati.json`
- TicketOne: {'gruppi': 34, 'ricerca': "per nome «['Ancona', 'Senigallia', 'Fabriano', 'Jesi', 'Sassoferrato', 'Osimo']», provincia AN: 34 gruppi", 'abbinamento': "eventi con TicketOne: 32 su 56\neventi con TicketOne dopo i controlli: 32\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 3})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 24, già in guida con il link: 21
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **1**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 1, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 4, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca comunale (Castelfidardo) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-castelfidardo-incontri.txt` |
| Biblioteca Multimediale Romualdo Sassi (Fabriano) – incontri | ok | **sì** | 0 | `pagine/biblioteca-multimediale-romualdo-sassi-fabriano-incontri.txt` |
| Biblioteca Comunale Antonelliana (Senigallia) – incontri | ok | no | 0 | `pagine/biblioteca-comunale-antonelliana-senigallia-incontri.txt` |
| Museo archeologico nazionale delle Marche (Ancona) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museinazionalimarche.cultura.gov.it/ | no |  | `pagine/museo-archeologico-nazionale-delle-marche-ancona-mostre.txt` |
| Museo diocesano di Ancona "Mons. Cesare Recanatini" (Ancona) – mostre | ok | **sì** | 0 | `pagine/museo-diocesano-di-ancona-mons-cesare-recanatini-ancona-most.txt` |
| Città sotterranea di Camerano (Camerano) – mostre | ok | no | 0 | `pagine/citta-sotterranea-di-camerano-camerano-mostre.txt` |
| Museo della Carta e della Filigrana (Fabriano) – mostre | ok | **sì** | 0 | `pagine/museo-della-carta-e-della-filigrana-fabriano-mostre.txt` |
| Museo di Palazzo Bisaccioni (Jesi) – mostre | ok | no | 0 | `pagine/museo-di-palazzo-bisaccioni-jesi-mostre.txt` |
| Palazzo Ghislieri Nuovo - Museo di Federico II (Jesi) – mostre | ok | no | 0 | `pagine/palazzo-ghislieri-nuovo-museo-di-federico-ii-jesi-mostre.txt` |
| Museo civico e della mail art (Montecarotto) – mostre | ok | no | 0 | `pagine/museo-civico-e-della-mail-art-montecarotto-mostre.txt` |
| MAM'S - Galleria d'Arte Contemporanea (Sassoferrato) – mostre | ok | no | 0 | `pagine/mam-s-galleria-d-arte-contemporanea-sassoferrato-mostre.txt` |
| Museo d'arte moderna, dell'informazione e della fotografia (Senigallia) – mostre | ok | no | 0 | `pagine/museo-d-arte-moderna-dell-informazione-e-della-fotografia-se.txt` |
| Museo del giocattolo antico (Senigallia) – mostre | ok | **sì** | 0 | `pagine/museo-del-giocattolo-antico-senigallia-mostre.txt` |
| Museo di storia della mezzadria Sergio Anselmi (Senigallia) – mostre | ok | no | 0 | `pagine/museo-di-storia-della-mezzadria-sergio-anselmi-senigallia-mo.txt` |
| Palazzetto Baviera (Senigallia) – mostre | ok | no | 0 | `pagine/palazzetto-baviera-senigallia-mostre.txt` |
| Teatrino del Piano (Ancona) – programma | ok | no | 0 | `pagine/teatrino-del-piano-ancona-programma.txt` |
| Teatro San Giovanni Bosco (Fabriano) – programma | ok | **sì** | 0 | `pagine/teatro-san-giovanni-bosco-fabriano-programma.txt` |
| Teatro Nuovo Melograno (Senigallia) – programma | ok | no | 0 | `pagine/teatro-nuovo-melograno-senigallia-programma.txt` |
| Teatro Cortesi (Sirolo) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.rivieradelconero.info/it/eventi/ | no |  | `pagine/teatro-cortesi-sirolo-programma.txt` |
| Teatro Della Luna (Ancona) – programma | ok | no | 0 | `pagine/teatro-della-luna-ancona-programma.txt` |
| Teatro Misa (Arcevia) – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-misa-arcevia-programma.txt` |
| Teatro studio Valeria Moriconi (Jesi) – programma | non letta: pagina di protezione contro i programmi | no |  | `pagine/teatro-studio-valeria-moriconi-jesi-programma.txt` |
| Teatro La Nuova Fenice (Osimo) – programma | ok | no | 0 | `pagine/teatro-la-nuova-fenice-osimo-programma.txt` |
| Cinema Teatro La Piccola Fenice (Senigallia) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://sabapancona.cultura.gov.it/monumentum-aere-peren | no |  | `pagine/cinema-teatro-la-piccola-fenice-senigallia-programma.txt` |
| Teatro San Giovanni Bosco (Fabriano) – programma | ok | **sì** | 0 | `pagine/teatro-san-giovanni-bosco-fabriano-programma.txt` |
| Teatro Vittorio Alfieri (Montemarciano) – programma | non letta: Error: Page.goto: net::ERR_CERT_COMMON_NAME_INVALID at https://www.montemarcianoturismo.it/category/news/ev | no |  | `pagine/teatro-vittorio-alfieri-montemarciano-programma.txt` |
| Teatro del Sentino (Sassoferrato) – programma | ok | no | 0 | `pagine/teatro-del-sentino-sassoferrato-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
