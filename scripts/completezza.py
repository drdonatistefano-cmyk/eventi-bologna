"""Completezza di ogni provincia accesa (8/12/2026, Stefano: «non deve accadere che una provincia esca incompleta»).

Una provincia è completa solo se TUTTE le sezioni hanno contenuto:
  - spettacoli, mostre, cinema, club: nessuna sezione vuota. NESSUN numero minimo (9/12/2026, Stefano: «chi l'ha detto
    che ne servono almeno 150? Cerca quelli che ci sono»): la completezza si misura sulle fonti, non sul conteggio.
  - sale principali (dati/sale_principali.json): ogni sala elencata ha una fonte sorvegliata in dati/fonti.json
  - mappa (9/12/2026, Stefano: «quando aggiungiamo una provincia non accada più»): almeno il 97% delle schede ha il punto
    sulla carta e almeno l'85% quello del luogo vero (prova_mappe_punti.py)
Uso:
  python3 scripts/completezza.py            controlla le province accese, esce con 1 se una è incompleta
  python3 scripts/completezza.py --tutte    controlla anche quelle spente (prima di accenderle)
  python3 scripts/completezza.py rm vr      solo queste
Il controllo è obbligatorio prima di ogni «pubblica» che accende una provincia (PROCEDURA, CONTROLLI OBBLIGATORI).
"""
import json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as C

MINIMO = 1   # solo «non vuota»: niente soglie inventate (Stefano 9/12/2026 19:06)


def leggi(path, chiave):
    try:
        t = open(path, encoding="utf-8").read()
        d = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";").replace("<\\/", "</"))
    except Exception:
        return []
    v = d.get(chiave, []) if isinstance(d, dict) else d
    return v if isinstance(v, list) else []


def taglia(s):
    return ""


def sale_principali():
    p = os.path.join(R, "dati", "sale_principali.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def fonti_sorvegliate():
    """Testo di dati/fonti.json (sentinella) e dati/locali_sito.json (programmi letti): una sala vale se compare in uno dei due."""
    t = ""
    for nome in ("fonti.json", "locali_sito.json"):
        try:
            t += json.dumps(json.load(open(os.path.join(R, "dati", nome), encoding="utf-8")), ensure_ascii=False).lower()
        except Exception:
            pass
    return t


# 8/12/2026: come fa il sito (index.html, isClub): le serate lette fra gli spettacoli (Xceed, Tacco «nightlife») vanno nei Clubs
BALLO = re.compile(r"\bdj\b|dj ?set|djset|consoll|techno|tekno|\bhouse\b|clubbing|\brave\b|\bb2b\b|drum ?(and|&|n) ?bass|\bdnb\b|dubstep|trance|\bedm\b|after ?party|discotec|reggaeton|baile|amapiano", re.I)


SPET_T = re.compile(r"musical|orchestra|\bcoro\b|choir|gospel|liric[oa]|cabaret|\bspettacolo\b|commedia|balletto|recital", re.I)


def e_club(e):
    if re.match(r"^(Teatro|Classica|Jazz)$", e.get("genere") or "") or re.match(
            r"^(Comicità|Comico|Opera|Musical|Danza|Prosa|Family|Dialettale|Concerto jazz)$", e.get("tipo") or ""):
        return False
    if e.get("genere") == "Serate e club":   # come isClub della pagina (8/12/2026): musical, orchestre, cori… restano spettacoli
        a = e.get("artista") or ""
        return not (SPET_T.search(a) and not BALLO.search(a) and not re.search(r"(?i)capodann|party|dancing|discotec|balera", a + " " + (e.get("luogo") or "")))
    return bool(BALLO.search(f"{e.get('artista','')} {e.get('descrizione','')} {e.get('tipo','')}"))


def controlla(s, cart, sp=None, fonti=None):
    """Elenco dei problemi della provincia s (vuoto = completa)."""
    b = os.path.join(R, cart) if cart else R
    oggi = __import__("datetime").date.today().isoformat()
    tutti = [e for e in leggi(os.path.join(b, "eventi.js"), "eventi") if (e.get("fino") or e.get("data") or "9999") >= oggi]
    ev = [e for e in tutti if not e_club(e)]
    mo = [m for m in leggi(os.path.join(b, "mostre.js"), "mostre") if (m.get("fine") or "9999") >= oggi]
    ci = [x for x in leggi(os.path.join(b, "cinema.js"), "sale") if x.get("film") or x.get("spettacoli") or x.get("orari")]
    se = [x for x in leggi(os.path.join(b, "serate.js"), "serate") if (x.get("fino") or x.get("data") or "9999") >= oggi] + [e for e in tutti if e_club(e)]
    t = taglia(s); out = []
    if len(ev) < MINIMO: out.append("spettacoli: sezione vuota")
    if len(mo) < MINIMO: out.append("mostre: sezione vuota")
    if len(ci) < MINIMO: out.append("cinema: nessuna sala con film")
    if len(se) < MINIMO: out.append("club: nessuna serata")
    sp = sale_principali() if sp is None else sp
    fonti = fonti_sorvegliate() if fonti is None else fonti
    for sala in sp.get(s, []):
        if sala.lower() not in fonti:
            out.append(f"sala principale senza fonte sorvegliata: {sala}")
    from prova_mappe_punti import problemi_mappa
    out += problemi_mappa(s)
    return out


def attive():
    try:
        a = json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))
        return set(a.get("attive", a) if isinstance(a, dict) else a)
    except Exception:
        return set(C.TUTTE)


def deroghe():
    """10/12/2026 19:40 (Stefano: «in via eccezionale, pubblica tutte e 8, le voglio tutte»): province accese anche se
    incomplete, scritte in dati/citta_attive.json sotto "deroghe" (sigla -> motivo). Restano segnalate, ma come avviso."""
    try:
        a = json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))
        return dict(a.get("deroghe", {})) if isinstance(a, dict) else {}
    except Exception:
        return {}


def main(argv):
    scelte = [x for x in argv if not x.startswith("--")]
    acc = attive()
    sp, fonti = sale_principali(), fonti_sorvegliate(); male = 0; der = deroghe()
    for s, (nome, cart) in C.TUTTE.items():
        if scelte and s not in scelte: continue
        if not scelte and "--tutte" not in argv and s not in acc: continue
        p = controlla(s, cart, sp, fonti)
        stato = "accesa" if s in acc else "spenta"
        if p and s in acc and s in der:
            print(f"DEROGA {nome} ({stato}, {der[s]}): " + "; ".join(p))
        elif p:
            male += 1
            print(f"INCOMPLETA {nome} ({stato}): " + "; ".join(p))
        else:
            print(f"ok {nome} ({stato})")
    print(f"\ncompletezza: {male} province incomplete")
    return 1 if male else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
