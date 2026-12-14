"""Scheda «Sport»: le partite in casa delle squadre di Bologna e Milano (gira su GitHub Actions, senza Claude).
uso: python3 scripts/sport_auto.py bo|mi [--prova]

Fonti (dati pubblici, letti una volta per giro):
  Calcio  - Serie A: fixturedownload.com (giorni e orari ufficiali appena la Lega li fissa); di riserva openfootball
          - Coppa Italia e Supercoppa: siti dell'Inter (inter.it) e del Bologna (pagine «Match center»)
          - Serie A femminile: Inter Women (inter.it)
          - coppe europee: API pubblica UEFA (match.uefa.com) per Champions, Europa e Conference League
  Basket  - Serie A: API del sito legabasket.it (calendario per squadra, con link ai biglietti Vivaticket)
          - EuroLeague: API pubblica api-live.euroleague.net
          - Serie A2: calendario sul sito della Fortitudo (fortitudobologna.it/calendario)
  Volley  - SuperLega maschile: calendario di legavolley.it (andata e ritorno)
          - Serie A1/A2 femminile: calendario di legavolleyfemminile.it
Hockey  - ICE Hockey League: calendario sul sito del Milano Hockey Club (milanohockeyclub.it/calendario_partite)
Altro   - dati/sport_extra.json: eventi singoli scritti a mano (tennis: Coppa Davis; finali e tornei), campo "guida" bo|mi.
Prende solo le partite in casa da oggi a 12 mesi. Se una fonte non risponde, restano le sue partite della volta prima.
Scrive sport.js (Bologna) o milano/sport.js (window.SPORT_DATA, stesso formato degli eventi) e dati/sport_<città>.json.
Campi: genere = Calcio | Basket | Volley; tipo = competizione; rassegna = squadra di casa."""
import json, re, sys, os, time, datetime, html, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
CITTA = sys.argv[1] if len(sys.argv) > 1 else "bo"
PROVA = "--prova" in sys.argv
sys.path.insert(0, QUI)
import citta_cfg as _CC  # noqa: E402
FILE = _CC.file_di(CITTA, "sport.js")   # 28/11/2026: anche Modena e Firenze
UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
OGGI = datetime.date.today()
FINE = OGGI + datetime.timedelta(days=366)
R = {"fonti": {}, "errori": [], "per_sport": {}}
_ult = [0.0]

# squadre seguite: nomi come compaiono nelle fonti
SQUADRE = {
    "bo": [
        {"nome": "Bologna FC", "sport": "Calcio", "of": "Bologna FC 1909", "uefa": "Bologna",
         "stadio": "Stadio Renato Dall'Ara", "citta": "Bologna", "sito": "https://www.bolognafc.it/", "biglietti": "https://www.bolognafc.it/biglietti/"},
        {"nome": "Virtus Bologna", "sport": "Basket", "lba": 1750, "el": "VIR", "sito": "https://www.virtus.it/"},
        {"nome": "Fortitudo Bologna", "sport": "Basket", "fortitudo": True, "sito": "https://fortitudobologna.it/", "biglietti": "https://fortitudobologna.vivaticket.it/"},
        {"nome": "Clai Imola Volley", "sport": "Volley", "lvf": "Clai Imola Volley", "sito": "https://www.imolavolley.it/"},
    ],
    "mi": [
        {"nome": "Inter", "sport": "Calcio", "of": "FC Internazionale Milano", "uefa": "Inter",
         "stadio": "Stadio San Siro", "citta": "Milano", "sito": "https://www.inter.it/", "biglietti": "https://www.inter.it/it/biglietti"},
        {"nome": "Milan", "sport": "Calcio", "of": "AC Milan", "uefa": "Milan",
         "stadio": "Stadio San Siro", "citta": "Milano", "sito": "https://www.acmilan.com/", "biglietti": "https://www.acmilan.com/it/biglietteria/biglietti-partite-maschile"},
        {"nome": "Olimpia Milano", "sport": "Basket", "lba": 1751, "el": "MIL", "sito": "https://www.olimpiamilano.com/"},
        {"nome": "Milano Hockey Club", "sport": "Hockey", "hockey": True, "sito": "https://www.milanohockeyclub.it/",
         "biglietti": "https://www.milanohockeyclub.it/acquisto_biglietti"},
        {"nome": "Allianz Milano", "sport": "Volley", "lvm": "Allianz Milano", "sito": "https://www.powervolleymilano.it/"},
        {"nome": "Vero Volley Milano", "sport": "Volley", "lvf": "Numia Vero Volley Milano", "sito": "https://www.verovolley.com/",
         "biglietti": "https://verovolley.vivaticket.it/"},
    ],
    # 28/11/2026 (Stefano: «cita mostre concerti sport»): le province nuove. Il Sassuolo gioca al Mapei Stadium di Reggio Emilia,
    # fuori provincia: non c'è. Forlì-Cesena non ha squadre nelle leghe che queste fonti leggono (Cesena in Serie B).
    "mo": [
        {"nome": "Modena Volley", "sport": "Volley", "lvm": "Valsa Group Modena", "sito": "https://www.modenavolley.it/"},
    ],
    "fi": [
        {"nome": "Fiorentina", "sport": "Calcio", "of": "ACF Fiorentina", "uefa": "Fiorentina",
         "stadio": "Stadio Artemio Franchi", "citta": "Firenze", "sito": "https://www.acffiorentina.com/"},
    ],
}.get(CITTA, [])

# nomi degli impianti come li scrivono le fonti → nome e comune per la guida
IMPIANTI = {
    "PALADOZZA": ("PalaDozza", "Bologna"), "VIRTUS ARENA": ("Virtus Arena", "Bologna"),
    "UNIPOL FORUM": ("Unipol Forum", "Assago"), "ALLIANZ CLOUD": ("Allianz Cloud", "Milano"),
    "SEGAFREDO ARENA": ("Virtus Arena", "Bologna"), "PALASPORT G.PANINI": ("PalaPanini", "Modena"), "PALAPANINI": ("PalaPanini", "Modena"), "PALARUGGI": ("PalaRuggi", "Imola"), "PALA RUGGI": ("PalaRuggi", "Imola"),
}
MESI = {m: i + 1 for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split())}
GIORNATA = lambda n: f"{n}ª giornata" if n else ""


_CACHE = os.environ.get("SPORT_CACHE", "")   # 12/12/2026: nel giro di tutte le province le stesse pagine si leggono una volta sola


def get(u, tent=3, js=False):
    if _CACHE:
        import hashlib
        f = os.path.join(_CACHE, hashlib.sha1(u.encode()).hexdigest())
        if os.path.exists(f):
            t = open(f, encoding="utf-8").read()
            try: return json.loads(t) if js else t
            except Exception: return None
        r = _get(u, tent, js)
        if r is not None:
            os.makedirs(_CACHE, exist_ok=True)
            open(f, "w", encoding="utf-8").write(json.dumps(r) if js else r)
        return r
    return _get(u, tent, js)


