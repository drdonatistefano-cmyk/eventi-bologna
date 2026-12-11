#!/usr/bin/env python3
"""Overture Maps per i luoghi senza punto preciso (9/12/2026, Stefano 20:46: «tutti i locali che non hanno un luogo …
prendi gli indirizzi e colloca tutto sulla mappa»; regola del 9/12 17:22: se un metodo non basta, se ne prova un altro).

Overture Maps Foundation (Linux Foundation) pubblica gratis, con licenza aperta, i luoghi di tutto il mondo (nome, punto,
indirizzo): un elenco diverso da OpenStreetMap e Wikidata, che spesso ha i locali, i cinema e le gallerie che mancano là.

Per ogni provincia: i luoghi che nell'ultimo giro sono rimasti al centro del comune (dati/coordinate_luoghi.json, «comune»),
la scatola della provincia (dai punti di dati/osm_luoghi_<sigla>.json), i luoghi di Overture in quella scatola letti con il
programma ufficiale «overturemaps» (pip install overturemaps). Si tengono solo quelli col nome simile a un luogo cercato:
dati/overture_<sigla>.json = [{"nome", "lat", "lon", "comune", "via"}]. Lo legge scripts/coordinate_luoghi.py (overture()).

Uso (nel flusso «Coordinate dei luoghi», prima del calcolo): python3 scripts/overture_luoghi.py [sigle…]
"""
import datetime
import hashlib
import json, os, re, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(R, "dati")
sys.path.insert(0, os.path.join(R, "scripts"))


def scatola(sigla):
    p = os.path.join(DATI, f"osm_luoghi_{sigla}.json")
    if not os.path.exists(p):
        return None
    pt = [(o["lat"], o["lon"]) for o in json.load(open(p, encoding="utf-8")) if o.get("lat")]
    if len(pt) < 5:
        return None
    la, lo = sorted(x[0] for x in pt), sorted(x[1] for x in pt)
    k = max(1, len(pt) // 200)            # si scartano i punti più estremi (un luogo sbagliato lontano allargherebbe tutto)
    return (lo[k] - 0.03, la[k] - 0.03, lo[-k - 1] + 0.03, la[-k - 1] + 0.03)


def cercati(sigla, capo):
    """Nomi dei luoghi della provincia rimasti al centro del comune (o senza punto)."""
    import coordinate_luoghi as CL
    import citta_cfg as C
    cart = C.TUTTE[sigla][1] or "."
    coord = json.load(open(os.path.join(DATI, "coordinate_luoghi.json"), encoding="utf-8"))
    out = []
    for (luogo, comune) in CL.luoghi_della_citta(cart, capo):
        v = coord.get(f"{luogo}|{comune}")
        if not v or v[2] != "luogo":
            out.append((luogo, comune))
    return out


def riduci(feat):
    pr = feat.get("properties") or {}
    nomi = pr.get("names") or {}
    nome = nomi.get("primary") if isinstance(nomi, dict) else None
    g = feat.get("geometry") or {}
    if not nome or g.get("type") != "Point":
        return None
    ad = (pr.get("addresses") or [{}])[0] or {}
    return {"nome": nome, "lon": round(g["coordinates"][0], 6), "lat": round(g["coordinates"][1], 6),
            "comune": ad.get("locality") or "", "via": ad.get("freeform") or ""}


def leggi(bbox):
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "o.geojsonseq")
        subprocess.run(["overturemaps", "download", "--bbox=" + ",".join(f"{x:.5f}" for x in bbox), "-f", "geojsonseq",
                        "--type=place", "-o", f], check=True, timeout=1500)
        for riga in open(f, encoding="utf-8"):
            riga = riga.strip().lstrip("\x1e")
            if riga:
                try:
                    x = riduci(json.loads(riga))
                except ValueError:
                    continue
                if x:
                    yield x


GIRI = os.path.join(DATI, "overture_giri.json")
GIORNI_VALIDO = 7   # Overture esce una volta al mese: dopo una settimana si rilegge comunque


def impronta(voluti, bbox):
    """Stessi luoghi cercati e stessa scatola = stessa risposta di Overture."""
    testo = json.dumps([sorted(map(list, voluti)), [round(x, 4) for x in bbox]], ensure_ascii=False)
    return hashlib.sha1(testo.encode("utf-8")).hexdigest()[:16]


def gia_letto(giri, sigla, imp, oggi):
    """11/12/2026: ogni giro riscaricava Overture per tutte le province (da 3 a 10 minuti) anche quando i luoghi cercati
    erano gli stessi del giro prima: ora si salta la provincia se impronta uguale, file presente e lettura di meno di 7 giorni."""
    g = giri.get(sigla) or {}
    if g.get("impronta") != imp or not os.path.exists(os.path.join(DATI, f"overture_{sigla}.json")):
        return False
    try:
        return (oggi - datetime.date.fromisoformat(g.get("data", ""))).days < GIORNI_VALIDO
    except ValueError:
        return False


def main(argv):
    import citta_cfg as C
    import coordinate_luoghi as CL
    sigle = argv or list(C.TUTTE)
    oggi = datetime.date.today()
    try:
        giri = json.load(open(GIRI, encoding="utf-8"))
    except (OSError, ValueError):
        giri = {}
    for s in sigle:
        capo = C.TUTTE[s][0]
        voluti = cercati(s, capo)
        b = scatola(s)
        if not voluti or not b:
            print(f"{capo}: niente da cercare" if not voluti else f"{capo}: scatola della provincia non nota", flush=True)
            continue
        imp = impronta(voluti, b)
        if gia_letto(giri, s, imp, oggi):
            print(f"{capo}: stessi {len(voluti)} luoghi del giro del {giri[s]['data']}, Overture non riletto", flush=True)
            continue
        parole = {w for l, _ in voluti for w in CL.parole(l) if w not in CL.GENERICHE and len(w) > 2}
        tenuti = []
        try:
            for x in leggi(b):
                if parole & set(CL.parole(x["nome"])) and any(CL.simile(l, x["nome"]) >= 1 for l, _ in voluti):
                    tenuti.append(x)
        except Exception as ex:  # noqa: BLE001
            print(f"{capo}: Overture non letto ({ex})", flush=True)
            continue
        json.dump(tenuti, open(os.path.join(DATI, f"overture_{s}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"{capo}: {len(voluti)} luoghi cercati, {len(tenuti)} candidati da Overture", flush=True)
        giri[s] = {"impronta": imp, "data": oggi.isoformat()}
        json.dump(giri, open(GIRI, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1:])
