"""Aggiornamento automatico di eventi e mostre (gira su GitHub Actions, senza Claude).
uso: python3 scripts/eventi_auto.py bo|mi [--prova]

Fonti (tutte lette nel rispetto dei robots.txt):
  - DICE (dice.fm/browse/<città>): concerti, club, comicità, teatro, con link ai biglietti
  - Ticketmaster Discovery API, solo se c'è il segreto TICKETMASTER_KEY
  - arte.it (calendario mostre del mese corrente e dei due successivi) per le mostre
  - portali turistici ufficiali (Ferrara: ferrarainfo.com, API Plone) per le mostre
  - Galleria Wikiarte (wikiarte.com, solo Bologna): mostre in corso e prossime della prima pagina
Regole: non toglie mai eventi o mostre (lo fa aggiorna.py solo per quelli finiti),
aggiunge solo ciò che manca, completa il link biglietti dove manca, e scrive solo
se aggiorna.py convalida tutto. Riepilogo in dati/auto_<città>.json."""
import collections, json, re, sys, os, time, datetime, unicodedata, urllib.request, urllib.parse, subprocess, html
if __name__ not in ("__main__", "eventi_auto_prova"):   # 8/12/2026 (prova_dati_events carica solo le funzioni): importato da un altro programma faceva partire un giro intero e riscriveva i dati
    raise ImportError("eventi_auto.py è un programma, non un modulo: non si importa (le funzioni comuni stanno in testi.py e regole_auto.py)")

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
CITTA = sys.argv[1] if len(sys.argv) > 1 else "bo"
PROVA = "--prova" in sys.argv
sys.argv = [sys.argv[0]] + (["--citta", CITTA] if CITTA != "bo" else [])
sys.path.insert(0, QUI)
import aggiorna as A  # comuni, generi e regole di convalida
import regole_auto as RA  # regole pure, provate in prova_verifica.py

CFG = {"bo": dict(eventi="eventi.js", mostre="mostre.js", dice="bologna", nome="Bologna", arte="bologna", tm="Bologna"),
       "mi": dict(eventi="milano/eventi.js", mostre="milano/mostre.js", dice="milan", nome="Milano", arte="milano", tm="Milano"),
       **{k: dict(eventi=f"{v['cartella']}/eventi.js", mostre=f"{v['cartella']}/mostre.js", dice=v["dice"], nome=v.get("capo", v["nome"]), arte=v["arte"], tm=v["tm"])
          for k, v in __import__("citta_cfg").CITTA.items()}}[CITTA]
UA = "Mozilla/5.0 (compatible; AchEventsGuide/1.0; +https://achevents.com)"
OGGI = datetime.date.today().isoformat()
LIMITE = (datetime.date.today() + datetime.timedelta(days=365)).isoformat()
COMUNI = set(A.COMUNE)
ALIAS_C = {"milan": "Milano", "milano": "Milano", "bologna": "Bologna", **{k: v for k, v in A.ALIAS.items()}}
STOP = set("e and the di il la lo i gli le de del della dei in a al alla live tour concerto teatro milano bologna milan ravenna ferrara modena forli forlì cesena firenze florence 2026 2027 show con feat ft x special guest guests ospiti presenta in tickets".split())
R = {"aggiunti": [], "link_biglietti": 0, "fonti": {}, "errori": []}



def testo_campo(v):
    """Un campo dei portali Plone può essere testo, {"token", "title"} o una lista: ne dà sempre il testo."""
    if isinstance(v, list): v = v[0] if v else ""
    if isinstance(v, dict): v = v.get("title") or v.get("token") or ""
    return str(v or "")

def get(u, tipo="text", tent=3, manca_va_bene=False):
    for i in range(tent):
        try:
            r = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it-IT,it;q=0.9"})
            b = urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "ignore")
            return json.loads(b) if tipo == "json" else b
        except Exception as ex:
            if i == tent - 1:
                # muto: con manca_va_bene un 404 è una risposta attesa (pagina che il sito non ha per quella provincia) e chi
                # chiama ha già la strada di riserva; ogni altro errore si scrive sempre
                if not (manca_va_bene and getattr(ex, "code", 0) == 404): R["errori"].append(f"{u[:90]}: {ex}")
                return None
            time.sleep(3 * (i + 1))


def tok(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z0-9]+", s) if w not in STOP and len(w) > 1}


VTOGLI = r"(?i)\b(teatro|club|circolo|arci|spazio|sala|auditorium|live|milano|bologna|ravenna|ferrara|modena|forl[iì]|cesena|firenze|florence|music|the|di|del|della)\b"
def vtok(s): return tok(re.sub(VTOGLI, " ", s or "")) or tok(s)


def comune(nome, indirizzo=""):
    c = ALIAS_C.get((nome or "").strip().lower(), (nome or "").strip())
    if c in COMUNI: return c
    m = [x for x in COMUNI if A.norm(x) == A.norm(c)]
    if m: return m[0]
    for x in sorted(COMUNI, key=len, reverse=True):  # comune scritto nell'indirizzo
        if re.search(r"\b%s\b" % re.escape(x), indirizzo or ""): return x
    return ""


# ---------- dati esistenti ----------
ev = A.leggi(os.path.join(RADICE, CFG["eventi"]))
mo = A.leggi_mostre(os.path.join(RADICE, CFG["mostre"]))
LUOGHI = {}
for e in ev: LUOGHI.setdefault(e["luogo"], e.get("citta"))
VEN = getattr(A, "VEN", []) if CITTA == "mi" else []


def luogo_guida(nome):
    """Usa il nome del luogo già scritto nella guida, se è lo stesso posto."""
    for rx, n in VEN:
        if re.search(rx, nome.lower()): return n
    tv = vtok(nome)
    cand = [l for l in LUOGHI if tv and vtok(l) and (tv <= vtok(l) or vtok(l) <= tv)]
    return min(cand, key=len) if cand else nome.strip()


def gia(x):
    """Evento già in guida? Restituisce l'evento esistente."""
    tx, vx = tok(x["artista"]), vtok(x["luogo"])
    for e in ev:
        if not (e["data"] <= x["fino"] and x["data"] <= (e.get("fino") or e["data"])): continue
        te = tok(e["artista"])
        stesso_luogo = e["luogo"] == x["luogo"] or bool(vx & vtok(e["luogo"]))
        # 26/12/2026: «Teatro Comunale» di Thiene e «Teatro Comunale» di Vicenza non sono lo stesso luogo
        if stesso_luogo and x.get("citta") and e.get("citta") and x["citta"] != e["citta"] and (vx & vtok(e["luogo"])) <= RA.LUOGO_COMUNI: stesso_luogo = False
        q = len(tx & te) / max(1, min(len(tx), len(te))) if tx and te else 0
        if stesso_luogo and q > 0: return e
        if stesso_luogo and x.get("_circuito") and x.get("citta") == e.get("citta") and RA.stessa_serata(e["artista"], x.get("_chi"), tok): return e
        if x.get("_circuito") and RA.stessa_sala_e_ora(e, x): return e
        if q >= 0.8 and e["data"] == x["data"]: return e
        # 23/11/2026: siti con più sale (TCBO, ERT): titolo quasi uguale («Tao Dance Theatre» / «TAO Dance Theater»), date che si
        # toccano e la stessa pagina d'acquisto o la fonte sullo stesso sito di teatro
        if q >= 0.6 and (RA.stesso_organizzatore(x.get("fonte"), e.get("fonte")) or RA.stesso_biglietto(x.get("biglietti"), e.get("biglietti"))): return e
        # titoli fatti di sigle («U.d.o.» / «U.D.O.»): nessuna parola lunga, si confrontano senza punti
        if stesso_luogo and e["data"] == x["data"] and A.stesso_titolo(e["artista"], x["artista"]): return e
    return None


# ---------- generi (MusicBrainz, con memoria in dati/generi_artisti.json) ----------
GFILE = os.path.join(RADICE, "dati", "generi_artisti.json")
GEN = json.load(open(GFILE)) if os.path.exists(GFILE) else {}
GEN_NUOVI = [0]
ROCK = ("rock", "metal", "punk", "indie", "alternative", "hardcore", "grunge", "shoegaze", "post-punk", "garage", "emo", "prog", "stoner", "doom", "noise", "new wave", "blues", "folk", "country", "psychedelic")
JAZZ = ("jazz", "soul", "funk", "bossa", "swing", "fusion", "gospel")
CLAS = ("classical", "opera", "baroque", "orchestral", "chamber", "neoclassical")


def genere_mb(nome):
    n = re.split(r"\s+(?:\+|&|e|and|with|w/|-|–|\|)\s+|,|:| @ ", nome)[0].strip()
    if n in GEN: return GEN[n].get("genere", "")
    if GEN_NUOVI[0] >= 60: return ""
    GEN_NUOVI[0] += 1
    time.sleep(1.1)  # regola di MusicBrainz: una richiesta al secondo
    try:
        r = urllib.request.Request("https://musicbrainz.org/ws/2/artist/?fmt=json&limit=1&query=" + urllib.parse.quote('artist:"%s"' % n),
                                   headers={"User-Agent": "AchEventsGuide/1.0 ( https://achevents.com )", "Accept": "application/json"})
        a = (json.load(urllib.request.urlopen(r, timeout=10)).get("artists") or [None])[0]
    except Exception:
        return ""
    g, tags = "", []
    if a and a.get("score", 0) >= 90:
        tags = [t["name"] for t in sorted(a.get("tags", []), key=lambda t: -t.get("count", 0))]
        for t in tags:
            if any(k in t for k in CLAS): g = "Classica"; break
            if any(k in t for k in JAZZ): g = "Jazz"; break
            if any(k in t for k in ROCK): g = "Rock"; break
        if tags and not g: g = "Pop e altra musica"
    GEN[n] = {"genere": g, "tag": tags[:6], "mbid": (a or {}).get("id", "")}
    return g


TIPO_G = {"Rock": "Concerto rock", "Jazz": "Concerto jazz", "Classica": "Concerto di musica classica", "Pop e altra musica": "Concerto"}


CITTA_RX = r"(?:Bologna|Milano|Milan)(?:,?\s*(?:Italy|Italia|IT))?"
def pulisci_titolo(t, luogo):
    import html as _h
    t = re.sub(r"<[^>]+>", " ", _h.unescape(t or ""))   # 14/12/2026: niente tag né entità nei titoli («<BR/>» a Pistoia)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(?i)\s*@\s*%s\b.*$" % re.escape(luogo.split()[0]) if luogo else r"$^", "", t)  # «@Teatro Testoni …»
    t = re.sub(r"\s*@\s*[^@]{3,40}$", "", t)                                # «… @ luogo»
    t = re.sub(r"\s*[:\-–|]\s*\?+\s*$", "", t)
    for _ in range(2):
        t = re.sub(r"(?i)\s*[-–|•:,]\s*%s\s*$" % CITTA_RX, "", t)       # «… - Bologna», «| Milano»
        t = re.sub(r"(?i)\s*\(\s*%s\s*\)\s*$" % CITTA_RX, "", t)       # «(Bologna)»
        t = re.sub(r"(?i)\s+(?:a|in|at)\s+%s\s*$" % CITTA_RX, "", t)     # «… a Bologna»
        t = re.sub(r"(?i)\s*[-–|•:]\s*$", "", t)
    return t.strip() or luogo


