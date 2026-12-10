# Copertura della guida per provincia e sezione

Scritto da `scripts/copertura.py` il 2026-12-09 (voci dei prossimi 30 giorni; cinema = sale con film). Famiglie di fonti: `dati/catalogo_fonti.json`. Luoghi fuori: dal censimento dei luoghi (con sito o in due fonti).

| Provincia | Spettacoli | Mostre | Incontri | Club | Cinema (sale con film) |
|---|---|---|---|---|---|
| Bologna | 🟢 180 | 🟢 35 | 🟢 81 | 🟢 17 | 🟢 36 |
| Milano | 🟢 307 | 🟢 74 | 🟢 11 | 🟢 112 | 🟢 46 |
| Ravenna | 🟠 33 | 🟢 16 | 🟠 8 | 🟢 122 | 🟢 14 |
| Ferrara | 🟠 36 | 🟢 17 | 🟢 17 | 🔴 0 | 🟠 9 |
| Modena | 🟠 39 | 🟢 17 | 🔴 0 | 🔴 0 | 🟢 25 |
| Forlì-Cesena | 🟠 24 | 🟠 5 | 🔴 0 | 🟢 130 | 🟢 19 |
| Firenze | 🟢 91 | 🟢 30 | 🔴 0 | 🟢 9 | 🟢 47 |
| Rimini | 🟠 11 | 🟠 6 | 🔴 0 | 🟢 259 | 🟢 15 |
| Torino | 🟢 121 | 🟢 25 | 🔴 0 | 🟢 18 | 🟢 65 |
| Parma | 🟠 24 | 🟠 7 | 🔴 0 | 🔴 0 | 🟢 13 |
| Reggio Emilia | 🟠 22 | 🟠 5 | 🔴 0 | 🔴 0 | 🟢 28 |
| Piacenza | 🟠 28 | 🟠 5 | 🔴 0 | 🔴 0 | 🟠 8 |
| Roma | 🟢 220 | 🟢 84 | 🔴 0 | 🟢 21 | 🟢 43 |
| Verona | 🟢 79 | 🟠 5 | 🔴 0 | 🔴 0 | 🟢 12 |
| Napoli | 🟢 113 | 🟢 20 | 🔴 0 | 🟢 30 | 🟢 18 |
| Venezia | 🟠 17 | 🟢 21 | 🔴 0 | 🔴 0 | 🟢 24 |
| Genova | 🟢 54 | 🟠 7 | 🔴 0 | 🔴 0 | 🟢 11 |
| Bari | 🟢 139 | 🟢 14 | 🔴 0 | 🔴 0 | 🟠 6 |
| Lecce | 🟠 26 | 🟠 9 | 🔴 0 | 🔴 0 | 🟠 4 |
| Palermo | 🟠 34 | 🟠 6 | 🔴 0 | 🟠 1 | 🟠 7 |
| Mantova | 🟠 6 | 🟠 3 | 🔴 0 | 🔴 0 | 🟠 4 |
| Padova | 🟠 8 | 🟠 3 | 🔴 0 | 🔴 0 | 🟢 11 |
| Cagliari | 🟠 5 | 🔴 0 | 🔴 0 | 🔴 0 | 🟠 5 |
| Bolzano | 🟠 5 | 🔴 0 | 🔴 0 | 🔴 0 | 🟠 7 |
| Trento | 🟠 6 | 🟠 6 | 🔴 0 | 🔴 0 | 🟠 7 |
| Trieste | 🟠 9 | 🟠 3 | 🔴 0 | 🔴 0 | 🟠 5 |
| Varese | 🟠 17 | 🟠 1 | 🔴 0 | 🔴 0 | 🟠 8 |
| Pisa | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Livorno | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Siena | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Arezzo | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |

## Caselle da riempire

