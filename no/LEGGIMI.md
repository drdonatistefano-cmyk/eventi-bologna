# Cartelloni di Novara letti da GitHub — 2026-12-21 01:42 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **3** in `candidati.json`
- TicketOne: {'gruppi': 26, 'ricerca': "per nome «['Novara', 'Arona', 'Borgomanero', 'Castelletto sopra Ticino', 'Cameri', 'Orta San Giulio']», provincia NO: 26 gruppi", 'abbinamento': "eventi con TicketOne: 25 su 62\neventi con TicketOne dopo i controlli: 25\nnuovi da TicketOne: 3 Counter({'Pop e altra musica/': 2, 'Teatro/Prosa': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 3}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 12, già in guida con il link: 9
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 4, pagina dell'evento letta: **4** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca N.H Giovanni Gemelli (Orta San Giulio) – incontri | ok | **sì** | 0 | `pagine/biblioteca-n-h-giovanni-gemelli-orta-san-giulio-incontri.txt` |
| Museo Tornielli (Ameno) – mostre | ok | no | 0 | `pagine/museo-tornielli-ameno-mostre.txt` |
| Museo manzoniano (Lesa) – mostre | ok | no | 0 | `pagine/museo-manzoniano-lesa-mostre.txt` |
| Galleria d'Arte Moderna Paolo ed Adele Giannoni (Novara) – mostre | ok | **sì** | 0 | `pagine/galleria-d-arte-moderna-paolo-ed-adele-giannoni-novara-mostr.txt` |
| Museo Ferroviario di Suno (Suno) – mostre | robots.txt vieta | no |  | `pagine/museo-ferroviario-di-suno-suno-mostre.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
