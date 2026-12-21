# Cartelloni di Bari letti da GitHub — 2026-12-21 01:23 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **5** in `candidati.json`
- TicketOne: {'gruppi': 85, 'ricerca': "per nome «['Bari']», provincia BA: 85 gruppi", 'abbinamento': "eventi con TicketOne: 96 su 305\neventi con TicketOne dopo i controlli: 96\nnuovi da TicketOne: 5 Counter({'Pop e altra musica/': 3, 'Teatro/Prosa': 1, 'Jazz/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 5}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 54, già in guida con il link: 53
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 1, non in guida 4

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 40, pagina dell'evento letta: **36** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Teatro Petruzzelli (Bari) – stagione | robots.txt vieta | no |  | `pagine/teatro-petruzzelli-bari-stagione.txt` |
| Area archeologica di San Pietro (Bari) – visite guidate | ok | no | 0 | `pagine/area-archeologica-di-san-pietro-bari-visite-guidate.txt` |
| Galleria Nazionale della Puglia «Girolamo e Rosaria Devanna» (Bitonto) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/luogo/galleria-nazionale-della-pu | no |  | `pagine/galleria-nazionale-della-puglia-girolamo-e-rosaria-devanna-b.txt` |
| Castello normanno-svevo e Museo archeologico nazionale (Gioia del Colle) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/luogo/museo-archeologico-nazional | no |  | `pagine/castello-normanno-svevo-e-museo-archeologico-nazionale-gioia.txt` |
| Fondazione Museo Pino Pascali (Polignano a Mare) – visite guidate | robots.txt vieta | no |  | `pagine/fondazione-museo-pino-pascali-polignano-a-mare-visite-guidat.txt` |
| Chiesa della Maddalena (Sammichele di Bari) – visite guidate | ok | no | 0 | `pagine/chiesa-della-maddalena-sammichele-di-bari-visite-guidate.txt` |
| Mentelocale Bari – itinerari | ok | **sì** | 0 | `pagine/mentelocale-bari-itinerari.txt` |
| Mentelocale Bari – itinerari | ok | **sì** | 0 | `pagine/mentelocale-bari-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Bari – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-bari-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Bari – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-bari-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Bari – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-bari-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Bari – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-bari-agenda-visite-anche-fra-le-mostre.txt` |
