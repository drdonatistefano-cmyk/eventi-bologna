"""Film completati a mano (dati/film_a_mano.json), 8/12/2026: per i titoli che mymovies, Wikipedia e Wikidata non
riconoscono la scheda mostrava solo il titolo. Si riempiono solo i campi vuoti (genere, regia, paese, anno, durata, descrizione).
Uso: import film_a_mano; film_a_mano.applica(d) su un dizionario con "sale" → "film";
     python3 scripts/film_a_mano.py   applica a tutti i cinema.js delle città."""
import glob, json, os, re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, "dati", "film_a_mano.json")


def norm(t):
    t = (t or "").lower()
    for a, b in (("à", "a"), ("è", "e"), ("é", "e"), ("ì", "i"), ("ò", "o"), ("ù", "u"), ("’", ""), ("'", "")):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", t)


def tabella():
    try:
        return {k: v for k, v in json.load(open(F, encoding="utf-8")).items() if not k.startswith("_")}
    except Exception:
        return {}


def cerca(titolo, tab=None):
    tab = tabella() if tab is None else tab
    n = norm(titolo)
    for k in sorted(tab, key=len, reverse=True):
        v = tab[k]
        if v.get("esatto") and n != k: continue   # titoli corti («Dom»): solo il titolo identico, mai «Domenica…»
        if n.startswith(k) and (not v.get("solo_se") or v["solo_se"] in n):
            return v
    return None


def applica(d, tab=None):
    tab = tabella() if tab is None else tab
    n = 0
    for s in d.get("sale", []):
        for f in s.get("film", []):
            v = cerca(f.get("titolo"), tab)
            if not v: continue
            for c in ("genere", "regia", "paese", "anno", "durata", "descrizione"):
                if v.get(c) and not f.get(c):
                    f[c] = v[c]; n += 1
    return n


CAMPI_GEMELLI = ("genere", "regia", "paese", "anno", "durata", "interpreti", "descrizione", "scheda")


def gemelli(tutti):
    """8/12/2026 22:58 (Stefano: «se le hai riempite nelle altre province sarai pure in grado di riempirle anche nelle
    altre: fai il controllo incrociato»): lo stesso film (titolo uguale in lettere e cifre) completato in un'altra città o
    in un'altra sala dà i campi vuoti a quello che li ha vuoti. tutti = elenco di dizionari con "sale". Restituisce quanti
    campi ha riempito. Vale il film con più campi pieni."""
    migliore = {}
    for d in tutti:
        for sl in d.get("sale", []):
            for f in sl.get("film", []):
                k = norm(f.get("titolo"))
                if len(k) < 3: continue
                pieni = sum(1 for c in CAMPI_GEMELLI if f.get(c))
                if pieni and pieni > migliore.get(k, (0, None))[0]: migliore[k] = (pieni, f)
    n = 0
    for d in tutti:
        for sl in d.get("sale", []):
            for f in sl.get("film", []):
                m = migliore.get(norm(f.get("titolo")), (0, None))[1]
                if not m or m is f: continue
                for c in CAMPI_GEMELLI:
                    if m.get(c) and not f.get(c): f[c] = m[c]; n += 1
    return n


def _leggi_js(p):
    t = open(p, encoding="utf-8").read(); i = t.index("=")
    return t, i, json.loads(t[i + 1:].rstrip().rstrip(";").replace("<\\/", "</"))


def main():
    tab = tabella(); tot = 0
    for p in sorted(glob.glob(os.path.join(R, "dati", "cinema.json")) + glob.glob(os.path.join(R, "*", "dati", "cinema.json"))):
        d = json.load(open(p, encoding="utf-8"))
        n = applica(d, tab)
        if n: json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        tot += n
    for p in [os.path.join(R, "cinema.js")] + sorted(glob.glob(os.path.join(R, "*", "cinema.js"))):
        t = open(p, encoding="utf-8").read(); i = t.index("=")
        d = json.loads(t[i + 1:].rstrip().rstrip(";").replace("<\\/", "</"))
        n = applica(d, tab)
        if n:
            open(p, "w", encoding="utf-8").write(t[:i + 1] + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
        tot += n
    # poi il controllo incrociato fra tutte le città (prima quelli a mano, così si propagano anche loro)
    pjs = [os.path.join(R, "cinema.js")] + sorted(glob.glob(os.path.join(R, "*", "cinema.js")))
    lett = [_leggi_js(p) for p in pjs]
    g = gemelli([d for _, _, d in lett])
    if g:
        for p, (t, i, d) in zip(pjs, lett):
            nuovo = t[:i + 1] + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n"
            if nuovo != t: open(p, "w", encoding="utf-8").write(nuovo)
    print(f"film_a_mano: {tot} campi completati a mano, {g} dai film gemelli delle altre città")


if __name__ == "__main__":
    main()
