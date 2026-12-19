#!/usr/bin/env python3
"""Controllo delle sezioni di tutte le città (8/12/2026 21:23, Stefano: «guarda che i criteri di suddivisione siano
perfettamente adeguati… cerca errori a tutti i costi»).

Legge i file di dati di ogni città accesa (eventi = Spettacoli, serate = Clubs, incontri, mostre, visite, sport) e cerca:
  - schede finite nella sezione sbagliata (un concerto fra le visite, una mostra fra gli spettacoli, un dj set fra gli
    incontri…), con parole del titolo che non lasciano dubbi;
  - date impossibili (fine prima dell'inizio, tutto già passato, più di 13 mesi di durata fuori dalle mostre);
  - titoli che sono nomi di pagina («Eventi», «Home»), entità HTML non sciolte, schede senza luogo;
  - doppioni (stesso titolo, giorno e luogo).
Uso: python3 scripts/controlla_sezioni.py [--esempi N] [--citta roma]
Esce con 1 se trova problemi gravi (sezione sbagliata o date impossibili). Prova: scripts/prova_controlla_sezioni.py."""
import datetime, json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = {"eventi": "Spettacoli", "serate": "Clubs", "incontri": "Incontri", "mostre": "Mostre", "visite": "Visite guidate"}

CONCERTO = r"\bin concerto\b|\bconcerto\b|\blive\b(?! (?:painting|show cooking))|\bdj[ -]?set\b|\btour 20\d\d\b"
SPETTACOLO = r"\bspettacolo\b|\bin scena\b|\bmusical\b|\bstand[- ]up\b|\bballetto\b"
MOSTRA = r"^mostra\b|\bmostra (?:fotografica|personale|collettiva|d'arte)\b|\besposizione\b"
LIBRO = r"presentazione del (?:libro|volume|romanzo)|\bpresenta il (?:suo )?(?:libro|romanzo)\b"
VISITA = r"\bvisit[ae] guidat[ae]\b|\btour guidato\b|\bpasseggiata guidata\b"
DJ = r"\bdj[ -]?set\b|\bdisco ?party\b|\bclubbing\b"
PARTITA = r"\b(?:vs\.?|contro)\b.*\b(?:calcio|basket|volley|serie a)\b|\bpartita\b"
SBAGLIATO = {
    "visite": [("concerto", CONCERTO), ("spettacolo", SPETTACOLO), ("dj", DJ)],
    "mostre": [("concerto", r"\bin concerto\b|\bdj[ -]?set\b"), ("spettacolo", r"\bspettacolo teatrale\b|\bmusical\b"), ("libro", LIBRO)],
    "eventi": [("mostra", MOSTRA), ("libro", LIBRO), ("visita", VISITA), ("partita", PARTITA)],
    "serate": [("mostra", MOSTRA), ("libro", LIBRO), ("visita", VISITA)],
    "incontri": [("concerto", r"\bin concerto\b|\bdj[ -]?set\b|\btour 20\d\d\b"), ("mostra", r"^mostra\b"), ("visita", r"^visit[ae] guidat")],
    "sport": [("concerto", r"\bin concerto\b|\bdj[ -]?set\b"), ("mostra", MOSTRA), ("libro", LIBRO)],
}
# parole che spiegano perché una scheda «sospetta» sta bene dov'è (es. «visita guidata con concerto finale»)
ECCEZIONI = {
    "visite": r"visit|tour guidat|passeggiat|percors|itinerar|alla scoperta",
    "mostre": r"mostra|esposizion|collezion",
    "eventi": r"concert|spettacol|teatro|in scena|reading|recital",
    "serate": r"\bdj\b|party|serata|live|concert",
    "incontri": r"incontro|presentazion|conferenz|dialogo|lezione|reading",
    "sport": r"partita|gara|campionat|torneo|match|corsa|maratona",
}
PAGINA = re.compile(r"(?i)^(eventi|home|homepage|calendario|agenda|programma|news|notizie|educazione|cultura|mostre|visite guidate|tutti gli eventi)$")
ENTITA = re.compile(r"&(?:amp|#x?[0-9a-f]+|quot|nbsp|rsquo|egrave|agrave);", re.I)


def carica(percorso):
    try: t = open(percorso, encoding="utf-8").read()
    except OSError: return []
    t = t[t.index("=") + 1:].strip().rstrip(";")
    d = json.loads(t)
    for k in ("eventi", "serate", "incontri", "mostre", "visite", "sport", "partite"):
        if isinstance(d.get(k), list): return d[k]
    return next((v for v in d.values() if isinstance(v, list)), [])