def nuovo(artista, d, fino, ora, luogo, citta, genere, tipo, url, disp, fonte):
    al = "all'" if re.match(r"(?i)[aeiou]", luogo) else "al "
    desc = {"Serate e club": f"Serata nel club {luogo}.", "Teatro": f"{tipo or 'Spettacolo'} {al}{luogo}."}.get(genere, f"{tipo or 'Concerto'} dal vivo {al}{luogo}.")
    artista = pulisci_titolo(artista, luogo)
    return {"id": "", "data": d, "fino": fino, "ora": ora, "artista": artista, "luogo": luogo, "citta": citta, "genere": genere,
            "tipo": tipo, "rassegna": "", "descrizione": desc, "fonte": fonte, "biglietti": url, "biglietti_tipo": "Acquista" if url else "",
            "disp": disp, "disp_nota": "", "disp_verificata": OGGI if disp != "da verificare" else "", "sito_luogo": ""}


from testi import IT, STRANIERE, italiano  # 8/12/2026: in comune con aggiorna.py (scripts/testi.py)


def descr_nomi(nomi, titolo, genere, stile=""):
    """8/12/2026 (descrizioni generiche dalle agende: DICE, Xceed, Tacco): se la fonte dà i nomi in cartellone, la scheda dice
    chi suona invece di «Serata nel club X». Solo nomi veri (fino a 4) e solo se aggiungono qualcosa al titolo."""
    vis, ok = set(), []
    for n in nomi or []:
        n = re.sub(r"\s+", " ", str(n or "")).strip(" ,;")
        if 2 <= len(n) <= 60 and n.lower() not in vis and not re.match(r"(?i)(tba|tbc|special guest|guest|dj set|live|vari|various)$", n):
            vis.add(n.lower()); ok.append(n)
    if not ok or (all(n.lower() in titolo.lower() for n in ok) and genere != "Serate e club"): return ""   # serate: chi suona, sempre
    ok = ok[:4]
    elenco = ok[0] if len(ok) == 1 else ", ".join(ok[:-1]) + " e " + ok[-1]
    if genere == "Serate e club": return f"Serata {stile + ' ' if stile else ''}con {elenco} in consolle."
    return f"In cartellone {elenco}."


DICE_PAGINE = [0]
def dettagli_dice(url, titolo, luogo, genere):
    """8/12/2026 (Milano: 49 schede DICE con la frase generica; l'elenco di DICE non dà né artisti né testo): apre la pagina
    dell'evento, se il robots.txt lo permette, e ne prende dal JSON-LD i nomi in cartellone o la prima frase della
    descrizione (ripulita). Al massimo 40 pagine a giro, solo per schede nuove o ancora generiche."""
    if DICE_PAGINE[0] >= 40: return ""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import locali_sito as LS
    try:
        if not LS.permesso(url): return ""
        DICE_PAGINE[0] += 1
        f, h = LS.get(url)
    except Exception: return ""
    for e in LS.jsonld(h or ""):
        dn = descr_nomi(e.get("artisti"), titolo, genere)
        if dn: return dn
        de = RA.pulisci_descrizione(LS.testo(e.get("descrizione") or ""), titolo, luogo) if e.get("descrizione") else ""
        frase = re.split(r"(?<=[.!?])\s", de)[0] if de else ""
        if 30 <= len(frase) <= 220 and not re.match(r"\s*(https?://|www\.)", frase): return frase
    return ""


def nomi_dice(x):
    """Nomi in cartellone di un evento DICE (__NEXT_DATA__): summary_lineup.top_artists, lineup o artists, se ci sono."""
    out = []
    for a in ((x.get("summary_lineup") or {}).get("top_artists") or []) + (x.get("artists") or []):
        out.append(a.get("name") if isinstance(a, dict) else a)
    for a in x.get("lineup") or []:
        out.append((a.get("details") or a.get("name")) if isinstance(a, dict) else a)
    return [n for n in out if n]


_AGENDE, _SERATE = [], []
def agende_di_serate():
    """I nomi delle agende nazionali accese (dati/fonti_standard.json, «nazionali»)."""
    if not _AGENDE:
        try: _AGENDE.append({n["nome"] for n in json.load(open(os.path.join(RADICE, "dati", "fonti_standard.json"), encoding="utf-8"))["nazionali"]})
        except (OSError, ValueError, KeyError): _AGENDE.append(set())   # muto: senza l'elenco vale solo gia()
    return _AGENDE[0]


def serate_js():
    """Le serate di technoairlines della città (serate.js), per non ripeterle."""
    if not _SERATE:
        import copertura as K, citta_cfg as CC
        _SERATE.append(K.leggi_js(os.path.join(RADICE, CC.TUTTE[CITTA][1], "serate.js")).get("serate") or [])
    return _SERATE[0]


def aggiungi(x, fonte_nome):
    if x.get("citta") == CFG["nome"]:   # 26/12/2026: il teatro è di un altro comune, e la guida lo sa già
        x["citta"] = RA.comune_dal_luogo(x["luogo"], x["citta"], CFG["nome"], {(y["luogo"], y.get("citta")) for y in ev if y.get("sezione") != "v"})
    e = gia(x)
    # 31/12/2026: un club, una sera, una scheda. Clubbel, technoairlines e le agende nazionali danno alla stessa serata titoli
    # diversi («Playa - Epiphany Party» e «Playa Malindi»): se il club ha già la serata di quel giorno, la seconda non entra
    # (vale anche se la seconda fonte la dà come concerto: «Rosa» al Bronson; il teatro no)
    if not e and fonte_nome in agende_di_serate() and x["genere"] != "Teatro":
        doppia = next((y for y in ev + serate_js() if y["data"] == x["data"] and "club" in str(y.get("genere") or "").lower() and RA.stesso_club(x, y)), None)
        if doppia: R.setdefault("serate_gia_in_guida", []).append(f'{x["data"]} {x["artista"][:50]} – {x["luogo"]} (= {doppia["artista"][:50]})'); return False
    chi, certo = x.pop("_chi", ""), x.pop("_certo", None)
    if e:
        if certo and certo[0] == "Teatro" != e.get("genere") and e.get("sezione") != "v" and A.stesso_titolo(e["artista"], x["artista"]):
            R.setdefault("generi_corretti", []).append(f'{e["data"]} {e["artista"]}: {e.get("genere")} → {certo[0]}'); e["genere"], e["tipo"] = certo
        if x.get("_circuito") and e.get("ora") in ("", "n.d.", None) and x.get("ora") not in ("", "n.d.", None) and e["data"] == x["data"] and e["luogo"] == x["luogo"]: e["ora"] = x["ora"]
        if x.get("_circuito") and RA.comune_vero(e, x, CFG["nome"]): R.setdefault("comuni_corretti", []).append(f'{e["data"]} {e["artista"]} – {e["luogo"]}, {e["citta"]}')
        if not re.match(r"^https://", e.get("biglietti") or "") and x["biglietti"]:
            e["biglietti"], e["biglietti_tipo"] = x["biglietti"], "Acquista"
            R["link_biglietti"] += 1
        # 8/12/2026: una scheda già in guida con la frase generica prende la descrizione migliore arrivata ora (nomi, sito)
        import descrizioni as DE
        if DE.generica(e.get("descrizione", "")) and not DE.generica(x.get("descrizione", "")):
            e["descrizione"] = x["descrizione"]; R.setdefault("descrizioni_migliorate", 0); R["descrizioni_migliorate"] += 1
        return False
    x.pop("_circuito", None)
    m = re.fullmatch(r"(.{4,}?)(?: di)? (.+?) \2", x["luogo"])   # «Teatro Pasolini di Salerno Salerno» (Tacco di Bacco)
    if m and m.group(2).lower() == (x.get("citta") or "").lower(): x["luogo"] = m.group(1)
    ev.append(x)
    R["aggiunti"].append(f'{x["data"]} {x["artista"]} – {x["luogo"]} ({fonte_nome})')
    return True


def mostra_da_scheda(e, ingresso=""):
    """Una scheda che è una mostra entra nelle Mostre se non c'è già (19/12/2026; dal 22/12 anche per le agende che scrivono
    il tipo). Vero se è stata aggiunta."""
    m = RA.come_mostra(e, CAT)
    try:   # più di due anni: è una collezione permanente, o la fonte ha sbagliato l'anno (Sondrio: «dal 10 Dicembre 2006»)
        if (datetime.date.fromisoformat(m["fine"]) - datetime.date.fromisoformat(m["inizio"])).days > 730: return False
    except ValueError: return False
    if ingresso in ("gratuito", "a pagamento"): m["ingresso"] = ingresso
    if RA.mostra_gia(m, mo) or any(RA.stessa_mostra(tok(m["titolo"]), tok(x["titolo"]), (m["sede"], m["inizio"], m["fine"]), (x.get("sede"), x.get("inizio"), x.get("fine"))) for x in mo):
        return False
    mo.append(m)
    R["aggiunti"].append(f'mostra {m["inizio"]} {m["titolo"]} – {m["sede"]}')
    return True


# ---------- DICE ----------
def dice():
    if not CFG["dice"]: return   # 6/12/2026: DICE ha la pagina solo per le città grandi (le altre davano 404 a ogni giro)
    base = "https://dice.fm/browse/" + CFG["dice"]
    pag = get(base)
    if not pag: return
    def dati(s):
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s or "", re.S)
        return json.loads(m.group(1))["props"]["pageProps"] if m else {}
    p0 = dati(pag)
    viste = {"": p0}
    for f in p0.get("primaryFilters") or []:
        time.sleep(1.5)
        viste[f["id"]] = dati(get("https://dice.fm" + f["activateLink"]))
    visti, n = set(), 0
    ordine = [c for c in viste if c not in ("", "music:gig")] + ["music:gig"]  # prima le categorie più precise
    for cat in ordine:
        for x in (viste.get(cat) or {}).get("events") or []:
            if x["id"] in visti: continue
            visti.add(x["id"])
            n += dice_evento(x, cat)
    R["fonti"]["DICE"] = {"letti": len(visti), "aggiunti": n}


def dice_evento(x, cat):
    """Un evento DICE (stessa forma in /browse e nelle pagine dei locali) → in guida. Restituisce 1 se aggiunto."""
    v = (x.get("venues") or [{}])[0]
    c = comune((v.get("city") or {}).get("name", ""), v.get("address", ""))
    if not c: return 0
    dt = (x.get("dates") or {}).get("event_start_date") or ""
    if len(dt) < 10: return 0
    d = dt[:10]
    fe = (x["dates"].get("event_end_date") or dt)[:10]
    if d < OGGI or d > LIMITE: return 0
    fino = fe if x["dates"].get("is_multi_days_event") and fe >= d else d
    ora = dt[11:16]
    luogo = luogo_guida(v.get("name") or "")
    if not luogo: return 0
    if cat in ("music:party", "music:dj"): g, t = "Serate e club", "Serata"
    elif cat == "culture:comedy": g, t = "Teatro", "Comicità"
    elif cat == "culture:theatre": g, t = "Teatro", "Spettacolo"
    elif cat == "music:gig":
        g = genere_mb(x["name"]) or "Pop e altra musica"; t = TIPO_G[g]
    else: return 0
    st = (x.get("status") or "").lower()
    disp = "sold out" if "sold" in st else "disponibile" if st == "on-sale" else "da verificare"
    url = "https://dice.fm/event/" + x["id"]
    ev_n = nuovo(x["name"].strip(), d, fino, ora, luogo, c, g, t, url, disp, url)
    dn = descr_nomi(nomi_dice(x), x["name"], g)   # 8/12/2026: chi suona, invece della frase generica
    if not dn:
        import descrizioni as DE
        ge = gia(ev_n)
        if not ge or DE.generica(ge.get("descrizione", "")): dn = dettagli_dice(url, x["name"], luogo, g)
    if dn: ev_n["descrizione"] = dn
    return aggiungi(ev_n, "DICE")


