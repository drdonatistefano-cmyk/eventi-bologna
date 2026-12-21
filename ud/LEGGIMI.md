# Cartelloni di Udine letti da GitHub — 2026-12-21 01:40 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 27, 'ricerca': "per nome «['Udine', 'Lignano Sabbiadoro', 'Gemona del Friuli', 'Cividale del Friuli', 'Codroipo', 'Aquileia']», provincia UD: 27 gruppi", 'abbinamento': "eventi con TicketOne: 26 su 109\neventi con TicketOne dopo i controlli: 26\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 3})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 9, già in guida con il link: 8
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 12, pagina dell'evento letta: **12** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Visionario (Udine) – eventi dal vivo | ok | **sì** | 0 | `pagine/visionario-udine-eventi-dal-vivo.txt` |
| Biblioteca comunale Giulio Andrea Pirona (Dignano) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-giulio-andrea-pirona-dignano-incontri.txt` |
| Biblioteca comunale (Tarcento) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-tarcento-incontri.txt` |
| Museo Storico Piero di Brazzà Savorgnan (Moruzzo) – mostre | ok | no | 0 | `pagine/museo-storico-piero-di-brazza-savorgnan-moruzzo-mostre.txt` |
| Casa-Museo della Civiltà contadina (Sappada) – mostre | ok | **sì** | 0 | `pagine/casa-museo-della-civilta-contadina-sappada-mostre.txt` |
| Museo Carnico delle Arti Popolari "Michele Gortani" (Tolmezzo) – mostre | ok | **sì** | 0 | `pagine/museo-carnico-delle-arti-popolari-michele-gortani-tolmezzo-m.txt` |
| Ciasa Dei Fornes (Forni di Sopra) – programma | ok | no | 0 | `pagine/ciasa-dei-fornes-forni-di-sopra-programma.txt` |
| Arena Alpe Adria (Lignano Sabbiadoro) – programma | ok | **sì** | 0 | `pagine/arena-alpe-adria-lignano-sabbiadoro-programma.txt` |
| Palamostre (Udine) – programma | ok | **sì** | 0 | `pagine/palamostre-udine-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
