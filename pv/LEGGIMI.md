# Cartelloni di Pavia letti da GitHub — 2026-12-28 03:06 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 27, 'ricerca': "per nome «['Pavia', 'Voghera', 'Vigevano', 'Casteggio', 'Godiasco Salice Terme', 'Zavattarello']», provincia PV: 27 gruppi", 'abbinamento': 'eventi con TicketOne: 29 su 129', 'serie_allungate': 0, 'link_nuovi': 1, 'spettacoli_mancanti': 0, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 28, già in guida con il link: 28
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 10, pagina dell'evento letta: **8** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca comunale "Gianni Rodari" (Bressana Bottarone) – incontri | ok | no | 0 | `pagine/biblioteca-comunale-gianni-rodari-bressana-bottarone-incontr.txt` |
| Civico museo archeologico di Casteggio e Oltrepò pavese (Casteggio) – mostre | ok | **sì** | 0 | `pagine/civico-museo-archeologico-di-casteggio-e-oltrepo-pavese-cast.txt` |
| Museo della Certosa di Pavia (Certosa di Pavia) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museilombardia.cultura.gov.it/musei/museo-della- | no |  | `pagine/museo-della-certosa-di-pavia-certosa-di-pavia-mostre.txt` |
| Teatro Fraschini (Pavia) – programma | ok | **sì** | 2 | `pagine/teatro-fraschini-pavia-programma.txt` |
| Teatro Sociale di Stradella (Stradella) – programma | ok | **sì** | 0 | `pagine/teatro-sociale-di-stradella-stradella-programma.txt` |
| Ridotto del Teatro Valentino Garavani (Voghera) – programma | ok | **sì** | 9 | `pagine/ridotto-del-teatro-valentino-garavani-voghera-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
