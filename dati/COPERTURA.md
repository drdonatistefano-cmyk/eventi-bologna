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

## Caselle da riempire

- 🟠 **Milano · incontri** (9 voci): famiglie accese (sentinella, calendari, milano_incontri) ma con poca resa
- 🟠 **Ravenna · spettacoli** (28 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari) ma con poca resa; 4 luoghi del censimento fuori dalla guida
- 🔴 **Ravenna · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Ferrara · spettacoli** (37 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari) ma con poca resa; 5 luoghi del censimento fuori dalla guida
- 🔴 **Ferrara · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa
- 🟠 **Modena · mostre** (4 voci): famiglie accese (sentinella, calendari, arte, portale_plone, visitromagna) ma con poca resa; 49 luoghi del censimento fuori dalla guida
- 🔴 **Modena · incontri** (0 voci): famiglie accese (sentinella, calendari, portale_plone) ma con poca resa; 13 luoghi del censimento fuori dalla guida
- 🔴 **Modena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · spettacoli** (23 voci): famiglie accese (ticketmaster, cartelloni, sentinella, calendari) ma con poca resa; 10 luoghi del censimento fuori dalla guida
- 🟠 **Forlì-Cesena · mostre** (2 voci): famiglie accese (sentinella, calendari, arte, visitromagna) ma con poca resa; 38 luoghi del censimento fuori dalla guida
- 🔴 **Forlì-Cesena · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa
- 🔴 **Forlì-Cesena · club** (0 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
- 🔴 **Firenze · incontri** (0 voci): famiglie accese (sentinella, calendari) ma con poca resa; 8 luoghi del censimento fuori dalla guida
- 🟠 **Firenze · club** (3 voci): famiglie accese (sentinella, calendari, technoairlines) ma con poca resa; 1 luoghi del censimento fuori dalla guida
