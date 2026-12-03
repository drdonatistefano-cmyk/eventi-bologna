"""Visite finte da togliere dai conteggi (3/12/2026, Stefano: «pulire i numeri»).

Perché: dal 2/12/2026 su achplaces.com c'è la regola Cloudflare «Fuori Europa» (Managed Challenge per chi non è
in Europa o Nord America, Google escluso). Il 3/12 Cloudflare dava 3.850 verifiche e lo 0% superate (CSR 0%):
da fuori Europa e Nord America nessuno riceve pagine di Places. Eppure GoatCounter conta ancora visite da
Brasile, Pakistan, Cile… senza provenienza: sono robot che mandano il conteggio direttamente a
achplaces.goatcounter.com/count, senza passare dal sito. Quelle visite si tolgono dai numeri.

Vale solo per i contatori protetti da quella regola (CONTATORI, con il giorno da cui vale). Le visite con
paese sconosciuto restano (non si sa da dove vengono). La pulizia è una stima: GoatCounter dà i paesi per
giorno, non per singola pagina, e conta i paesi in modo un po' diverso dalle pagine (il 2/12: 662 visite estere
contro 623 pagine viste). Per questo si toglie la QUOTA estera del giorno (estere / tutte, dalla stessa lista dei
paesi), non il numero.
Prova: scripts/prova_robot_visite.py.
"""
import datetime

# contatore GoatCounter -> primo giorno (UTC) in cui vale la regola «Fuori Europa»
CONTATORI = {"achplaces": "2026-12-02"}

# paesi del continente Europa (EU) e Nord America (NA) per Cloudflare (ip.src.continent), codici ISO
EUROPA_NA = set("""
AD AL AT AX BA BE BG BY CH CY CZ DE DK EE ES FI FO FR GB GG GI GR HR HU IE IM IS IT JE LI LT LU LV MC MD ME MK
MT NL NO PL PT RO RS RU SE SI SJ SK SM UA VA XK
AG AI AW BB BL BM BQ BS BZ CA CR CU CW DM DO GD GL GP GT HN HT JM KN KY LC MF MQ MS MX NI PA PM PR SV SX TC TT
US VC VG VI
""".split())


def fuori_porta(stats):
    """Visite da paesi che la regola non lascia entrare (paese sconosciuto escluso)."""
    n = 0
    for s in stats or []:
        paese = (s.get("id") or "").strip().upper()
        if paese and paese not in EUROPA_NA:
            n += int(s.get("count", 0) or 0)
    return n


def quota_fuori(stats):
    """Quota (0-1) dei conteggi del giorno che vengono da fuori porta."""
    tot = sum(int(x.get("count", 0) or 0) for x in stats or [])
    return fuori_porta(stats) / tot if tot else 0.0


def robot_per_giorno(contatore, giorni, adesso, leggi_paesi):
    """{giorno: quota di visite finte (0-1)} per i giorni in `giorni` (date ISO) dal giorno della regola in poi.
    leggi_paesi(inizio, fine) -> lista di {"id": paese, "count": n} (GoatCounter /stats/locations).
    adesso: datetime UTC arrotondato all'ora (GoatCounter non vuole orari nel futuro)."""
    dal = CONTATORI.get(contatore)
    if not dal:
        return {}
    tolti = {}
    for g in sorted(giorni):
        if g < dal:
            continue
        inizio = datetime.datetime.fromisoformat(g).replace(tzinfo=datetime.timezone.utc)
        fine = min(inizio + datetime.timedelta(days=1), adesso)
        if fine <= inizio:
            continue
        q = quota_fuori(leggi_paesi(inizio, fine))
        if q:
            tolti[g] = round(q, 4)
    return tolti


def togli(visite, quote):
    """Toglie da ogni giorno la sua quota di visite finte. Cambia `visite` ({giorno: n}) e restituisce
    {giorno: visite tolte}, per mostrarle a parte."""
    tolte = {}
    for g, q in quote.items():
        if g in visite and visite[g]:
            n = min(visite[g], round(visite[g] * q))
            visite[g] -= n
            if n:
                tolte[g] = n
    return tolte
