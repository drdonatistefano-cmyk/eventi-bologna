# Cartelloni di Alessandria letti da GitHub — 2026-12-21 01:37 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **10** in `candidati.json`
- TicketOne: {'gruppi': 68, 'ricerca': "per nome «['Alessandria', 'Tortona', 'Acqui Terme', 'Ovada', 'Casale Monferrato', 'Novi Ligure']», provincia AL: 68 gruppi", 'abbinamento': "eventi con TicketOne: 61 su 66\neventi con TicketOne dopo i controlli: 61\nnuovi da TicketOne: 10 Counter({'Teatro/Musical': 5, 'Pop e altra musica/': 3, 'Classica/Opera': 1, 'Classica/': 1})", 'link_nuovi': 0, 'spettacoli_mancanti': 10}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 42, già in guida con il link: 34
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 1

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 5, pagina dell'evento letta: **4** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Museo ACdB (Alessandria Città delle Biciclette) (Alessandria) – mostre | ok | **sì** | 0 | `pagine/museo-acdb-alessandria-citta-delle-biciclette-alessandria-mo.txt` |
| Museo Civico e Gipsoteca Bistolfi (Casale Monferrato) – mostre | ok | no | 0 | `pagine/museo-civico-e-gipsoteca-bistolfi-casale-monferrato-mostre.txt` |
| complesso museale ebraico di Casale Monferrato (Casale Monferrato) – mostre | ok | no | 0 | `pagine/complesso-museale-ebraico-di-casale-monferrato-casale-monfer.txt` |
| Galleria civica d'arte moderna e sala dei reperti di Libarna (Serravalle Scrivia) – mostre | ok | **sì** | 0 | `pagine/galleria-civica-d-arte-moderna-e-sala-dei-reperti-di-libarna.txt` |
| Museo del Gioiello (Valenza) – mostre | ok | no | 0 | `pagine/museo-del-gioiello-valenza-mostre.txt` |
| Museo Didattico in Piazza Quarto Stato (Volpedo) – mostre | ok | no | 0 | `pagine/museo-didattico-in-piazza-quarto-stato-volpedo-mostre.txt` |
| La Crescentina (Fubine Monferrato) – programma | ok | no | 0 | `pagine/la-crescentina-fubine-monferrato-programma.txt` |
| Teatro Romualdo Marenco (Novi Ligure) – programma | ok | **sì** | 0 | `pagine/teatro-romualdo-marenco-novi-ligure-programma.txt` |
| Teatro Sociale di Valenza (Valenza) – programma | ok | **sì** | 0 | `pagine/teatro-sociale-di-valenza-valenza-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
