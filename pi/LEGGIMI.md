# Cartelloni di Pisa letti da GitHub — 2026-12-14 10:37 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **12** in `candidati.json`
- TicketOne: {'gruppi': 41, 'ricerca': "per nome «['Pisa', 'Pontedera', 'Volterra', 'San Giuliano Terme', 'San Miniato', 'Casciana Terme Lari']», provincia PI: 41 gruppi", 'abbinamento': "eventi con TicketOne: 50 su 65\neventi con TicketOne dopo i controlli: 50\nnuovi da TicketOne: 3 Counter({'Teatro/Comicità': 2, 'Teatro/Prosa': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 28, già in guida con il link: 25
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **1**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 2, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Cinema teatro Lux (Pisa) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-lux-pisa-eventi-dal-vivo.txt` |
| Cinema Teatro Roma (Pontedera) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-roma-pontedera-eventi-dal-vivo.txt` |
| Complesso delle Mura di Pisa (Pisa) – mostre | ok | no | 8 | `pagine/complesso-delle-mura-di-pisa-pisa-mostre.txt` |
| Gipsoteca di Arte Antica (Pisa) – mostre | non letta: Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://www.gipsoteca.sma.unipi.it/mostre/ | no |  | `pagine/gipsoteca-di-arte-antica-pisa-mostre.txt` |
| Mostra delle tradizioni, della storia e dell'identità di Pisa (Pisa) – mostre | ok | **sì** | 0 | `pagine/mostra-delle-tradizioni-della-storia-e-dell-identita-di-pisa.txt` |
| Museo dell'Opera del Duomo (Pisa) – mostre | ok | no | 0 | `pagine/museo-dell-opera-del-duomo-pisa-mostre.txt` |
| Museo della Grafica (Pisa) – mostre | non letta: Error: Page.goto: net::ERR_NAME_NOT_RESOLVED at https://museodellagrafica.sma.unipi.it/mostre-concluse/ | no |  | `pagine/museo-della-grafica-pisa-mostre.txt` |
| Museo delle navi antiche di Pisa (Pisa) – mostre | ok | no | 0 | `pagine/museo-delle-navi-antiche-di-pisa-pisa-mostre.txt` |
| CREC - Circolo Ricreativo e Culturale Piaggio (Pontedera) – mostre | ok | no | 0 | `pagine/crec-circolo-ricreativo-e-culturale-piaggio-pontedera-mostre.txt` |
| PALP Palazzo Pretorio Pontedera (Pontedera) – mostre | ok | no | 0 | `pagine/palp-palazzo-pretorio-pontedera-pontedera-mostre.txt` |
| Fondazione Cerratelli (San Giuliano Terme) – mostre | ok | no | 0 | `pagine/fondazione-cerratelli-san-giuliano-terme-mostre.txt` |
| Pinacoteca e museo civico di Volterra (Volterra) – mostre | ok | no | 0 | `pagine/pinacoteca-e-museo-civico-di-volterra-volterra-mostre.txt` |
| Boccaccio (Calcinaia) – programma | ok | no | 0 | `pagine/boccaccio-calcinaia-programma.txt` |
| Castigo (Pisa) – programma | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://exwide.com/eventi/ | no |  | `pagine/castigo-pisa-programma.txt` |
| Penelope Sexy Disco (Pontedera) – programma | ok | **sì** | 0 | `pagine/penelope-sexy-disco-pontedera-programma.txt` |
| Teatro Francesco di Bartolo (Buti) – programma | ok | no | 0 | `pagine/teatro-francesco-di-bartolo-buti-programma.txt` |
| Teatro comunale (Capannoli) – programma | ok | no | 0 | `pagine/teatro-comunale-capannoli-programma.txt` |
| Città del Teatro (Cascina) – programma | ok | **sì** | 0 | `pagine/citta-del-teatro-cascina-programma.txt` |
| Chiesa di Sant'Andrea Forisportam (Pisa) – programma | non letta: errore del sito | no |  | `pagine/chiesa-di-sant-andrea-forisportam-pisa-programma.txt` |
| Teatro di Quaranthana (San Miniato) – programma | ok | no | 0 | `pagine/teatro-di-quaranthana-san-miniato-programma.txt` |
| Teatro comunale di Santa Maria a Monte (Santa Maria a Monte) – programma | ok | no | 0 | `pagine/teatro-comunale-di-santa-maria-a-monte-santa-maria-a-monte-p.txt` |
