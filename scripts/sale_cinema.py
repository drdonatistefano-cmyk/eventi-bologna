"""Una sala del cinema = una scheda, con indirizzo (21/12/2026, Stefano: «a Bologna mancano le sale Pop Up (Jolly,
Arlecchino, Medica, Astra e le altre) con la loro programmazione. Trova perché sfuggono, sistemalo alla radice e controlla
con Orchestra tutti i cinema e le sale di tutte le province»).

Perché sfuggivano: la stessa sala entrava più volte da fonti diverse (MoviePlayer col nome e un numero vecchio, MyMovies dal
censimento, CineMap) perché la scoperta del lunedì su MoviePlayer non guardava se la sala c'era già. Così «Pop Up Cinema
Bristol» e «Cinema Bristol» erano due schede con metà dei film ciascuna, e una scheda senza indirizzo non ha il punto sulla
mappa. In tutta Italia: 2.301 schede, 1.044 senza indirizzo, circa 600 coppie doppie.

Qui:
  - stessa_sala(a, b): stesso comune e stesso nome (regole di censimento_luoghi.stesso_nome), e indirizzi che non si
    contraddicono (via diversa = sale diverse);
  - stessa_programmazione(a, b) (27/12/2026, Stefano: «come fai ad avere il cinema Arcobaleno a Bologna?»): MoviePlayer chiama
    ancora «Arcobaleno», chiuso nel 2007, la sala che dal 2023 è il Modernissimo. Due schede dello stesso comune con gli stessi
    film alle stesse ore sono la stessa sala, se l'indirizzo non dice il contrario;
  - unisci_doppioni(sale): una scheda per sala; tiene quella con più dati (CineMap, indirizzo, scheda fatta a mano), prende
    dalle altre indirizzo, sito, CineMap, MyMovies e la pagina di MoviePlayer, unisce i film e gli orari; i nomi delle altre
    restano in «altri_nomi», le loro pagine in «fonti_altre». Gira all'inizio di ogni giro del cinema (cinema_auto.py).
  - indirizzi_dal_censimento(sale, luoghi): l'indirizzo che MyMovies o OpenStreetMap danno per la stessa sala nel
    censimento dei luoghi (dati/censimento_luoghi/<sigla>.json); il punto poi lo trova il giro delle coordinate.
Prova: scripts/prova_sale_cinema.py.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from censimento_luoghi import chiave, stesso_nome  # noqa: E402

CAMPI = ("indirizzo", "sito", "cinemap", "mymovies")


def via_civico(ind):
    """«Via Lame 57, Bologna» / «Via Lame, 59/A - Bologna» → ("lame", "57" / "59"); None se non c'è una via"""
    m = re.search(r"\b(?:via|viale|v\.le|piazza|p\.za|piazzale|corso|largo|vicolo|strada|borgo|contrada|lungomare|galleria)\s+"
                  r"([^,\d-]+)[\s,]*(\d+)?", (ind or "").lower())
    if not m or not chiave(m.group(1)): return None
    return (chiave(m.group(1)), m.group(2) or "")


# parole che non distinguono una sala da un'altra: tipi di sala, catene e circuiti (prima prova del 21/12: «The Space Cinema»
# univa le due The Space di Torino, «Cineteatro» univa Baretti e Monterosa, «Anteo» l'Ariosto e CityLife)
GENERICHE = set("""cinema cinemas cine cineteatro cinematografo cinematografico teatro sala sale multisala multisale multiplex
multicinema multiscreen cityplex plex arena nuovo comunale the space uci ugc cite luxe screen notorious anteo spaziocinema
cineteca circuito autore essai film center movie planet giometti cinelandia cineland madison palazzo persol arthouse university
friendly cinecafe parrocchiale san santa santo della delle del dei degli di da la il lo le gli and al alla mnc maximo shopping
centro studio d""".split())


def distintive(nome, citta=""):
    via = set(chiave(citta).split())
    return {w for w in chiave(nome).split() if len(w) >= 3 and w not in GENERICHE and w not in via and not w.isdigit()}


