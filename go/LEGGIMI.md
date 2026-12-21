# Cartelloni di Gorizia letti da GitHub — 2026-12-21 02:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 4, 'ricerca': 'per nome «[\'Gorizia\', \'Monfalcone\', \'Grado\', \'Staranzano\', "Gradisca d\'Isonzo", \'Villesse\']», provincia GO: 4 gruppi', 'abbinamento': "eventi con TicketOne: 2 su 66\neventi con TicketOne dopo i controlli: 2\nnuovi da TicketOne: 2 Counter({'Pop e altra musica/': 2})", 'link_nuovi': 0, 'spettacoli_mancanti': 2}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 2, già in guida con il link: 1
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 5, pagina dell'evento letta: **5** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca della Camera di commercio, industria, artigianato e agricoltura - CCIAA (Gorizia) – incontri | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://archivi.cultura.gov.it/in-evidenza/iniziative-ed | no |  | `pagine/biblioteca-della-camera-di-commercio-industria-artigianato-e.txt` |
| MuCa - Museo della Cantieristica (Monfalcone) – mostre | ok | no | 0 | `pagine/muca-museo-della-cantieristica-monfalcone-mostre.txt` |
| Piccolo Cielo (Gorizia) – programma | ok | no | 0 | `pagine/piccolo-cielo-gorizia-programma.txt` |
| Kulturni center Lojze Bratuž (Gorizia) – programma | ok | **sì** | 0 | `pagine/kulturni-center-lojze-bratuz-gorizia-programma.txt` |
| Piccolo Cielo (Gorizia) – programma | non letta: Error: Page.goto: Download is starting | no |  | `pagine/piccolo-cielo-gorizia-programma.txt` |
| Teatro Verdi Gorizia | ok | **sì** | 0 | `pagine/teatro-verdi-gorizia.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
