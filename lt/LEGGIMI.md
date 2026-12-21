# Cartelloni di Latina letti da GitHub — 2026-12-21 02:07 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **17** in `candidati.json`
- TicketOne: {'gruppi': 50, 'ricerca': "per nome «['Latina', 'Fondi', 'Gaeta', 'Aprilia', 'Terracina', 'Formia']», provincia LT: 50 gruppi", 'abbinamento': "eventi con TicketOne: 47 su 98\neventi con TicketOne dopo i controlli: 47\nnuovi da TicketOne: 16 Counter({'Classica/': 6, 'Pop e altra musica/': 5, 'Teatro/Prosa': 4, 'Teatro/Comicità': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 16}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 46, già in guida con il link: 35
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **1**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 7, pagina dell'evento letta: **4** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca Mario Costa del Centro di ricerca e servizi per lo sviluppo tecnologico sostenibile (Latina) – incontri | ok | **sì** | 0 | `pagine/biblioteca-mario-costa-del-centro-di-ricerca-e-servizi-per-l.txt` |
| Parco archeologico di Minturnae e Ponte Real Ferdinando (Minturno) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://direzioneregionalemuseilazio.cultura.gov.it/luog | no |  | `pagine/parco-archeologico-di-minturnae-e-ponte-real-ferdinando-mint.txt` |
| Teatro Città di Fondi "Nino Canale" (Fondi) – programma | ok | **sì** | 0 | `pagine/teatro-citta-di-fondi-nino-canale-fondi-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
