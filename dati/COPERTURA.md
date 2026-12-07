# Copertura della guida per provincia e sezione

Scritto da `scripts/copertura.py` il 2026-12-07 (voci dei prossimi 30 giorni; cinema = sale con film). Famiglie di fonti: `dati/catalogo_fonti.json`. Luoghi fuori: dal censimento dei luoghi (con sito o in due fonti).

| Provincia | Spettacoli | Mostre | Incontri | Club | Cinema (sale con film) |
|---|---|---|---|---|---|
| Bologna | 🟢 167 | 🟢 30 | 🟢 103 | 🟢 16 | 🟢 43 |
| Milano | 🟢 267 | 🟢 71 | 🟢 12 | 🟢 106 | 🟢 47 |
| Ravenna | 🟠 31 | 🟢 18 | 🟢 21 | 🟢 110 | 🟢 15 |
| Ferrara | 🟠 35 | 🟢 18 | 🟢 40 | 🔴 0 | 🟢 12 |
| Modena | 🟠 39 | 🟢 14 | 🟠 2 | 🔴 0 | 🟢 28 |
| Forlì-Cesena | 🟠 24 | 🟠 2 | 🔴 0 | 🟢 133 | 🟢 20 |
| Firenze | 🟢 83 | 🟢 28 | 🔴 0 | 🟢 8 | 🟢 52 |
| Rimini | 🟠 13 | 🔴 0 | 🔴 0 | 🟢 260 | 🟠 8 |
| Torino | 🟢 80 | 🟢 22 | 🔴 0 | 🟢 16 | 🟢 37 |
| Parma | 🟠 22 | 🟠 7 | 🔴 0 | 🔴 0 | 🟠 8 |
| Reggio Emilia | 🟠 16 | 🔴 0 | 🔴 0 | 🔴 0 | 🟢 14 |
| Piacenza | 🟠 23 | 🟠 3 | 🔴 0 | 🔴 0 | 🟠 5 |
| Roma | 🔴 0 | 🔴 0 | 🔴 0 | 🟢 21 | 🔴 0 |
| Verona | 🟠 2 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Napoli | 🔴 0 | 🔴 0 | 🔴 0 | 🟢 32 | 🔴 0 |
| Venezia | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Genova | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Bari | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Lecce | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Palermo | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |

## Caselle da riempire

- 🟠 **Ravenna · spettacoli** (31 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🟠 **Ferrara · spettacoli** (35 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Ferrara · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Modena · spettacoli** (39 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🟠 **Modena · incontri** (2 voci): famiglie accese (sentinella, calendari, portale_plone) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Modena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · spettacoli** (24 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · mostre** (2 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Forlì-Cesena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Firenze · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · spettacoli** (13 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🔴 **Torino · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🟠 **Parma · spettacoli** (22 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 14 luoghi del censimento fuori dalla guida
- 🟠 **Parma · mostre** (7 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 65 luoghi del censimento fuori dalla guida
- 🔴 **Parma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Parma · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Parma · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🟠 **Reggio Emilia · spettacoli** (16 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 21 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 42 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Piacenza · spettacoli** (23 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🟠 **Piacenza · mostre** (3 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 32 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Piacenza · cinema** (5 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Roma · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 22 luoghi del censimento fuori dalla guida
- 🔴 **Roma · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 151 luoghi del censimento fuori dalla guida
- 🔴 **Roma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Roma · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 72 luoghi del censimento fuori dalla guida
- 🟠 **Verona · spettacoli** (2 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 16 luoghi del censimento fuori dalla guida
- 🔴 **Verona · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Verona · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Verona · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🔴 **Verona · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🔴 **Napoli · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 29 luoghi del censimento fuori dalla guida
- 🔴 **Napoli · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 107 luoghi del censimento fuori dalla guida
- 🔴 **Napoli · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Napoli · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 28 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 77 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Venezia · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
- 🔴 **Genova · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa
- 🔴 **Genova · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa
- 🔴 **Genova · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Genova · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🔴 **Genova · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa
- 🔴 **Bari · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 27 luoghi del censimento fuori dalla guida
- 🔴 **Bari · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 51 luoghi del censimento fuori dalla guida
- 🔴 **Bari · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Bari · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Bari · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Lecce · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 3 luoghi del censimento fuori dalla guida
- 🔴 **Lecce · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 25 luoghi del censimento fuori dalla guida
- 🔴 **Lecce · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Lecce · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🔴 **Lecce · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 24 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 78 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 3 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🔴 **Palermo · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 10 luoghi del censimento fuori dalla guida
