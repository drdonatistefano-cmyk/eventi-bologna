# Copertura della guida per provincia e sezione

Scritto da `scripts/copertura.py` il 2026-12-07 (voci dei prossimi 30 giorni; cinema = sale con film). Famiglie di fonti: `dati/catalogo_fonti.json`. Luoghi fuori: dal censimento dei luoghi (con sito o in due fonti).

| Provincia | Spettacoli | Mostre | Incontri | Club | Cinema (sale con film) |
|---|---|---|---|---|---|
| Bologna | 🟢 165 | 🟢 30 | 🟢 95 | 🟢 18 | 🟢 43 |
| Milano | 🟢 267 | 🟢 71 | 🟢 12 | 🟢 105 | 🟢 47 |
| Ravenna | 🟠 31 | 🟢 18 | 🟢 21 | 🔴 0 | 🟢 15 |
| Ferrara | 🟠 34 | 🟢 18 | 🟢 38 | 🔴 0 | 🟢 12 |
| Modena | 🟠 37 | 🟢 14 | 🟠 2 | 🔴 0 | 🟢 28 |
| Forlì-Cesena | 🟠 21 | 🟠 2 | 🔴 0 | 🔴 0 | 🟢 20 |
| Firenze | 🟢 83 | 🟢 28 | 🔴 0 | 🟢 9 | 🟢 52 |
| Rimini | 🟠 1 | 🔴 0 | 🔴 0 | 🔴 0 | 🟠 8 |
| Torino | 🟢 42 | 🟢 22 | 🔴 0 | 🟢 20 | 🟢 37 |
| Parma | 🟠 6 | 🟠 7 | 🔴 0 | 🔴 0 | 🟠 8 |
| Reggio Emilia | 🟠 12 | 🔴 0 | 🔴 0 | 🔴 0 | 🟢 14 |
| Piacenza | 🟠 3 | 🔴 0 | 🔴 0 | 🔴 0 | 🟠 5 |

## Caselle da riempire

- 🟠 **Ravenna · spettacoli** (31 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🔴 **Ravenna · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Ferrara · spettacoli** (34 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Ferrara · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Modena · spettacoli** (37 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🟠 **Modena · incontri** (2 voci): famiglie accese (sentinella, calendari, portale_plone) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Modena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · spettacoli** (21 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · mostre** (2 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Forlì-Cesena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Forlì-Cesena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Firenze · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · spettacoli** (1 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🟠 **Rimini · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🔴 **Torino · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🟠 **Parma · spettacoli** (6 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 14 luoghi del censimento fuori dalla guida
- 🟠 **Parma · mostre** (7 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 65 luoghi del censimento fuori dalla guida
- 🔴 **Parma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Parma · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Parma · cinema** (8 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🟠 **Reggio Emilia · spettacoli** (12 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 21 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 42 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Piacenza · spettacoli** (3 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 32 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Piacenza · cinema** (5 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
