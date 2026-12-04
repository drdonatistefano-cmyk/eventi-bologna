"""Eventi con poche date sparse (4/12/2026, Stefano: «com'è possibile che oggi a San Filippo Neri alle 17:30 ci siano
3 spettacoli alla stessa ora?»).

I concerti Candlelight di Fever (e simili) hanno date sparse, per esempio «8 nov, 10 dic, 7 gen, 26 feb». Salvati come un
periodo unico data→fino, il sito li mostrava «oggi» tutti i giorni del periodo, con tutti gli orari insieme. Ora un evento
può avere il campo «date»: {"AAAA-MM-GG": "ora di quel giorno" o ""}. Il sito lo mostra solo in quei giorni, con l'ora del
giorno (se vuota, l'ora generale dell'evento).

- Se «date» manca ma la descrizione dice «Date: 8 nov, 10 dic, 7 gen.» e l'evento dura più di un giorno, le date si
  ricavano da lì (gli anni vanno avanti da quello di «data»), purché la prima sia «data» e l'ultima «fino».
- Se no, si cercano le date scritte nel testo in qualunque forma (date_dal_testo), solo se tornano col periodo.
- Con «date», «data» e «fino» diventano la prima e l'ultima data.
- da_controllare: eventi di Fever / Candlelight lunghi senza «date», che aggiorna.py segnala a ogni giro.
"""
import datetime, re

MESI = {"gen": 1, "feb": 2, "mar": 3, "apr": 4, "mag": 5, "giu": 6, "lug": 7, "ago": 8, "set": 9, "ott": 10, "nov": 11, "dic": 12}
_ORA = re.compile(r"^\d{1,2}[:.]\d{2}( / \d{1,2}[:.]\d{2})*$")


def _valida(d):
    try: datetime.date.fromisoformat(d); return True
    except (TypeError, ValueError): return False


def date_da_descrizione(e):
    """{giorno: ""} dalle «Date: …» della descrizione, o None se non ci sono o non tornano con data/fino."""
    m = re.search(r"\bDate: ([^.]+)\.", e.get("descrizione") or "")
    if not m or not _valida(e.get("data")) or (e.get("fino") or e["data"]) <= e["data"]: return None
    pezzi = [p.strip().lower() for p in m.group(1).split(",")]
    if len(pezzi) < 2: return None
    anno, prima, fuori = int(e["data"][:4]), None, []
    for p in pezzi:
        x = re.fullmatch(r"(\d{1,2}) ([a-z]{3})[a-z]*", p)
        if not x or x.group(2) not in MESI: return None
        g, mm = int(x.group(1)), MESI[x.group(2)]
        try: d = datetime.date(anno, mm, g)
        except ValueError: return None
        if prima and d < prima:
            anno += 1
            try: d = datetime.date(anno, mm, g)
            except ValueError: return None
        prima = d; fuori.append(d.isoformat())
    if fuori[0] != e["data"] or fuori[-1] != (e.get("fino") or e["data"]): return None
    return {d: "" for d in fuori}


_MESE_RE = r"(gen|feb|mar|apr|mag|giu|lug|ago|set|ott|nov|dic)[a-z]*\.?"
# un gruppo di giorni dello stesso mese: «27, 28 e 30 novembre», «1-2 dic», «23, 26, 27 dicembre», «il 2, 4, 5 e il 6 dicembre»
_GRUPPO = re.compile(r"\b((?:\d{1,2}(?:\s*[-–]\s*\d{1,2})?\s*(?:,|\be\b(?:\s+il\b)?)\s*)*\d{1,2}(?:\s*[-–]\s*\d{1,2})?)\s+" + _MESE_RE + r"(?:\s+(\d{4}))?(?![a-z])", re.I)


