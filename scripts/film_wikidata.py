"""Schede dei film da Wikidata (5/12/2026, Stefano: «ci sono cinema tipo "È andata così" a Ravenna che non hanno nessun tipo
di descrizione… fai una verifica complessiva e scrivi le regole affinché non avvenga più»).

Perché: genere, regia e interpreti arrivavano solo dalla pagina di mymovies della città; i film che lì non ci sono (sale di
provincia, rassegne, film appena usciti) restavano con il solo titolo, anche quando avevano già la voce di Wikipedia.
Ora, per ogni film senza genere o senza regia che ha la voce di it.wikipedia (campo «scheda»), si leggono da Wikidata
(dati liberi CC0, gratis, nessuna chiave): regia (P57), genere (P136), paese (P495), anno (P577), durata (P2047),
interpreti (P161, i primi tre). Ogni film si legge una volta sola e si ricorda in dati/film_wikidata.json.
Si riempiono solo i campi vuoti: quello che arriva da mymovies o dalla sala resta com'è.

Uso dai programmi: arricchisci(dati_cinema, log, scarica)   — scarica(url) -> testo (quella di cinema_auto.py)
Prova: scripts/prova_film_wikidata.py (senza rete, con risposte finte).
"""
import datetime, json, os, re, time, urllib.parse

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(RADICE, "dati", "film_wikidata.json")
MAX_NUOVI = 60          # film nuovi letti a ogni giro (3 richieste ciascuno, con una pausa): gli altri al giro dopo
RIPROVA_GIORNI = 7      # un film senza dati su Wikidata si riprova dopo 7 giorni (le voci nuove si completano col tempo)

# generi di Wikidata → le parole che usa già la guida (quelle di mymovies, con i loro colori)
GENERI = [
    (r"dramm", "Drammatico"), (r"commedi|comic", "Commedia"), (r"animazion|animat", "Animazione"),
    (r"fantascienz", "Fantascienza"), (r"fantasy", "Fantasy"), (r"fantastic", "Fantastico"), (r"horror|orrore", "Horror"),
    (r"thriller", "Thriller"), (r"giall|mystery", "Giallo"), (r"poliziesc|crimin|noir|gangster", "Poliziesco"),
    (r"azione", "Azione"), (r"avventur", "Avventura"), (r"biografic", "Biografico"), (r"storic|guerra|bellic", "Storico"),
    (r"sentimental|romantic", "Romantico"), (r"musical|musicale|concerto", "Musicale"), (r"documentar", "Documentario"),
    (r"ragazzi|famiglia|bambini", "Ragazzi"), (r"western", "Western"), (r"sportiv", "Sportivo"),
]


def genere_guida(etichetta):
    t = (etichetta or "").lower()
    for p, g in GENERI:
        if re.search(p, t):
            return g
    return ""


def _json(scarica, url):
    return json.loads(scarica(url))


def qid_da_wiki(scarica, url_wiki):
    """Q-id di Wikidata della voce di it.wikipedia (o "")."""
    m = re.match(r"^https://it\.wikipedia\.org/wiki/(.+)$", url_wiki or "")
    if not m:
        return ""
    titolo = urllib.parse.unquote(m.group(1)).replace("_", " ")
    q = urllib.parse.urlencode({"action": "query", "prop": "pageprops", "ppprop": "wikibase_item", "redirects": 1,
                                "format": "json", "titles": titolo})
    d = _json(scarica, "https://it.wikipedia.org/w/api.php?" + q)
    for p in d.get("query", {}).get("pages", {}).values():
        return p.get("pageprops", {}).get("wikibase_item", "")
    return ""


def _valori(claims, prop):
    out = []
    for c in claims.get(prop, []):
        if c.get("rank") == "deprecated":
            continue
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            out.append(v)
    return out


