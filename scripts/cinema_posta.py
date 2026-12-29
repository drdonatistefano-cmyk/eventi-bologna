#!/usr/bin/env python3
"""Programmi dei cinema arrivati per posta (28/12/2026: Pianeta Cinema di Nardò e Il Portico di Firenze li mandano ogni settimana).

Fonte: dati/cinema_dalla_posta.json, elenco di {cartella, sala (id), nome, dal, al, da, quando, film: [{titolo, orari}]}.
Nei giorni «dal–al» il programma mandato dal cinema SOSTITUISCE quello letto in rete, per quella sala sola (REGOLE: chi ci
scrive ha la precedenza). Un film può avere «giorni»: {data: [orari]} quando gli orari non sono uguali tutti i giorni.
Lo applica cinema_auto.py a ogni giro; a mano:

  python3 scripts/cinema_posta.py applica lecce     # riscrive lecce/dati/cinema.json e lecce/cinema.js
"""
import datetime, html, json, os, re, subprocess, sys, unicodedata

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(RADICE, "dati", "cinema_dalla_posta.json")


def chiave(s):   # la stessa di cinema_auto.chiave
    s = unicodedata.normalize("NFD", html.unescape(s).lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def leggi(file=FILE):
    return json.load(open(file, encoding="utf-8"))["programmi"] if os.path.exists(file) else []


def applica(d, cartella, oggi, programmi=None):
    """Cambia le sale di d (dati/cinema.json). → quante sale."""
    n, o = 0, oggi.isoformat()
    for p in leggi() if programmi is None else programmi:
        if p["cartella"] != cartella or p["al"] < o:
            continue
        s = next((x for x in d["sale"] if x["id"] == p["sala"] and chiave(x["nome"]) == chiave(p["nome"])), None)
        if not s:
            print(f"::warning::programma per posta di {p['nome']}: sala non trovata in {cartella}")
            continue
        a, b = datetime.date.fromisoformat(p["dal"]), datetime.date.fromisoformat(p["al"])
        giorni = [g.isoformat() for g in (a + datetime.timedelta(k) for k in range((b - a).days + 1)) if g >= oggi]
        for f in s["film"]:   # in quei giorni vale solo ciò che ha mandato il cinema
            f["giorni"] = {g: x for g, x in (f.get("giorni") or {}).items() if g not in giorni}
        per = {chiave(f["titolo"]): f for f in s["film"]}
        for m in p["film"]:
            f = per.get(chiave(m["titolo"]))
            if not f:
                gemello = next((x for y in d["sale"] for x in y["film"] if chiave(x["titolo"]) == chiave(m["titolo"])), {})
                f = {k: v for k, v in gemello.items() if k not in ("orari", "giorni", "biglietti", "versione")}
                f.update({"titolo": m["titolo"], "giorni": {}, "versione": "", "genere": f.get("genere", ""), "regia": f.get("regia", "")})
                link = next((x["biglietti"] for x in s["film"] if x.get("biglietti")), "")
                if link: f["biglietti"] = link
                s["film"].append(f); per[chiave(m["titolo"])] = f
            for k in ("durata", "regia", "interpreti"):   # scritti nel programma del cinema: riempiono solo i campi vuoti
                if m.get(k) and not f.get(k): f[k] = m[k]
            if m.get("versione"): f["versione"] = m["versione"]   # es. le proiezioni in lingua originale, scritte dal cinema
            for g in giorni:
                x = sorted(m["giorni"].get(g, []) if m.get("giorni") else m["orari"])
                if x: f["giorni"][g] = x
        for f in s["film"]: f["orari"] = f["giorni"].get(o, [])
        s["film"] = [f for f in s["film"] if f["giorni"]]
        n += 1
        if programmi is None and any(not f.get("genere") for f in s["film"]):   # i dati del film dalle altre città
            import glob, film_a_mano
            altri = []
            for x in glob.glob(os.path.join(RADICE, "*", "cinema.js")) + [os.path.join(RADICE, "cinema.js")]:
                try: altri.append(film_a_mano._leggi_js(x)[2])
                except Exception as e: print(f"avviso: {x} non letto ({type(e).__name__})")
            film_a_mano.gemelli([d] + altri)
    return n


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "applica": print(__doc__); sys.exit(2)
    c = sys.argv[2]; cart = RADICE if c == "bologna" else os.path.join(RADICE, c)
    dati = os.path.join(cart, "dati", "cinema.json"); d = json.load(open(dati, encoding="utf-8"))
    from zoneinfo import ZoneInfo
    print("sale cambiate:", applica(d, c, datetime.datetime.now(ZoneInfo("Europe/Rome")).date()))
    json.dump(d, open(dati, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(subprocess.run([sys.executable, os.path.join(RADICE, "scripts", "cinema.py"), dati, os.path.join(cart, "cinema.js")]).returncode)