# ---------- DICE, pagine dei singoli locali (10/12/2026, Stefano: «cerca club, bar, concertini, cerca») ----------
# DICE ha la pagina città (/browse) solo per le città grandi; ogni locale però ha dice.fm/venue/<codice> con i suoi eventi,
# nella stessa forma. I locali: dati/dice_locali.json {"<sigla>": ["codice", ...]} più quelli dell'elenco dice.fm/venues
# il cui indirizzo è in un comune della provincia. Il genere viene dalle etichette DICE dell'evento (party/dj → club,
# comedy → comicità, theatre → teatro, il resto concerti).
def dice_trova(o, prendi):
    """tutti i dizionari dentro o per cui prendi(d) è vero"""
    out, pila = [], [o]
    while pila:
        a = pila.pop()
        if isinstance(a, dict):
            if prendi(a): out.append(a)
            pila.extend(a.values())
        elif isinstance(a, list): pila.extend(a)
    return out


def dice_cat(x):
    s = json.dumps(x, ensure_ascii=False).lower()
    if re.search(r'"music:(party|dj)"|"party"', s): return "music:party"
    if re.search(r'"culture:comedy"|stand.?up|comedy', s): return "culture:comedy"
    if re.search(r'"culture:theatre"', s): return "culture:theatre"
    return "music:gig"


def dice_locali():
    try: el = json.load(open(os.path.join(RADICE, "dati", "dice_locali.json"), encoding="utf-8")).get(CITTA, [])
    except FileNotFoundError: el = []
    codici = list(dict.fromkeys(el))
    def nd(s):
        m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', s or "", re.S)
        return json.loads(m.group(1)) if m else {}
    try:   # elenco dei locali di DICE: quelli con l'indirizzo in un comune della provincia
        for v in dice_trova(nd(get("https://dice.fm/venues")), lambda d: d.get("address") and (d.get("perm_name") or d.get("permalink") or d.get("slug"))):
            cod = str(v.get("perm_name") or v.get("permalink") or v.get("slug")).rstrip("/").split("/")[-1]
            if comune("", v.get("address", "")) and cod not in codici: codici.append(cod)
    except Exception as ex: R["errori"].append(f"DICE elenco locali: {type(ex).__name__}: {ex}")
    visti, n, letti = set(), 0, 0
    for cod in codici:
        time.sleep(1.5)
        pag = get("https://dice.fm/venue/" + cod)
        if not pag: continue
        letti += 1
        for x in dice_trova(nd(pag), lambda d: isinstance(d.get("dates"), dict) and d.get("id") and d.get("name") and d["dates"].get("event_start_date")):
            if x["id"] in visti: continue
            visti.add(x["id"])
            n += dice_evento(x, dice_cat(x))
    R["fonti"]["DICE locali"] = {"locali": len(codici), "pagine lette": letti, "eventi letti": len(visti), "aggiunti": n}


# ---------- Ticketmaster (solo con chiave) ----------
def ticketmaster():
    k = os.environ.get("TICKETMASTER_KEY", "").strip()
    if not k:
        R["fonti"]["Ticketmaster"] = "manca la chiave TICKETMASTER_KEY"; return
    letti, n = 0, 0
    for pg in range(5):
        u = ("https://app.ticketmaster.com/discovery/v2/events.json?" + urllib.parse.urlencode(
            {"apikey": k, "countryCode": "IT", "city": CFG["tm"], "size": 200, "page": pg, "sort": "date,asc", "locale": "*"}))
        d = get(u, "json")
        if not d: break
        evs = (d.get("_embedded") or {}).get("events") or []
        for x in evs:
            letti += 1
            v = ((x.get("_embedded") or {}).get("venues") or [{}])[0]
            c = comune((v.get("city") or {}).get("name", ""), (v.get("address") or {}).get("line1", ""))
            s = (x.get("dates") or {}).get("start") or {}
            d0 = s.get("localDate") or ""
            if not c or not d0 or d0 < OGGI or d0 > LIMITE: continue
            cl = (x.get("classifications") or [{}])[0]
            seg = (cl.get("segment") or {}).get("name", ""); gn = (cl.get("genre") or {}).get("name", "")
            if seg == "Music":
                g = "Classica" if re.search(r"(?i)classical|opera", gn) else "Jazz" if re.search(r"(?i)jazz|blues|soul", gn) else \
                    "Rock" if re.search(r"(?i)rock|metal|punk|alternative", gn) else (genere_mb(x["name"]) or "Pop e altra musica")
                t = TIPO_G[g]
            elif seg == "Arts & Theatre": g, t = "Teatro", "Spettacolo"
            else: continue
            st = ((x.get("dates") or {}).get("status") or {}).get("code", "")
            disp = {"onsale": "disponibile", "offsale": "non disponibile", "cancelled": "non disponibile"}.get(st, "da verificare")
            if st in ("cancelled", "postponed"): continue
            n += aggiungi(nuovo(x["name"].strip(), d0, d0, (s.get("localTime") or "")[:5] or "n.d.", luogo_guida(v.get("name", "")), c, g, t,
                                x.get("url", ""), disp, x.get("url", "")), "Ticketmaster")
        if (d.get("page") or {}).get("totalPages", 1) <= pg + 1: break
        time.sleep(0.6)
    R["fonti"]["Ticketmaster"] = {"letti": letti, "aggiunti": n}


