# Cartelloni di Venezia letti da GitHub — 2026-12-21 01:25 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **23** in `candidati.json`
- TicketOne: {'gruppi': 61, 'ricerca': "per nome «['Venezia']», provincia VE: 61 gruppi", 'abbinamento': "eventi con TicketOne: 61 su 134\neventi con TicketOne dopo i controlli: 61\nnuovi da TicketOne: 8 Counter({'Pop e altra musica/': 5, 'Jazz/': 1, 'Teatro/Musical': 1, 'Teatro/Prosa': 1})", 'link_nuovi': 1, 'spettacoli_mancanti': 8, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 33, già in guida con il link: 31
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 9, pagina dell'evento letta: **8** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Teatro San Benedetto (Venezia) – eventi dal vivo | ok | **sì** | 0 | `pagine/teatro-san-benedetto-venezia-eventi-dal-vivo.txt` |
| Museo Letterario Ippolito Nievo (Fossalta di Portogruaro) – mostre | ok | no | 0 | `pagine/museo-letterario-ippolito-nievo-fossalta-di-portogruaro-most.txt` |
| La fabbrica della Scienza (Jesolo) – mostre | ok | **sì** | 0 | `pagine/la-fabbrica-della-scienza-jesolo-mostre.txt` |
| Museo di storia naturale di Jesolo (Jesolo) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://jmuseo.it/eventi/ | no |  | `pagine/museo-di-storia-naturale-di-jesolo-jesolo-mostre.txt` |
| Museo provinciale di Torcello (Quarto d'Altino) – mostre | ok | no | 0 | `pagine/museo-provinciale-di-torcello-quarto-d-altino-mostre.txt` |
| MUVEC - Centro delle Contemporaneità (Spinea) – mostre | ok | **sì** | 0 | `pagine/muvec-centro-delle-contemporaneita-spinea-mostre.txt` |
| Museo del paesaggio di Torre di Mosto (Torre di Mosto) – mostre | ok | no | 0 | `pagine/museo-del-paesaggio-di-torre-di-mosto-torre-di-mosto-mostre.txt` |
| Centro Studi di Storia del Tessuto, del Costume e del Profumo di Palazzo Mocenigo (Venezia) – mostre | ok | **sì** | 0 | `pagine/centro-studi-di-storia-del-tessuto-del-costume-e-del-profumo.txt` |
| Collezione Peggy Guggenheim (Venezia) – mostre | ok | **sì** | 0 | `pagine/collezione-peggy-guggenheim-venezia-mostre.txt` |
| Museo del Merletto di Burano (Venezia) – mostre | ok | **sì** | 0 | `pagine/museo-del-merletto-di-burano-venezia-mostre.txt` |
| Museo dell'Opera del Palazzo Ducale di Venezia (Venezia) – mostre | ok | **sì** | 0 | `pagine/museo-dell-opera-del-palazzo-ducale-di-venezia-venezia-mostr.txt` |
| Palazzo Contarini del Bovolo (Venezia) – mostre | ok | **sì** | 0 | `pagine/palazzo-contarini-del-bovolo-venezia-mostre.txt` |
| Pinacoteca e museo dell’isola di San Lazzaro degli Armeni (Venezia) – mostre | ok | **sì** | 0 | `pagine/pinacoteca-e-museo-dell-isola-di-san-lazzaro-degli-armeni-ve.txt` |
| Vi. Ve. Vivaldi Venezia - Percorso Museale della Chiesa della Pietà (Venezia) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://interactivedavincimuseum.com/ | no |  | `pagine/vi-ve-vivaldi-venezia-percorso-museale-della-chiesa-della-pi.txt` |
| museo del vetro di Murano (Venezia) – mostre | ok | **sì** | 0 | `pagine/museo-del-vetro-di-murano-venezia-mostre.txt` |
| Capannina Beach (Jesolo) – programma | ok | **sì** | 0 | `pagine/capannina-beach-jesolo-programma.txt` |
| il Muretto (Jesolo) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://www.ilmuretto.org/prossimi-eventi/ | no |  | `pagine/il-muretto-jesolo-programma.txt` |
| Teatro Luigi Russolo (Portogruaro) – programma | ok | **sì** | 0 | `pagine/teatro-luigi-russolo-portogruaro-programma.txt` |
| Teatro Arnaldo Momo (Spinea) – programma | ok | **sì** | 0 | `pagine/teatro-arnaldo-momo-spinea-programma.txt` |
| Gran Teatro La Fenice (Venezia) – programma | ok | **sì** | 0 | `pagine/gran-teatro-la-fenice-venezia-programma.txt` |
| Istituto Ellenico di Studi Bizantini e Postbizantini (Venezia) – programma | ok | no | 0 | `pagine/istituto-ellenico-di-studi-bizantini-e-postbizantini-venezia.txt` |
| Teatro a l'Avogaria (Venezia) – programma | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.teatro-avogaria.it/i-martedi-dellavogaria-st | no |  | `pagine/teatro-a-l-avogaria-venezia-programma.txt` |
| Oasi WWF di Valle Averto (Campagna Lupia) – visite guidate | ok | **sì** | 0 | `pagine/oasi-wwf-di-valle-averto-campagna-lupia-visite-guidate.txt` |
| Laguna di Caorle e i casoni (Caorle) – visite guidate | ok | **sì** | 0 | `pagine/laguna-di-caorle-e-i-casoni-caorle-visite-guidate.txt` |
| Area archeologica sotto la Cattedrale (Concordia Sagittaria) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/luogo/concordia-sagittaria-area-a | no |  | `pagine/area-archeologica-sotto-la-cattedrale-concordia-sagittaria-v.txt` |
| Museo nazionale concordiese (Portogruaro) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museoportogruaro.cultura.gov.it/ | no |  | `pagine/museo-nazionale-concordiese-portogruaro-visite-guidate.txt` |
| Basilica di San Marco (Venezia) – visite guidate | ok | **sì** | 9 | `pagine/basilica-di-san-marco-venezia-visite-guidate.txt` |
| Basilica di Santa Maria della Salute (Venezia) – visite guidate | ok | no | 0 | `pagine/basilica-di-santa-maria-della-salute-venezia-visite-guidate.txt` |
| Ca' Pesaro – Galleria Internazionale d'Arte Moderna e Museo d'Arte Orientale (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/ca-pesaro-galleria-internazionale-d-arte-moderna-e-museo-d-a.txt` |
| Ca' Rezzonico – Museo del Settecento Veneziano (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/ca-rezzonico-museo-del-settecento-veneziano-venezia-visite-g.txt` |
| Collezione Peggy Guggenheim (Venezia) – visite guidate | ok | **sì** | 10 | `pagine/collezione-peggy-guggenheim-venezia-visite-guidate.txt` |
| Fondazione Querini Stampalia (Venezia) – visite guidate | ok | no | 0 | `pagine/fondazione-querini-stampalia-venezia-visite-guidate.txt` |
| Gallerie dell'Accademia (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/gallerie-dell-accademia-venezia-visite-guidate.txt` |
| Murano e Museo del Vetro (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/murano-e-museo-del-vetro-venezia-visite-guidate.txt` |
| Museo Correr e Museo Archeologico Nazionale (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/museo-correr-e-museo-archeologico-nazionale-venezia-visite-g.txt` |
| Negozio Olivetti (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/negozio-olivetti-venezia-visite-guidate.txt` |
| Palazzo Ducale e Ponte dei Sospiri (Venezia) – visite guidate | ok | **sì** | 0 | `pagine/palazzo-ducale-e-ponte-dei-sospiri-venezia-visite-guidate.txt` |
| Scuola Grande di San Giovanni Evangelista (Venezia) – visite guidate | non letta: errore del sito | no |  | `pagine/scuola-grande-di-san-giovanni-evangelista-venezia-visite-gui.txt` |
| Mentelocale Venezia – itinerari | ok | **sì** | 0 | `pagine/mentelocale-venezia-itinerari.txt` |
| Mentelocale Venezia – itinerari | ok | **sì** | 0 | `pagine/mentelocale-venezia-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Venezia – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-venezia-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Venezia – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-venezia-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Venezia – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-venezia-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Venezia – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-venezia-agenda-visite-anche-fra-le-mostre.txt` |
