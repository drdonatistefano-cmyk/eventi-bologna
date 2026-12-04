"""Eventi con poche date sparse (4/12/2026, Stefano: «com'è possibile che oggi a San Filippo Neri alle 17:30 ci siano
3 spettacoli alla stessa ora?»).

I concerti Candlelight di Fever (e simili) hanno date sparse, per esempio «8 nov, 10 dic, 7 gen, 26 feb». Salvati come un
periodo unico data→fino, il sito li mostrava «oggi» tutti i giorni del periodo, con tutti gli orari insieme. Ora un evento
può avere il campo «date»: {"AAAA-MM-GG": "ora di quel giorno" o ""}. Il sito lo mostra solo in quei giorni, con l'ora del
giorno (se vuota, l'ora generale dell'evento).

- Se «date» manca ma la descrizione dice «Date: 8 nov, 10 dic, 7 gen.» e l'evento dura più di un giorno, le date si
  ricavano da lì (gli anni vanno avanti da quello di «data»), purché la prima sia «data» e l'ultima «fino».
- Con «date», «data» e «fino» diventano la prima e l'ultima data.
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


def sistema(e):
    """Mette a posto «date» nell'evento (lo cambia) e restituisce gli errori trovati (lista di testi)."""
    errori = []
    date = e.get("date")
    if date in (None, "", {}):
        date = date_da_descrizione(e)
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
