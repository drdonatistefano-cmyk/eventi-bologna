# Cartelloni di Frosinone letti da GitHub — 2026-12-21 01:58 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **12** in `candidati.json`
- TicketOne: {'gruppi': 5, 'ricerca': "per nome «['Frosinone', 'Cassino', 'Alatri', 'Anagni', 'Ceprano', 'Aquino']», provincia FR: 5 gruppi", 'abbinamento': 'eventi con TicketOne: 5 su 26\neventi con TicketOne dopo i controlli: 5\nnuovi da TicketOne: 0 Counter()', 'link_nuovi': 0, 'spettacoli_mancanti': 0}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 4, già in guida con il link: 4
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
| Museo arte della lana di Arpino (Arpino) – mostre | ok | **sì** | 0 | `pagine/museo-arte-della-lana-di-arpino-arpino-mostre.txt` |
| Museo Abbaziale di Montecassino (Cassino) – mostre | ok | **sì** | 0 | `pagine/museo-abbaziale-di-montecassino-cassino-mostre.txt` |
| Museo d'arte contemporanea di Cassino (Cassino) – mostre | ok | **sì** | 0 | `pagine/museo-d-arte-contemporanea-di-cassino-cassino-mostre.txt` |
| Esposizione permanente di costumi teatrali (Serrone) – mostre | ok | **sì** | 26 | `pagine/esposizione-permanente-di-costumi-teatrali-serrone-mostre.txt` |
| Associazione Oltre L'Occidente Srl (Frosinone) – programma | ok | **sì** | 0 | `pagine/associazione-oltre-l-occidente-srl-frosinone-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
