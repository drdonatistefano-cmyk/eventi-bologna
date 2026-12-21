# Cartelloni di Varese letti da GitHub — 2026-12-21 01:51 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **5** in `candidati.json`
- TicketOne: {'gruppi': 119, 'ricerca': "per nome «['Varese', 'Busto Arsizio', 'Gallarate', 'Saronno', 'Castiglione Olona', 'Tradate']», provincia VA: 119 gruppi", 'abbinamento': "eventi con TicketOne: 133 su 156\neventi con TicketOne dopo i controlli: 133\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 2, 'Teatro/Prosa': 1})", 'link_nuovi': 1, 'spettacoli_mancanti': 3, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 84, già in guida con il link: 81
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 2
- Mostre in vendita su TicketOne: senza link in guida 2, non in guida 3

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 10, pagina dell'evento letta: **5** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Multisala Electric (Gavirate) – eventi dal vivo | ok | **sì** | 0 | `pagine/multisala-electric-gavirate-eventi-dal-vivo.txt` |
| il Kapannone dei libri (Angera) – incontri | ok | no | 0 | `pagine/il-kapannone-dei-libri-angera-incontri.txt` |
| Cinema Teatro Castellani (Azzate) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-castellani-azzate-eventi-dal-vivo.txt` |
| Il Portico degli Amici (Induno Olona) – eventi dal vivo | ok | no | 0 | `pagine/il-portico-degli-amici-induno-olona-eventi-dal-vivo.txt` |
| Cinema Teatro Nuovo (Tradate) – eventi dal vivo | ok | no | 0 | `pagine/cinema-teatro-nuovo-tradate-eventi-dal-vivo.txt` |
| Sala Civica M. Bergamaschi (Induno Olona) – programma | ok | **sì** | 0 | `pagine/sala-civica-m-bergamaschi-induno-olona-programma.txt` |
| civico museo archeologico di Angera (Angera) – mostre | ok | **sì** | 0 | `pagine/civico-museo-archeologico-di-angera-angera-mostre.txt` |
| Civiche raccolte d'arte di palazzo Marliani-Cicogna (Busto Arsizio) – mostre | ok | **sì** | 0 | `pagine/civiche-raccolte-d-arte-di-palazzo-marliani-cicogna-busto-ar.txt` |
| Museo delle arti di palazzo Bandera (Busto Arsizio) – mostre | ok | no | 0 | `pagine/museo-delle-arti-di-palazzo-bandera-busto-arsizio-mostre.txt` |
| Villa Della Porta Bozzolo (Casalzuigno) – mostre | ok | **sì** | 0 | `pagine/villa-della-porta-bozzolo-casalzuigno-mostre.txt` |
| Museo della Collegiata (Castiglione Olona) – mostre | ok | no | 0 | `pagine/museo-della-collegiata-castiglione-olona-mostre.txt` |
| Museo Arte Gallarate - MAGA (Gallarate) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.museomaga.it/it/mostre/ | no |  | `pagine/museo-arte-gallarate-maga-gallarate-mostre.txt` |
| Museo della Società Gallaratese per gli Studi Patri (Gallarate) – mostre | ok | no | 0 | `pagine/museo-della-societa-gallaratese-per-gli-studi-patri-gallarat.txt` |
| Monastero di Torba (Gornate Olona) – mostre | ok | **sì** | 0 | `pagine/monastero-di-torba-gornate-olona-mostre.txt` |
| Civico Museo Parisi - Valle (Maccagno con Pino e Veddasca) – mostre | non letta: pagina quasi vuota | no |  | `pagine/civico-museo-parisi-valle-maccagno-con-pino-e-veddasca-mostr.txt` |
| Museo civico di Scienze Naturali Mario Realini (Malnate) – mostre | ok | **sì** | 0 | `pagine/museo-civico-di-scienze-naturali-mario-realini-malnate-mostr.txt` |
| Gipsoteca Spazio Scultura Pellini Bozzolo (Marchirolo) – mostre | ok | no | 0 | `pagine/gipsoteca-spazio-scultura-pellini-bozzolo-marchirolo-mostre.txt` |
| collezione Francesco De Rocchi (Saronno) – mostre | non letta: pagina quasi vuota | no |  | `pagine/collezione-francesco-de-rocchi-saronno-mostre.txt` |
| Volandia (Somma Lombardo) – mostre | non letta: pagina quasi vuota | no |  | `pagine/volandia-somma-lombardo-mostre.txt` |
| Museo Fisogni (Tradate) – mostre | non letta: pagina quasi vuota | no |  | `pagine/museo-fisogni-tradate-mostre.txt` |
| Cinema Teatro Lux (Busto Arsizio) – programma | ok | **sì** | 0 | `pagine/cinema-teatro-lux-busto-arsizio-programma.txt` |
| Teatro Comunale (Cassano Valcuvia) – programma | ok | no | 0 | `pagine/teatro-comunale-cassano-valcuvia-programma.txt` |
| Black Inside (Lonate Ceppino) – programma | ok | **sì** | 0 | `pagine/black-inside-lonate-ceppino-programma.txt` |
| Teatro Sociale Fo Rame (Luino) – programma | ok | **sì** | 0 | `pagine/teatro-sociale-fo-rame-luino-programma.txt` |
| Teatro Giuditta Pasta (Saronno) – programma | ok | **sì** | 3 | `pagine/teatro-giuditta-pasta-saronno-programma.txt` |
| Associazione Amici di Piero Chiara-Premio Chiara-Festival del Racconto (Varese) – programma | ok | **sì** | 0 | `pagine/associazione-amici-di-piero-chiara-premio-chiara-festival-de.txt` |
| Teatro di Varese (Varese) – programma | ok | **sì** | 0 | `pagine/teatro-di-varese-varese-programma.txt` |
| Museo internazionale design ceramico - Civica raccolta di Terraglia (Laveno-Mombello) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://midec.org/mostre/ | no |  | `pagine/museo-internazionale-design-ceramico-civica-raccolta-di-terr.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
