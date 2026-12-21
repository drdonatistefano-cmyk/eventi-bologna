# Cartelloni di Pescara letti da GitHub — 2026-12-21 02:08 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **10** in `candidati.json`
- TicketOne: {'gruppi': 58, 'ricerca': 'per nome «[\'Pescara\', \'Montesilvano\', \'Spoltore\', \'Penne\', "Città Sant\'Angelo", \'Loreto Aprutino\']», provincia PE: 58 gruppi', 'abbinamento': "eventi con TicketOne: 53 su 68\neventi con TicketOne dopo i controlli: 53\nnuovi da TicketOne: 10 Counter({'Pop e altra musica/': 8, 'Teatro/Prosa': 2})", 'link_nuovi': 0, 'spettacoli_mancanti': 10}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 38, già in guida con il link: 33
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 3, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museolaboratorio d'Arte Contemporanea c/o ex manifattura tabacchi (Città Sant'Angelo) – mostre | ok | **sì** | 0 | `pagine/museolaboratorio-d-arte-contemporanea-c-o-ex-manifattura-tab.txt` |
| Galleria delle antiche ceramiche abruzzesi (Loreto Aprutino) – mostre | ok | **sì** | 0 | `pagine/galleria-delle-antiche-ceramiche-abruzzesi-loreto-aprutino-m.txt` |
| Museo Paparella Treccia Devlet (Pescara) – mostre | ok | **sì** | 0 | `pagine/museo-paparella-treccia-devlet-pescara-mostre.txt` |
| Museo delle Genti d'Abruzzo (Pescara) – mostre | ok | **sì** | 0 | `pagine/museo-delle-genti-d-abruzzo-pescara-mostre.txt` |
| museo civico "Basilio Cascella" (Pescara) – mostre | ok | **sì** | 0 | `pagine/museo-civico-basilio-cascella-pescara-mostre.txt` |
| Il Dollaro (Cepagatti) – programma | ok | **sì** | 0 | `pagine/il-dollaro-cepagatti-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
