# Cartelloni di Firenze letti da GitHub — 2026-12-21 01:04 UTC

Il giro del lunedì legge questi file e non apre pagine web.

- Candidati da giudicare (non ancora in guida): **56** in `candidati.json`
- TicketOne: {'gruppi': 240, 'ricerca': "per nome «['Firenze', 'Empoli']», provincia FI: 240 gruppi", 'abbinamento': "eventi con TicketOne: 308 su 437\neventi con TicketOne dopo i controlli: 308\nnuovi da TicketOne: 30 Counter({'Teatro/Prosa': 17, 'Pop e altra musica/': 10, 'Jazz/': 2, 'Teatro/Musical': 1})", 'link_nuovi': 1, 'spettacoli_mancanti': 30, 'link_scritti': True}
- Songkick: non previsto per questa città

## Controllo TicketOne (date in vendita nei prossimi 3 mesi)

- Date in vendita: 170, già in guida con il link: 131
- Date in più di spettacoli già in guida, messe fra i candidati pronti: **14**
- Forse in guida ma senza link TicketOne, da controllare: **0**
- In vendita e non in guida (spesso pacchetti, prove TV, laboratori): 2
- Mostre in vendita su TicketOne: senza link in guida 0, non in guida 2

Il dettaglio è in `candidati.json`, voce `controllo_ticketone.da_controllare`.

## Schede povere (prossime 3 settimane)

- Eventi con la scheda povera: 40, pagina dell'evento letta: **20** (testo in `povere/<id>.txt`, elenco in `povere.json`)
- Da completare con parole tue: protagonisti in `chi`, ora, durata e prezzi se scritti, una descrizione di 1-2 frasi. Mai copiare il testo.

## Pagine dei cartelloni