def _nomi_uguali(x, y, citta, stessa_via):
    # l'arena estiva sta spesso altrove («Arena Verdi» e «Teatro Verdi» a Forlì-Cesena): si unisce solo allo stesso indirizzo
    if ("arena" in chiave(x).split()) != ("arena" in chiave(y).split()) and not stessa_via: return False
    a, b = distintive(x, citta), distintive(y, citta)
    if not a or not b:   # «UCI Cinemas», «The Space Cinema»: solo se stanno allo stesso indirizzo
        return stessa_via
    if a == b: return True
    piccolo, grande = (a, b) if len(a) < len(b) else (b, a)
    # «Lumière» = «Le Petit Lumière» (una parola in più); «Vittoria» ≠ «Villa Vittoria Posillipo» (Napoli: due cinema),
    # salvo stesso indirizzo
    return piccolo <= grande and any(len(w) >= 5 for w in piccolo) and (len(grande - piccolo) <= 1 or stessa_via)


def stessa_sala(a, b):
    if chiave(a.get("citta")) != chiave(b.get("citta")): return False
    va, vb = via_civico(a.get("indirizzo")), via_civico(b.get("indirizzo"))
    # due vie diverse: due sale («Via Pirandello» = «Via Luigi Pirandello»: conta l'ultima parola del nome della via)
    if va and vb and va[0].split()[-1] != vb[0].split()[-1]: return False
    stessa_via = bool(va and vb and va[0].split()[-1] == vb[0].split()[-1] and (va[1] == vb[1] or not va[1] or not vb[1]))
    return any(_nomi_uguali(x, y, a.get("citta", ""), stessa_via) for x in [a["nome"]] + a.get("altri_nomi", [])
               for y in [b["nome"]] + b.get("altri_nomi", []))


# sale che hanno cambiato nome e che una fonte chiama ancora come prima: {comune: {nome vecchio: nome di oggi}}
def _note():
    """dati/sale_note.json: sale guardate una per una (nomi vecchi o doppi, indirizzi che nessuna fonte dà)."""
    import json as _j, os as _o
    try: return _j.load(open(_o.path.join(_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__))), "dati", "sale_note.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}   # muto: senza il file valgono solo le regole generali


NOTE = _note()
NOMI_VECCHI = {chiave(c): {k.lower(): v for k, v in t.items()} for c, t in NOTE.get("uguali", {}).items()}


def indirizzi_a_mano(sale):
    """L'indirizzo delle sale che nessuna fonte dà (dati/sale_note.json). Restituisce i nomi completati."""
    fatti = []
    for s in sale:
        v = NOTE.get("indirizzi", {}).get(s.get("citta"), {}).get(s["nome"])
        if v and s.get("indirizzo") != f"{v}, {s['citta']}": s["indirizzo"] = f"{v}, {s['citta']}"; fatti.append(s["nome"])   # vince su quello della fonte
    return fatti


def _proiezioni(s):
    return {(chiave(f["titolo"]), g, _ora(o)) for f in s.get("film") or [] for g, oo in (f.get("giorni") or {}).items() for o in oo}


def stessa_programmazione(a, b):
    """Stesso comune e stesse proiezioni (almeno 7 su 10, nei giorni che hanno tutte e due) = stessa sala, se gli indirizzi
    non si contraddicono. I circuiti che danno gli stessi film alle stesse ore in due vie diverse restano due sale."""
    if chiave(a.get("citta")) != chiave(b.get("citta")): return False
    va, vb = via_civico(a.get("indirizzo")), via_civico(b.get("indirizzo"))
    qui = bool(va and vb and va[0].split()[-1] == vb[0].split()[-1])
    civico = qui and bool(va[1]) and va[1] == vb[1]
    pa, pb = _proiezioni(a), _proiezioni(b)
    if civico and distintive(a["nome"], a.get("citta", "")) & distintive(b["nome"], b.get("citta", "")): return True
    giorni = {x[1] for x in pa} & {x[1] for x in pb}
    pa, pb = {x for x in pa if x[1] in giorni}, {x for x in pb if x[1] in giorni}
    m = min(len(pa), len(pb))
    if m < 2 or len(pa & pb) < .7 * m: return False
    if qui: return True
    n = [set(chiave(x["nome"]).split()) - {"cinema", "cinemas", "teatro"} - set(chiave(x.get("citta")).split()) for x in (a, b)]
    if va and vb:   # due vie scritte in modo diverso: solo se anche i nomi coincidono («UCI Cinemas» e «UCI Cinemas Villesse»)
        return m >= 6 and bool(n[0] and n[1]) and (n[0] <= n[1] or n[1] <= n[0])
    return m >= 6 or (m >= 3 and any(len(w) >= 4 for w in n[0] & n[1]))


def _nome_vecchio(a, b):
    v = NOMI_VECCHI.get(chiave(a.get("citta")), {})
    return chiave(a.get("citta")) == chiave(b.get("citta")) and (v.get(a["nome"].lower()) == b["nome"] or v.get(b["nome"].lower()) == a["nome"])