def date_dal_testo(e):
    """4/12/2026 («fai in modo che non avvenga più»): le date scritte in qualunque punto della descrizione, in italiano
    («sette serate, il 27, 28 e 30 novembre e il 2, 4, 5 e 6 dicembre», «La stanza (1-2 dic) e Alla meta (4-5 dic)»,
    «Repliche 10, 13, 16 dicembre, 2 e 5 gennaio»). Si usano solo se tornano: almeno 2 date nel testo, tutte dentro il periodo,
    l'ultima uguale a «fino» («data» si aggiunge se il testo non la ripete) e con almeno un giorno vuoto in mezzo
    (se sono tutti i giorni di fila è un periodo vero). Altrimenti None."""
    if not _valida(e.get("data")) or (e.get("fino") or e["data"]) <= e["data"]: return None
    a, b = datetime.date.fromisoformat(e["data"]), datetime.date.fromisoformat(e["fino"])
    # «dal 25 novembre al 22 dicembre», «otto serate fino al 5 marzo»: il testo parla di un periodo, non di date una per una
    if re.search(r"(?i)\b(dal|dall'|fino\s+al?|fino\s+all'|entro\s+il)\s*\d", e.get("descrizione") or ""): return None
    anno, prima, trovate = a.year, None, []
    for m in _GRUPPO.finditer(e.get("descrizione") or ""):
        mese = MESI.get(m.group(2).lower()[:3])
        giorni = []
        for pezzo in re.split(r"\s*(?:,|\be\b(?:\s+il\b)?)\s*", m.group(1)):
            r = re.fullmatch(r"(\d{1,2})(?:\s*[-–]\s*(\d{1,2}))?", pezzo.strip())
            if not r: continue
            g1, g2 = int(r.group(1)), int(r.group(2) or r.group(1))
            if g2 < g1 or g2 - g1 > 6: return None
            giorni += range(g1, g2 + 1)
        y = int(m.group(3)) if m.group(3) else anno
        for g in giorni:
            try: d = datetime.date(y, mese, g)
            except ValueError: return None
            if not m.group(3) and prima and d < prima:
                try: d = datetime.date(y + 1, mese, g)
                except ValueError: return None
            prima = d; anno = d.year; trovate.append(d)
    trovate = sorted(set(trovate))
    if len(trovate) < 2 or trovate[-1] != b or any(d < a or d > b for d in trovate): return None
    if trovate[0] != a: trovate.insert(0, a)
    if len(trovate) == (b - a).days + 1: return None   # tutti i giorni di fila: è un periodo vero
    return {d.isoformat(): "" for d in trovate}


def da_controllare(e):
    """Un evento lungo che probabilmente ha date sparse ma senza «date»: i Candlelight e gli altri eventi di Fever
    (hanno quasi sempre serate non consecutive). Lo segnala aggiorna.py a ogni giro, prima del «pubblica»."""
    if e.get("date") or not _valida(e.get("data")) or not _valida(e.get("fino") or e["data"]): return False
    if (datetime.date.fromisoformat(e.get("fino") or e["data"]) - datetime.date.fromisoformat(e["data"])).days < 2: return False   # due giorni di fila: niente buchi possibili
    return bool(re.search(r"feverup\.com", (e.get("fonte") or "") + " " + (e.get("biglietti") or "")) or re.search(r"(?i)candlelight", e.get("artista") or ""))


def sistema(e):
    """Mette a posto «date» nell'evento (lo cambia) e restituisce gli errori trovati (lista di testi)."""
    errori = []
    date = e.get("date")
    if date in (None, "", {}):
        date = date_da_descrizione(e) or date_dal_testo(e)
        if not date: e.pop("date", None); return errori
    if not isinstance(date, dict):
        e.pop("date", None); return ["«date» deve essere un elenco {\"AAAA-MM-GG\": \"ora\"}"]
    buone = {}
    for d, o in date.items():
        o = (o or "").strip() if isinstance(o, str) else ""
        if not _valida(d): errori.append(f"«date»: giorno non valido '{d}'"); continue
        if o and not _ORA.match(o): errori.append(f"«date» {d}: ora non valida '{o}'"); o = ""
        buone[d] = o
    if not buone: e.pop("date", None); return errori
    e["date"] = {d: buone[d] for d in sorted(buone)}
    e["data"], e["fino"] = min(buone), max(buone)
    return errori
