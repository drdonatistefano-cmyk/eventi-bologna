# Cartelloni di Milano letti da GitHub — 2026-11-29 23:07 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **58** in `candidati.json`
- TicketOne: {'gruppi': 500, 'abbinamento': "eventi con TicketOne: 517 su 1155\neventi con TicketOne dopo i controlli: 517\nnuovi da TicketOne: 26 Counter({'Pop e altra musica/': 12, 'Teatro/Prosa': 9, 'Teatro/Musical': 3, 'Jazz/': 1, 'Classica/': 1})", 'link_nuovi': 21, 'spettacoli_mancanti': 26, 'link_scritti': True}
- Songkick: {'pagine': 12, 'concerti': 556, 'mancanti': 30}

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 321, già in guida con il link: 221
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **3**
- Forse in guida ma senza link TicketOne, da controllare: **2**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 4
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 4

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 40, pagina dell'evento letta: **17** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Songkick – concerti Milano | ok | **sì** |  | `pagine/songkick-concerti-milano.txt` |
| Teatro alla Scala – stagione | ok | no | 0 | `pagine/teatro-alla-scala-stagione.txt` |
| Piccolo Teatro | ok | **sì** | 0 | `pagine/piccolo-teatro.txt` |
| Teatro Manzoni | ok | **sì** | 0 | `pagine/teatro-manzoni.txt` |
| Teatro Arcimboldi | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.teatroarcimboldi.it/ | no |  | `pagine/teatro-arcimboldi.txt` |
| Teatro dal Verme – I Pomeriggi Musicali | ok | **sì** | 0 | `pagine/teatro-dal-verme-i-pomeriggi-musicali.txt` |
| Teatro Franco Parenti | ok | **sì** | 0 | `pagine/teatro-franco-parenti.txt` |
| Teatro Elfo Puccini | ok | **sì** | 0 | `pagine/teatro-elfo-puccini.txt` |
| Blue Note Milano | ok | **sì** | 0 | `pagine/blue-note-milano.txt` |
| arte.it – mostre a Milano | ok | **sì** | 0 | `pagine/arte-it-mostre-a-milano.txt` |
| Mentelocale – cosa fare a Milano (aggregatore con schede JSON-LD) | ok | **sì** | 0 | `pagine/mentelocale-cosa-fare-a-milano-aggregatore-con-schede-json-l.txt` |