def comune_sbagliato(a, b):
    """2/1/2027: MoviePlayer mette la Multisala Roma di Andria anche nella pagina di Barletta. Comuni diversi, ma stessa via,
    una parola del nome in comune e le stesse proiezioni (almeno 6, 7 su 10 nei giorni di tutte e due) = la stessa sala."""
    if chiave(a.get("citta")) == chiave(b.get("citta")): return False
    va, vb = via_civico(a.get("indirizzo")), via_civico(b.get("indirizzo"))
    if not (va and vb and va[0] == vb[0] and (va[1] == vb[1] or not va[1] or not vb[1])): return False
    if not distintive(a["nome"]) & distintive(b["nome"]): return False
    pa, pb = _proiezioni(a), _proiezioni(b)
    giorni = {x[1] for x in pa} & {x[1] for x in pb}
    pa, pb = {x for x in pa if x[1] in giorni}, {x for x in pb if x[1] in giorni}
    m = min(len(pa), len(pb))
    return m >= 6 and len(pa & pb) >= .7 * m


def stessa(a, b):
    return stessa_sala(a, b) or _nome_vecchio(a, b) or stessa_programmazione(a, b) or comune_sbagliato(a, b)


def _punti(s, cineteca=()):
    return (5 if s["nome"] in cineteca else 0) + (3 if s.get("cinemap") else 0) + (2 if s.get("indirizzo") else 0) + \
        (9 if s["nome"] in NOMI_VECCHI.get(chiave(s.get("citta")), {}).values() else 0) + \
        (2 if not s.get("auto") else 0) + (1 if s.get("mymovies") else 0) + min(len(s.get("film") or []), 5) / 10


def _ora(h):
    m = re.match(r"(\d{1,2})[:.](\d{2})", h or "")
    return (int(m.group(1)), int(m.group(2))) if m else (99, 0)


def _unisci_film(dst, src):
    per = {chiave(f["titolo"]): f for f in dst}
    for f in src:
        g = per.get(chiave(f["titolo"]))
        if not g:
            dst.append(f); per[chiave(f["titolo"])] = f; continue
        for k, v in f.items():
            if k not in ("orari", "giorni") and v and not g.get(k): g[k] = v
        g["orari"] = sorted(set(g.get("orari") or []) | set(f.get("orari") or []), key=_ora)
        gg = g.setdefault("giorni", {})
        for d, o in (f.get("giorni") or {}).items():
            gg[d] = sorted(set(gg.get(d, [])) | set(o), key=_ora)


def unisci_doppioni(sale, cineteca=()):
    """Unisce sul posto le schede della stessa sala. Restituisce [(nome tenuto, [nomi uniti])]."""
    fatti, i = [], 0
    while i < len(sale):
        a = sale[i]
        gruppo = [j for j in range(i + 1, len(sale)) if stessa(a, sale[j]) and not (a["nome"] in cineteca and sale[j]["nome"] in cineteca)]
        if not gruppo:
            i += 1; continue
        tutte = [a] + [sale[j] for j in gruppo]
        p = max(tutte, key=lambda s: _punti(s, cineteca))
        altri = [s for s in tutte if s is not p]
        for s in altri:
            for k in CAMPI:
                if s.get(k) and not p.get(k): p[k] = s[k]
            if "movieplayer.it" in (s.get("fonte") or "") and "movieplayer.it" not in (p.get("fonte") or "") and p["nome"] not in cineteca:
                p.setdefault("fonti_altre", []).append(p.get("fonte")); p["fonte"] = s["fonte"]
            elif s.get("fonte") and s["fonte"] != p.get("fonte"):
                p.setdefault("fonti_altre", []).append(s["fonte"])
            for n in [s["nome"]] + s.get("altri_nomi", []):
                if chiave(n) != chiave(p["nome"]) and n not in p.get("altri_nomi", []): p.setdefault("altri_nomi", []).append(n)
            _unisci_film(p.setdefault("film", []), s.get("film") or [])
            if not s.get("auto"): p.pop("auto", None)   # una scheda fatta a mano resta fatta a mano
        p["fonti_altre"] = sorted(set(x for x in p.get("fonti_altre", []) if x and x != p.get("fonte")))
        if not p["fonti_altre"]: p.pop("fonti_altre")
        fatti.append((p["nome"], [s["nome"] for s in altri]))
        tolte = {id(s) for s in altri}
        sale[:] = [s for s in sale if id(s) not in tolte]
        i = 0   # si ricomincia: la scheda tenuta, coi nomi nuovi, può somigliare a un'altra (la lista si accorcia sempre)
    return fatti