def _get(u, tent=3, js=False):
    for i in range(tent):
        try:
            att = 1.0 - (time.time() - _ult[0])
            if att > 0: time.sleep(att)
            _ult[0] = time.time()
            r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9", "Accept": "application/json" if js else "text/html,*/*"})
            t = urllib.request.urlopen(r, timeout=40).read().decode("utf-8", "ignore")
            return json.loads(t) if js else t
        except Exception as ex:
            if i == tent - 1:
                R["errori"].append(f"{u[:90]}: {ex}")
                return None
            time.sleep(3 * (i + 1))


def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def impianto(nome, comune=""):
    k = re.sub(r"\s*\(.*?\)\s*", " ", nome or "").strip().upper()
    for a, v in IMPIANTI.items():
        if k.startswith(a): return v
    n = " ".join(w if w.isupper() and len(w) <= 4 else w.capitalize() if w.isupper() else w for w in re.sub(r"\s+", " ", nome or "").split())
    return n, comune


def partita(fonte, sq, d, ora, casa, ospite, luogo, citta, comp, descr, url, big=""):
    return {"data": d.isoformat(), "fino": d.isoformat(), "ora": ora or "", "artista": f"{casa} – {ospite}", "luogo": luogo, "citta": citta,
            "genere": sq["sport"], "tipo": comp, "rassegna": sq["nome"], "descrizione": descr, "fonte": url or sq["sito"],
            "biglietti": big or sq.get("biglietti", ""), "biglietti_tipo": "Acquista" if (big or sq.get("biglietti")) else "",
            "disp": "", "sito_luogo": sq["sito"], "_f": fonte}


def dentro(d): return d and OGGI <= d <= FINE


# ---------------- calcio ----------------
NOMI_BREVI = {"FC Internazionale Milano": "Inter", "AC Milan": "Milan", "Bologna FC 1909": "Bologna", "Juventus FC": "Juventus", "SS Lazio": "Lazio",
              "AS Roma": "Roma", "SSC Napoli": "Napoli", "ACF Fiorentina": "Fiorentina", "Atalanta BC": "Atalanta", "Torino FC": "Torino", "Genoa CFC": "Genoa",
              "Udinese Calcio": "Udinese", "US Lecce": "Lecce", "Cagliari Calcio": "Cagliari", "Hellas Verona FC": "Verona", "Parma Calcio 1913": "Parma",
              "Como 1907": "Como", "US Sassuolo Calcio": "Sassuolo", "AC Monza": "Monza", "Venezia FC": "Venezia", "Frosinone Calcio": "Frosinone",
              "US Cremonese": "Cremonese", "AC Pisa 1909": "Pisa", "Empoli FC": "Empoli", "Palermo FC": "Palermo", "Spezia Calcio": "Spezia"}


def breve(n):
    if n in NOMI_BREVI: return NOMI_BREVI[n]
    return re.sub(r"^(AC|AS|SS|SSC|US|ACF|FC|UC)\s+|\s+(FC|Calcio|BC|CFC|1909|1913|1907)$", "", n).strip()


FXD = {"Bologna FC 1909": "Bologna", "FC Internazionale Milano": "Internazionale", "AC Milan": "Milan", "ACF Fiorentina": "Fiorentina"}
FXD_NOMI = {"Internazionale": "Inter", "Hellas Verona": "Verona"}


def serie_a():
    """Serie A: fixturedownload.com (giorni e orari ufficiali della Lega appena fissati); se non risponde, openfootball."""
    out = []
    anno = OGGI.year if OGGI.month >= 7 else OGGI.year - 1
    d = get(f"https://fixturedownload.com/feed/json/serie-a-{anno}", js=True)
    if d:
        for m in d:
            for sq in SQUADRE:
                if not sq.get("of") or FXD.get(sq["of"]) != m.get("HomeTeam"): continue
                try: dt = datetime.datetime.fromisoformat(m["DateUtc"].replace(" ", "T").replace("Z", "+00:00"))
                except Exception: continue
                fissato = not (dt.hour == 0 and dt.minute == 0)
                loc = dt.astimezone(ROMA)
                g = loc.date() if fissato else dt.date()
                if not dentro(g) or m.get("HomeTeamScore") is not None: continue
                osp = FXD_NOMI.get(m["AwayTeam"], m["AwayTeam"])
                out.append(partita("seriea", sq, g, loc.strftime("%H:%M") if fissato else "", sq["nome"].replace(" FC", ""), osp, sq["stadio"], sq["citta"],
                                   "Serie A", f"Serie A, {GIORNATA(m.get('RoundNumber'))}." + ("" if fissato else " Giorno e orario indicativi: la Lega li fissa poche settimane prima."), sq["sito"]))
        if out:
            R["fonti"]["seriea"] = len(out)
            return out
    return serie_a_openfootball()


def serie_a_openfootball():
    out = []
    anno = OGGI.year if OGGI.month >= 7 else OGGI.year - 1
    for stag in (f"{anno}-{str(anno + 1)[2:]}", f"{anno + 1}-{str(anno + 2)[2:]}"):
        d = get(f"https://raw.githubusercontent.com/openfootball/football.json/master/{stag}/it.1.json", js=True)
        if not d: continue
        for m in d.get("matches", []):
            for sq in SQUADRE:
                if sq.get("of") != m.get("team1"): continue
                try: g = datetime.date.fromisoformat(m["date"])
                except Exception: continue
                if not dentro(g): continue
                n = re.search(r"\d+", m.get("round", ""))
                out.append(partita("seriea", sq, g, "", breve(m["team1"]), breve(m["team2"]), sq["stadio"], sq["citta"],
                                   "Serie A", f"Serie A, {GIORNATA(n.group(0) if n else '')}. Giorno e orario indicativi: la Lega li fissa poche settimane prima.", sq["sito"]))
    R["fonti"]["seriea"] = len(out)
    return out


def uefa():
    out = []
    anno = OGGI.year + (1 if OGGI.month >= 7 else 0)
    nomi = {"1": "Champions League", "14": "Europa League", "2019": "Conference League"}
    for cid, comp in nomi.items():
        for off in range(0, 1200, 200):
            d = get(f"https://match.uefa.com/v5/matches?competitionId={cid}&seasonYear={anno}&limit=200&offset={off}&order=ASC", js=True)
            if not d: break
            for m in d:
                casa = (m.get("homeTeam") or {}).get("internationalName", "")
                for sq in SQUADRE:
                    if not sq.get("uefa") or casa != sq["uefa"]: continue
                    if m.get("status") not in ("UPCOMING", "LIVE"): continue
                    k = (m.get("kickOffTime") or {}).get("dateTime", "")
                    try: dt = datetime.datetime.fromisoformat(k.replace("Z", "+00:00")).astimezone(ROMA)
                    except Exception: continue
                    if not dentro(dt.date()): continue
                    fase = ((m.get("round") or {}).get("translations") or {}).get("name", {}).get("IT") or (m.get("round") or {}).get("metaData", {}).get("name", "")
                    osp = (m.get("awayTeam") or {}).get("translations", {}).get("displayName", {}).get("IT") or (m.get("awayTeam") or {}).get("internationalName", "")
                    st = ((m.get("stadium") or {}).get("translations") or {}).get("name", {})
                    luogo = sq["stadio"] if not st else (sq["stadio"] if "Siro" in (st.get("IT") or st.get("EN") or "") or "Dall" in (st.get("IT") or st.get("EN") or "") else (st.get("IT") or st.get("EN")))
                    ora = "" if (m.get("kickOffTime") or {}).get("dateTimeType") == "DATE" else dt.strftime("%H:%M")
                    url = f"https://it.uefa.com/{ {'1': 'uefachampionsleague', '14': 'uefaeuropaleague', '2019': 'uefaconferenceleague'}[cid] }/match/{m.get('id')}/"
                    out.append(partita("uefa", sq, dt.date(), ora, sq["uefa"], osp, luogo, sq["citta"], comp, f"{comp}" + (f", {fase}." if fase else "."), url))
            if len(d) < 200: break
    R["fonti"]["uefa"] = len(out)
    return out


# coppe nazionali e calcio femminile dai siti dei club
NON_LEGA = re.compile(r"(?i)^(serie a|uefa champions league|uefa europa league|uefa conference league)$")


def inter_sito():
    """inter.it: Coppa Italia e Supercoppa della prima squadra (con lo stadio), Serie A femminile dell'Inter Women."""
    out = []
    if CITTA != "mi": return out
    sq_m = next(s for s in SQUADRE if s["nome"] == "Inter")
    sq_w = {"nome": "Inter Women", "sport": "Calcio", "sito": "https://www.inter.it/it/squadre/women", "biglietti": ""}
    for squadra, sq in (("men", sq_m), ("women", sq_w)):
        h = get(f"https://www.inter.it/it/matches?squadra={squadra}&competizione=all&categoria=upcoming") or ""
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
        if not m: continue
        trovati = []
        def giro(o):
            if isinstance(o, dict):
                if "teams" in o and "date" in o and "competition" in o: trovati.append(o)
                else:
                    for v in o.values(): giro(v)
            elif isinstance(o, list):
                for v in o: giro(v)
        giro(json.loads(m.group(1)))
        visti = set()
        for x in trovati:
            casa = ((x.get("teams") or {}).get("homeTeam") or {}).get("name", "")
            comp = (x.get("competition") or {}).get("name", "")
            if x.get("id") in visti or not casa.startswith("Inter") or x.get("status") != "Scheduled": continue
            visti.add(x.get("id"))
            if squadra == "men" and NON_LEGA.match(comp): continue
            if squadra == "women" and comp != "Serie A Femminile": continue
            try: dt = datetime.datetime.fromisoformat(x["date"].replace("Z", "+00:00")).astimezone(ROMA)
            except Exception: continue
            if not dentro(dt.date()): continue
            ok_ora = x.get("isDateConfirmed")
            osp = ((x.get("teams") or {}).get("awayTeam") or {}).get("name", "")
            if squadra == "men":
                luogo = "Stadio San Siro" if re.search(r"(?i)meazza|san siro", x.get("location") or "San Siro") else x.get("location")
                descr = f"{comp}." + ("" if ok_ora else " Giorno e orario da confermare.")
                out.append(partita("inter", sq, dt.date(), dt.strftime("%H:%M") if ok_ora else "", "Inter", osp, luogo, "Milano", comp, descr, "https://www.inter.it/it/matches"))
            else:
                descr = "Serie A femminile. Di solito all'Arena Civica, ingresso libero: la sede va confermata sul sito dell'Inter." + ("" if ok_ora else " Giorno e orario da confermare.")
                out.append(partita("interw", sq, dt.date(), dt.strftime("%H:%M") if ok_ora else "", "Inter Women", osp, "Arena Civica Gianni Brera", "Milano",
                                   "Serie A femminile", descr, "https://www.inter.it/it/matches?squadra=women&competizione=all&categoria=upcoming"))
    R["fonti"]["inter_sito"] = len(out)
    return out


BFC_MATCH = {}  # data → pagina «Match center» del Bologna (per mettere il link biglietti della partita giusta)
MESI_IT = {m: i + 1 for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split())}


def bologna_sito():
    """bolognafc.it: le prossime partite in casa che non sono di Serie A (Coppa Italia ecc.), dalle pagine «Match center»."""
    out = []
    if CITTA != "bo": return out
    sq = next(s for s in SQUADRE if s["nome"] == "Bologna FC")
    h = get("https://www.bolognafc.it/") or ""
    for u in sorted(set(re.findall(r'href="(https://www\.bolognafc\.it/match/bologna-[a-z0-9-]+/)"', h))):
        p = cl(get(u) or "")
        m = re.search(r"MATCH CENTER Bologna (.+?) \w{3} (\d{1,2}) (\w+) - (\d{1,2}):(\d{2}) (Stadio Renato Dall'Ara) (.+?) Bologna ", p)
        if not m: continue
        mese = MESI_IT.get(m.group(3).lower())
        if not mese: continue
        anno = OGGI.year if mese >= OGGI.month else OGGI.year + 1
        d = datetime.date(anno, mese, int(m.group(2)))
        if not dentro(d): continue
        BFC_MATCH[d.isoformat()] = u
        if m.group(1).strip().lower() == "serie a": continue
        comp = m.group(1).strip()
        out.append(partita("bologna_sito", sq, d, f"{int(m.group(4)):02d}:{m.group(5)}", "Bologna", m.group(7).strip(), "Stadio Renato Dall'Ara", "Bologna",
                           comp, f"{comp}.", u, u + "?info=ticket"))
    R["fonti"]["bologna_sito"] = len(out)
    return out


# ---------------- basket ----------------
def ora_roma(s):
    try:
        dt = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo: dt = dt.astimezone(ROMA)
        return dt
    except Exception: return None


def lba():
    out, big = [], {}
    comp = None
    # il campionato in corso si legge dai dati della pagina calendario (campo focus_on della stagione regolare)
    h = get("https://www.legabasket.it/calendario") or ""
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
    try: lista = json.loads(m.group(1))["props"]["pageProps"]["allCompetitionsBySeriesId"]["competitions"]
    except Exception: lista = []
    att = [c for c in lista if c.get("status") == 1 and c.get("ctype_code") == "RS"] or [c for c in lista if c.get("focus_on")]
    comp = (att or [{"id": 602}])[-1]["id"]
    for sq in SQUADRE:
        if not sq.get("lba"): continue
        d = get(f"https://www.legabasket.it/api/championships/get-championships-calendar-by-id?id={comp}&t_id={sq['lba']}", js=True) or {}
        for m in d.get("matches", []):
            if m.get("h_team_id") != sq["lba"]: continue
            if str(m.get("ticketing_url") or "").startswith("https://"): big.setdefault(sq["nome"], m["ticketing_url"])
            dt = ora_roma(m.get("match_datetime", ""))
            if not dt or not dentro(dt.date()) or str(m.get("game_status")) == "2": continue
            luogo, citta = impianto(m.get("plant_name", ""), m.get("town_name", ""))
            tk = m.get("ticketing_url") or ""
            out.append(partita("lba", sq, dt.date(), dt.strftime("%H:%M"), sq["nome"], m.get("v_team_name", ""), luogo, citta or "",
                               "Serie A basket", f"Serie A di basket, {m.get('day_name', '').lower()}.", f"https://www.legabasket.it/game/{m.get('id')}",
                               tk if tk.startswith("https://") else ""))
    R["fonti"]["lba"] = len(out)
    return out, big


def euroleague(big):
    out = []
    anno = OGGI.year if OGGI.month >= 7 else OGGI.year - 1
    d = get(f"https://api-live.euroleague.net/v2/competitions/E/seasons/E{anno}/games", js=True) or {}
    for m in d.get("data", []):
        loc = ((m.get("local") or {}).get("club") or {})
        for sq in SQUADRE:
            if sq.get("el") != loc.get("code") or m.get("played"): continue
            dt = ora_roma(m.get("utcDate", "")) or ora_roma(m.get("date", ""))
            if not dt or not dentro(dt.date()): continue
            osp = (((m.get("road") or {}).get("club")) or {}).get("name", "")
            luogo, citta = impianto((m.get("venue") or {}).get("name", ""), "")
            if not citta: luogo, citta = luogo or "", "Bologna" if CITTA == "bo" else "Milano"
            ora = dt.strftime("%H:%M") if m.get("confirmedHour", True) else ""
            out.append(partita("euroleague", sq, dt.date(), ora, sq["nome"], osp, luogo, citta, "EuroLeague",
                               f"EuroLeague, {m.get('roundName', '').replace('Round', 'turno')}.",
                               f"https://www.euroleaguebasketball.net/it/euroleague/game-center/{anno}-{anno + 1 - 2000}/{m.get('gameCode')}/", big.get(sq["nome"], "")))
    R["fonti"]["euroleague"] = len(out)
    return out


MESI3 = {m[:3]: i + 1 for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split())}


def fortitudo():
    """Serie A2: calendario sul sito della Fortitudo (fortitudobologna.it/calendario, robots.txt lo permette)."""
    out = []
    sq = next((s for s in SQUADRE if s.get("fortitudo")), None)
    if not sq: return out
    h = get("https://fortitudobologna.it/calendario") or ""
    for li in re.findall(r'(?s)<li class="grid gap-3 p-5.*?</li>', h):
        testa = re.search(r'(?s)tracking-\[0\.14em\] text-muted-foreground">\s*\w+ (\d{1,2}) (\w{3}) (\d{4})(?:<span[^>]*>(\d{1,2}):(\d{2})</span>)?.*?<div[^>]*>(\d+)ª giornata', li)
        nomi = [cl(x) for x in re.findall(r'line-clamp-1 font-semibold sm:truncate">(.*?)</span>', li)]
        imp = re.search(r'(?s)<p class="mt-1[^"]*">(.*?)</p>', li)
        if not testa or len(nomi) < 2 or not re.search(r"Fortitudo", nomi[0]): continue
        try: d = datetime.date(int(testa.group(3)), MESI3[testa.group(2).lower()], int(testa.group(1)))
        except Exception: continue
        if not dentro(d) or re.search(r">\s*\d+\s*<[^>]*>\s*-\s*<", li): continue
        luogo, citta = impianto(cl(imp.group(1)) if imp else "PalaDozza", "Bologna")
        tk = re.search(r'href="(https://[^"]*vivaticket[^"]*)"', li)
        ora = f"{int(testa.group(4)):02d}:{testa.group(5)}" if testa.group(4) else ""
        out.append(partita("fortitudo", sq, d, ora, sq["nome"], nomi[1], luogo, citta or "Bologna", "Serie A2 basket",
                           f"Serie A2 di basket, {GIORNATA(testa.group(6))}.", "https://fortitudobologna.it/calendario", tk.group(1) if tk else ""))
    R["fonti"]["fortitudo"] = len(out)
    return out


def hockey():
    """ICE Hockey League: calendario sul sito del Milano Hockey Club (milanohockeyclub.it/calendario_partite)."""
    out = []
    sq = next((s for s in SQUADRE if s.get("hockey")), None)
    if not sq: return out
    h = get("https://www.milanohockeyclub.it/calendario_partite") or ""
    visti = set()  # la pagina ripete ogni partita (schede Tutte / Casa / Trasferta)
    for r in re.split(r'<div class="game-row', h)[1:]:
        f = lambda rx: (re.search(rx, r, re.S) or [None, ""])[1]
        dm = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", f(r'data-game">(.*?)</div>'))
        casa = cl(f(r'col-home-team">.*?team-name[^"]*">(.*?)</div>'))
        if not dm or casa != "MHC" or re.search(r"\d", cl(f(r'class="result">(.*?)</div>'))): continue
        if re.search(r"(?i)preseason", r): continue
        d = datetime.date(int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
        if not dentro(d): continue
        osp = html.unescape(f(r'col-away-team">.*?alt="([^"]+)"')) or cl(f(r'col-away-team">.*?team-name[^"]*">(.*?)</div>'))
        om = re.search(r"(\d{1,2}):(\d{2})", f(r'hour-game">(.*?)</div>'))
        arena = cl(f(r'class="arena">(.*?)</div>')) or "Fiera Ice Arena"
        url = f(r'<a href="(https://www\.milanohockeyclub\.it/game/\d+)"')
        if url in visti: continue
        visti.add(url)
        out.append(partita("hockey", sq, d, f"{int(om.group(1)):02d}:{om.group(2)}" if om else "", "Milano", osp,
                           arena, "Rho" if "Fiera" in arena else "Milano", "ICE Hockey League", "ICE Hockey League, hockey su ghiaccio.", url))
    R["fonti"]["hockey"] = len(out)
    return out


def extra():
    """Eventi singoli (tornei di tennis, finali, grandi eventi) scritti a mano in dati/sport_extra.json."""
    p = os.path.join(RADICE, "dati", "sport_extra.json")
    out = []
    if not os.path.exists(p): return out
    for v in json.load(open(p, encoding="utf-8")).get("eventi", []):
        if v.get("guida") != CITTA: continue
        try: d = datetime.date.fromisoformat(v["data"])
        except Exception: continue
        if not dentro(d): continue
        e = {k: v.get(k, "") for k in ("data", "fino", "ora", "artista", "luogo", "citta", "genere", "tipo", "rassegna", "descrizione", "fonte", "biglietti", "biglietti_tipo", "disp", "sito_luogo")}
        e["fino"] = e["fino"] or e["data"]; e["_f"] = "extra"
        if e["biglietti"] and not e["biglietti_tipo"]: e["biglietti_tipo"] = "Acquista"
        out.append(e)
    R["fonti"]["extra"] = len(out)
    return out


# ---------------- volley ----------------
def cl(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x or ""))).strip()


def superlega():
    out = []
    sqs = [s for s in SQUADRE if s.get("lvm")]
    if not sqs: return out
    for fase in (1, 2):
        h = get(f"https://www.legavolley.it/calendario/?IdCampionato=999&IdFase={fase}") or ""
        m0 = re.search(r'<option selected value=(\d+)>Regular Season', h)
        giornata, gdata, gora = "", None, ""
        for r in re.findall(r"(?s)<tr.*?</tr>", h[h.find('id="GareGiornata"'):]):
            t = cl(r)
            g = re.match(r"(\d+)ª Giornata \w+ - \w+ (\d{1,2}) ([A-Za-z]+) (\d{4})(?: Ore (\d{1,2}):(\d{2}))?", t)
            if g:
                giornata = g.group(1)
                try: gdata = datetime.date(int(g.group(4)), MESI[g.group(3).lower()], int(g.group(2)))
                except Exception: gdata = None
                gora = f"{int(g.group(5)):02d}:{g.group(6)}" if g.group(5) else ""
                continue
            tds = [cl(x) for x in re.findall(r"(?s)<td.*?</td>", r)]
            if len(tds) < 7 or not tds[0].isdigit(): continue
            for sq in sqs:
                if tds[2] != sq["lvm"]: continue
                m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})(?: Ore (\d{1,2}):(\d{2}))?", tds[1])
                d = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else gdata
                ora = f"{int(m.group(4)):02d}:{m.group(5)}" if m and m.group(4) else ("" if m else gora)
                if not dentro(d): continue
                imp = tds[6]
                mm = re.match(r"(.+?)\s+([A-ZÀ-Ü][\w' ]+?)\s+\(([A-Z]{2})\)$", imp)
                luogo, citta = impianto(mm.group(1) if mm else imp, mm.group(2) if mm else "Milano")   # «Modena (MO)» → Modena
                if re.search(r"(?i)allianz cloud", imp): luogo, citta = "Allianz Cloud", "Milano"
                out.append(partita("superlega", sq, d, ora, sq["nome"], tds[4], luogo, citta,
                                   "SuperLega", f"SuperLega di volley maschile, {GIORNATA(giornata)} ({'andata' if fase == 1 else 'ritorno'})." + ("" if m else " Data ufficiale da confermare."),
                                   "https://www.legavolley.it/calendario/"))
    R["fonti"]["superlega"] = len(out)
    return out


def volley_femminile():
    out = []
    sqs = [s for s in SQUADRE if s.get("lvf")]
    if not sqs: return out
    h = get("https://www.legavolleyfemminile.it/calendario/") or ""
    for t in re.findall(r'(?s)<table class="table risultati">.*?</table>', h):
        th = [cl(x) for x in re.findall(r"(?s)<th[^>]*>(.*?)</th>", t)]
        squadre = [cl(x) for x in re.findall(r'(?s)<a href="/club/club/\d+/">(.*?)</a>', t)]
        if len(th) < 5 or len(squadre) < 2: continue
        for sq in sqs:
            if squadre[0] != sq["lvf"]: continue
            try: d = datetime.datetime.strptime(th[1], "%d/%m/%Y").date()
            except Exception: continue
            if not dentro(d): continue
            lega = re.match(r"LVF (A\d)", th[3])
            gm = re.search(r"(\d+)\s*a?\s*Giornata\s*-\s*(Andata|Ritorno)", th[3])
            imp = th[4]
            mm = re.match(r"(.+?)\s+-\s+(.+)$", imp)
            luogo, citta = impianto(mm.group(1) if mm else imp, mm.group(2) if mm else "")
            if citta == "Milano" and re.search(r"(?i)allianz cloud", luogo): luogo = "Allianz Cloud"
            url = re.search(r'href="(https://www\.legavolleyfemminile\.it/match-center/\d+/)"', t)
            comp = f"Serie {lega.group(1) if lega else 'A1'} femminile"
            out.append(partita("volleyf", sq, d, th[2] if re.match(r"\d{1,2}:\d{2}$", th[2]) else "", sq["nome"], squadre[1], luogo, citta, comp,
                               f"{comp} di volley" + (f", {GIORNATA(gm.group(1))} ({gm.group(2).lower()})." if gm else "."), url.group(1) if url else ""))
    R["fonti"]["volleyf"] = len(out)
    return out


# ---------------- scrittura ----------------
try:
    from zoneinfo import ZoneInfo
    ROMA = ZoneInfo("Europe/Rome")
except Exception:
    ROMA = datetime.timezone(datetime.timedelta(hours=1))



# ---------------- modo automatico (12/12/2026, Stefano 14:39: «la regola anche alla parte sportiva, per tutte le province») ----------------
# Le province senza squadre scritte a mano prendono da sole le partite in casa giocate nei loro comuni, dalle stesse fonti:
# Serie A di calcio (comune della squadra da CASA_CALCIO), basket (comune scritto dalla Lega), SuperLega (sigla della provincia
# scritta accanto al palazzetto), volley femminile (comune scritto dalla Lega).
AUTO = not SQUADRE and CITTA not in ("bo", "mi")
# squadra (nome di fixturedownload) → comune dello stadio
CASA_CALCIO = {"Roma": "Roma", "Lazio": "Roma", "Napoli": "Napoli", "Juventus": "Torino", "Torino": "Torino", "Genoa": "Genova",
               "Sampdoria": "Genova", "Atalanta": "Bergamo", "Udinese": "Udine", "Lecce": "Lecce", "Cagliari": "Cagliari",
               "Hellas Verona": "Verona", "Parma": "Parma", "Como": "Como", "Sassuolo": "Reggio nell'Emilia", "Reggiana": "Reggio nell'Emilia",
               "Cremonese": "Cremona", "Pisa": "Pisa", "Venezia": "Venezia", "Palermo": "Palermo", "Monza": "Monza", "Empoli": "Empoli",
               "Frosinone": "Frosinone", "Spezia": "La Spezia", "Salernitana": "Salerno", "Bari": "Bari", "Cesena": "Cesena",
               "Modena": "Modena", "Catanzaro": "Catanzaro", "Avellino": "Avellino", "Padova": "Padova", "Pescara": "Pescara",
               "Mantova": "Mantova", "Sudtirol": "Bolzano", "Südtirol": "Bolzano", "Benevento": "Benevento", "Brescia": "Brescia",
               "Perugia": "Perugia", "Arezzo": "Arezzo", "Triestina": "Trieste", "Vicenza": "Vicenza", "Fiorentina": "Firenze",
               "Bologna": "Bologna", "Internazionale": "Milano", "Milan": "Milano", "Lecco": "Lecco", "Ternana": "Terni",
               "Carrarese": "Carrara", "Juve Stabia": "Castellammare di Stabia", "Virtus Entella": "Chiavari", "Cosenza": "Cosenza",
               "Reggina": "Reggio di Calabria", "Foggia": "Foggia", "Taranto": "Taranto", "Catania": "Catania", "Messina": "Messina",
               "Trapani": "Trapani", "Latina": "Latina", "Rimini": "Rimini", "Ravenna": "Ravenna", "Piacenza": "Piacenza",
               "Alessandria": "Alessandria", "Ascoli": "Ascoli Piceno", "Novara": "Novara", "Pro Vercelli": "Vercelli", "Vercelli": "Vercelli"}


# stadi delle squadre di Serie B (openfootball non scrive lo stadio): una squadra che manca qui si salta, non si inventa
STADI_B = {"Palermo": "Stadio Renzo Barbera", "Bari": "Stadio San Nicola", "Pescara": "Stadio Adriatico", "Catanzaro": "Stadio Nicola Ceravolo",
           "Avellino": "Stadio Partenio-Lombardi", "Padova": "Stadio Euganeo", "Modena": "Stadio Alberto Braglia", "Cesena": "Stadio Dino Manuzzi",
           "Mantova": "Stadio Danilo Martelli", "Sudtirol": "Stadio Druso", "Südtirol": "Stadio Druso", "Sampdoria": "Stadio Luigi Ferraris",
           "Spezia": "Stadio Alberto Picco", "Empoli": "Stadio Carlo Castellani", "Monza": "U-Power Stadium", "Salernitana": "Stadio Arechi",
           "Benevento": "Stadio Ciro Vigorito", "Reggiana": "Mapei Stadium", "Carrarese": "Stadio dei Marmi", "Juve Stabia": "Stadio Romeo Menti",
           "Cosenza": "Stadio San Vito-Gigi Marulla", "Brescia": "Stadio Mario Rigamonti", "Cremonese": "Stadio Giovanni Zini",
           "Frosinone": "Stadio Benito Stirpe", "Venezia": "Stadio Pier Luigi Penzo", "Pisa": "Arena Garibaldi", "Perugia": "Stadio Renato Curi",
           "Arezzo": "Stadio Città di Arezzo", "Triestina": "Stadio Nereo Rocco", "Ternana": "Stadio Libero Liberati",
           "Catania": "Stadio Angelo Massimino", "Foggia": "Stadio Pino Zaccheria", "Virtus Entella": "Stadio Comunale di Chiavari",
           "Hellas Verona": "Stadio Marcantonio Bentegodi", "Parma": "Stadio Ennio Tardini", "Ascoli": "Stadio Cino e Lillo Del Duca",
           "Vicenza": "Stadio Romeo Menti"}


# 14/12/2026: squadre di Serie C con comune e stadio (verificati); quelle che mancano si saltano e finiscono in «squadre_senza_comune»
SERIE_C = {"Union Brescia": ("Brescia", "Stadio Mario Rigamonti"), "Carpi": ("Carpi", "Stadio Sandro Cabassi"),
           "Cittadella": ("Cittadella", "Stadio Pier Cesare Tombolato"), "Pergolettese": ("Crema", "Stadio Giuseppe Voltini"),
           "Novara": ("Novara", "Stadio Silvio Piola"), "Lumezzane": ("Lumezzane", "Stadio Tullio Saleri"),
           "Giana Erminio": ("Gorgonzola", "Stadio Città di Gorgonzola"), "Albinoleffe": ("Zanica", "AlbinoLeffe Stadium"),
           "AlbinoLeffe": ("Zanica", "AlbinoLeffe Stadium"), "Lecco": ("Lecco", "Stadio Rigamonti-Ceppi"),
           "Arzignano": ("Arzignano", "Stadio Tommaso Dal Molin"), "Arzignano V.": ("Arzignano", "Stadio Tommaso Dal Molin"),
           "Arzignano Valchiampo": ("Arzignano", "Stadio Tommaso Dal Molin"), "Pro Vercelli": ("Vercelli", "Stadio Silvio Piola"),
           "Treviso": ("Treviso", "Stadio Omobono Tenni"), "Renate": ("Meda", "Stadio Città di Meda"),
           "Campobasso": ("Campobasso", "Stadio Nuovo Romagnoli"), "Grosseto": ("Grosseto", "Stadio Carlo Zecchini"),
           "Gubbio": ("Gubbio", "Stadio Pietro Barbetti"), "Latina": ("Latina", "Stadio Domenico Francioni"),
           "Pineto": ("Pineto", "Stadio Pavone-Mariani"), "Livorno": ("Livorno", "Stadio Armando Picchi"),
           "Torres": ("Sassari", "Stadio Vanni Sanna"), "Ostiamare": ("Roma", "Stadio Anco Marzio"), "OstiaMare": ("Roma", "Stadio Anco Marzio"),
           "Vis Pesaro": ("Pesaro", "Stadio Tonino Benelli"), "Ravenna": ("Ravenna", "Stadio Bruno Benelli"),
           "Altamura": ("Altamura", "Stadio Tonino D'Angelo"), "Team Altamura": ("Altamura", "Stadio Tonino D'Angelo"),
           "Monopoli": ("Monopoli", "Stadio Vito Simone Veneziani"), "Audace Cerignola": ("Cerignola", "Stadio Domenico Monterisi"),
           "A. Cerignola": ("Cerignola", "Stadio Domenico Monterisi"), "Cavese": ("Cava de' Tirreni", "Stadio Simonetta Lamberti"),
           "Casertana": ("Caserta", "Stadio Alberto Pinto"), "Barletta": ("Barletta", "Stadio Cosimo Puttilli"),
           "Crotone": ("Crotone", "Stadio Ezio Scida"), "Giugliano": ("Giugliano in Campania", "Stadio Alberto De Cristofaro"),
           "Picerno": ("Picerno", "Stadio Donato Curcio"), "Savoia": ("Torre Annunziata", "Stadio Alfredo Giraud"),
           "Casarano": ("Casarano", "Stadio Giuseppe Capozza"), "Potenza": ("Potenza", "Stadio Alfredo Viviani"),
           "Forlì": ("Forlì", "Stadio Tullio Morgagni"), "Trento": ("Trento", "Stadio Briamasco"),
           "Sambenedettese": ("San Benedetto del Tronto", "Stadio Riviera delle Palme"), "Vado": ("Vado Ligure", "Stadio Ferruccio Chittolina")}
for _n, (_c, _s) in SERIE_C.items():
    CASA_CALCIO.setdefault(_n, _c); STADI_B.setdefault(_n, _s)


def _qui():
    s = {c.lower() for c in _CC.comuni(CITTA)} if CITTA in _CC.CITTA else set()
    return s | {a.lower() for a in _CC.CITTA.get(CITTA, {}).get("alias", {})}


def _nel_perimetro(comune): return bool(comune) and comune.strip().lower() in _qui()


def _sq(nome, sport, sito):
    return {"nome": nome, "sport": sport, "sito": sito}


MESI_TMW = {"gen": 1, "feb": 2, "mar": 3, "apr": 4, "mag": 5, "giu": 6, "lug": 7, "ago": 8, "set": 9, "ott": 10, "nov": 11, "dic": 12}


def tmw_partite(h, anno):
    """14/12/2026: calendario di una lega da tuttomercatoweb.com/calendario_classifica/<lega>/<stagione>. Le partite giocate hanno il
    risultato, quelle da giocare «dom 27 dic, 15:00»: si prendono solo queste. Dà (giornata, casa, ospite, data, ora)."""
    out, gior = [], ""
    for blocco in re.split(r'(?=Giornata n\. \d+)', h or ""):
        n = re.match(r"Giornata n\. (\d+)", blocco)
        if n: gior = n.group(1)
        for sq, quando in re.findall(r'col-sm-7 col-8">([^<]+?)</div>\s*<div class="col-sm-5 col-4 text-center">(.*?)</div>', blocco):
            q = re.sub(r"<[^>]+>", "", quando).strip()
            if "-" not in sq: continue
            n2 = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2})(?:\s+(\d{1,2}:\d{2}))?", q)   # «27/12/26 17:15» (così il sito)
            m = None if n2 else re.search(r"(\d{1,2}) (gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)\w*,?\s*(\d{1,2}:\d{2})?", q)
            if not n2 and not m: continue
            casa, osp = [x.strip() for x in html.unescape(sq).split("-", 1)]
            try:
                if n2: g, ora = datetime.date(2000 + int(n2.group(3)), int(n2.group(2)), int(n2.group(1))), n2.group(4) or ""
                else:
                    mese = MESI_TMW[m.group(2)]
                    g, ora = datetime.date(anno if mese >= 7 else anno + 1, mese, int(m.group(1))), m.group(3) or ""
            except ValueError: continue
            if ora == "00:00": ora = ""
            out.append((gior, casa, osp, g, ora.zfill(5) if ora else ""))
    # 14/12/2026: la Serie C ha andata e ritorno nella stessa riga («Casa-Ospite | andata | ritorno»): al ritorno gioca in casa la
    # seconda squadra, giornata + 19 (gironi da 20 squadre)
    for blocco in re.split(r'(?=<h3[^>]*>Giornata n\. \d+)', h or ""):
        n = re.search(r"Giornata n\. (\d+)", blocco)
        if not n: continue
        for sq, an, ri in re.findall(r'col-sm-6 col-6">([^<]+?)</div>\s*<div class="col-sm-3 col-3 text-center">(.*?)</div>\s*<div class="col-sm-3 col-3 text-center">(.*?)</div>', blocco):
            if "-" not in sq: continue
            a, b = [x.strip() for x in html.unescape(sq).split("-", 1)]
            for cella, casa, osp, gg in ((an, a, b, n.group(1)), (ri, b, a, str(int(n.group(1)) + 19))):
                q = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{2})(?:\s+(\d{1,2}:\d{2}))?", re.sub(r"<[^>]+>", "", cella).strip())
                if not q: continue
                try: g = datetime.date(2000 + int(q.group(3)), int(q.group(2)), int(q.group(1)))
                except ValueError: continue
                ora = "" if (q.group(4) or "00:00") == "00:00" else q.group(4).zfill(5)
                out.append((gg, casa, osp, g, ora))
    return out


def serie_a_auto():
    out, nonnote = [], set()
    anno = OGGI.year if OGGI.month >= 7 else OGGI.year - 1
    for lega, nomec in (("serie-a", "Serie A"), ("serie-b", "Serie B")):
        d = get(f"https://fixturedownload.com/feed/json/{lega}-{anno}", js=True, tent=2) or []
        for m in d:
            casa = m.get("HomeTeam") or ""
            if casa not in CASA_CALCIO: nonnote.add(casa); continue
            com = CASA_CALCIO[casa]
            if not _nel_perimetro(com): continue
            try: dt = datetime.datetime.fromisoformat(m["DateUtc"].replace(" ", "T").replace("Z", "+00:00"))
            except Exception: continue
            fissato = not (dt.hour == 0 and dt.minute == 0)
            loc = dt.astimezone(ROMA)
            g = loc.date() if fissato else dt.date()
            if not dentro(g) or m.get("HomeTeamScore") is not None: continue
            nome = FXD_NOMI.get(casa, casa)
            sq = _sq(nome, "Calcio", f"https://fixturedownload.com/results/{lega}-{anno}")
            stadio = (m.get("Location") or "").strip() or f"Stadio di {com}"
            out.append(partita(lega, sq, g, loc.strftime("%H:%M") if fissato else "", nome, FXD_NOMI.get(m["AwayTeam"], m["AwayTeam"]), stadio, com,
                               nomec, f"{nomec}, {GIORNATA(m.get('RoundNumber'))}." + ("" if fissato else " Giorno e orario indicativi: la Lega li fissa poche settimane prima."), sq["sito"]))
    if not any(v["tipo"] == "Serie B" for v in out):   # fixturedownload non ha la B: openfootball
        stag = f"{anno}-{str(anno + 1)[2:]}"
        d = get(f"https://raw.githubusercontent.com/openfootball/football.json/master/{stag}/it.2.json", js=True, tent=2) or {}
        for m in d.get("matches", []):
            casa = breve(m.get("team1", ""))
            com, stadio = CASA_CALCIO.get(casa), STADI_B.get(casa)
            if not com or not stadio: nonnote.add(casa); continue
            if not _nel_perimetro(com): continue
            try: g = datetime.date.fromisoformat(m["date"])
            except Exception: continue
            if not dentro(g) or (m.get("score") or {}).get("ft"): continue
            n = re.search(r"\d+", m.get("round", ""))
            sq = _sq(casa, "Calcio", "https://www.legab.it/")
            out.append(partita("serie-b", sq, g, (m.get("time") or "")[:5], casa, breve(m.get("team2", "")), stadio, com,
                               "Serie B", f"Serie B, {GIORNATA(n.group(0) if n else '')}." + ("" if m.get("time") else " Orario da confermare."), sq["sito"]))
    if not any(v["tipo"] == "Serie B" for v in out):   # 14/12/2026 (Pisa senza sport): né fixturedownload né openfootball
        h = get(f"https://www.tuttomercatoweb.com/calendario_classifica/serie_b/{anno}-{anno + 1}", tent=2) or ""   # hanno la B 2026/27
        for gior, casa, osp, g, ora in tmw_partite(h, anno):
            com, stadio = CASA_CALCIO.get(casa), STADI_B.get(casa)
            if not com or not stadio: nonnote.add(casa); continue
            if not _nel_perimetro(com) or not dentro(g): continue
            sq = _sq(casa, "Calcio", "https://www.legab.it/")
            out.append(partita("serie-b", sq, g, ora, casa, osp, stadio, com, "Serie B",
                               f"Serie B, {GIORNATA(gior)}." + ("" if ora else " Orario da confermare."), sq["sito"]))
    # 14/12/2026 (Stefano: «Pisa non ha sport»): anche la Serie C (tre gironi nella stessa pagina); una squadra senza comune e stadio
    # scritti in CASA_CALCIO e STADI_B si salta e finisce nell'elenco «squadre_senza_comune», da completare
    h = get(f"https://www.tuttomercatoweb.com/calendario_classifica/serie_c/{anno}-{anno + 1}", tent=2) or ""
    for gior, casa, osp, g, ora in tmw_partite(h, anno):
        com, stadio = CASA_CALCIO.get(casa), STADI_B.get(casa)
        if not com or not stadio: nonnote.add(casa); continue
        if not _nel_perimetro(com) or not dentro(g): continue
        sq = _sq(casa, "Calcio", "https://www.lega-pro.com/")
        out.append(partita("serie-c", sq, g, ora, casa, osp, stadio, com, "Serie C",
                           f"Serie C, {GIORNATA(gior)}." + ("" if ora else " Orario da confermare."), sq["sito"]))
    if nonnote: R["squadre_senza_comune"] = sorted(x for x in nonnote if x)[:120]
    R["fonti"]["calcio_auto"] = len(out)
    return out


def lba_auto():
    out = []
    h = get("https://www.legabasket.it/calendario") or ""
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', h, re.S)
    try: lista = json.loads(m.group(1))["props"]["pageProps"]["allCompetitionsBySeriesId"]["competitions"]
    except Exception: lista = []
    att = [c for c in lista if c.get("status") == 1 and c.get("ctype_code") == "RS"] or [c for c in lista if c.get("focus_on")]
    comp = (att or [{"id": 602}])[-1]["id"]
    d = get(f"https://www.legabasket.it/api/championships/get-championships-calendar-by-id?id={comp}", js=True) or {}
    # senza squadra la Lega dà una giornata sola: da lì si prendono le squadre e si legge il calendario di ognuna
    ids = sorted({m.get(k) for m in d.get("matches", []) for k in ("h_team_id", "v_team_id") if m.get(k)})
    tutte, viste = [], set()
    for i in ids:
        for m in (get(f"https://www.legabasket.it/api/championships/get-championships-calendar-by-id?id={comp}&t_id={i}", js=True) or {}).get("matches", []):
            if m.get("id") not in viste: viste.add(m.get("id")); tutte.append(m)
    for m in tutte or d.get("matches", []):
        luogo, citta = impianto(m.get("plant_name", ""), (m.get("town_name") or "").title())
        if not _nel_perimetro(citta): continue
        dt = ora_roma(m.get("match_datetime", ""))
        if not dt or not dentro(dt.date()) or str(m.get("game_status")) == "2": continue
        tk = m.get("ticketing_url") or ""
        sq = _sq(m.get("h_team_name", ""), "Basket", "https://www.legabasket.it/")
        out.append(partita("lba", sq, dt.date(), dt.strftime("%H:%M"), sq["nome"], m.get("v_team_name", ""), luogo, citta,
                           "Serie A basket", f"Serie A di basket, {m.get('day_name', '').lower()}.", f"https://www.legabasket.it/game/{m.get('id')}",
                           tk if tk.startswith("https://") else ""))
    R["fonti"]["lba_auto"] = len(out)
    return out


def superlega_auto():
    out = []
    for fase in (1, 2):
        h = get(f"https://www.legavolley.it/calendario/?IdCampionato=999&IdFase={fase}") or ""
        giornata, gdata, gora = "", None, ""
        for r in re.findall(r"(?s)<tr.*?</tr>", h[h.find('id="GareGiornata"'):]):
            t = cl(r)
            g = re.match(r"(\d+)ª Giornata \w+ - \w+ (\d{1,2}) ([A-Za-z]+) (\d{4})(?: Ore (\d{1,2}):(\d{2}))?", t)
            if g:
                giornata = g.group(1)
                try: gdata = datetime.date(int(g.group(4)), MESI[g.group(3).lower()], int(g.group(2)))
                except Exception: gdata = None
                gora = f"{int(g.group(5)):02d}:{g.group(6)}" if g.group(5) else ""
                continue
            tds = [cl(x) for x in re.findall(r"(?s)<td.*?</td>", r)]
            if len(tds) < 7 or not tds[0].isdigit(): continue
            imp = tds[6]
            mm = re.match(r"(.+?)\s+([A-ZÀ-Ü][\w' ]+?)\s+\(([A-Z]{2})\)$", imp)
            if not mm or mm.group(3).lower() != CITTA: continue
            m = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})(?: Ore (\d{1,2}):(\d{2}))?", tds[1])
            d = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else gdata
            ora = f"{int(m.group(4)):02d}:{m.group(5)}" if m and m.group(4) else ("" if m else gora)
            if not dentro(d): continue
            # «Kioene Arena Padova (PD)», «Pala Barton Energy Perugia (PG)»: il comune è la coda del nome che è un comune della provincia
            nome = re.sub(r"\s*\([A-Z]{2}\)$", "", imp).strip()
            com = next((c for c in sorted(_qui(), key=len, reverse=True) if nome.lower().endswith(" " + c)), "")
            luogo, citta = impianto(nome[:len(nome) - len(com)].strip() if com else mm.group(1), nome[len(nome) - len(com):].strip() if com else mm.group(2))
            sq = _sq(tds[2], "Volley", "https://www.legavolley.it/calendario/")
            out.append(partita("superlega", sq, d, ora, tds[2], tds[4], luogo, citta,
                               "SuperLega", f"SuperLega di volley maschile, {GIORNATA(giornata)} ({'andata' if fase == 1 else 'ritorno'})." + ("" if m else " Data ufficiale da confermare."),
                               "https://www.legavolley.it/calendario/"))
    R["fonti"]["superlega_auto"] = len(out)
    return out


def volley_femminile_auto():
    out = []
    h = get("https://www.legavolleyfemminile.it/calendario/") or ""
    for t in re.findall(r'(?s)<table class="table risultati">.*?</table>', h):
        th = [cl(x) for x in re.findall(r"(?s)<th[^>]*>(.*?)</th>", t)]
        squadre = [cl(x) for x in re.findall(r'(?s)<a href="/club/club/\d+/">(.*?)</a>', t)]
        if len(th) < 5 or len(squadre) < 2: continue
        mm = re.match(r"(.+?)\s+-\s+(.+)$", th[4])
        luogo, citta = impianto(mm.group(1) if mm else th[4], mm.group(2).strip() if mm else "")
        if not _nel_perimetro(citta): continue
        try: d = datetime.datetime.strptime(th[1], "%d/%m/%Y").date()
        except Exception: continue
        if not dentro(d): continue
        lega = re.match(r"LVF (A\d)", th[3])
        gm = re.search(r"(\d+)\s*a?\s*Giornata\s*-\s*(Andata|Ritorno)", th[3])
        url = re.search(r'href="(https://www\.legavolleyfemminile\.it/match-center/\d+/)"', t)
        comp = f"Serie {lega.group(1) if lega else 'A1'} femminile"
        sq = _sq(squadre[0], "Volley", "https://www.legavolleyfemminile.it/calendario/")
        out.append(partita("volleyf", sq, d, th[2] if re.match(r"\d{1,2}:\d{2}$", th[2]) else "", squadre[0], squadre[1], luogo, citta, comp,
                           f"{comp} di volley" + (f", {GIORNATA(gm.group(1))} ({gm.group(2).lower()})." if gm else "."), url.group(1) if url else ""))
    R["fonti"]["volleyf_auto"] = len(out)
    return out

def leggi_vecchio():
    p = os.path.join(RADICE, FILE)
    if not os.path.exists(p): return []
    s = open(p, encoding="utf-8").read()
    try: return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
    except Exception: return []


def main():
    nuovi = []
    if AUTO:   # 12/12/2026: province senza squadre scritte a mano
        for f in (serie_a_auto, lba_auto, superlega_auto, volley_femminile_auto, extra):
            try: nuovi += f()
            except Exception as ex: R["errori"].append(f"{f.__name__}: {ex}")
        return fine(nuovi)
    for f in (serie_a, uefa, inter_sito, bologna_sito, superlega, volley_femminile, fortitudo, hockey, extra):
        try: nuovi += f()
        except Exception as ex: R["errori"].append(f"{f.__name__}: {ex}")
    try:   # 14/12/2026: anche le province con squadre scritte a mano prendono la Serie B e la C (Modena, Carpi)
        nuovi += [v for v in serie_a_auto() if v["tipo"] in ("Serie B", "Serie C")]
    except Exception as ex: R["errori"].append(f"serie B e C: {ex}")
    try:
        l, big = lba(); nuovi += l
        nuovi += euroleague(big)
    except Exception as ex: R["errori"].append(f"basket: {ex}")
    # Bologna FC: link biglietti della partita (pagina «Match center» con ?info=ticket) al posto della biglietteria generica
    for v in nuovi:
        if v.get("rassegna") == "Bologna FC" and v["data"] in BFC_MATCH:
            v["biglietti"] = BFC_MATCH[v["data"]] + "?info=ticket"; v["fonte"] = BFC_MATCH[v["data"]]; v["biglietti_tipo"] = "Acquista"
    return fine(nuovi)


def fine(nuovi):
    fonti_ok = {v["_f"] for v in nuovi}
    for v in leggi_vecchio():
        if v.get("_f") and v["_f"] not in fonti_ok and v["data"] >= OGGI.isoformat(): nuovi.append(v)
    ok, visti = [], set()
    for v in sorted(nuovi, key=lambda v: (v["data"], v["ora"] or "99", v["artista"])):
        k = (v["data"], v["rassegna"], norm(v["artista"]))
        if k in visti or not (v["luogo"] and v["citta"] and v["fonte"].startswith("https://")): continue
        visti.add(k); ok.append(v)
    for i, v in enumerate(ok): v["id"] = f"p{i + 1:03d}"
    for v in ok: R["per_sport"][v["genere"]] = R["per_sport"].get(v["genere"], 0) + 1
    R["totale"] = len(ok); R["giorno"] = OGGI.isoformat()
    print(json.dumps(R, ensure_ascii=False, indent=1))
    if PROVA:
        for v in ok[:60]: print(v["data"], v["ora"], v["genere"], v["tipo"], "|", v["artista"], "|", v["luogo"], v["citta"], "|", v["descrizione"][:60], "|", v["biglietti"][:50])
        return
    if not ok:
        if AUTO:   # una provincia senza squadre nelle leghe lette: file vuoto e scritto, non è un errore
            print("nessuna partita in casa nelle leghe lette")
        else:
            print("nessuna partita: file lasciato com'era"); sys.exit(1)
    dati = {"aggiornato": OGGI.isoformat(), "eventi": [{k: v[k] for k in ["id"] + [x for x in v if x != "id"]} for v in ok]}
    open(os.path.join(RADICE, FILE), "w", encoding="utf-8").write("window.SPORT_DATA=" + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n")
    json.dump(R, open(os.path.join(RADICE, "dati", f"sport_{CITTA}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
