"""Controllo delle città di Events: ogni città accesa è collegata dappertutto? (18/11/2026)

Uso: python3 scripts/controlla_citta.py [CARTELLA_DEL_REPOSITORY]
Esce con 1 se una città accesa non funzionerebbe (errore); gli avvisi (fonti che mancano) non fermano.

Perché: una città nuova si accende in un punto solo (dati/citta_attive.json; fino al 3/12/2026 CITTA_ATTIVE nella guida
di prima, che è stata eliminata), ma per funzionare deve essere
scritta in una dozzina di file. Se se ne dimentica uno la città compare nel selettore e resta vuota, o non si
aggiorna più, senza che nessuno se ne accorga. Questo controllo gira:
  - nel flusso «Pagine delle città» (citta.yml) a ogni modifica delle città o del modello: se fallisce GitHub manda un'email;
  - nella «Verifica delle guide» di ogni mattina (scripts/verifica.py, vista «Città di Events»).
Le prove che prenda davvero gli errori sono in scripts/prova_verifica.py.
L'elenco dei passi per aprire una provincia è in coordinamento/eventi/PROCEDURA.md (repository privato),
sezione «Aprire una provincia nuova».
"""
import json
import os
import re
import sys

# file di dati che la pagina di ogni città carica: se mancano la pagina resta bianca
DATI_PAGINA = ["index.html", "eventi.js", "eventi-presto.js", "eventi-resto.js", "mostre.js", "cinema.js", "incontri.js", "visite.js", "serate.js", "versioni.js"]
# flussi che salvano i dati della città: se la città non c'è, i suoi dati non si aggiornano più
FLUSSI_DATI = {"eventi_auto.yml": "eventi e mostre automatici", "incontri.yml": "incontri", "cinema.yml": "cinema",
               "protagonisti.yml": "protagonisti"}
MINIMO = 5   # eventi sotto i quali una città accesa è da considerare vuota (come «minimo» in citta_cfg.py)



def spettacoli_in_deroga(rad, sigla):
    """Vero se Stefano ha accettato la provincia senza spettacoli (dati/citta_attive.json, «deroghe»)."""
    try:
        d = json.load(open(os.path.join(rad, "dati", "citta_attive.json"), encoding="utf-8")).get("deroghe") or {}
    except (OSError, ValueError):
        return False
    return "spettacoli" in (d.get(sigla) or "")