# ---------- mostre da arte.it ----------
MESI = {m: i for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(), 1)}
def data_it(s):
    m = re.match(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", s.strip())
    return f"{int(m.group(3)):04d}-{MESI[m.group(2).lower()]:02d}-{int(m.group(1)):02d}" if m and m.group(2).lower() in MESI else ""

CAT = RA.CAT_MOSTRE   # 19/12/2026: spostata in regole_auto (la usano anche gli Incontri)



# 15/12/2026 (Stefano 11:01: «le esposizioni permanenti devono andare in places»): una mostra permanente (o di anni, o un nuovo
# allestimento stabile) non entra in Events ma si mette da parte per Ach's Places: R["permanenti"] → dati/auto_xx.json →
# scripts/permanenti_places.py le raccoglie in dati/permanenti_places.json per la chat Places.
def perm(ini, fin, tit, sede, com, fonte):
    if not RA.permanente(ini, fin, OGGI): return False
    if com and fin >= OGGI and tit:
        el = R.setdefault("permanenti", [])
        if not any(x["titolo"] == tit and x["sede"] == sede for x in el):
            el.append({"titolo": tit, "sede": sede, "comune": com, "inizio": ini, "fine": fin, "fonte": fonte})
    return True

def arte():
    """Mostre dal calendario di arte.it (mese corrente e i due successivi, 17/12/2026). Lettura dei riquadri in regole_auto.arte_blocchi:
    23/11/2026 corretto l'errore per cui nessuna mostra entrava mai (sede non letta)."""
    import regole_auto as RA
    # 17/12/2026 (Stefano: la mostra su Raffaella Carrà, annunciata il 15/12 per il 26/01, non c'era): tre mesi, non due,
    # così le mostre «in arrivo» entrano appena arte.it le pubblica, anche se aprono fra sei-otto settimane
    oggi = datetime.date.today(); mesi = []
    for k in range(3):
        mm = oggi.month - 1 + k
        mesi.append((oggi.year + mm // 12, mm % 12 + 1))
    letti, n, visti, scarti = 0, 0, set(), {}
    def scarta(motivo): scarti[motivo] = scarti.get(motivo, 0) + 1
    blocchi = []
    for y, m in mesi:
        s = get(f"https://www.arte.it/calendario-arte/{CFG['arte']}/{y}/{m:02d}/")
        if not s: continue
        bl, motivi = RA.arte_blocchi(s)
        for k, v in motivi.items(): scarta(k)
        blocchi += bl
        time.sleep(1.5)
    # 17/12/2026 (Stefano: «rifai una ricerca su tutta Italia… gli aggiornamenti settimanali recepiscano le nuove fonti»): le
    # pagine nazionali di arte.it dei prossimi 90 giorni, lette una volta per giro da scripts/arte_aperture.py (passo
    # «aperture» del flusso): la pagina della provincia non le ha tutte (Lucca: «GIAPPONE», Palazzo Guinigi, dal 16/01/2027)
    naz = 0
    try:
        for b in json.load(open(os.path.join(RADICE, "dati", "arte_aperture.json"), encoding="utf-8")).get("mostre", []):
            blocchi.append(b); naz += 1
    except (OSError, ValueError):
        pass   # muto: senza il file del passo «aperture» restano le pagine della provincia
    if True:
        for b in blocchi:
            if b["href"] in visti: continue
            visti.add(b["href"]); letti += 1
            tit, ini, fin, sede = b["titolo"], b["inizio"], b["fine"], b["sede"]
            c = comune(b["citta"])
            if not c: scarta("fuori perimetro"); continue
            if fin < OGGI or ini > LIMITE: scarta("finita o troppo lontana"); continue
            if perm(ini, fin, tit, sede, c, b["href"]): scarta("permanente o di anni"); continue
            if re.search(r"(?i)\bfestival\b", tit): scarta("festival, non mostra"); continue
            tt = tok(tit)
            if any(RA.stessa_mostra(tt, tok(x["titolo"]), (sede, ini, fin), (x.get("sede"), x.get("inizio"), x.get("fine")))
                   for x in mo if tok(x["titolo"])):
                scarta("già in guida"); continue
            testo = (tit + " " + b["sommario"]).lower()
            cat = next((v for rx, v in CAT if re.search(rx, testo)), "Pittura")
            al = "all'" if re.match(r"(?i)[aeiou]", sede) else "a "
            mo.append({"id": "", "titolo": tit, "sede": sede, "citta": c, "inizio": ini, "fine": fin, "categoria": cat,
                       "descrizione": f"Mostra {al}{sede}.", "ingresso": "da verificare", "orari": "",
                       "fonte": "https://www.arte.it" + urllib.parse.quote(b["href"], safe="/-"), "sito": ""})
            R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede} (arte.it)"); n += 1
    if RA.arte_da_controllare(letti, n, scarti, naz):
        R["errori"].append(f"arte.it: {letti} mostre lette e nessuna aggiunta né riconosciuta: controllare la lettura ({scarti})")
    R["fonti"]["arte.it"] = {"letti": letti, "aggiunti": n, "scartate": scarti, "pagine nazionali (tutta Italia)": naz}


# ---------- mostre dal Tacco di Bacco (8/12/2026, Stefano: «quante più mostre possibili» nelle province nuove) ----------
def tacco_mostre():
    """Mostre dalla categoria «Arte e fotografia» del Tacco di Bacco (iltaccodibacco.it/<città>/mostre/, JSON-LD), per ogni
    città che ha già il Tacco tra le fonti. Solo mostre nei comuni della provincia, non permanenti, non già in guida."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import locali_sito as LS, regole_auto as RA
    slug = next((m.group(1) for e in LS.config(CITTA) for m in [re.search(r"iltaccodibacco\.it/([^/]+)/", str(e.get("url")))] if m), None)
    if not slug: return
    c = {"nome": "Il Tacco di Bacco – mostre", "metodo": "jsonld", "url": f"https://iltaccodibacco.it/{slug}/mostre/", "citta": CITTA,
         "comune": "", "luogo_da_evento": True, "titolo_dopo_barra": True}
    evs, esito = LS.leggi(c)
    n = 0
    for e in evs:
        tit, ini, fin, sede, com = e["titolo"], e["data"], e["fino"], e["luogo"], comune(e["comune"] or "")
        if not com or fin < OGGI or ini > LIMITE or perm(ini, fin, tit, sede, com, e.get("url", "")): continue
        if re.search(r"(?i)\bfestival|laborator|visita guidata|mercatin", tit): continue
        tt = tok(tit)
        if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
        testo = (tit + " " + (e.get("descrizione") or "")).lower()
        cat = next((v for rx, v in CAT if re.search(rx, testo)), "Pittura")
        al = "all'" if re.match(r"(?i)[aeiou]", sede) else "a "
        de = e.get("descrizione") or ""
        mo.append({"id": "", "titolo": tit, "sede": sede, "citta": com, "inizio": ini, "fine": fin, "categoria": cat,
                   "descrizione": de if len(de) > 30 else f"Mostra {al}{sede}.", "ingresso": "da verificare", "orari": "",
                   "fonte": e["fonte"] or c["url"], "sito": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede} (Tacco di Bacco)"); n += 1
    R["fonti"]["Il Tacco di Bacco – mostre"] = {"letti": len(evs), "aggiunti": n, "esito": esito}


def citynews_mostre():
    """14/12/2026 (Stefano: «Pisa ha 2 mostre? Non dire cagate»): mostre dall'agenda del quotidiano Citynews della provincia
    (pisatoday.it/eventi/tipo/mostre/ …, vedi citynews.py). Solo con data di chiusura scritta, nei comuni della provincia, non
    permanenti, non già in guida. La descrizione la scriviamo noi dai fatti (non si copia il testo del giornale)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import citynews as CN, regole_auto as RA, locali_sito as LS
    schede, esito = CN.leggi(CITTA, "mostre", lambda u: get(u, tent=1) or "", LS.permesso)
    n = 0
    for s in schede:
        tit, ini, fin, sede = s["titolo"], s["inizio"].isoformat(), s["fine"].isoformat(), s["luogo"]
        com = comune("", s["indirizzo"]) or comune(s["indirizzo"].split(",")[-1])
        if not com or fin < OGGI or ini > LIMITE or fin == ini or perm(ini, fin, tit, sede, com, s.get("url", "")): continue
        if re.search(r"(?i)\bfestival|laborator|visita guidata|visite guidate|mercatin|presepe|presepi", tit): continue
        tt = tok(tit)
        if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
        cat = next((v for rx, v in CAT if re.search(rx, tit.lower())), "Pittura")
        al = "all'" if re.match(r"(?i)[aeiou]", sede) else "a "
        mo.append({"id": "", "titolo": tit, "sede": sede, "citta": com, "inizio": ini, "fine": fin, "categoria": cat,
                   "descrizione": f"Mostra {al}{sede}" + (", a ingresso gratuito." if s["gratis"] else "."),
                   "ingresso": "gratuito" if s["gratis"] else "da verificare", "orari": "", "fonte": s["url"], "sito": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede} (Citynews)"); n += 1
    R["fonti"]["Citynews – mostre"] = {"letti": len(schede), "aggiunti": n, "esito": esito}


MESI_NOMI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()



def cosedicasa_mostre():
    """14/12/2026 (Stefano: «Pisa ha 2 mostre? … fonti che si aggiornano da sole»): il calendario mensile delle mostre per
    provincia di cosedicasa.com (anche gallerie e spazi piccoli), con le date e la sede dai dati schema.org di ogni scheda.
    Mese in corso e successivo; solo comuni della provincia, non permanenti, non già in guida; descrizione nostra."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import regole_auto as RA, locali_sito as LS
    nome = CFG.get("nome") or ""
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", nome.lower()).encode("ascii", "ignore").decode()).strip("-")
    if not slug: return
    oggi = datetime.date.today(); mesi = [(oggi.year, oggi.month), (oggi.year + (oggi.month == 12), oggi.month % 12 + 1)]
    links = []
    # 17/12/2026: da dicembre molte pagine per provincia rispondono 404 (125 errori nel giro del 15/12); il sito ora ordina le
    # mostre per regione (/mostre/regione/lazio): se la pagina della provincia non c'è si legge quella della regione, e le
    # schede fuori provincia le scarta il controllo del comune qui sotto
    import citta_cfg as CC
    reg = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", (CC.regione(CITTA) or "").lower()).encode("ascii", "ignore").decode()).strip("-")
    for y, m in mesi:
        u = f"https://www.cosedicasa.com/mostre/provincia/{slug}/mese/{MESI_NOMI[m - 1]}-{y}"
        if not LS.permesso(u): R["fonti"]["cosedicasa"] = {"nota": "robots.txt vieta"}; return
        h = get(u, tent=1, manca_va_bene=True) or ""   # 24/12/2026: il 404 della provincia è atteso (215 «errori» a giro), c'è la regione
        if not h and reg:
            h = get(f"https://www.cosedicasa.com/mostre/regione/{reg}/mese/{MESI_NOMI[m - 1]}-{y}", tent=1, manca_va_bene=True) or \
                get(f"https://www.cosedicasa.com/mostre/regione/{reg}", tent=1) or ""
        for l in RA.cosedicasa_link(h):
            if l not in links: links.append(l)
        time.sleep(1.5)
    n = letti = 0
    for u in links[:80]:
        s = RA.cosedicasa_scheda(get(u, tent=1) or ""); time.sleep(1.5)
        if not s: continue
        letti += 1
        com = comune(s["comune"])
        if not com or s["fine"] < OGGI or s["inizio"] > LIMITE or perm(s["inizio"], s["fine"], s["titolo"], s["sede"], com, u): continue
        if re.search(r"(?i)\bfestival|mercatin|presepe|presepi|laborator|visita guidata", s["titolo"]): continue
        tt = tok(s["titolo"])
        if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
        cat = next((v for rx, v in CAT if re.search(rx, s["titolo"].lower())), "Pittura")
        al = "all'" if re.match(r"(?i)[aeiou]", s["sede"]) else "a "
        mo.append({"id": "", "titolo": s["titolo"], "sede": s["sede"], "citta": com, "inizio": s["inizio"], "fine": s["fine"],
                   "categoria": cat, "descrizione": f"Mostra {al}{s['sede']}.", "ingresso": "da verificare", "orari": "",
                   "fonte": u, "sito": ""})
        R["aggiunti"].append(f"mostra {s['inizio']}→{s['fine']} {s['titolo']} – {s['sede']} (Cose di Casa)"); n += 1
    R["fonti"]["cosedicasa"] = {"schede": len(links), "lette": letti, "aggiunti": n}


def artribune_mostre():
    """15/12/2026 (Stefano: «non esiste una singola mostra a Matera? … almeno 10 metodi»): le schede delle mostre di
    artribune.com, cercate per nome del capoluogo nell'elenco ufficiale del sito (/wp-json/wp/v2/event, le più nuove prima).
    Date, sede e comune dai dati schema.org di ogni scheda; solo comuni della provincia, non chiuse, non permanenti, non già in
    guida; descrizione nostra."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import regole_auto as RA, locali_sito as LS
    nm = CFG.get("nome") or ""
    if not nm: return
    u = "https://www.artribune.com/wp-json/wp/v2/event?" + urllib.parse.urlencode({"search": nm, "per_page": 40, "_fields": "link,modified"})
    if not LS.permesso(u): R["fonti"]["artribune"] = {"nota": "robots.txt vieta"}; return
    try: el = json.loads(get(u, tent=1) or "[]")
    except ValueError: el = []
    vecchie = (datetime.date.today() - datetime.timedelta(days=400)).isoformat()
    links = [x["link"] for x in (el if isinstance(el, list) else []) if isinstance(x, dict) and x.get("link") and (x.get("modified") or "") >= vecchie]
    # 15/12/2026: e le schede nuove di tutta Italia già lette da scripts/artribune_recenti.py (quelle che non nominano la città)
    try: memoria = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "artribune_recenti.json"), encoding="utf-8")).get("schede", {})
    except (OSError, ValueError): memoria = {}
    gia = {l: v for l, v in memoria.items() if not v.get("vuota") and comune(v.get("comune") or "")}
    n = letti = 0
    for u in links[:40] + [l for l in gia if l not in links]:
        if u in gia: s = gia[u]
        else:
            time.sleep(1.5); s = RA.artribune_scheda(get(u, tent=1) or "")
        if not s: continue
        letti += 1
        com = comune(s["comune"])
        if not com or s["fine"] < OGGI or s["inizio"] > LIMITE or perm(s["inizio"], s["fine"], s["titolo"], s["sede"], com, u): continue
        if re.search(r"(?i)\bfestival|mercatin|presepe|presepi|laborator|visita guidata|\bpremio\b|residenz", s["titolo"]): continue
        tt = tok(s["titolo"])
        if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
        cat = next((v for rx, v in CAT if re.search(rx, (s["titolo"] + " " + s.get("testo", "")).lower())), "Arte contemporanea e installazioni")   # 15/12: Artribune è arte d'oggi
        al = "all'" if re.match(r"(?i)[aeiou]", s["sede"]) else "a "
        mo.append({"id": "", "titolo": s["titolo"], "sede": s["sede"], "citta": com, "inizio": s["inizio"], "fine": s["fine"],
                   "categoria": cat, "descrizione": f"Mostra {al}{s['sede']}.", "ingresso": "da verificare", "orari": "",
                   "fonte": u, "sito": ""})
        R["aggiunti"].append(f"mostra {s['inizio']}→{s['fine']} {s['titolo']} – {s['sede']} (Artribune)"); n += 1
    R["fonti"]["artribune"] = {"schede": len(links), "dalla memoria nazionale": len(gia), "lette": letti, "aggiunti": n}


