"""Prova (9/12/2026, Stefano: «le mappe di events non funzionano, dalla scheda cinema di Roma non esce nulla, idem mostre;
fai una verifica puntuale di tutti i link delle mappe»). Per ogni provincia e ogni sezione conta le schede il cui bottone
«Mappa» trova il punto in dati/coordinate_luoghi.json con le stesse regole della pagina (puntoDi in scorri/index.html:
«luogo|comune», «luogo|capoluogo», poi lo stesso nome senza «Cinema» e senza il numero della sala nello stesso comune).
Fallisce se in una provincia accesa (dati/citta_attive.json) meno del 97% delle schede ha il punto; con --elenco scrive i luoghi senza punto.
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


def conta():
    coord = json.load(open(os.path.join(R, "dati", "coordinate_luoghi.json"), encoding="utf-8"))
    per_nome = {}
    for k in coord:
        a, b = k.split("|", 1)
        per_nome.setdefault(senza_sala(a), set()).add(piano(b))
    out = {}
    for _k, cfg in C.TUTTE.items():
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
                ok = f"{luogo}|{com}" in coord or f"{luogo}|{capo}" in coord or piano(com) in per_nome.get(senza_sala(luogo), ())
                v = out.setdefault(capo, {}).setdefault(s, [0, 0, set()])
                v[0] += 1
                if not ok:
                    v[1] += 1
                    v[2].add(f"{luogo}|{com}")
    return out


def main():
    D = []
    s = open(os.path.join(R, "scripts", "coordinate_luoghi.py"), encoding="utf-8").read()
    if "COORD_MINUTI" not in s or "def rete()" not in s:
        D.append("il programma delle coordinate non ha il tempo massimo")
    if "si scrive dopo ogni città" not in s:
        D.append("il programma delle coordinate scrive solo alla fine")
    accese = {C.TUTTE[k][0] for k in C.attive(R) if k in C.TUTTE}
    for capo, sez in sorted(conta().items()):
        n = sum(v[0] for v in sez.values())
        m = sum(v[1] for v in sez.values())
        if n and (n - m) / n < SOGLIA and capo in accese:
            D.append(f"{capo}: {m} schede su {n} senza punto sulla mappa (" +
                     ", ".join(f"{k} {v[1]}" for k, v in sorted(sez.items()) if v[1]) + ")")
        if "--elenco" in sys.argv:
            for k, v in sorted(sez.items()):
                for x in sorted(v[2]):
                    print(f"  {capo} · {k}: {x}")
    for x in D:
        print("FALLITA", x)
    print("prova_mappe_punti:", "riuscita" if not D else f"{len(D)} problemi")
    sys.exit(1 if D else 0)


if __name__ == "__main__":
    main()