def titolo(x): return str(x.get("artista") or x.get("titolo") or "")


def uniforma(x):
    """Le mostre hanno titolo/sede/inizio/fine: le porto ai nomi delle altre sezioni."""
    if "inizio" in x or "sede" in x:
        x = dict(x, data=x.get("data") or x.get("inizio"), fino=x.get("fino") or x.get("fine"), luogo=x.get("luogo") or x.get("sede"))
    return x


def controlla_scheda(sez, x, oggi):
    """Restituisce l'elenco dei problemi di una scheda: [(gravità, tipo, spiegazione)]."""
    P, t = [], titolo(x)
    tl = t.lower()
    if sez == "eventi" and (re.match(r"(?i)^\s*visit[ae] guidat", t) or x.get("sezione") == "v"): return P   # la pagina la sposta nelle Visite (VISITA_SP; «sezione» "v" dal 19/12/2026)
    for nome, rx in SBAGLIATO.get(sez, []):
        if re.search(rx, tl) and not re.search(ECCEZIONI[sez], tl):
            P.append(("grave", "sezione", f"parola da «{nome}» fra {FILE[sez]}"))
    d, f = x.get("data") or "", x.get("fino") or x.get("data") or ""
    if d and f and f < d: P.append(("grave", "date", f"finisce ({f}) prima di cominciare ({d})"))
    if f and f < oggi:   # finita ieri: i file sono di stamattina e la pagina non la mostra; da prima è un errore del giro
        ieri = (datetime.date.fromisoformat(oggi) - datetime.timedelta(days=1)).isoformat()
        P.append(("avviso" if f >= ieri else "grave", "date", f"già finita il {f}"))
    if d and f and sez not in ("mostre", "visite") and (datetime.date.fromisoformat(f[:10]) - datetime.date.fromisoformat(d[:10])).days > 400:
        P.append(("avviso", "date", f"dura più di 13 mesi ({d} → {f})"))
    if PAGINA.match(t.strip()) and not (sez == "serate" and tl.strip() == "home"): P.append(("grave", "titolo", "il titolo è il nome di una pagina"))
    if ENTITA.search(t) or ENTITA.search(str(x.get("luogo") or "")): P.append(("avviso", "titolo", "entità HTML non sciolta"))
    if not t.strip(): P.append(("grave", "titolo", "senza titolo"))
    if sez != "sport" and not (x.get("luogo") or x.get("sale")): P.append(("avviso", "luogo", "senza luogo"))
    return P


def controlla(citta=None, oggi=None):
    oggi = oggi or datetime.date.today().isoformat()
    att = json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]
    sys.path.insert(0, os.path.join(R, "scripts"))
    import citta_cfg as CC
    out = []
    for s in att:
        cart = CC.TUTTE[s][1] or "."
        if not os.path.isdir(os.path.join(R, cart)): out.append((s, "-", "grave", "città", "cartella non trovata", "")); continue
        if citta and citta not in (s, cart): continue
        visti = {}
        for f, sez in FILE.items():
            for x in map(uniforma, carica(os.path.join(R, cart, f + ".js"))):
                for g, tipo, sp in controlla_scheda(f, x, oggi):
                    out.append((cart, sez, g, tipo, sp, titolo(x)[:90]))
                k = (f, titolo(x).lower().strip(), x.get("data"), str(x.get("luogo") or "").lower())
                if k in visti: out.append((cart, sez, "avviso", "doppione", "stesso titolo, giorno e luogo", titolo(x)[:90]))
                visti[k] = 1
    return out


def main(a):
    n = int(a[a.index("--esempi") + 1]) if "--esempi" in a else 4
    c = a[a.index("--citta") + 1] if "--citta" in a else None
    out = controlla(c)
    gravi = [o for o in out if o[2] == "grave"]
    conta = {}
    for o in out: conta.setdefault((o[2], o[3], o[1]), []).append(o)
    for (g, tipo, sez), L in sorted(conta.items(), key=lambda kv: (kv[0][0] != "grave", -len(kv[1]))):
        print(f"{g:6} {tipo:8} {sez:15} {len(L):4}")
        for o in L[:n]: print(f"         {o[0]:14} {o[4]} · «{o[5]}»")
    print(f"controlla_sezioni: {len(gravi)} problemi gravi, {len(out) - len(gravi)} avvisi")
    return 1 if gravi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
