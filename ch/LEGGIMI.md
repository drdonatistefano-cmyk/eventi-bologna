# Cartelloni di Chieti letti da GitHub — 2026-12-28 03:03 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 2, 'ricerca': "per nome «['Chieti', 'Francavilla al Mare', 'Lanciano', 'Ortona', 'Vasto', 'Guardiagrele']», provincia CH: 2 gruppi", 'abbinamento': 'eventi con TicketOne: 2 su 72', 'serie_allungate': 0, 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 1, già in guida con il link: 0
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 1
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 10, pagina dell'evento letta: **8** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| raccolta comunale di beni culturali di Crecchio (Crecchio) – mostre | ok | no | 0 | `pagine/raccolta-comunale-di-beni-culturali-di-crecchio-crecchio-mos.txt` |
| palazzo San Domenico (Francavilla al Mare) (Francavilla al Mare) – mostre | ok | no | 0 | `pagine/palazzo-san-domenico-francavilla-al-mare-francavilla-al-mare.txt` |
| Museo del duomo di Guardiagrele "don Domenico Grossi" (Guardiagrele) – mostre | ok | no | 0 | `pagine/museo-del-duomo-di-guardiagrele-don-domenico-grossi-guardiag.txt` |
| Museo Musicale d'Abruzzo (Ortona) – mostre | ok | **sì** | 0 | `pagine/museo-musicale-d-abruzzo-ortona-mostre.txt` |
| Galleria d'arte contemporanea «Mediterranea» (Vasto) – mostre | ok | no | 0 | `pagine/galleria-d-arte-contemporanea-mediterranea-vasto-mostre.txt` |
| Michail Cechov Studio (Chieti) – programma | ok | no | 0 | `pagine/michail-cechov-studio-chieti-programma.txt` |
| Teatro Francesco Paolo Tosti (Ortona) – programma | ok | no | 0 | `pagine/teatro-francesco-paolo-tosti-ortona-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