def mic_mostre():
    """15/12/2026 (Stefano: «non esiste una singola mostra a Matera? … almeno 10 metodi»): le mostre dei luoghi della cultura
    statali, dalla ricerca eventi del Ministero della Cultura (cultura.gov.it). Il modulo chiede il «gettone» di sicurezza della
    pagina: si legge la pagina, poi si cerca la regione con tipo «Mostra» e si tengono le schede con la sigla della provincia.
    Inizio e fine dalla scheda; non chiuse, non permanenti (nuovi allestimenti), non già in guida; descrizione nostra."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import http.cookiejar, regole_auto as RA, locali_sito as LS, citta_cfg as CC
    reg = CC.regione(CITTA)
    if not reg: return
    val = "regione-" + re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", reg.lower()).encode("ascii", "ignore").decode()).strip("-")
    base = "https://cultura.gov.it/eventi/cerca-evento"
    if not LS.permesso(base): R["fonti"]["mic"] = {"nota": "robots.txt vieta"}; return
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def leggi(u, dati=None):
        rq = urllib.request.Request(u, data=urllib.parse.urlencode(dati).encode() if dati else None,
                                    headers={"User-Agent": LS.UA, "Accept-Language": "it-IT,it;q=0.9", "Referer": base})
        try:
            with op.open(rq, timeout=60) as r: return r.read(4_000_000).decode("utf-8", "replace")
        except Exception: return ""
    h = leggi(base)
    tok_ = re.search(r'name="_token"[^>]*value="([^"]+)"', h)
    if not tok_ or f'value="{val}"' not in h: R["fonti"]["mic"] = {"nota": f"modulo non letto o regione {val} assente"}; return
    time.sleep(1.5)
    h = leggi("https://cultura.gov.it/eventi/cerca/cerca-evento", {"_token": tok_.group(1), "daterange": "", "title": "", "regione": val,
                                                                   "event_type": "mostra", "keyword": "", "view": ""})
    if not RA.mic_risultati(h):   # 15/12/2026: a volte la ricerca risponde senza risultati; si riprova una volta da capo
        time.sleep(10); h = leggi(base); tok_ = re.search(r'name="_token"[^>]*value="([^"]+)"', h)
        if tok_:
            time.sleep(1.5)
            h = leggi("https://cultura.gov.it/eventi/cerca/cerca-evento", {"_token": tok_.group(1), "daterange": "", "title": "", "regione": val,
                                                                           "event_type": "mostra", "keyword": "", "view": ""})
    schede = [s for s in RA.mic_risultati(h) if s["sigla"] == CITTA and s["categoria"].lower().startswith("mostr")]
    n = 0
    for s in schede[:40]:
        time.sleep(1.5); ini, fin = RA.mic_date(leggi(s["url"]))
        com = comune(s["comune"])
        if not (ini and fin and com) or fin < OGGI or ini > LIMITE: continue
        tit = re.sub(r"^(Musei nazionali di [^-–]+|Museo [^-–]+)\s[-–]\s", "", s["titolo"]).strip()
        if perm(ini, fin, tit, s["sede"], com, s["url"]): continue
        if re.search(r"(?i)allestiment|\bnuova sala|mostra permanente|collezione permanente", tit + " " + s["titolo"]):   # allestimento stabile: a Places
            R.setdefault("permanenti", []).append({"titolo": tit, "sede": s["sede"], "comune": com, "inizio": ini, "fine": fin, "fonte": s["url"]}); continue
        if re.search(r"(?i)apertura straordinaria|riapertura", tit): continue
        tt = tok(tit)
        if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
        sede = re.sub(r"^Musei nazionali di \w+ - ", "", s["sede"]) or s["sede"]
        cat = next((v for rx, v in CAT if re.search(rx, tit.lower())), "Storia e archeologia")   # 15/12: musei statali
        al = "all'" if re.match(r"(?i)[aeiou]", sede) else "a "
        mo.append({"id": "", "titolo": tit, "sede": sede, "citta": com, "inizio": ini, "fine": fin, "categoria": cat,
                   "descrizione": f"Mostra {al}{sede}.", "ingresso": "da verificare", "orari": "", "fonte": s["url"], "sito": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede} (Ministero della Cultura)"); n += 1
    R["fonti"]["mic"] = {"regione": val, "risultati": len(RA.mic_risultati(h)), "schede della provincia": len(schede), "aggiunti": n}


def musei_mostre():
    """15/12/2026 (Stefano: «almeno 10 metodi»): il calendario pubblicato dai musei stessi (dati/musei_sito.json, per sigla:
    nome, comune, url, metodo). Per ora il metodo «ics» (il calendario che si importa nel telefono, es. MUSMA di Matera): entrano
    gli eventi lunghi almeno tre giorni o col titolo «mostra». Sede = il museo; non permanenti, non già in guida."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import regole_auto as RA, locali_sito as LS
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "musei_sito.json")
    try: musei = json.load(open(p, encoding="utf-8")).get(CITTA, [])
    except (OSError, ValueError): musei = []
    n = letti = 0
    for m in musei:
        if m.get("metodo") not in ("ics", "tribe", "jsonld") or not LS.permesso(m["url"]): continue
        time.sleep(1.5); testo = get(m["url"], tent=1) or ""
        # 15/12/2026 (percorso inverso): oltre al calendario ICS, l'elenco eventi WordPress (tribe) e i dati schema.org
        el = {"ics": RA.ics_mostre, "tribe": RA.tribe_mostre, "jsonld": RA.jsonld_mostre}[m["metodo"]](testo, OGGI); letti += len(el)
        for s in el: s["titolo"] = RA.titolo_mostra(s["titolo"])
        com = comune(m.get("comune") or "")
        for s in el:
            if not com or s["inizio"] > LIMITE or perm(s["inizio"], s["fine"], s["titolo"], m["nome"], com, m.get("pagina") or m["url"]): continue
            if re.search(r"(?i)laborator|visita guidata|workshop|\bcorso\b", s["titolo"]): continue
            tt = tok(s["titolo"])
            if any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])): continue
            cat = next((v for rx, v in CAT if re.search(rx, s["titolo"].lower())), m.get("categoria") or "Pittura")   # 15/12: un museo d'arte contemporanea dà la sua categoria
            al = "all'" if re.match(r"(?i)[aeiou]", m["nome"]) else "a "
            mo.append({"id": "", "titolo": s["titolo"], "sede": m["nome"], "citta": com, "inizio": s["inizio"], "fine": s["fine"],
                       "categoria": cat, "descrizione": f"Mostra {al}{m['nome']}.", "ingresso": "da verificare", "orari": "",
                       "fonte": s.get("url") or m.get("pagina") or m["url"], "sito": m.get("sito", "")})
            R["aggiunti"].append(f"mostra {s['inizio']}→{s['fine']} {s['titolo']} – {m['nome']} (calendario del museo)"); n += 1
    R["fonti"]["siti dei musei"] = {"musei": len(musei), "letti": letti, "aggiunti": n}


# ---------- Galleria Wikiarte (Bologna, Galleria Falcone e Borsellino 2/D): una mostra personale ogni 2 settimane ----------
MESI_EN = {m: i for i, m in enumerate("january february march april may june july august september october november december".split(), 1)}


