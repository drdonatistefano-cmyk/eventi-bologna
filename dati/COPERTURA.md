# Copertura della guida per provincia e sezione

Scritto da `scripts/copertura.py` il 2026-12-06 (voci dei prossimi 30 giorni; cinema = sale con film). Famiglie di fonti: `dati/catalogo_fonti.json`. Luoghi fuori: dal censimento dei luoghi (con sito o in due fonti).

| Provincia | Spettacoli | Mostre | Incontri | Club | Cinema (sale con film) |
|---|---|---|---|---|---|
| Bologna | 🟢 168 | 🟢 28 | 🟢 85 | 🟢 17 | 🟢 43 |
| Milano | 🟢 252 | 🟢 71 | 🟠 9 | 🟢 96 | 🟢 47 |
| Ravenna | 🟠 28 | 🟢 18 | 🟢 21 | 🔴 0 | 🟢 15 |
| Ferrara | 🟠 37 | 🟢 17 | 🟢 30 | 🔴 0 | 🟢 12 |
| Modena | 🟢 40 | 🟠 4 | 🔴 0 | 🔴 0 | 🟢 28 |
| Forlì-Cesena | 🟠 23 | 🟠 2 | 🔴 0 | 🔴 0 | 🟢 20 |
| Firenze | 🟢 84 | 🟢 26 | 🔴 0 | 🟠 3 | 🟢 49 |
| Rimini | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Torino | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Parma | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Reggio Emilia | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |
| Piacenza | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 | 🔴 0 |

## Caselle da riempire

- 🟠 **Milano · incontri** (9 voci): famiglie accese (sentinella, calendari, milano_incontri) ma con poca resa
- 🟠 **Ravenna · spettacoli** (28 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 12 luoghi del censimento fuori dalla guida
- 🔴 **Ravenna · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🟠 **Ferrara · spettacoli** (37 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Ferrara · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Modena · mostre** (4 voci): famiglie accese (sentinella, calendari, arte, portale_plone, visitromagna) ma con poca resa; 48 luoghi del censimento fuori dalla guida
- 🔴 **Modena · incontri** (0 voci): famiglie accese (sentinella, calendari, portale_plone) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Modena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · spettacoli** (23 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · mostre** (2 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Forlì-Cesena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Forlì-Cesena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Firenze · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Firenze · club** (3 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 46 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Rimini · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🔴 **Torino · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, cinema_live) ma con poca resa; 52 luoghi del censimento fuori dalla guida
- 🔴 **Torino · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 183 luoghi del censimento fuori dalla guida
- 🔴 **Torino · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 20 luoghi del censimento fuori dalla guida
- 🔴 **Torino · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🔴 **Torino · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 41 luoghi del censimento fuori dalla guida
- 🔴 **Parma · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 14 luoghi del censimento fuori dalla guida
- 🔴 **Parma · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 65 luoghi del censimento fuori dalla guida
- 🔴 **Parma · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 6 luoghi del censimento fuori dalla guida
- 🔴 **Parma · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 2 luoghi del censimento fuori dalla guida
- 🔴 **Parma · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 9 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 21 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 42 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 15 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Reggio Emilia · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 19 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · spettacoli** (0 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari, visitemilia, cinema_live) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · mostre** (0 voci): famiglie accese (sentinella, calendari, arte, visitromagna, visitemilia) ma con poca resa; 32 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Piacenza · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🔴 **Piacenza · cinema** (0 voci): famiglie accese (movieplayer, cinemap, mymovies) ma con poca resa; 7 luoghi del censimento fuori dalla guida