def indirizzo_pulito(ind, comune):
    """«Via Lame, 59/A - Bologna (Bologna)» → «Via Lame 59/A, Bologna»"""
    ind = re.sub(r"\s*Sito\b.*$", "", ind or "").strip(" .")
    m = re.match(r"(.+?)\s+-\s+([^-()]+?)(?:\s*\([^)]*\))?$", ind)
    via, dove = (m.group(1), m.group(2)) if m else (ind, comune)
    via = re.sub(r"\s*,\s*(\d)", r" \1", via).strip(" ,")
    return f"{via}, {dove.strip()}" if via else ""


def indirizzi_dal_censimento(sale, luoghi):
    """indirizzo (MyMovies, OpenStreetMap) della stessa sala nel censimento, per le schede che non ce l'hanno.
    Restituisce i nomi completati."""
    fatti = []
    cin = [l for l in luoghi if l.get("cat") == "cinema" and l.get("indirizzo")]
    for s in sale:
        if s.get("indirizzo"): continue
        for l in cin:
            if chiave(l.get("comune")) == chiave(s.get("citta")) and any(stesso_nome(n, l["nome"], s.get("citta", ""))
                                                                       for n in [s["nome"]] + s.get("altri_nomi", [])):
                v = indirizzo_pulito(l["indirizzo"], s.get("citta", ""))
                if v:
                    s["indirizzo"] = v; fatti.append(s["nome"]); break
    return fatti


# la località che MyMovies scrive → il comune (frazioni e nomi corti; 21/12/2026, controllati sulla mappa)
COMUNI_GIUSTI = {"Venaria": "Venaria Reale", "Darfo": "Darfo Boario Terme", "Lonato": "Lonato del Garda",
                 "Isola del Liri e Superiore": "Isola del Liri", "Torreano di Martignacco": "Martignacco",
                 "Praticello di Gattatico": "Gattatico", "Francavilla Sul Sinni": "Francavilla in Sinni",
                 "Castelletto Ticino": "Castelletto sopra Ticino", "Silvi Marina": "Silvi"}


def completa_citta(sale):
    """21/12/2026: 18 schede arrivate dal censimento senza comune e con l'indirizzo grezzo di MyMovies («Via Tassoni, 4 -
    Reggio Emilia»): il comune si prende dall'indirizzo e l'indirizzo si scrive pulito. Restituisce i nomi completati."""
    fatti = []
    for s in sale:
        if s.get("citta"): continue
        ind = re.sub(r"\s*(?:Sito ufficiale|Facebook).*$", "", s.get("indirizzo") or "").strip(" .")
        m = re.search(r"\s-\s([^-()]+?)(?:\s*\(([^)]*)\))?\s*$", ind)
        if not m: continue
        comune = m.group(1).strip()
        if comune.lower().startswith(("contrada", "frazione", "loc")) and m.group(2): comune = m.group(2).strip()
        s["citta"] = COMUNI_GIUSTI.get(comune, comune)
        s["indirizzo"] = indirizzo_pulito(ind, comune)
        fatti.append(f"{s['nome']} ({comune})")
    return fatti


def indirizzi_dal_punto(sale, punti, scarica, massimo=40, pausa=1.1):
    """21/12/2026: le schede senza indirizzo ma col punto sulla mappa (307 in Italia): l'indirizzo dal punto, con
    OpenStreetMap (Nominatim, una domanda al secondo come chiede la sua regola d'uso). `punti`: {"nome|città" in minuscolo:
    [lat, lon, …]}. Restituisce i nomi completati."""
    import json as _j, time as _t
    fatti = []
    for s in sale:
        if s.get("indirizzo") or len(fatti) >= massimo: continue
        p = punti.get(f"{s['nome']}|{s.get('citta', '')}".lower())
        if not p: continue
        try:
            _t.sleep(pausa)
            r = _j.loads(scarica(f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&accept-language=it"
                                 f"&lat={p[0]}&lon={p[1]}"))
        except Exception:
            continue
        a = r.get("address") or {}
        via = a.get("road") or a.get("pedestrian") or a.get("square")
        if not via: continue
        s["indirizzo"] = f"{via}{' ' + a['house_number'] if a.get('house_number') else ''}, {s.get('citta') or a.get('town') or a.get('city') or a.get('village') or ''}".strip(", ")
        fatti.append(s["nome"])
    return fatti

