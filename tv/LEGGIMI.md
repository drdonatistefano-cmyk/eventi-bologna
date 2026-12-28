# Cartelloni di Treviso letti da GitHub — 2026-12-28 02:13 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **30** in `candidati.json`
- TicketOne: {'gruppi': 44, 'ricerca': "per nome «['Treviso', 'Vittorio Veneto', 'Conegliano', 'Castelfranco Veneto', 'Montebelluna', 'Villorba']», provincia TV: 44 gruppi", 'abbinamento': 'eventi con TicketOne: 47 su 123', 'serie_allungate': 0, 'link_nuovi': 1, 'spettacoli_mancanti': 0, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 34, già in guida con il link: 28
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **6**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 15, pagina dell'evento letta: **14** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca Comunale (Castelfranco Veneto) – incontri | ok | no | 0 | `pagine/biblioteca-comunale-castelfranco-veneto-incontri.txt` |
| Biblioteca Comunale (Montebelluna) – incontri | ok | **sì** | 30 | `pagine/biblioteca-comunale-montebelluna-incontri.txt` |
| Museo civico di Asolo (Asolo) – mostre | ok | **sì** | 0 | `pagine/museo-civico-di-asolo-asolo-mostre.txt` |
| Memoriale Veneto Grande Guerra (Montebelluna) – mostre | ok | no | 0 | `pagine/memoriale-veneto-grande-guerra-montebelluna-mostre.txt` |
| Museo di Storia Naturale e Archeologia (Montebelluna) – mostre | ok | no | 0 | `pagine/museo-di-storia-naturale-e-archeologia-montebelluna-mostre.txt` |
| Gipsoteca canoviana (Possagno) – mostre | ok | **sì** | 0 | `pagine/gipsoteca-canoviana-possagno-mostre.txt` |
| casa natale e museo di San Pio X (Riese Pio X) – mostre | ok | no | 0 | `pagine/casa-natale-e-museo-di-san-pio-x-riese-pio-x-mostre.txt` |
| Museo Civico Luigi Bailo - Galleria del Novecento (Treviso) – mostre | ok | no | 0 | `pagine/museo-civico-luigi-bailo-galleria-del-novecento-treviso-most.txt` |
| Galleria civica d'arte medievale moderna e contemporanea di Vittorio Veneto (Vittorio Veneto) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museivittorioveneto.it/galleria_civica.html | no |  | `pagine/galleria-civica-d-arte-medievale-moderna-e-contemporanea-di-.txt` |
| New Age Club (Roncade) – programma | ok | **sì** | 0 | `pagine/new-age-club-roncade-programma.txt` |
| El Garufa Deep in Tango (Villorba) – programma | ok | **sì** | 0 | `pagine/el-garufa-deep-in-tango-villorba-programma.txt` |
| Teatro Accademia (Conegliano) – programma | non letta: pagina quasi vuota | no |  | `pagine/teatro-accademia-conegliano-programma.txt` |
| Teatro Comunale Mario Del Monaco (Treviso) – programma | ok | no | 0 | `pagine/teatro-comunale-mario-del-monaco-treviso-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