def leggi_qid(scarica, qid):
    """Dati del film dall'entità Wikidata: {regia, genere, paese, anno, durata, interpreti} (campi vuoti se mancano)."""
    q = urllib.parse.urlencode({"action": "wbgetentities", "ids": qid, "props": "claims", "format": "json"})
    e = _json(scarica, "https://www.wikidata.org/w/api.php?" + q).get("entities", {}).get(qid, {})
    cl = e.get("claims", {})
    regia = [v["id"] for v in _valori(cl, "P57") if isinstance(v, dict) and "id" in v][:2]
    generi = [v["id"] for v in _valori(cl, "P136") if isinstance(v, dict) and "id" in v][:6]
    paesi = [v["id"] for v in _valori(cl, "P495") if isinstance(v, dict) and "id" in v][:2]
    attori = [v["id"] for v in _valori(cl, "P161") if isinstance(v, dict) and "id" in v][:3]
    anni = sorted(int(m.group(1)) for v in _valori(cl, "P577") if isinstance(v, dict)
                  for m in [re.match(r"^\+(\d{4})-", v.get("time", ""))] if m)
    durata = None
    for v in _valori(cl, "P2047"):
        try:
            n = float(v.get("amount", "0"))
        except (TypeError, ValueError):
            continue
        u = v.get("unit", "")
        if u.endswith("/Q7727"): durata = int(round(n))          # minuti
        elif u.endswith("/Q25235"): durata = int(round(n * 60))   # ore
        elif u.endswith("/Q11574"): durata = int(round(n / 60))   # secondi
        if durata: break
    ids = regia + generi + paesi + attori
    nomi = etichette(scarica, ids) if ids else {}
    gen = []
    for g in generi:
        x = genere_guida(nomi.get(g, ""))
        if x and x not in gen:
            gen.append(x)
    att = [nomi[a] for a in attori if nomi.get(a)]
    return {"regia": " e ".join(nomi[r] for r in regia if nomi.get(r)),
            "genere": ", ".join(gen[:3]),
            "paese": ", ".join(nomi[p] for p in paesi if nomi.get(p)),
            "anno": anni[0] if anni else None,
            "durata": durata if durata and 20 <= durata <= 400 else None,
            "interpreti": (", ".join(att[:-1]) + " e " + att[-1]) if len(att) > 1 else "".join(att)}


def etichette(scarica, ids):
    """Nomi in italiano (se manca, in inglese) delle entità."""
    out = {}
    for i in range(0, len(ids), 50):
        q = urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]), "props": "labels",
                                    "languages": "it|en", "format": "json"})
        for k, e in _json(scarica, "https://www.wikidata.org/w/api.php?" + q).get("entities", {}).items():
            l = e.get("labels", {})
            out[k] = (l.get("it") or l.get("en") or {}).get("value", "")
    return out


def _paese_breve(p):
    return {"Stati Uniti d'America": "Stati Uniti", "Regno Unito di Gran Bretagna e Irlanda del Nord": "Regno Unito"}.get(p, p)


def arricchisci(d, log, scarica, attesa=0.5):
    """Riempie i campi vuoti dei film che hanno la voce di it.wikipedia ma non genere o regia. Torna quanti film ha completato."""
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    oggi = datetime.date.today().isoformat()
    nuovi = completati = 0
    for s in d.get("sale", []):
        for f in s.get("film", []):
            u = f.get("scheda", "")
            if not u.startswith("https://it.wikipedia.org/wiki/") or (f.get("genere") and f.get("regia") and f.get("interpreti")):   # 8/12/2026 (Stefano: «guarda che ci siano gli autori e gli interpreti»): anche gli interpreti
                continue
            c = cache.get(u)
            vecchio = c is not None and not c.get("regia") and not c.get("genere") and \
                (datetime.date.fromisoformat(c.get("visto", oggi)) + datetime.timedelta(days=RIPROVA_GIORNI)).isoformat() <= oggi
            if c is None or vecchio:
                if nuovi >= MAX_NUOVI:
                    continue
                nuovi += 1
                try:
                    qid = qid_da_wiki(scarica, u)
                    c = dict(leggi_qid(scarica, qid), qid=qid) if qid else {"qid": ""}
                except Exception as e:
                    log.append(f"wikidata {u}: {e}")
                    continue
                c["visto"] = oggi
                c["paese"] = ", ".join(_paese_breve(p.strip()) for p in (c.get("paese") or "").split(",") if p.strip())
                cache[u] = c
                if attesa: time.sleep(attesa)
            prima = bool(f.get("genere") or f.get("regia"))
            for k in ("genere", "regia", "interpreti", "paese", "durata", "anno"):
                if c.get(k) and not f.get(k):
                    f[k] = c[k]
            if not prima and (f.get("genere") or f.get("regia")):
                completati += 1
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    log.append(f"wikidata: {completati} film completati, {nuovi} letti oggi")
    return completati
