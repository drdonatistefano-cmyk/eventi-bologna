"""Prova (9/12/2026, Stefano: «le mappe di events non funzionano, dalla scheda cinema di Roma non esce nulla, idem mostre;
fai una verifica puntuale di tutti i link delle mappe»). Per ogni provincia e ogni sezione conta le schede il cui bottone
«Mappa» trova il punto in dati/coordinate_luoghi.json con le stesse regole della pagina (puntoDi in scorri/index.html:
«luogo|comune», «luogo|capoluogo», poi lo stesso nome senza «Cinema» e senza il numero della sala nello stesso comune).
Fallisce se in una provincia accesa (dati/citta_attive.json) meno del 97% delle schede ha il punto o meno dell'85% ha il
punto del luogo vero (non il centro del comune); lo stesso controllo è in completezza.py (anche prima di accendere); con --elenco scrive i luoghi senza punto.
Controlla anche che il programma delle coordinate abbia il tempo massimo e scriva dopo ogni città (il giro dell'8/12 era
stato fermato da GitHub prima di scrivere e otto province erano rimaste senza punti)."""
import json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as C  # noqa: E402
from coordinate_luoghi import leggi_js  # noqa: E402

SOGLIA = 0.97
SEZ = {"eventi.js": "Spettacoli", "eventi-presto.js": "Spettacoli", "eventi-resto.js": "Spettacoli", "incontri.js": "Incontri",
       "visite.js": "Visite guidate", "mostre.js": "Mostre", "cinema.js": "Cinema", "sport.js": "Sport", "serate.js": "Clubs"}


def piano(t):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFD", str(t or "").lower()).encode("ascii", "ignore").decode()).strip()


def senza_sala(t):
    t = re.sub(r"^(cinema|cine|multisala|cineteatro)\s+", "", piano(t))
    return re.sub(r"\s*[-–·,]?\s*(sala|screen)?\s*\d+\s*$", "", t).strip()


SOGLIA_PRECISI = 0.85   # schede col punto del luogo vero (non il centro del comune)


def luogo_e_comune(luogo, e):
    """Vero se il luogo della scheda è il comune stesso (visita «a Stresa»): lì il centro del comune è il punto giusto."""
    return bool(e.get("comune")) and piano(luogo) == piano(e["comune"])


def conta(sigle=None):
    """{capoluogo: {sezione: [schede, senza punto, {luoghi senza punto}, al centro del comune]}}"""
    coord = json.load(open(os.path.join(R, "dati", "coordinate_luoghi.json"), encoding="utf-8"))
    per_nome = {}
    for k, v in coord.items():
        a, b = k.split("|", 1)
        per_nome.setdefault(senza_sala(a), {})[piano(b)] = v
    out = {}
    for _k, cfg in C.TUTTE.items():
        if sigle and _k not in sigle:
            continue
        capo, cart = cfg[0], (cfg[1] or ".")
        for f, s in SEZ.items():
            d = leggi_js(os.path.join(R, cart, f))
            if d is None:
                continue
            righe = d if isinstance(d, list) else [x for kk in ("eventi", "incontri", "visite", "mostre", "serate", "sale")
                                                    for x in (d.get(kk) or []) if isinstance(x, dict)]
            for e in righe:
                luogo = (e.get("luogo") or e.get("sede") or (e.get("nome") if f == "cinema.js" else "") or "").strip()
                if not luogo:
                    continue
                com = (e.get("citta") or capo).strip()
                p = coord.get(f"{luogo}|{com}") or coord.get(f"{luogo}|{capo}") or per_nome.get(senza_sala(luogo), {}).get(piano(com))
                v = out.setdefault(capo, {}).setdefault(s, [0, 0, set(), 0])
                v[0] += 1
                # 12/12/2026: una visita «a Stresa» (GetYourGuide, Tiqets) ha come luogo il comune stesso: il centro del
                # comune è il suo punto giusto, non un punto impreciso
                if p and len(p) > 2 and p[2] == "comune" and not luogo_e_comune(luogo, e):
                    v[3] += 1
                if not p:
                    v[1] += 1
                    v[2].add(f"{luogo}|{com}")
    return out


