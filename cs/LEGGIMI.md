# Cartelloni di Cosenza letti da GitHub — 2026-12-14 10:50 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **11** in `candidati.json`
- TicketOne: {'gruppi': 47, 'ricerca': 'per nome «[\'Cosenza\', \'Rende\', \'Corigliano-Rossano\', \'Castrovillari\', "Cassano all\'Ionio", \'Acri\']», provincia CS: 47 gruppi', 'abbinamento': "eventi con TicketOne: 42 su 44\neventi con TicketOne dopo i controlli: 42\nnuovi da TicketOne: 11 Counter({'Teatro/Prosa': 7, 'Classica/': 2, 'Classica/Opera': 1, 'Teatro/Danza': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 11}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 31, già in guida con il link: 21
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 1
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 0, pagina dell'evento letta: **0** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo "Franco Azzinari" (Altomonte) – mostre | ok | no | 0 | `pagine/museo-franco-azzinari-altomonte-mostre.txt` |
| Museo del Mare della Riserva naturale Foce del fiume Crati (Cassano all'Ionio) – mostre | ok | no | 0 | `pagine/museo-del-mare-della-riserva-naturale-foce-del-fiume-crati-c.txt` |
| Museo delle Arti e dei Mestieri (Cosenza) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museofumetto.it/ | no |  | `pagine/museo-delle-arti-e-dei-mestieri-cosenza-mostre.txt` |
| Museo del Cedro di Santa Maria del Cedro (Santa Maria del Cedro) – mostre | ok | no | 0 | `pagine/museo-del-cedro-di-santa-maria-del-cedro-santa-maria-del-ced.txt` |
