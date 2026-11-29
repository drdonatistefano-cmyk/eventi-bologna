"""Descrizioni generiche: le schede che dicono solo «X dal vivo: luogo» o «Concerto dal vivo» (29/11/2026).

Stefano 29/11 sera: c'erano circa 250 schede con frasi vuote e nessun controllo le contava. Da oggi:
- verifica.py le conta in ogni città (avviso se ce n'è anche una, errore se superano il 2%);
- aggiorna.py le elenca a ogni giro, così chi aggiorna le vede subito;
- `python3 scripts/descrizioni.py` le elenca tutte, città per città (con --conta solo i numeri).
Prove: prova_verifica.py.
"""
import glob, json, os, re, sys

GENERICHE = [
    r"^Concerto\.?$",
    r"^Concerto dal vivo\.?$",
    r"^[^,.;]{1,60} dal vivo: [^,;]{1,70}\.?$",
    r"^Concerto (rock|jazz|pop|dal vivo|di musica classica) (al |all'|alla |allo |ai |a )",
    r"^Serata nel club ",
    r"^(Spettacolo|Prosa|Comicità|Musical|Danza|Family|Teatro|Opera)\.?$",
    r"^(Spettacolo|Prosa|Comicità|Musical|Danza|Family|Teatro|Opera) (al |all'|alla |allo )",
]
SOGLIA_ERRORE = 0.02


def generica(testo):
    t = (testo or "").strip()
    return not t or any(re.search(p, t) for p in GENERICHE)


def generiche(eventi):
    return [e for e in eventi if generica(e.get("descrizione"))]


def _tutte():
    radice = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for p in [os.path.join(radice, "eventi.js")] + sorted(glob.glob(os.path.join(radice, "*", "eventi.js"))):
        s = open(p, encoding="utf-8").read()
        yield os.path.relpath(p, radice), json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["eventi"]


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