def wikiarte():
    if CITTA != "bo": return
    rob = get("https://www.wikiarte.com/robots.txt", tent=1) or ""
    if re.search(r"(?im)^user-agent:\s*\*\s*$(?:\n(?!user-agent).*)*?\n\s*disallow:\s*/\s*$", rob):
        R["fonti"]["wikiarte"] = {"letti": 0, "aggiunti": 0, "nota": "robots.txt vieta"}; return
    s = get("https://www.wikiarte.com/")
    if not s: return
    links = []
    for u in re.findall(r'href="(https://www\.wikiarte\.com/20\d\d/\d\d/\d\d/[^"#?]+/)"', s):
        if u not in links and not re.search(r"fiera|baf-|arte-fiera|asta", u): links.append(u)
    letti = n = 0; trovate = []
    for u in links[:6]:
        time.sleep(1.5)
        h = get(u)
        if not h: continue
        letti += 1
        og = lambda k: html.unescape((re.search(r'<meta property="og:%s" content="([^"]*)"' % k, h) or [None, ""])[1]).strip()
        tit = re.sub(r"\s*[-–]\s*Galleria Wikiarte\s*$", "", og("title")).strip()
        testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", h))))
        mesi = "|".join(list(MESI) + list(MESI_EN))
        def d(g, m, y): 
            k = m.lower(); return f"{int(y):04d}-{(MESI.get(k) or MESI_EN.get(k)):02d}-{int(g):02d}"
        dd = re.search(r"(?i)(?:durata|duration)[^0-9]{0,40}(\d{1,2})\s+(%s)(?:\s+(\d{4}))?\s+(?:al|a|to|-|–)\s+(\d{1,2})\s+(%s)\s+(\d{4})" % (mesi, mesi), testo) \
            or re.search(r"(?i)\bdal\s+(\d{1,2})\s+(%s)(?:\s+(\d{4}))?\s+al\s+(\d{1,2})\s+(%s)\s+(\d{4})" % (mesi, mesi), testo)
        if dd:
            ini, fin = d(dd.group(1), dd.group(2), dd.group(3) or dd.group(6)), d(dd.group(4), dd.group(5), dd.group(6))
        else:
            dd = re.search(r"(?i)\bdal\s+(\d{1,2})\s+al\s+(\d{1,2})\s+(%s)\s+(\d{4})" % mesi, testo)
            if not dd: continue
            ini, fin = d(dd.group(1), dd.group(3), dd.group(4)), d(dd.group(2), dd.group(3), dd.group(4))
        trovate.append(f"{ini}→{fin} {tit}")
        if not tit or fin < OGGI or ini > LIMITE or ini > fin: continue
        tit = tit.title() if tit.isupper() else tit
        tt = tok(tit)
        if any(x["sede"] == "Galleria Wikiarte" and x["inizio"] == ini for x in mo) or \
           any((len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6) for x in mo if tok(x["titolo"])):
            continue
        desc = og("description")
        desc = " ".join(re.split(r"(?<=[.!?])\s", desc)[0].split()[:25]).rstrip(" …[") if desc else ""
        cat = next((v for rx, v in CAT if re.search(rx, (tit + " " + desc).lower())), "Arte contemporanea e installazioni")
        mo.append({"id": "", "titolo": f"{tit}. Mostre personali", "sede": "Galleria Wikiarte", "citta": "Bologna", "inizio": ini, "fine": fin,
                   "categoria": cat, "descrizione": desc or "Mostre personali alla Galleria Wikiarte, Galleria Falcone e Borsellino 2/D.",
                   "ingresso": "gratuito", "orari": "mar–sab 15–18", "fonte": u, "sito": "https://www.wikiarte.com/", "biglietti": "", "biglietti_tipo": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – Galleria Wikiarte"); n += 1
    R["fonti"]["wikiarte"] = {"letti": letti, "aggiunti": n, "trovate": trovate}


# ---------- calendari dei locali sul loro sito (dal 14/11/2026, richiesta di Stefano) ----------
# DICE dà a GitHub solo la prima pagina per città (circa 70 eventi): i locali con molte date restano scoperti.
# Per questi si legge il calendario sul sito del locale (elenco → pagina di ogni evento: data, ora, link d'acquisto).
LOCALI_SITO = {"bo": [("Locomotiv Club", "https://www.locomotivclub.it", "/eventtype/calendario/")]}
MESI_IT = {m: i for i, m in enumerate("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(), 1)}


def locali_sito():
    import urllib.robotparser
    for nome, sito, cal in LOCALI_SITO.get(CITTA, []):
        rp = urllib.robotparser.RobotFileParser(); rp.parse((get(sito + "/robots.txt", tent=1) or "").splitlines())
        if not rp.can_fetch("*", sito + cal):
            R["fonti"][nome] = {"letti": 0, "aggiunti": 0, "nota": "robots.txt vieta"}; continue
        links = []
        for p in range(1, 15):
            h = get(sito + cal + ("" if p == 1 else f"page/{p}/"), tent=1)
            if not h: break
            nuovi = [u for u in re.findall(r'href="(%s/event/[^"#?]+/)"' % re.escape(sito), h) if u not in links]
            if not nuovi: break
            links += nuovi; time.sleep(1.5)
        letti = n = 0; ultima = ""
        for u in links:
            time.sleep(1.5)
            h = get(u, tent=1)
            if not h: continue
            letti += 1
            testo = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", h))))
            m = re.search(r"(?i)Data:\s*(?:Data:\s*)?(\d{1,2})\s+(%s)\s+(\d{4})" % "|".join(MESI_IT), testo)
            if not m: continue
            d = f"{int(m.group(3)):04d}-{MESI_IT[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
            ultima = max(ultima, d)
            if d < OGGI or d > LIMITE: continue
            ora = "n.d."
            mo = re.search(r"(?i)Inizio ore:?\s*(\d{1,2})[:.](\d{2})\s*(am|pm)?", testo) or re.search(r"(?i)Ora:\s*(?:Ora:\s*)?(\d{1,2})[:.](\d{2})\s*(am|pm)?", testo)
            if mo:
                hh = int(mo.group(1)) % 12 + (12 if (mo.group(3) or "").lower() == "pm" else 0) if mo.group(3) else int(mo.group(1))
                ora = f"{hh:02d}:{mo.group(2)}"
            tit = html.unescape((re.search(r"<title>(.*?)</title>", h, re.S) or [None, ""])[1])
            tit = re.split(r"\s+[–-]\s+%s" % re.escape(nome.split()[0]), tit)[0].strip()
            tit = tit.split(" | ")[0].strip()
            esaurito = bool(re.match(r"(?i)\s*sold\s*out\s*/+\s*", tit))
            tit = re.sub(r"(?i)^\s*sold\s*out\s*/+\s*", "", tit)
            tit = re.sub(r"(?i)\s+[–-]\s+(ingresso|free entry|ingresso libero|up to you).*$", "", tit).strip()
            if not tit: continue
            SIGLE = {"DJ", "MC", "CCCP", "AC/DC", "USA", "UK", "EP", "LP"}
            tit = " ".join(w.capitalize() if w.isupper() and len(re.sub(r"\W", "", w)) > 2 and w not in SIGLE else w for w in tit.split())
            # link d'acquisto: il primo dopo «Acquista biglietto» che non sia la tessera del circolo
            bl = ""
            ia = h.find("Acquista biglietto")
            if ia > 0:
                for x in re.findall(r'href="(https://[^"]+)"', h[ia:ia + 4000]):
                    x = html.unescape(x)
                    if re.search(r"locomotivclub\.it|portal\.|preadesione|hydradmin|tesser|facebook|fb\.me|instagram|awin1\.com", x): continue
                    bl = re.sub(r"[?&](fbclid|utm_[a-z]+)=[^&]*", "", x).rstrip("?&"); break
            low = tit.lower()
            if re.search(r"stand[- ]?up|comedy|comic", low): g, t = "Teatro", "Comicità"
            elif re.search(r"balera|party|\bdj\b|disco|dance|night", low) or ora >= "23:00": g, t = "Serate e club", "Serata"
            else: g = genere_mb(tit) or "Pop e altra musica"; t = TIPO_G[g]
            x = nuovo(tit, d, d, ora, luogo_guida(nome), "Bologna" if CITTA == "bo" else CFG["nome"], g, t, bl,
                      "sold out" if esaurito else "disponibile" if bl else "da verificare", u)
            det = testo.split("Dettagli", 1)[1] if "Dettagli" in testo else ""
            frase = re.split(r"(?<=[.!?])\s", det.strip())[0] if det.strip() else ""
            frase = RA.pulisci_descrizione(frase, tit, nome) if frase else ""                                  # 23/11: niente telefoni ed email
            if 30 <= len(frase) <= 260: x["descrizione"] = " ".join(frase.split()[:25]).rstrip(",;:") + ("" if frase.rstrip().endswith((".", "!", "?", "…")) else "…")
            n += aggiungi(x, nome)
        R["fonti"][nome] = {"letti": letti, "aggiunti": n, "pagine_evento": len(links), "ultima_data": ultima}


# ---------- programmi completi dei locali (dal 14/11/2026): dati/locali_sito.json, lettore in scripts/locali_sito.py ----------
def mentelocale_schede(conf):
    """17/12/2026 (Stefano 09:50: «fai la stessa cosa con le 10 ottiche per spettacoli ed incontri»): oltre alla pagina della
    provincia (solo i prossimi giorni), le schede di Mentelocale degli ultimi mesi dall'indice del giro (passo «aperture»,
    scripts/mentelocale_indice.py): così entrano gli spettacoli annunciati in anticipo (Campobasso, Teatro Savoia; Nuoro,
    Teatro Eliseo). Stesse regole della pagina della provincia; il luogo e il comune vengono dalla scheda."""
    import mentelocale_indice as MI
    base = next((c for c in conf if c.get("nome", "").startswith("Mentelocale")), None)
    if not base: return []
    u0 = base["url"][0] if isinstance(base["url"], list) else base["url"]
    m = re.search(r"mentelocale\.it/([a-z0-9-]+)/", u0)
    pagine = MI.di_provincia(MI.carica(), m.group(1)) if m else []
    if not pagine: return []
    c = {k: v for k, v in base.items() if k not in ("link", "max", "url")}
    c.update({"nome": "Mentelocale – schede degli ultimi mesi", "metodo": "jsonld", "url": pagine, "misto": True,
              "schede": True})   # 22/12/2026: ogni indirizzo è la pagina di un evento → memoria delle pagine (locali_sito.pagina_evento)
    return [c]


def riconcilia(c, evs, esito):
    """25/12/2026 (Stefano: «migliorare il meccanismo e consolidarlo»). Finora una scheda già in guida non cambiava MAI: uno
    spettacolo spostato restava nel giorno vecchio, uno annullato restava, l'ora mancante non arrivava. Ora ogni giro
    confronta le schede con la pagina da cui vengono (stesso indirizzo «fonte»):
      - la pagina dà un altro giorno e non scrive più quello vecchio → la data si corregge; l'ora mancante si riempie;
      - la pagina dice annullato → la scheda si toglie;
      - la pagina è stata letta ma l'unica data era del modello del sito (locali_sito.date_del_modello) → si toglie.
    Solo le schede con lo stesso indirizzo di UN evento: le pagine elenco e i luoghi letti da altre fonti non si toccano."""
    if esito != "ok": return
    chi = lambda u: re.sub(r"^https?://(www\.)?", "", (u or "").split("#")[0]).rstrip("/")
    ann = {(chi(u), d) for u, d in c.get("_annullati", []) if u}; ann_u = {u for u, _ in ann}
    dalla = {}
    for e in evs: dalla.setdefault(chi(e.get("fonte")), []).append(e)
    via = {(chi(u), d) for u, d in c.get("_senza_data", [])}
    # 28/12/2026: il riquadro «prossimo spettacolo» porta su tutte le pagine il giorno dello spettacolo più vicino, e il giro toglieva
    # anche quello vero (Palladium, «La Canzone Romana», la mattina del concerto). La data è finta solo se in guida l'hanno almeno
    # due schede dello stesso sito; se ce n'è una sola è la sua
    con_data = {}
    for k, d in {(chi(e.get("fonte")), e["data"]) for e in ev}:
        if (k, d) in via: con_data[d] = con_data.get(d, 0) + 1
    passati = {chi(u) for u, _ in c.get("_passati", [])} - set(dalla)   # la pagina dice che è già stato (Club Modà: «04-12-26»)
    elenco = {chi(u) for u in (c["url"] if isinstance(c["url"], list) else [c["url"]])}
    tieni = []
    for e in ev:
        k = chi(e.get("fonte"))
        if not k or k in elenco or (e.get("fino") or e["data"]) < OGGI: tieni.append(e); continue
        nota = f"{e['data']} {e['artista'][:60]} – {e['luogo'][:40]} ({c['nome'][:40]})"
        if (k, e["data"]) in via and k not in dalla and con_data.get(e["data"], 0) > 1: R.setdefault("tolte_data_non_sua", []).append(nota); continue
        if k in ann_u and k not in dalla and any(d == e["data"] for u, d in ann if u == k): R.setdefault("tolte_annullate", []).append(nota); continue
        if k in passati and c["metodo"] == "elenco" and sum(1 for x in ev if chi(x.get("fonte")) == k) == 1 and e["data"] >= OGGI:
            R.setdefault("tolte_gia_passate", []).append(nota); continue
        nuovi = dalla.get(k, [])
        if len(nuovi) == 1 and sum(1 for x in ev if chi(x.get("fonte")) == k) == 1 and c["metodo"] in ("elenco", "jsonld", "tribe"):
            n = nuovi[0]
            # la pagina scrive ancora il giorno che è in guida (titolo, repliche): la data letta a parole non lo cambia
            ancora = not n.get("certa", True) and (int(e["data"][5:7]), int(e["data"][8:10])) in {tuple(x) for x in n.get("giorni", [])}
            if ancora: pass
            elif n["data"] != e["data"] and not (e["data"] <= n["data"] <= (e.get("fino") or e["data"])):
                R.setdefault("date_corrette", []).append(f"{nota} → {n['data']}")
                e["data"], e["fino"] = n["data"], n["fino"]
                if n.get("ora"): e["ora"] = n["ora"]
            elif n["fino"] != (e.get("fino") or e["data"]) and n["data"] == e["data"] < n["fino"]:   # solo un periodo scritto («dal… al…»)
                R.setdefault("date_corrette", []).append(f"{nota} fine → {n['fino']}"); e["fino"] = n["fino"]
            if (e.get("ora") or "n.d.") == "n.d." and n.get("ora") and n["data"] == e["data"]:
                e["ora"] = n["ora"]; R["ore_trovate"] = R.get("ore_trovate", 0) + 1
        tieni.append(e)
    ev[:] = tieni


def siti_locali():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import locali_sito as LS
    rep = {}
    conf = LS.config(CITTA) + mentelocale_schede(LS.config(CITTA, tutte=True))
    for c, (evs, esito, dt) in zip(conf, LS.leggi_tutti(conf)):   # 7/12/2026: i siti si leggono insieme (prima uno alla volta)
        t0 = time.time() - dt
        luogo = c.get("luogo") or c["nome"]; com = c.get("comune") or CFG["nome"]      # nome esatto della guida, non quello «più corto» simile
        n = 0
        riconcilia(c, evs, esito)
        # 16/12/2026 (Stefano 12:48: «vedi bene la classificazione tra spettacoli mostre club ed incontri»): un teatro che
        # ospita concerti (Don Bosco di Potenza: Piovani, Soul Legacy) li metteva fra il «Teatro»; un'agenda mista (Ciociaria
        # Turismo) metteva l'accensione delle luci di Montecassino fra la «Pop e altra musica». Le regole della musica valgono
        # anche per i teatri, e in un'agenda mista ciò che non si riconosce come spettacolo non entra.
        for e in evs:
            # 22/12/2026: agende pubbliche col tipo scritto dalla fonte (regole_auto.tipo_fonte). Mercatini, corsi e film
            # fuori; gli incontri li prende scripts/incontri_auto.py dalla stessa agenda; mostre e visite vanno nella loro
            # sezione anche se il titolo non lo dice; per gli spettacoli il genere viene dal titolo e, se non basta, dal tipo.
            tf = e.get("tipo_fonte") or ""
            gt = RA.genere_con_tipo(c, e, TIPO_G, genere_mb)   # 16/12/2026: regole in regole_auto (con la prova)
            if isinstance(gt, str): R.setdefault("non_spettacoli", []).append(f"{c['nome']}: {e['titolo'][:80]} ({gt})"); continue
            certo = e.get("genere_certo")   # 26/12/2026: scritto dal teatro; se dice solo «concerto», il titolo può dire quale musica
            if certo and not (certo[0] == "Pop e altra musica" and gt[0] in ("Jazz", "Rock", "Classica") and not re.search(r"(?i)\btrio\b", e["titolo"])): gt = tuple(certo)
            g, t = gt
            bl = e["biglietti"]
            x = nuovo(e["titolo"], e["data"], e["fino"], e["ora"] or "n.d.", e.get("luogo") or luogo, e.get("comune") or com, g, t, bl,
                      "sold out" if e["esaurito"] else ("disponibile" if bl else "da verificare"), e["fonte"] or (c["url"] if isinstance(c["url"], str) else c["url"][0]))
            if bl and re.search(r"/venue/|/biglietti/?$|shop\.", bl): x["biglietti_tipo"] = "Biglietteria"
            de = RA.pulisci_descrizione(e["descrizione"], e["titolo"], luogo) if e["descrizione"] else ""   # 23/11: menu, contatti, intestazioni via
            if de and not italiano(de): de = ""   # 8/12/2026: niente testi in inglese o spagnolo copiati (Xceed)
            if de and len(de) > 30 and not re.match(r"\s*(https?://|www\.)", de): x["descrizione"] = de
            elif e.get("artisti"):   # 8/12/2026: Xceed, Tacco: i nomi in cartellone dal JSON-LD (performer)
                dn = descr_nomi(e["artisti"], e["titolo"], g, e.get("stile", ""))
                if dn: x["descrizione"] = dn
            if c["metodo"] in ("circuito", "modello", "ertfvg"):   # 26/12/2026: circuiti teatrali regionali (scripts/circuiti.py)
                in_guida = collections.Counter((y["luogo"], y.get("citta")) for y in ev if y.get("sezione") != "v")
                x["luogo"] = RA.luogo_del_circuito(x["luogo"], x["citta"], in_guida)
                x["_circuito"], x["_chi"], x["_certo"] = True, e.get("chi") or "", e.get("genere_certo")
                x["descrizione"] = RA.frase_circuito(e, x["luogo"], x["citta"], c.get("coda") or "")
            if tf in ("mostra", "visita"):
                # 26/12/2026: la scheda che era già negli Spettacoli con lo stesso indirizzo segue il tipo scritto dalla fonte
                for y in [y for y in ev if x["fonte"] and y.get("fonte") == x["fonte"] and y.get("sezione") != "v"]:
                    R.setdefault("sezione_dalla_fonte", []).append(f"{y['data']} {y['artista']} – {y['luogo']} → {tf}")
                    if tf == "visita": y["sezione"] = "v"
                    else: mostra_da_scheda(y); ev.remove(y)
                if not (de and len(de) > 30): x["descrizione"] = ""   # mai «Concerto dal vivo al museo»: senza testo vero resta vuota
                if tf == "mostra":
                    n += mostra_da_scheda(x, e.get("ingresso", "")); continue
                x["sezione"] = "v"
            n += aggiungi(x, c["nome"])
        nostri = sum(1 for e in ev if e["luogo"] == luogo and (e.get("fino") or e["data"]) >= OGGI)
        rep[c["nome"] + ("" if c["nome"] not in rep else " (2)")] = {"sul_sito": len(evs), "in_guida": nostri, "aggiunti": n, "esito": esito, "secondi": round(time.time() - t0)}
    R["fonti"]["siti dei locali"] = rep
    R["memoria_pagine"] = dict(LS.CONTI)   # 22/12/2026: pagine di eventi prese dal sito, dalla memoria, salvate dalla memoria (sito giù)



# ---------- portali turistici ufficiali (Plone, API pubblica; robots.txt permette tutto) ----------
# Ferrara: ferrarainfo.com (Ferrara Terra e Acqua). Di ogni mostra si legge la scheda una volta e la si ricorda.
PORTALI = {"fe": "https://www.ferrarainfo.com",
           # 6/12/2026 (ricerca delle fonti per provincia: Modena aveva 4 mostre): stesso tipo di portale (Plone, API pubblica)
           "mo": "https://www.visitmodena.it"}
SFILE = os.path.join(RADICE, "dati", f"portale_{CITTA}.json")


VIA = r"(?:via|corso|piazza|piazzale|viale|largo|vicolo|p\.zza|v\.le)\b"
SEDI_NOTE = {r"piangipane,?\s*81": "MEIS – Museo Nazionale dell'Ebraismo Italiano e della Shoah"}


def sede_portale(via, descr, c):
    """Nome della sede dal campo indirizzo del portale («Palazzo X - Corso Y 12»)."""
    v = re.sub(r"(?i)\s*vedi programma.*$", "", via or "").strip()
    for rx, n in SEDI_NOTE.items():
        if re.search(rx, v, re.I): return n
    s = re.split(r"\s+[-–]\s+|,\s*(?=%s)|\s+(?=%s)" % (VIA, VIA), v, 1, flags=re.I)[0].strip(" ,")
    if s and not re.match(VIA, s, re.I) and not re.match(r"\d", s) and not re.match(r"(?i)sedi diverse", s): return s
    m = re.search(r"\b(?:presso|nei|negli|nelle|nel|nella|al|alla|allo)\s+(?:(?:le\s+)?(?:sale|spazi)\s+(?:del|della|dello|dei|degli)\s+)?((?:[A-Z][\w'’.-]*)(?:\s+(?:d[ei]l?l?[aoei']?\s+|di\s+|e\s+)?[A-Z][\w'’.-]*){0,5})", descr or "")
    if not m: return v or c
    r = m.group(1).strip()
    if len(r.split()) == 1:  # «nei Musei nazionali di Ferrara»: prende il nome per intero fino alla punteggiatura
        r = " ".join(re.split(r"[,.;:(]", descr[m.start(1):])[0].split()[:5])
    return r


def portale_ra():
    """Ravenna: mostre dal sito turistico del Comune (turismo.ra.it), categoria «Mostre e Arte»."""
    import turismo_ra as T
    cache = json.load(open(SFILE)) if os.path.exists(SFILE) else {}
    voci = T.leggi(lambda u: get(u))
    letti = n = 0
    for v in voci:
        if v["categoria"] != "Mostre e Arte": continue
        letti += 1
        tit, ini, fin = v["titolo"], v["inizio"], v["fine"]
        if fin < OGGI or ini > LIMITE: continue
        if (datetime.date.fromisoformat(fin) - datetime.date.fromisoformat(ini)).days > 730: continue
        tt = tok(tit)
        if any(len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6 for x in mo if tok(x["titolo"])): continue
        de = T.descrizione(lambda u: get(u), v["url"], cache)
        time.sleep(1)
        parole = de.split()
        de = " ".join(parole[:28]).rstrip(",;:") + ("…" if len(parole) > 28 else "") if de else f"Mostra a {v['luogo'] or 'Ravenna'}."
        testo = (tit + " " + de).lower()
        cat = next((c for rx, c in CAT if re.search(rx, testo)), "Pittura")
        mo.append({"id": "", "titolo": tit, "sede": v["luogo"] or "Ravenna", "citta": "Ravenna", "inizio": ini, "fine": fin, "categoria": cat,
                   "descrizione": de, "ingresso": "da verificare", "orari": "", "fonte": v["url"], "sito": "", "biglietti": "", "biglietti_tipo": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {v['luogo']} (turismo.ra.it)"); n += 1
    if not PROVA: json.dump(cache, open(SFILE, "w"), ensure_ascii=False, indent=1)
    R["fonti"]["portale turistico"] = {"letti": letti, "aggiunti": n}


def portale():
    if CITTA == "ra": return portale_ra()
    base = PORTALI.get(CITTA)
    if not base: return
    cache = json.load(open(SFILE)) if os.path.exists(SFILE) else {}
    q = (f"{base}/++api++/@search?portal_type=Event&b_size=300&end.query={OGGI}&end.range=min&sort_on=start"
         "&metadata_fields=event_category&metadata_fields=modified&metadata_fields=city")
    d = get(q, "json")
    if not d: return
    letti, n, nuove = 0, 0, {}
    for it in d.get("items", []):
        u = it["@id"]
        cat_p = str(it.get("event_category") or "").lower()
        if "/it/" not in u or not (cat_p == "exhibitions" or cat_p.startswith("mostre") or "/eventi/mostre/" in u): continue
        letti += 1
        sc = cache.get(u)
        if not sc or sc.get("modified") != it.get("modified"):
            o = get(base + "/++api++" + urllib.parse.urlparse(u).path, "json")
            time.sleep(1)
            if not o: continue
            prz = o.get("prices") or {}
            pr = re.sub(r"<[^>]+>", " ", prz.get("data") or "" if isinstance(prz, dict) else " ".join(map(str, prz)))
            geo = (o.get("geolocation") or {}).get("description", "") if isinstance(o.get("geolocation"), dict) else ""
            sc = {"modified": it.get("modified"), "titolo": o.get("title", "").strip(), "inizio": (o.get("start") or "")[:10],
                  "fine": (o.get("end") or "")[:10], "citta": testo_campo(o.get("city") or o.get("municipality") or o.get("location_text") or it.get("city") or ""),
                  "via": testo_campo(o.get("street") or o.get("address") or geo or ""),
                  "descr": o.get("description") or "", "prezzi": pr,
                  "sito": next((c["value"] for c in o.get("link_contacts") or [] if str(c.get("value", "")).startswith("http")), "")
                          or (o.get("ticket_url") or "")}
            m = re.search(r"UNTIL=(\d{8})", o.get("recurrence") or "")
            if m: sc["fine"] = max(sc["fine"], f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}")
        nuove[u] = sc
        tit, ini, fin = sc["titolo"], sc["inizio"], sc["fine"]
        c = comune(sc["citta"].title(), sc["via"])
        if not (tit and ini and fin and c) or fin < OGGI or ini > LIMITE: continue
        if (datetime.date.fromisoformat(fin) - datetime.date.fromisoformat(ini)).days > 730: continue  # allestimenti permanenti
        sede = sede_portale(sc["via"], sc["descr"], c)
        tt = tok(tit)
        if any(len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6 for x in mo if tok(x["titolo"])): continue
        testo = (tit + " " + sc["descr"]).lower()
        cat = next((v for rx, v in CAT if re.search(rx, testo)), "Pittura")
        if re.search(r"presep", testo): cat = "Storia e archeologia"
        de = re.sub(r"\s+", " ", sc["descr"]).strip()
        parole = de.split()
        de = " ".join(parole[:28]).rstrip(",;:") + ("…" if len(parole) > 28 else "") if de else f"Mostra a {sede}."
        pz = sc["prezzi"].lower()
        ing = "gratuito" if re.search(r"ingresso (libero|gratuito)|gratuit", pz) and not re.search(r"euro|€|\d+,\d\d", pz) else ("a pagamento" if re.search(r"euro|€", pz) else "da verificare")
        mo.append({"id": "", "titolo": tit, "sede": sede, "citta": c, "inizio": ini, "fine": fin, "categoria": cat, "descrizione": de,
                   "ingresso": ing, "orari": "", "fonte": u, "sito": sc["sito"], "biglietti": "", "biglietti_tipo": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede} (portale turistico)"); n += 1
    if not PROVA: json.dump(nuove, open(SFILE, "w"), ensure_ascii=False, indent=1)
    R["fonti"]["portale turistico"] = {"letti": letti, "aggiunti": n}

def visitromagna():
    """Mostre da visitromagna.it (6/12/2026: la Bassa Romagna non era coperta da nessuna fonte; mancava «In ponta d'pì» a
    Bagnacavallo). Vale per tutte le città: entrano solo le mostre dei comuni del perimetro (Ravenna, Forlì-Cesena, Ferrara)."""
    import visitromagna as V
    nomi = sorted({re.sub(r"[^a-z0-9]+", "-", A.norm(c)).strip("-") for c in list(COMUNI) + list(ALIAS_C)}, key=len, reverse=True)
    filtro = lambda u: any(re.search(r"/eventi/\d+/" + re.escape(n) + r"(-|$)", u) for n in nomi if len(n) >= 3)
    voci, nuove = V.leggi(lambda u: get(u), os.path.join(RADICE, "dati", "visitromagna.json"), OGGI, filtro=filtro)
    letti = n = 0
    for v in voci:
        if not V.e_mostra(v):   # solo mostre vere (la categoria «Mostre ed Arte» comprende anche sagre e feste)
            continue
        c = comune(v.get("localita", "").title(), " ".join([v.get("slug", "").title(), v.get("luogo", ""), v.get("descr", "")]))
        if not c:
            continue
        letti += 1
        tit, ini, fin = v["titolo"], v["inizio"], v["fine"]
        if not (tit and ini and fin) or fin < OGGI or ini > LIMITE: continue
        if (datetime.date.fromisoformat(fin) - datetime.date.fromisoformat(ini)).days > 730: continue
        tt = tok(tit)
        if any(len(tt & tok(x["titolo"])) / max(1, min(len(tt), len(tok(x["titolo"])))) >= 0.6 for x in mo if tok(x["titolo"])): continue
        sede = v.get("luogo") or c
        testo = (tit + " " + v.get("sottotitolo", "") + " " + v.get("descr", "")).lower()
        cat = next((k for rx, k in CAT if re.search(rx, testo)), "Pittura")
        al = "all'" if re.match(r"(?i)[aeiou]", sede) else "a "
        de = (v["sottotitolo"].rstrip(".") + ". " if v.get("sottotitolo") else "") + f"Mostra {al}{sede}" + ("" if sede == c else f", {c}") + "."
        ing = "gratuito" if re.search(r"(?i)gratu|libero", v.get("costo", "")) else ("a pagamento" if re.search(r"€|euro|\d", v.get("costo", "")) else "da verificare")
        mo.append({"id": "", "titolo": tit, "sede": sede, "citta": c, "inizio": ini, "fine": fin, "categoria": cat, "descrizione": de,
                   "ingresso": ing, "orari": "", "fonte": v["url"], "sito": v.get("sito", ""), "biglietti": "", "biglietti_tipo": ""})
        R["aggiunti"].append(f"mostra {ini}→{fin} {tit} – {sede}, {c} (visitromagna.it)"); n += 1
    R["fonti"]["visitromagna"] = {"letti": letti, "aggiunti": n, "schede nuove lette": nuove}


for f in (dice, dice_locali, ticketmaster, portale, arte, tacco_mostre, citynews_mostre, cosedicasa_mostre, artribune_mostre, mic_mostre, musei_mostre, visitromagna, wikiarte, locali_sito, siti_locali):
    try: f()
    except Exception as ex: R["errori"].append(f"{f.__name__}: {type(ex).__name__}: {ex}")

# 9/12/2026 (Stefano: «tutti i luoghi di Events che hanno biglietti siano linkati con le affiliazioni»): gli spettacoli entrati
# oggi prendono subito il link TicketOne (Awin) se sono in vendita lì, senza aspettare il giro della domenica
try:
    import ticketone_ponte as _TP, citta_cfg as _CCt
    R["link_ticketone"] = _TP.applica(ev, CITTA, _CCt.TUTTE[CITTA][0])
except Exception as ex: R["errori"].append(f"ticketone_ponte: {type(ex).__name__}: {ex}")

# 11/12/2026: gli spettacoli già pronti del giro dei cartelloni (TicketOne) entrano in tutte le province a ogni giro
DAI_CARTELLONI = []
try:
    import ticketone_ponte as _TP2
    DAI_CARTELLONI = _TP2.pronti(CITTA, ev)
    ev.extend(DAI_CARTELLONI)
    R["dai_cartelloni"] = len(DAI_CARTELLONI)
    R["aggiunti"] += [f"spettacolo {x['data']} {x.get('artista', '')} – {x.get('luogo', '')} (cartelloni, TicketOne)" for x in DAI_CARTELLONI]
except Exception as ex: R["errori"].append(f"cartelloni pronti: {type(ex).__name__}: {ex}")

# 19/12/2026 (Stefano: «riverifica tutta la guida e sistema»; «sì, sposta mostre e visite… fai in modo che non accada più»):
# una scheda delle agende miste che non è uno spettacolo va nella sua sezione: mostra → Mostre (se non c'è già), visita guidata →
# resta qui con «sezione»: "v" (la pagina la toglie dagli Spettacoli, scripts/visite.py la mette nelle Visite), mercatini e
# laboratori fuori. Regola in regole_auto.tipo_non_spettacolo (prova_non_spettacoli.py).
try:
    _spostate = {"mostra": [], "visita": [], "altro": []}
    _tieni = []
    for e in ev:
        if RA.anno_vecchio(e):   # 28/12/2026: spettacoli di stagioni finite rimessi nell'anno prossimo (Foggia, Bari, Verona)
            R.setdefault("tolte_anno_vecchio", []).append(f"{e['data']} {e['artista'][:60]} – {e['luogo'][:40]}"); continue
        k = RA.tipo_scheda(e)
        e.update((RA.SEZIONI_VERIFICATE.get(e.get("fonte") or "") or {}).get("campi") or {})   # 26/12/2026: titolo, sede e testo controllati alla fonte
        if k == "visita": e["sezione"] = "v"
        if k: _spostate[k].append(f"{e.get('data', '')} {e.get('artista', '')} – {e.get('luogo', '')}")
        if k == "mostra":
            mostra_da_scheda(e)   # 22/12/2026: la stessa funzione delle agende col tipo scritto
            continue
        if k == "altro": continue
        _tieni.append(e)
    ev[:] = _tieni
    if any(_spostate.values()): R["non_spettacoli"] = _spostate
except Exception as ex: R["errori"].append(f"tipo_non_spettacolo: {type(ex).__name__}: {ex}")

# 25/12/2026: la provincia col nome che non è un comune (Pesaro e Urbino, Monza e Brianza, Massa-Carrara…): se la fonte non
# scrive il comune, tre schede del Teatro Rossini di Pesaro fermavano TUTTA la provincia. Il comune si prende dalle altre
# schede dello stesso luogo; se non si sa, la scheda nuova si lascia fuori e si scrive.
try:
    import locali_sito as _LSc
    _com = set(_LSc.comuni_di(CITTA))
    if CFG["nome"] not in _com:
        _tieni = []
        for e in ev:
            if e.get("citta") in _com or e.get("citta") != CFG["nome"]: _tieni.append(e); continue
            c = RA.comune_di_un_luogo_noto(e["luogo"], ev, _com)
            if c: e["citta"] = c; _tieni.append(e); R.setdefault("comune_trovato", []).append(f"{e['luogo']} → {c}")
            else: R.setdefault("senza_comune", []).append(f"{e['data']} {e['artista'][:60]} – {e['luogo']}")
        ev[:] = _tieni
except Exception as ex: R["errori"].append(f"comune dal luogo: {type(ex).__name__}: {ex}")
_nm = [m for m in mo if RA.non_mostra(m.get("titolo"))]
if _nm:
    mo[:] = [m for m in mo if m not in _nm]; R["non_mostre"] = [f"{m['inizio']} {m['titolo'][:80]}" for m in _nm]
for e in ev:   # 25/12/2026: segni invisibili e indirizzi tecnici anche nelle schede già in guida
    for k in ("artista", "luogo", "descrizione"):
        if e.get(k): e[k] = re.sub("[\u00ad\u200b\u2060\ufeff]", "", e[k])
    if "\ufffd" in (e.get("descrizione") or ""): e["descrizione"] = ""
    if e.get("descrizione") and not RA.pulisci_descrizione(e["descrizione"]) and re.match(r"(?i)(la )?biglietteria", e["descrizione"]):
        e["descrizione"] = nuovo(e["artista"], "", "", "", e["luogo"], "", e.get("genere"), e.get("tipo"), "", "da verificare", "")["descrizione"]
    if (e.get("ora") or "n.d.") == "n.d." and e["data"] == (e.get("fino") or e["data"]) and RA.ora_dal_testo(e.get("descrizione")):
        e["ora"] = RA.ora_dal_testo(e["descrizione"]); R["ore_dal_testo"] = R.get("ore_dal_testo", 0) + 1
    if re.search(r"/wp-json/|/api/", e.get("biglietti") or ""): e["biglietti"] = e["biglietti_tipo"] = ""

# ---------- convalida e scrittura ----------
os.makedirs(os.path.join(RADICE, "dati"), exist_ok=True)
tmp_e, tmp_m = f"/tmp/auto_{CITTA}_eventi.json", f"/tmp/auto_{CITTA}_mostre.json"
json.dump(ev, open(tmp_e, "w"), ensure_ascii=False)
json.dump(mo, open(tmp_m, "w"), ensure_ascii=False)
cc = ["--citta", CITTA] if CITTA != "bo" else []
ok = True
if not PROVA:
    os.chdir("/tmp")  # aggiorna.py scrive i suoi .json di servizio nella cartella corrente
    for args in ([tmp_e, "--out", os.path.join(RADICE, CFG["eventi"])], [tmp_m, "--mostre", "--out", os.path.join(RADICE, CFG["mostre"])]):
        p = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py")] + args + cc, capture_output=True, text=True)
        if p.returncode and DAI_CARTELLONI and args[0] == tmp_e:
            # uno spettacolo dei cartelloni che non passa la convalida (comune fuori perimetro…) non deve fermare la città:
            # si riprova senza, e si scrive il perché
            R["errori"].append("cartelloni pronti scartati per la convalida: " + p.stdout[-300:])
            json.dump([e for e in ev if not any(e is x for x in DAI_CARTELLONI)], open(tmp_e, "w"), ensure_ascii=False)
            p = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py")] + args + cc, capture_output=True, text=True)
        print(p.stdout[-1500:])
        # 16/12/2026: le schede scartate una per una (fuori perimetro, categoria sconosciuta) restano scritte qui, da guardare
        R.setdefault("scartate", []).extend(x.strip()[len("scartata: "):][:300] for x in p.stdout.splitlines() if x.strip().startswith("scartata: "))
        if p.returncode: ok = False; R["errori"].append("convalida: " + p.stdout[-600:])
    os.chdir(RADICE)
    if GEN_NUOVI[0]: json.dump(GEN, open(GFILE, "w"), ensure_ascii=False, indent=1)
R["data"] = datetime.datetime.now().isoformat(timespec="minutes")
R["eventi_totali"], R["mostre_totali"] = len(ev), len([m for m in mo if m["fine"] >= OGGI])
json.dump(R, open(os.path.join(RADICE, "dati", f"auto_{CITTA}.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: R[k] for k in ("fonti", "link_biglietti", "errori")}, ensure_ascii=False, indent=1))
print(f"aggiunti {len(R['aggiunti'])}:"); [print("  +", a) for a in R["aggiunti"]]
sys.exit(0 if ok else 1)
