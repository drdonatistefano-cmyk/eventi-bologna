# Cartelloni di Parma letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **0** in `candidati.json`
- TicketOne: {'gruppi': 37, 'ricerca': "per nome «['Parma', 'Fidenza', 'Salsomaggiore Terme', 'Busseto', 'Noceto']», provincia PR: 37 gruppi", 'abbinamento': 'eventi con TicketOne: 42 su 68\neventi con TicketOne dopo i controlli: 42\nnuovi da TicketOne: 0 Counter()', 'link_nuovi': 1, 'spettacoli_mancanti': 0, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 19, già in guida con il link: 19
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **0**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 0
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 0

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 3, pagina dell'evento letta: **1** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Centro studi movimenti (Parma) – incontri | ok | **sì** | 0 | `pagine/centro-studi-movimenti-parma-incontri.txt` |
| Museo nazionale Giuseppe Verdi (Busseto) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://bussetolive.com/it/eventi/ | no |  | `pagine/museo-nazionale-giuseppe-verdi-busseto-mostre.txt` |
| Museo del pomodoro (Collecchio) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museidelcibo.it/event/ | no |  | `pagine/museo-del-pomodoro-collecchio-mostre.txt` |
| Museo del Duomo di Fidenza (Fidenza) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museoduomofidenza.it/eventi/ | no |  | `pagine/museo-del-duomo-di-fidenza-fidenza-mostre.txt` |
| Collezione d'arte Franco Maria Ricci (Fontanellato) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.labirintodifrancomariaricci.it/ | no |  | `pagine/collezione-d-arte-franco-maria-ricci-fontanellato-mostre.txt` |
| Museo della tipografia Fernando Libassi (Noceto) – mostre | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://vascavotivadinoceto.it/attivita/calendario-appuntament | no |  | `pagine/museo-della-tipografia-fernando-libassi-noceto-mostre.txt` |
| Casa della Musica (Parma) – mostre | ok | **sì** | 0 | `pagine/casa-della-musica-parma-mostre.txt` |
| Castello dei Burattini - Museo Giordano Ferrari (Parma) – mostre | ok | **sì** | 0 | `pagine/castello-dei-burattini-museo-giordano-ferrari-parma-mostre.txt` |
| Museo Glauco Lombardi (Parma) – mostre | ok | no | 0 | `pagine/museo-glauco-lombardi-parma-mostre.txt` |
| Museo d'Arte Cinese ed Etnografico (Parma) – mostre | ok | no | 0 | `pagine/museo-d-arte-cinese-ed-etnografico-parma-mostre.txt` |
| Museo di storia naturale di Parma (Parma) – mostre | ok | no | 0 | `pagine/museo-di-storia-naturale-di-parma-parma-mostre.txt` |
| Fondazione Magnani-Rocca (Traversetolo) – mostre | ok | **sì** | 0 | `pagine/fondazione-magnani-rocca-traversetolo-mostre.txt` |
| Museo Renato Brozzi (Traversetolo) – mostre | ok | no | 0 | `pagine/museo-renato-brozzi-traversetolo-mostre.txt` |
| Teatro Due (Parma) – programma | ok | **sì** | 0 | `pagine/teatro-due-parma-programma.txt` |
| Teatro Regio (Parma) – programma | ok | **sì** | 0 | `pagine/teatro-regio-parma-programma.txt` |
| Castello di Bardi (Bardi) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/bardi/ | no |  | `pagine/castello-di-bardi-bardi-visite-guidate.txt` |
| Santuario della Madonna di San Marco (Bedonia) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/santuario-della-madonna-di-san- | no |  | `pagine/santuario-della-madonna-di-san-marco-bedonia-visite-guidate.txt` |
| Museo Martino Jasoni (Berceto) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-martino-jasoni/ | no |  | `pagine/museo-martino-jasoni-berceto-visite-guidate.txt` |
| Casa natale di Giuseppe Verdi (Busseto) – visite guidate | ok | **sì** | 0 | `pagine/casa-natale-di-giuseppe-verdi-busseto-visite-guidate.txt` |
| Museo del Pomodoro (Collecchio) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://www.museidelcibo.it/info-pratiche/servizi-per-i- | no |  | `pagine/museo-del-pomodoro-collecchio-visite-guidate.txt` |
| Museo della Pasta (Collecchio) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://pasta.museidelcibo.it/informazioni-e-contatti/in | no |  | `pagine/museo-della-pasta-collecchio-visite-guidate.txt` |
| Cappella ducale di San Liborio (Colorno) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/in-bici-verso-colorno/ | no |  | `pagine/cappella-ducale-di-san-liborio-colorno-visite-guidate.txt` |
| Reggia di Colorno (Colorno) – visite guidate | ok | no | 0 | `pagine/reggia-di-colorno-colorno-visite-guidate.txt` |
| Museo Massonico Internazionale (Compiano) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/compiano-localita/ | no |  | `pagine/museo-massonico-internazionale-compiano-visite-guidate.txt` |
| Castello di Felino (Felino) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://salamedifelino.museidelcibo.it/informazioni-e-co | no |  | `pagine/castello-di-felino-felino-visite-guidate.txt` |
| Rocca Sanvitale (Fontanellato) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/rocca-sanvitale-di-fontanellato | no |  | `pagine/rocca-sanvitale-fontanellato-visite-guidate.txt` |
| Teatro comunale Pompeo Piazza (Fontanellato) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/teatro-comunale-di-fontanellato | no |  | `pagine/teatro-comunale-pompeo-piazza-fontanellato-visite-guidate.txt` |
| Museo storico dei lucchetti – Collezione Vittorio Cavalli (Neviano degli Arduini) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-storico-dei-lucchetti-col | no |  | `pagine/museo-storico-dei-lucchetti-collezione-vittorio-cavalli-nevi.txt` |
| Museo storico della Resistenza di Sasso (Neviano degli Arduini) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-storico-della-resistenza/ | no |  | `pagine/museo-storico-della-resistenza-di-sasso-neviano-degli-arduin.txt` |
| Castello della Musica – Museo della Liuteria e Museo del Disco (Noceto) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/castello-della-musica/ | no |  | `pagine/castello-della-musica-museo-della-liuteria-e-museo-del-disco.txt` |
| Museo della tipografia Ferdinando Libassi (Noceto) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-della-tipografia-ferdinan | no |  | `pagine/museo-della-tipografia-ferdinando-libassi-noceto-visite-guid.txt` |
| Museo della Vasca votiva (Noceto) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://vascavotivadinoceto.it/ | no |  | `pagine/museo-della-vasca-votiva-noceto-visite-guidate.txt` |
| Antica Spezieria di San Giovanni (Parma) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://complessopilotta.it/ | no |  | `pagine/antica-spezieria-di-san-giovanni-parma-visite-guidate.txt` |
| Battistero e Museo Diocesano (Parma) – visite guidate | ok | no | 0 | `pagine/battistero-e-museo-diocesano-parma-visite-guidate.txt` |
| Casa natale e Museo Arturo Toscanini (Parma) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/casa-natale-e-museo-di-arturo-t | no |  | `pagine/casa-natale-e-museo-arturo-toscanini-parma-visite-guidate.txt` |
| Chiesa di Santa Croce (Parma) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/parma-a-pedali/ | no |  | `pagine/chiesa-di-santa-croce-parma-visite-guidate.txt` |
| CSAC, Centro Studi e Archivio della Comunicazione (Parma) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-dello-csac/ | no |  | `pagine/csac-centro-studi-e-archivio-della-comunicazione-parma-visit.txt` |
| Museo d'Arte Cinese ed Etnografico (Parma) – visite guidate | ok | **sì** | 0 | `pagine/museo-d-arte-cinese-ed-etnografico-parma-visite-guidate.txt` |
| Museo Glauco Lombardi (Parma) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-glauco-lombardi/ | no |  | `pagine/museo-glauco-lombardi-parma-visite-guidate.txt` |
| Museo Il Mondo piccolo (Roccabianca) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/museo-il-mondo-piccolo/ | no |  | `pagine/museo-il-mondo-piccolo-roccabianca-visite-guidate.txt` |
| Rocca (Castello) di Roccabianca (Roccabianca) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/castello-di-roccabianca/ | no |  | `pagine/rocca-castello-di-roccabianca-roccabianca-visite-guidate.txt` |
| Pieve di San Genesio (San Secondo Parmense) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/pieve-di-san-genesio-san-second | no |  | `pagine/pieve-di-san-genesio-san-secondo-parmense-visite-guidate.txt` |
| Rocca dei Rossi (San Secondo Parmense) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/rocca-dei-rossi/ | no |  | `pagine/rocca-dei-rossi-san-secondo-parmense-visite-guidate.txt` |
| Sinagoga e Museo ebraico «Fausto Levi» (Soragna) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/sinagoga-e-museo-ebraico-fausto | no |  | `pagine/sinagoga-e-museo-ebraico-fausto-levi-soragna-visite-guidate.txt` |
| Corte civica Bruno Agresti e Sala Proferio Grossi (Traversetolo) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/traversetolo/ | no |  | `pagine/corte-civica-bruno-agresti-e-sala-proferio-grossi-traverseto.txt` |
| Fondazione Magnani-Rocca (Traversetolo) – visite guidate | ok | **sì** | 0 | `pagine/fondazione-magnani-rocca-traversetolo-visite-guidate.txt` |
| Museo della Resistenza (Valmozzola) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://parmawelcome.it/scheda/valmozzola/ | no |  | `pagine/museo-della-resistenza-valmozzola-visite-guidate.txt` |
| Mentelocale Parma – itinerari | ok | **sì** | 0 | `pagine/mentelocale-parma-itinerari.txt` |
| Mentelocale Parma – itinerari | ok | **sì** | 0 | `pagine/mentelocale-parma-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Parma – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-parma-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Parma – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-parma-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Parma – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-parma-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Parma – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-parma-agenda-visite-anche-fra-le-mostre.txt` |
