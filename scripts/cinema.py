#!/usr/bin/env python3
"""Controlla dati/cinema.json e scrive cinema.js per la scheda Cinema.
Uso: python3 scripts/cinema.py [dati/cinema.json] [cinema.js]
Schema: {aggiornato, giorno_orari (AAAA-MM-GG), sale:[{id,nome,citta,indirizzo,tipo,sito,fonte,
         film:[{titolo,orari:["HH:MM"],versione,genere,regia}]}]}
tipo ammessi: Multisala, D'essai, Cineteca, Sala di comunità, Arena."""
import json, re, sys, datetime
src = sys.argv[1] if len(sys.argv) > 1 else "dati/cinema.json"
out = sys.argv[2] if len(sys.argv) > 2 else "cinema.js"
d = json.load(open(src, encoding="utf-8"))
ERR, AVV = [], []
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
try:
    from zoneinfo import ZoneInfo
    OGGI = datetime.datetime.now(ZoneInfo("Europe/Rome")).date().isoformat()
except Exception:
    OGGI = datetime.date.today().isoformat()
TIPI = {"Multisala", "D'essai", "Cineteca", "Sala di comunità", "Arena"}
for k in ("aggiornato", "giorno_orari"):
    if not ISO.match(d.get(k, "")): ERR.append(f"{k} mancante o non AAAA-MM-GG")
ids = set()
for s in d.get("sale", []):
    n = s.get("nome") or "?"
    if not s.get("nome"): ERR.append("sala senza nome")
    if s.get("id") in ids: ERR.append(f"id ripetuto {s.get('id')}")
    ids.add(s.get("id"))
    if s.get("tipo") not in TIPI: ERR.append(f"{n}: tipo «{s.get('tipo')}» non ammesso")
    for u in (s.get("sito"), s.get("fonte"), s.get("biglietti")):
        if u and not u.startswith("https://"): ERR.append(f"{n}: link non https {u}")
    if not (s.get("sito") or s.get("fonte")): AVV.append(f"{n}: nessun link al programma")
    for f in s.get("film", []):
        if not f.get("titolo"): ERR.append(f"{n}: film senza titolo")
        if f.get("biglietti") and not f["biglietti"].startswith("https://"): ERR.append(f"{n} / {f.get('titolo')}: link biglietti non https")
        if "\\u00" in f.get("biglietti", "") or "&amp;" in f.get("biglietti", ""): ERR.append(f"{n} / {f.get('titolo')}: link biglietti con caratteri non decodificati (\\u0026)")
        o = f.get("orari", [])
        bad = [x for x in o if not re.match(r"^\d{1,2}:\d{2}$", x)]
        if bad: ERR.append(f"{n} / {f.get('titolo')}: orari non validi {bad}")
        f["orari"] = sorted(set(x for x in o if x not in bad), key=lambda x: (int(x.split(':')[0]), x))
        # 29/12/2026: 324 film di sale non rilette da giorni avevano «giorni» solo passati (Oceania 2 a Castiglione dei Pepoli: 6/12) e
        # «orari» di quell'ultimo giorno: tolto il giorno passato restavano gli orari soli e la guida li dava per «Oggi». Se i
        # giorni ci sono ma nessuno arriva al giorno degli orari, quegli orari sono vecchi
        if isinstance(f.get("giorni"), dict) and f["giorni"] and max(f["giorni"]) < max(OGGI, d.get("giorno_orari", "")): f["orari"] = []; f["giorni"] = {}
        # 28/12/2026: 350 film avevano solo «orari», senza il giorno: dopo mezzanotte, fino al giro del mattino, risultavano «Oggi»
        # con gli orari di ieri. Gli orari sono quelli di «giorno_orari»: si scrive il giorno
        if f["orari"] and not f.get("giorni") and ISO.match(d.get("giorno_orari", "")): f["giorni"] = {d["giorno_orari"]: list(f["orari"])}
        g = f.get("giorni") or {}
        if isinstance(g, dict):   # 20/12/2026: i giorni passati non restano (a Bologna c'erano ancora proiezioni del 6/12)
            for k in [k for k in g if ISO.match(k) and k < OGGI]: del g[k]
        if not isinstance(g, dict): ERR.append(f"{n} / {f.get('titolo')}: giorni deve essere un oggetto data → orari")
        else:
            for k, v in list(g.items()):
                if not ISO.match(k) or not isinstance(v, list) or any(not re.match(r"^\d{1,2}:\d{2}$", x) for x in v):
                    ERR.append(f"{n} / {f.get('titolo')}: giorno non valido {k}: {v}")
                else: g[k] = sorted(set(v), key=lambda x: (int(x.split(':')[0]), x))
try:
    g = datetime.date.fromisoformat(d.get("giorno_orari", ""))
    if (datetime.date.today() - g).days > 7: AVV.append(f"orari vecchi di {(datetime.date.today()-g).days} giorni")
except ValueError: pass
# un film senza nemmeno un orario non si pubblica (resta in dati/cinema.json, il giro dopo lo rilegge)
for s in d.get("sale", []): s["film"] = [f for f in s.get("film") or [] if f.get("orari") or f.get("giorni") or not isinstance(f.get("giorni"), dict)]
con = [s for s in d.get("sale", []) if s.get("film")]
print(f"{len(d.get('sale', []))} sale, {len(con)} con film, "
      f"{len({f['titolo'].lower() for s in con for f in s['film']})} film distinti")
for a in AVV: print("AVVISO:", a)
if ERR:
    for e in ERR: print("ERRORE:", e)
    sys.exit(1)
open(out, "w", encoding="utf-8").write("/* Programmazione dei cinema: generato da scripts/cinema.py */\nwindow.CINEMA_DATA="
    + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("scritto", out)
