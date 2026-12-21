# Cartelloni di Pordenone letti da GitHub — 2026-12-21 01:14 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 26, 'ricerca': "per nome «['Pordenone', 'San Vito al Tagliamento', 'Sacile', 'Fiume Veneto', 'Aviano', 'Porcia']», provincia PN: 26 gruppi", 'abbinamento': "eventi con TicketOne: 24 su 104\neventi con TicketOne dopo i controlli: 24\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 3})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 14, già in guida con il link: 13
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 4, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca civica (Meduno) – incontri | ok | **sì** | 0 | `pagine/biblioteca-civica-meduno-incontri.txt` |
| Biblioteca dell'Ordine degli Architetti, Pianificatori, Paesaggisti e Conservatori della provincia di Pordenone (Pordenone) – incontri | ok | **sì** | 0 | `pagine/biblioteca-dell-ordine-degli-architetti-pianificatori-paesag.txt` |
| Mulino di Ampiano (Pinzano al Tagliamento) – mostre | ok | **sì** | 0 | `pagine/mulino-di-ampiano-pinzano-al-tagliamento-mostre.txt` |
| Palazzo del fumetto (Pordenone) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://palazzodelfumetto.it/esposizioni/ | no |  | `pagine/palazzo-del-fumetto-pordenone-mostre.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
