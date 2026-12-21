# Cartelloni di Arezzo letti da GitHub — 2026-12-21 01:18 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **2** in `candidati.json`
- TicketOne: {'gruppi': 29, 'ricerca': "per nome «['Arezzo', 'Sansepolcro', 'Castiglion Fiorentino', 'Cortona', 'Pratovecchio Stia', 'Poppi']», provincia AR: 29 gruppi", 'abbinamento': "eventi con TicketOne: 32 su 48\neventi con TicketOne dopo i controlli: 32\nnuovi da TicketOne: 2 Counter({'Pop e altra musica/': 2})", 'link_nuovi': 0, 'spettacoli_mancanti': 2}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 29, già in guida con il link: 29
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 1, non in guida 1

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 2, pagina dell'evento letta: **2** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Munacs - Museo Nazionale del Collezionismo Storico (Arezzo) – mostre | ok | no | 0 | `pagine/munacs-museo-nazionale-del-collezionismo-storico-arezzo-most.txt` |
| Museo diocesano d'arte sacra (Arezzo) (Arezzo) – mostre | ok | **sì** | 0 | `pagine/museo-diocesano-d-arte-sacra-arezzo-arezzo-mostre.txt` |
| Ecomuseo del Casentino - Raccolta Rurale Casa Rossi (Bibbiena) – mostre | ok | no | 0 | `pagine/ecomuseo-del-casentino-raccolta-rurale-casa-rossi-bibbiena-m.txt` |
| MAEC - Museo dell'Accademia Etrusca e della Città di Cortona (Cortona) – mostre | ok | **sì** | 0 | `pagine/maec-museo-dell-accademia-etrusca-e-della-citta-di-cortona-c.txt` |
| Museo diocesano di Cortona (Cortona) – mostre | ok | no | 0 | `pagine/museo-diocesano-di-cortona-cortona-mostre.txt` |
| Oratorio della Misericordia e Mostra Religiosa della Carità (Lucignano) – mostre | ok | no | 0 | `pagine/oratorio-della-misericordia-e-mostra-religiosa-della-carita-.txt` |
| Museo dell'Arte della Lana (Pratovecchio Stia) – mostre | ok | no | 0 | `pagine/museo-dell-arte-della-lana-pratovecchio-stia-mostre.txt` |
| Teatro Dante (Sansepolcro) – programma | ok | **sì** | 1 | `pagine/teatro-dante-sansepolcro-programma.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
