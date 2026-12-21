# Cartelloni di Sondrio letti da GitHub — 2026-12-21 02:00 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **1** in `candidati.json`
- TicketOne: {'gruppi': 12, 'ricerca': "per nome «['Sondrio', 'Morbegno', 'Chiavenna', 'Tirano', 'Livigno', 'Ponte in Valtellina']», provincia SO: 12 gruppi", 'abbinamento': "eventi con TicketOne: 12 su 28\neventi con TicketOne dopo i controlli: 12\nnuovi da TicketOne: 1 Counter({'Teatro/Prosa': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 1}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 6, già in guida con il link: 5
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 1, pagina dell'evento letta: **1** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Cineteatro Victoria (Chiavenna) – eventi dal vivo | ok | **sì** | 0 | `pagine/cineteatro-victoria-chiavenna-eventi-dal-vivo.txt` |
| Teatro Sociale Sondrio – programmazione | ok | no | 0 | `pagine/teatro-sociale-sondrio-programmazione.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