- 🟠 **Ravenna · spettacoli** (33 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🟠 **Ravenna · incontri** (8 voci): famiglie accese (sentinella, calendari, turismo_ra) ma con poca resa
- 🟠 **Ferrara · spettacoli** (36 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Ferrara · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Ferrara · cinema** (9 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Modena · spettacoli** (39 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🔴 **Modena · incontri** (0 voci): famiglie accese (sentinella, calendari, portale_plone) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Modena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · spettacoli** (24 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · mostre** (5 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Forlì-Cesena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Firenze · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · spettacoli** (11 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · mostre** (6 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Torino · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🟠 **Parma · spettacoli** (24 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 14 luoghi del censimento fuori dalla guida
- 🟠 **Parma · mostre** (7 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 65 luoghi del censimento fuori dalla guida
- 🔴 **Parma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Parma · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Reggio Emilia · spettacoli** (22 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 21 luoghi del censimento fuori dalla guida
- 🟠 **Reggio Emilia · mostre** (5 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 42 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Piacenza · spettacoli** (28 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🟠 **Piacenza · mostre** (5 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 32 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Piacenza · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Roma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 28 luoghi del censimento fuori dalla guida
- 🟠 **Verona · mostre** (5 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Verona · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Verona · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🔴 **Napoli · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🟠 **Venezia · spettacoli** (17 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🟠 **Genova · mostre** (7 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 75 luoghi del censimento fuori dalla guida
- 🔴 **Genova · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Genova · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Bari · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Bari · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Bari · cinema** (6 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🟠 **Lecce · spettacoli** (26 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 11 luoghi del censimento fuori dalla guida
- 🟠 **Lecce · mostre** (9 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 45 luoghi del censimento fuori dalla guida
- 🔴 **Lecce · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🔴 **Lecce · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🟠 **Lecce · cinema** (4 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🟠 **Palermo · spettacoli** (34 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 24 luoghi del censimento fuori dalla guida
- 🟠 **Palermo · mostre** (6 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 78 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 3 luoghi del censimento fuori dalla guida
- 🟠 **Palermo · club** (1 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Palermo · cinema** (7 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Mantova · spettacoli** (6 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🟠 **Mantova · mostre** (3 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 32 luoghi del censimento fuori dalla guida
- 🔴 **Mantova · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Mantova · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Mantova · cinema** (4 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Padova · spettacoli** (8 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🟠 **Padova · mostre** (3 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 48 luoghi del censimento fuori dalla guida
- 🔴 **Padova · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 3 luoghi del censimento fuori dalla guida
- 🔴 **Padova · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🟠 **Cagliari · spettacoli** (5 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Cagliari · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Cagliari · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Cagliari · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Cagliari · cinema** (5 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🟠 **Bolzano · spettacoli** (5 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🔴 **Bolzano · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 124 luoghi del censimento fuori dalla guida
- 🔴 **Bolzano · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 27 luoghi del censimento fuori dalla guida
- 🔴 **Bolzano · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🟠 **Bolzano · cinema** (7 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 16 luoghi del censimento fuori dalla guida
- 🟠 **Trento · spettacoli** (6 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 17 luoghi del censimento fuori dalla guida
- 🟠 **Trento · mostre** (6 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 76 luoghi del censimento fuori dalla guida
- 🔴 **Trento · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🔴 **Trento · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 3 luoghi del censimento fuori dalla guida
- 🟠 **Trento · cinema** (7 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🟠 **Trieste · spettacoli** (9 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Trieste · mostre** (3 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🔴 **Trieste · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Trieste · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Trieste · cinema** (5 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🟠 **Varese · spettacoli** (17 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🟠 **Varese · mostre** (1 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 48 luoghi del censimento fuori dalla guida
- 🔴 **Varese · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 104 luoghi del censimento fuori dalla guida
- 🔴 **Varese · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Varese · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Pisa · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 26 luoghi del censimento fuori dalla guida
- 🔴 **Pisa · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 66 luoghi del censimento fuori dalla guida
- 🔴 **Pisa · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Pisa · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 11 luoghi del censimento fuori dalla guida
- 🔴 **Pisa · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 16 luoghi del censimento fuori dalla guida
- 🔴 **Livorno · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Livorno · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 47 luoghi del censimento fuori dalla guida
- 🔴 **Livorno · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🔴 **Livorno · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Livorno · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 11 luoghi del censimento fuori dalla guida
- 🔴 **Siena · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 26 luoghi del censimento fuori dalla guida
- 🔴 **Siena · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 79 luoghi del censimento fuori dalla guida
- 🔴 **Siena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🔴 **Siena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Siena · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🔴 **Arezzo · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Arezzo · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 60 luoghi del censimento fuori dalla guida
- 🔴 **Arezzo · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Arezzo · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🔴 **Arezzo · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 2 luoghi del censimento fuori dalla guida