def _leggi(rad, *p):
    f = os.path.join(rad, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


def citta_attive(rad="."):
    """le città accese (dati/citta_attive.json)"""
    try:
        return list(json.load(open(os.path.join(rad, "dati", "citta_attive.json"), encoding="utf-8"))["attive"])
    except (OSError, ValueError, KeyError):
        return []


def cartella_di(rad, k):
    """la cartella della città k (scripts/citta_cfg.py, TUTTE)"""
    m = re.search(r'"' + k + r'": \("[^"]+", "([a-z-]*)"\)', _leggi(rad, "scripts", "citta_cfg.py"))
    if m:
        return m.group(1)
    try:   # senza toccare sys.path (le prove lo chiamano su copie del repository)
        return _tutte(os.path.join(rad, "scripts", "citta_cfg.py")).get(k, (None, None))[1]
    except Exception:
        return None


_TUTTE = {}


def _tutte(f):
    """14/12/2026 (Cobra): TUTTE di citta_cfg.py letto una volta sola per versione del file. Prima runpy lo ricompilava a ogni
    chiamata: 5.670 volte per controllo, 78 s su 82, e prova_verifica (8 controlli) arrivava a 12 minuti, fino a far
    sforare la notte delle prove (14/12 04:52). La chiave è percorso + data + grandezza: le prove cambiano le copie."""
    st = os.stat(f)
    chiave = (os.path.abspath(f), st.st_mtime_ns, st.st_size)
    if chiave not in _TUTTE:
        import runpy
        _TUTTE[chiave] = runpy.run_path(f)["TUTTE"]
    return _TUTTE[chiave]


def rimasto_indietro(rad, sigla, cartella, f):
    """16/12/2026 (Stefano 12:48: «gravissimo che vada male un aggiornamento di Events… non accada mai più»): se l'ultimo
    giro automatico (dati/auto_<sigla>.json, «data») è più nuovo del file pubblicato, il file non è stato riscritto (Milano e
    Sud Sardegna ferme al 14/12 senza che nessun controllo lo dicesse). Restituisce la frase dell'errore o ""."""
    try:
        giro = (json.loads(_leggi(rad, "dati", f"auto_{sigla}.json") or "{}").get("data") or "")[:10]
    except ValueError:
        return f"dati/auto_{sigla}.json non si legge"
    if not giro:
        return ""   # muto: nessun giro automatico ancora (copie di prova, province appena accese)
    t = _leggi(rad, *([cartella] if cartella not in ("", ".") else []), f)
    m = re.search(r'"aggiornato":"([^"]*)"', t or "")
    agg = m.group(1) if m else ""
    if agg >= giro:
        return ""
    return (f"{(cartella + '/') if cartella not in ('', '.') else ''}{f}: non riscritto nell'ultimo giro automatico del {giro} "
            f"(fermo al {agg or 'mai'}); motivo in dati/auto_{sigla}.json, voce «errori»")


def controlla(rad=".", indietro="errore"):
    """Restituisce [(livello, città, che cosa)]; livello «errore» o «avviso». Lista vuota = tutto a posto.
    indietro: livello dei file non riscritti dall'ultimo giro automatico (16/12/2026): «errore» nella verifica del mattino,
    «avviso» nei flussi che salvano pagine e dati (citta.yml, versioni.yml), che non devono fermarsi per questo."""
    out = []
    att = citta_attive(rad)
    if not att:
        return [("errore", "-", "dati/citta_attive.json: nessuna città accesa (file mancante o rotto)")]
    if "bo" not in att:
        out.append(("errore", "bo", "Bologna non è fra le città attive"))
    citta_py = _leggi(rad, "scripts", "citta.py")
    cfg = _leggi(rad, "scripts", "citta_cfg.py")
    versioni = _leggi(rad, "scripts", "versioni.py")
    salva = _leggi(rad, "scripts", "salva.sh")
    cartelloni = _leggi(rad, "scripts", "cartelloni.py")
    verifica = _leggi(rad, "scripts", "verifica.py")
    wf = {f: _leggi(rad, ".github", "workflows", f) for f in ["citta.yml", "versioni.yml", *FLUSSI_DATI]}
    try:
        sent = json.loads(_leggi(rad, "dati", "sentinella.json") or "{}").get("pagine", [])
    except ValueError:
        sent = []
        out.append(("errore", "-", "dati/sentinella.json non si legge"))
    home = _leggi(rad, "index.html")
    if 'window.ACH_PAGINA={"citta":"Bologna"}' not in home:
        out.append(("errore", "Bologna", "index.html non è la pagina del sito (scripts/pagine_scorri.py)"))

    for f in ("eventi.js", "mostre.js"):   # 16/12/2026: anche Bologna
        g = rimasto_indietro(rad, "bo", "", f)
        if g: out.append((indietro, "Bologna", g))
    for k in att:
        if k == "bo":
            continue
        c = cartella_di(rad, k)
        if not c:
            out.append(("errore", k, "scripts/citta_cfg.py: la città non c'è (TUTTE, con la cartella)"))
            continue
        mn = re.search(r'"' + c + r'": \{\s*"nome": "([^"]+)"', citta_py)
        nome = mn.group(1) if mn else c.capitalize()   # 28/11/2026: «Forlì-Cesena», non «Forli-cesena»

        def err(cosa): out.append(("errore", nome, cosa))
        def avv(cosa): out.append(("avviso", nome, cosa))

        pg = _leggi(rad, c, "index.html")
        if f'window.ACH_PAGINA={{"citta":"{nome}"}}' not in pg:
            err(f"{c}/index.html: non è la pagina della città (scripts/pagine_scorri.py)")
        mc = re.search(r"window\.ACH_CITTA=(\[.*?\]);</script>", home)
        if not mc or f'["{nome}",' not in mc.group(1):
            err("index.html: la città manca nel pulsante delle città (ACH_CITTA, scripts/pagine_scorri.py)")
        if f'"{c}"' not in citta_py:
            err("scripts/citta.py: manca in CITTA (la pagina della città non viene rigenerata)")
        if k != "mi" and f'"{k}"' not in cfg:
            err("scripts/citta_cfg.py: manca il perimetro (zone e comuni)")
        if f'"{c}"' not in versioni and not ("_CC.TUTTE" in versioni and (k == "mi" or f'"{k}"' in cfg)):
            err("scripts/versioni.py: manca in CARTELLE (i dati nuovi non arrivano a chi ha già aperto la pagina)")
        if f"{c}/index.html" not in salva:
            err("scripts/salva.sh: manca fra i file fissi")
        if f"git add" not in wf["citta.yml"] or not re.search(r"git add[^\n]*\b" + c + r"\b", wf["citta.yml"]):
            err("citta.yml: la pagina della città non viene salvata")
        if f"{c}/*.js" not in wf["versioni.yml"] and f"{c}/eventi.js" not in wf["versioni.yml"]:
            err("versioni.yml: manca il percorso dei dati della città")
        for f, cosa in FLUSSI_DATI.items():
            # 7/12/2026: la lettura automatica in parallelo prende le città da dati/citta_attive.json e salva quello che
            # ogni città ha scritto (unisci_auto.py): vale per tutte, senza elencarle a mano
            if f == "eventi_auto.yml" and "citta_attive.json" in wf[f] and "unisci_auto.py" in wf[f]:
                continue
            if f"{c}/" not in wf[f]:
                err(f"{f}: {cosa} della città non vengono salvati")
        for f in DATI_PAGINA:
            if not os.path.exists(os.path.join(rad, c, f)):
                err(f"manca il file {c}/{f}")
        ev = _leggi(rad, c, "eventi.js")
        if ev:
            try:
                n = len(json.loads(ev[ev.index("=") + 1:].rstrip().rstrip(";")).get("eventi", []))
                if n < MINIMO:
                    # 11/12/2026 (Stefano: «Accendile tutte»): con la deroga sugli spettacoli è un avviso, non un errore
                    (avv if spettacoli_in_deroga(rad, k) else err)(f"{c}/eventi.js ha {n} eventi: la città è accesa ma vuota")
            except ValueError:
                err(f"{c}/eventi.js non si legge")
        for f in ("eventi.js", "mostre.js"):   # 16/12/2026: un file che il giro automatico non ha riscritto è un errore
            g = rimasto_indietro(rad, k, c, f)
            if g: out.append((indietro, nome, g))
        if not re.search(r'"' + nome + r'"', verifica) and "EV_CITTA" not in verifica:   # dal 28/11 verifica.py le prende da sola
            err("scripts/verifica.py: la città non è nei controlli dei dati di ogni mattina")
        # fonti: senza, la città va avanti solo con i flussi automatici (DICE, arte.it, Ticketmaster, portali)
        if f'"{k}"' not in cartelloni:
            avv("scripts/cartelloni.py: manca in CITTA (niente TicketOne né cartelloni dei teatri la domenica)")
        car = _leggi(rad, ".github", "workflows", "cartelloni.yml")
        tutte_car = "citta_attive.json" in car and "matrix" in car   # 7/12/2026: giro in parallelo su tutte le città accese
        if not tutte_car and (not re.search(r"inputs\.citta \|\| '[^']*\b" + k + r"\b", car) or f"{c}/eventi.js" not in car):
            avv("cartelloni.yml: la città non è nel giro della domenica (o i suoi link TicketOne non vengono salvati)")
        if not any(p.get("citta") == k for p in sent):
            avv("dati/sentinella.json: nessuna pagina di teatri o locali da sorvegliare")

    # al contrario: città preparate ma non accese (normale mentre si prepara, da non dimenticare)
    accese = {cartella_di(rad, k) for k in att}   # 14/12/2026: una volta sola, non una per città preparata
    for c in re.findall(r'^    "([a-z-]+)": \{', citta_py, re.M):
        if c not in accese:
            mn = re.search(r'"' + c + r'": \{\s*"nome": "([^"]+)"', citta_py)
            out.append(("avviso", mn.group(1) if mn else c.capitalize(), "preparata in scripts/citta.py ma non accesa in dati/citta_attive.json"))
    return out


def main():
    rad = sys.argv[1] if len(sys.argv) > 1 else "."
    r = controlla(rad, indietro="avviso")   # 16/12/2026: nei flussi un file fermo è un avviso, non ferma il salvataggio
    att = citta_attive(rad)
    print("Città attive:", ", ".join(att))
    for liv, c, cosa in r:
        print(f"{liv.upper():7} {c}: {cosa}")
    if not r:
        print("Tutte le città attive sono collegate dappertutto.")
    sys.exit(1 if any(liv == "errore" for liv, _, _ in r) else 0)


if __name__ == "__main__":
    main()
