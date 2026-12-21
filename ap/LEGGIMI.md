# Cartelloni di Ascoli Piceno letti da GitHub — 2026-12-21 01:41 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 8, 'ricerca': "per nome «['Ascoli Piceno', 'San Benedetto del Tronto', 'Ripatransone', 'Grottammare', 'Cupra Marittima', 'Offida']», provincia AP: 8 gruppi", 'abbinamento': 'eventi con TicketOne: 10 su 55\neventi con TicketOne dopo i controlli: 10\nnuovi da TicketOne: 0 Counter()', 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 3, già in guida con il link: 3
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 3, pagina dell'evento letta: **3** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Biblioteca Comunale Mario Rivosecchi (Grottammare) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-mario-rivosecchi-grottammare-incontri.txt` |
| Galleria d'arte contemporanea Osvaldo Licini (Ascoli Piceno) – mostre | ok | no | 0 | `pagine/galleria-d-arte-contemporanea-osvaldo-licini-ascoli-piceno-m.txt` |
| EventiOK – Teatro Ventidio Basso | ok | **sì** | 14 | `pagine/eventiok-teatro-ventidio-basso.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
