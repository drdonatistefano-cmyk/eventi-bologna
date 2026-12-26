"""Descrizioni generiche: le schede che dicono solo «X dal vivo: luogo» o «Concerto dal vivo» (29/11/2026).

Stefano 29/11 sera: c'erano circa 250 schede con frasi vuote e nessun controllo le contava. Da oggi:
- verifica.py le conta in ogni città (avviso se ce n'è anche una, errore se superano il 2%);
- aggiorna.py le elenca a ogni giro, così chi aggiorna le vede subito;
- `python3 scripts/descrizioni.py` le elenca tutte, città per città (con --conta solo i numeri).
Prove: prova_verifica.py.
"""
import glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import testi as _TX

GENERICHE = [
    r"serata al ([^(),]+) \(\1\)",   # 26/12/2026: «serata al Tolmezzo (Tolmezzo)», la fonte dava solo il paese
    r"^Concerto\.?$",
    r"^Concerto dal vivo\.?$",
    r"^[^,.;]{1,60} dal vivo: [^,;]{1,70}\.?$",
    r"^Concerto (rock|jazz|pop|dal vivo|di musica classica) (al |all'|alla |allo |ai |a )",
    r"^Serata nel club ",
    r"^(Spettacolo|Prosa|Comicità|Musical|Danza|Family|Teatro|Opera)\.?$",
    r"^(Spettacolo|Prosa|Comicità|Musical|Danza|Family|Teatro|Opera) (al |all'|alla |allo )",
    # 8/12/2026 (Stefano: «fallo bene»): frasi che non descrivono niente, prese dai siti delle agende
    r"(?i)^\W*\d{1,2}\s+(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre)\s+\d{1,2}[:.]\d{2}\b",   # «10 Dicembre 18:00 Sala Onu…»
    r"(?i)^\W*(lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica)\s+\d{1,2}\s+\w+\s+start ore",
    r"(?i)^(area city|program\b|doors open|tickets)",
    r"(?i)\bh\.$",
    r"(?i)^torna nei teatri italiani uno degli spettacoli più amati",
    r"(?i)^annunciati nuovi (concerti|appuntamenti)",
    # 10/12/2026 (foto di Padova: «Mario Biondi at Gran Teatro Geox at 2026-12-10T21:00…»): il testo inglese di Songkick
    r"(?i)\bat .{1,90}\bat \d{4}-\d{2}-\d{2}",
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}",
    # 14/12/2026 (Chieti, Ravenna, Trento): pezzi di pagina copiati al posto della descrizione
    r"(?i)^(acquista il tuo biglietto|search for:|search button|stagione in abbonamento,)",
]
SOGLIA_ERRORE = 0.02


def generica(testo):
    t = (testo or "").strip()
    # 8/12/2026: un testo copiato in inglese o spagnolo vale come generico (va scritto in italiano)
    return not t or any(re.search(p, t) for p in GENERICHE) or not _TX.italiano(t)


def generiche(eventi):
    return [e for e in eventi if generica(e.get("descrizione"))]


def _tutte():
    radice = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for p in [os.path.join(radice, "eventi.js")] + sorted(glob.glob(os.path.join(radice, "*", "eventi.js"))):
        s = open(p, encoding="utf-8").read()
        yield os.path.relpath(p, radice), json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["eventi"]


GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()


def dai_fatti(e):
    """14/12/2026 (Stefano 17:45: «aggiornamento del lunedì semplice ed efficace»): una scheda con descrizione generica
    riceve una frase fatta SOLO dei suoi fatti verificati (titolo, luogo, comune, giorno, ora), mai inventata. Le serate
    citano la biglietteria se è Xceed. Restituisce la frase, o "" se mancano titolo, luogo o data."""
    import datetime
    tit, luogo, com = (e.get("artista") or "").strip(), (e.get("luogo") or "").strip(), (e.get("citta") or "").strip()
    try: g = datetime.date.fromisoformat(str(e.get("data"))[:10])
    except ValueError: return ""
    if not tit or not luogo: return ""
    ora = e.get("ora") or ""
    quando = f"{GIORNI[g.weekday()]} {g.day} {MESI[g.month - 1]}"
    if re.fullmatch(r"\d{2}:\d{2}", ora): quando += " alle " + (ora[:2].lstrip("0") or "0") + ("" if ora.endswith(":00") else "." + ora[3:])
    dove = luogo + ("" if not com or com.lower() in luogo.lower() else f" ({com})")
    if e.get("genere") == "Serate e club" or "xceed.me" in (e.get("fonte") or ""):
        return f"Serata «{tit}» al {dove}, {quando}" + ("; biglietti su Xceed." if "xceed.me" in (e.get("fonte") or "") else ".")
    al = "all'" if re.match(r"(?i)[aeiouàèéìòù]", luogo) else "al "
    return f"«{tit}» {al}{dove}, {quando}."


if __name__ == "__main__" and "--dai-fatti" in sys.argv:
    # scrive la frase dai fatti in ogni scheda generica di ogni */eventi.js (lo fa il giro «Eventi e mostre automatici»)
    radice = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    n = 0
    for p in [os.path.join(radice, "eventi.js")] + sorted(glob.glob(os.path.join(radice, "*", "eventi.js"))):
        s = open(p, encoding="utf-8").read(); i = s.index("=") + 1
        d = json.loads(s[i:].rstrip().rstrip(";")); cambiate = 0
        for e in d.get("eventi", []):
            if generica(e.get("descrizione")):
                f = dai_fatti(e)
                if f: e["descrizione"] = f; cambiate += 1
        if cambiate:
            open(p, "w", encoding="utf-8").write(s[:i] + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n"); n += cambiate
    print(f"descrizioni dai fatti: {n}")
    sys.exit(0)


if __name__ == "__main__":
    tot = 0
    for nome, ev in _tutte():
        g = generiche(ev)
        tot += len(g)
        print(f"{nome}: {len(g)} generiche su {len(ev)} ({100 * len(g) / max(len(ev), 1):.1f}%)")
        if "--conta" not in sys.argv:
            for e in g:
                print(f"   {e['id']} {e.get('data')} {e.get('artista')} | {e.get('luogo')} | «{e.get('descrizione')}»")
    print(f"TOTALE: {tot}")
    sys.exit(1 if tot else 0)