def problemi_mappa(sigla):
    """Per completezza.py: i problemi della mappa di una provincia (vuoto = ogni bottone Mappa porta al suo punto)."""
    out = []
    for capo, sez in conta({sigla}).items():
        n = sum(v[0] for v in sez.values())
        m = sum(v[1] for v in sez.values())
        c = sum(v[3] for v in sez.values())
        if n and (n - m) / n < SOGLIA:
            out.append(f"mappa: {m} schede su {n} senza punto (" + ", ".join(f"{k} {v[1]}" for k, v in sorted(sez.items()) if v[1]) + ")")
        elif n and (n - m - c) / n < SOGLIA_PRECISI:
            out.append(f"mappa: {c} schede su {n} col punto al centro del comune invece che sul luogo")
    return out


def main():
    D = []
    s = open(os.path.join(R, "scripts", "coordinate_luoghi.py"), encoding="utf-8").read()
    if "COORD_MINUTI" not in s or "def rete()" not in s:
        D.append("il programma delle coordinate non ha il tempo massimo")
    ind = open(os.path.join(R, "scripts", "indirizzi_luoghi.py"), encoding="utf-8").read()
    if 'nwr["tourism"~"^(museum|gallery)$"]' not in ind:
        D.append("la lettura di OpenStreetMap non prende musei e gallerie (le mostre finiscono al centro del comune)")
    if "( Capitale)?$" not in ind:
        D.append("la lettura di OpenStreetMap non riconosce le province col nome lungo (Roma Capitale)")
    from coordinate_luoghi import stesso_comune
    if not stesso_comune("Reggio Emilia", "Reggio nell'Emilia"):
        D.append("«Reggio Emilia» (OpenStreetMap) e «Reggio nell'Emilia» (dati) non sono riconosciuti come lo stesso comune")
    if stesso_comune("Trezzano sul Naviglio", "Milano"):
        D.append("Trezzano sul Naviglio confuso con Milano")
    if "def wikidata(" not in s or "def overpass_nome(" not in s:
        D.append("mancano le strade in più per i luoghi senza punto (Wikidata, nome dentro il comune in OpenStreetMap)")
    if "si scrive dopo ogni città" not in s:
        D.append("il programma delle coordinate scrive solo alla fine")
    accese = {C.TUTTE[k][0] for k in C.attive(R) if k in C.TUTTE}
    try:   # 10/12/2026 19:40 (Stefano: «pubblica tutte e 8»): le province accese in deroga sono segnalate ma non fanno fallire la prova
        import completezza as _K
        in_deroga = {C.TUTTE[k][0] for k in _K.deroghe() if k in C.TUTTE}
    except Exception:
        in_deroga = set()
    for nome in sorted(accese & in_deroga):
        print("in deroga (avviso):", nome)
    accese -= in_deroga
    for capo, sez in sorted(conta().items()):
        n = sum(v[0] for v in sez.values())
        m = sum(v[1] for v in sez.values())
        if n and (n - m) / n < SOGLIA and capo in accese:
            D.append(f"{capo}: {m} schede su {n} senza punto sulla mappa (" +
                     ", ".join(f"{k} {v[1]}" for k, v in sorted(sez.items()) if v[1]) + ")")
        c = sum(v[3] for v in sez.values())
        if n and (n - m) / n >= SOGLIA and (n - m - c) / n < SOGLIA_PRECISI and capo in accese:
            D.append(f"{capo}: {c} schede su {n} col punto al centro del comune invece che sul luogo")
        if "--elenco" in sys.argv:
            for k, v in sorted(sez.items()):
                for x in sorted(v[2]):
                    print(f"  {capo} · {k}: {x}")
    if not luogo_e_comune("Stresa", {"comune": "Stresa"}) or luogo_e_comune("Teatro Chiabrera", {"comune": "Savona"}) \
            or luogo_e_comune("Savona", {}):
        D.append("luogo_e_comune: una visita «a Stresa» va al centro del comune, un teatro no")
    for x in D:
        print("FALLITA", x)
    print("prova_mappe_punti:", "riuscita" if not D else f"{len(D)} problemi")
    sys.exit(1 if D else 0)


if __name__ == "__main__":
    main()