| Pagina | Esito | Cambiata | Eventi strutturati | Testo |
|---|---|---|---|---|
| Fondazione Teatro della Toscana (Pergola, Niccolini, Era) | ok | **sì** | 0 | `pagine/fondazione-teatro-della-toscana-pergola-niccolini-era.txt` |
| Teatro Verdi Firenze | ok | **sì** | 0 | `pagine/teatro-verdi-firenze.txt` |
| Maggio Musicale Fiorentino | ok | **sì** | 0 | `pagine/maggio-musicale-fiorentino.txt` |
| Destination Florence – eventi | ok | **sì** | 0 | `pagine/destination-florence-eventi.txt` |
| Mentelocale – cosa fare a Firenze | ok | **sì** | 0 | `pagine/mentelocale-cosa-fare-a-firenze.txt` |
| Teatro Cartiere Carrara – tutti gli eventi | ok | **sì** | 0 | `pagine/teatro-cartiere-carrara-tutti-gli-eventi.txt` |
| Viper Theatre – concerti | ok | **sì** | 11 | `pagine/viper-theatre-concerti.txt` |
| Mandela Forum – eventi | ok | **sì** | 0 | `pagine/mandela-forum-eventi.txt` |
| Bit Concerti – elenco eventi (Mandela Forum, Teatro Verdi, Cartiere Carrara) | ok | **sì** | 0 | `pagine/bit-concerti-elenco-eventi-mandela-forum-teatro-verdi-cartie.txt` |
| Viper Theatre – prossimi eventi (anche le serate ospitate al Tenax) | ok | **sì** | 11 | `pagine/viper-theatre-prossimi-eventi-anche-le-serate-ospitate-al-te.txt` |
| Fever – concerti Candlelight a Firenze (Sala Vanni, Teatro Niccolini) | ok | **sì** | 15 | `pagine/fever-concerti-candlelight-a-firenze-sala-vanni-teatro-nicco.txt` |
| Songkick – concerti a Firenze e dintorni | ok | **sì** |  | `pagine/songkick-concerti-a-firenze-e-dintorni.txt` |
| Teatro Regina Margherita (Barberino Tavarnelle) – programma | ok | **sì** | 0 | `pagine/teatro-regina-margherita-barberino-tavarnelle-programma.txt` |
| Institut Français Firenze (Firenze) – programma | ok | no | 0 | `pagine/institut-francais-firenze-firenze-programma.txt` |
| Sala della Musica (Firenze) – programma | ok | **sì** | 0 | `pagine/sala-della-musica-firenze-programma.txt` |
| Teatro 13 (Firenze) – programma | ok | **sì** | 0 | `pagine/teatro-13-firenze-programma.txt` |
| Teatro dell'Affratellamento (Firenze) – programma | ok | **sì** | 0 | `pagine/teatro-dell-affratellamento-firenze-programma.txt` |
| Teatro di Cestello (Firenze) – programma | non letta: TimeoutError: Page.goto: Timeout 60000ms exceeded. | no |  | `pagine/teatro-di-cestello-firenze-programma.txt` |
| Fonte della Fata Morgana (Bagno a Ripoli) – mostre | ok | **sì** | 0 | `pagine/fonte-della-fata-morgana-bagno-a-ripoli-mostre.txt` |
| Museo archeologico di Gonfienti (Campi Bisenzio) – mostre | ok | no | 0 | `pagine/museo-archeologico-di-gonfienti-campi-bisenzio-mostre.txt` |
| Art Athletic Center, Museo Storico degli Attrezzi Sportivi Walter Rontani (Firenze) – mostre | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/luogo/maf-museo-archeologico-nazi | no |  | `pagine/art-athletic-center-museo-storico-degli-attrezzi-sportivi-wa.txt` |
| Cortile dei Fiorentini (Firenze) – mostre | ok | **sì** | 0 | `pagine/cortile-dei-fiorentini-firenze-mostre.txt` |
| Galleria delle pitture e delle statue degli Uffizi (Firenze) – mostre | ok | no | 0 | `pagine/galleria-delle-pitture-e-delle-statue-degli-uffizi-firenze-m.txt` |
| Giardino delle Scuderie Reali e Edificio delle Pagliere (Firenze) – mostre | ok | no | 0 | `pagine/giardino-delle-scuderie-reali-e-edificio-delle-pagliere-fire.txt` |
| Museo Agrario Tropicale dell'Istituto Agronomico Per L'Oltremare (Firenze) – mostre | ok | **sì** | 0 | `pagine/museo-agrario-tropicale-dell-istituto-agronomico-per-l-oltre.txt` |
| Museo Horne (Firenze) – mostre | ok | no | 0 | `pagine/museo-horne-firenze-mostre.txt` |
| Museo Nazionale Alinari della Fotografia (Firenze) – mostre | ok | **sì** | 0 | `pagine/museo-nazionale-alinari-della-fotografia-firenze-mostre.txt` |
| Museo del Calcio (Firenze) – mostre | ok | **sì** | 0 | `pagine/museo-del-calcio-firenze-mostre.txt` |
| Museo nazionale di antropologia ed etnologia (Firenze) – mostre | ok | no | 0 | `pagine/museo-nazionale-di-antropologia-ed-etnologia-firenze-mostre.txt` |
| Palazzo del Bargello (Firenze) – mostre | ok | **sì** | 0 | `pagine/palazzo-del-bargello-firenze-mostre.txt` |
| Museo archeologico di Montelupo (Montelupo Fiorentino) – mostre | ok | no | 0 | `pagine/museo-archeologico-di-montelupo-montelupo-fiorentino-mostre.txt` |
| L'Albergaccio di Niccolò Machiavelli (San Casciano in Val di Pesa) – mostre | ok | **sì** | 0 | `pagine/l-albergaccio-di-niccolo-machiavelli-san-casciano-in-val-di-.txt` |
| Museo Geopaleontologico di Scandicci (Scandicci) – mostre | ok | no | 0 | `pagine/museo-geopaleontologico-di-scandicci-scandicci-mostre.txt` |
| Museo dei Ferri Taglienti - Bottega del Coltellinaio (Scarperia e San Piero) – mostre | ok | no | 0 | `pagine/museo-dei-ferri-taglienti-bottega-del-coltellinaio-scarperia.txt` |
| Castello dei Conti Guidi - Museo leonardiano (Vinci) – mostre | ok | no | 0 | `pagine/castello-dei-conti-guidi-museo-leonardiano-vinci-mostre.txt` |
| Biblioteca Comunale Di Impruneta (Impruneta) – incontri | ok | **sì** | 0 | `pagine/biblioteca-comunale-di-impruneta-impruneta-incontri.txt` |
| Biblioteca del Museo della Ceramica (Montelupo Fiorentino) – incontri | ok | **sì** | 0 | `pagine/biblioteca-del-museo-della-ceramica-montelupo-fiorentino-inc.txt` |
| Biblioteca del Centro di Documentazione e Produzione didattica del Comune di Scandicci (Scandicci) – incontri | ok | **sì** | 0 | `pagine/biblioteca-del-centro-di-documentazione-e-produzione-didatti.txt` |
| Cinema Teatro La Compagnia (Firenze) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-la-compagnia-firenze-eventi-dal-vivo.txt` |
| Cinema Teatro Odeon (Firenze) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-teatro-odeon-firenze-eventi-dal-vivo.txt` |
| Teatro Cinema Italia (Pontassieve) – eventi dal vivo | ok | **sì** | 0 | `pagine/teatro-cinema-italia-pontassieve-eventi-dal-vivo.txt` |
| Cinema Auditorium Stensen (Firenze) – eventi dal vivo | ok | **sì** | 0 | `pagine/cinema-auditorium-stensen-firenze-eventi-dal-vivo.txt` |
| Antico Spedale del Bigallo (Bagno a Ripoli) – visite guidate | ok | **sì** | 0 | `pagine/antico-spedale-del-bigallo-bagno-a-ripoli-visite-guidate.txt` |
| BeGo, Museo Benozzo Gozzoli (Castelfiorentino) – visite guidate | ok | no | 0 | `pagine/bego-museo-benozzo-gozzoli-castelfiorentino-visite-guidate.txt` |
| Area archeologica e Museo archeologico di Fiesole (Fiesole) – visite guidate | ok | no | 0 | `pagine/area-archeologica-e-museo-archeologico-di-fiesole-fiesole-vi.txt` |
| Basilica di San Lorenzo (Firenze) – visite guidate | non letta: Error: Page.goto: net::ERR_EMPTY_RESPONSE at https://sanlorenzofirenze.it/visite-guidate-gratuita-scuole/ | no |  | `pagine/basilica-di-san-lorenzo-firenze-visite-guidate.txt` |
| Basilica di Santa Croce (Firenze) – visite guidate | ok | no | 0 | `pagine/basilica-di-santa-croce-firenze-visite-guidate.txt` |
| Casa Buonarroti (Firenze) – visite guidate | ok | no | 0 | `pagine/casa-buonarroti-firenze-visite-guidate.txt` |
| Corridoio Vasariano (Firenze) – visite guidate | ok | no | 0 | `pagine/corridoio-vasariano-firenze-visite-guidate.txt` |
| Galleria dell'Accademia (Firenze) – visite guidate | ok | no | 0 | `pagine/galleria-dell-accademia-firenze-visite-guidate.txt` |
| Museo Archeologico Nazionale di Firenze (Firenze) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museitoscana.cultura.gov.it/news/i-luoghi-della- | no |  | `pagine/museo-archeologico-nazionale-di-firenze-firenze-visite-guida.txt` |
| Museo dell'Opificio delle Pietre Dure (Firenze) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://opificiodellepietredure.cultura.gov.it/ | no |  | `pagine/museo-dell-opificio-delle-pietre-dure-firenze-visite-guidate.txt` |
| Museo di San Marco (Firenze) – visite guidate | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://museitoscana.cultura.gov.it/luoghi_della_cultura | no |  | `pagine/museo-di-san-marco-firenze-visite-guidate.txt` |
| Museo Galileo (Firenze) – visite guidate | ok | no | 0 | `pagine/museo-galileo-firenze-visite-guidate.txt` |
| Museo La Specola (Firenze) – visite guidate | ok | no | 0 | `pagine/museo-la-specola-firenze-visite-guidate.txt` |
| Museo Novecento (Firenze) – visite guidate | ok | **sì** | 0 | `pagine/museo-novecento-firenze-visite-guidate.txt` |
| Museo Stibbert (Firenze) – visite guidate | ok | no | 0 | `pagine/museo-stibbert-firenze-visite-guidate.txt` |
| Palazzo Strozzi (Firenze) – visite guidate | ok | **sì** | 0 | `pagine/palazzo-strozzi-firenze-visite-guidate.txt` |
| Villa medicea della Petraia (Firenze) – visite guidate | ok | **sì** | 0 | `pagine/villa-medicea-della-petraia-firenze-visite-guidate.txt` |
| Museo Ginori della Manifattura di Doccia (Sesto Fiorentino) – visite guidate | ok | no | 0 | `pagine/museo-ginori-della-manifattura-di-doccia-sesto-fiorentino-vi.txt` |
| Casa natale di Leonardo ad Anchiano (Vinci) – visite guidate | ok | no | 0 | `pagine/casa-natale-di-leonardo-ad-anchiano-vinci-visite-guidate.txt` |
| Mentelocale Firenze – itinerari | ok | **sì** | 0 | `pagine/mentelocale-firenze-itinerari.txt` |
| Mentelocale Firenze – itinerari | ok | **sì** | 0 | `pagine/mentelocale-firenze-itinerari.txt` |
| Ministero della Cultura – eventi | non letta: Error: Page.goto: net::ERR_CONNECTION_TIMED_OUT at https://cultura.gov.it/eventi/cerca-evento | no |  | `pagine/ministero-della-cultura-eventi.txt` |
| Mentelocale Firenze – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-firenze-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Firenze – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-firenze-agenda-visite-anche-fra-le-mostre.txt` |
| Mentelocale Firenze – agenda (visite anche fra le mostre) | ok | **sì** | 0 | `pagine/mentelocale-firenze-agenda-visite-anche-fra-le-mostre.txt` |
