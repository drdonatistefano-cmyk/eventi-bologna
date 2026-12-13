#!/usr/bin/env python3
"""Indirizzo di ogni luogo che ha il punto sulla mappa (12/12/2026, Stefano 14:58: «metti tutto su mappa con indirizzo»).

I luoghi di dati/coordinate_luoghi.json con il punto del luogo vero (precisione «luogo») e senza indirizzo in
dati/indirizzi_manuali.json o dati/indirizzi_luoghi.json prendono via, numero, CAP e comune da Nominatim, il servizio di
ricerca di OpenStreetMap, partendo dal punto (una domanda ogni 1,1 secondi, come chiede la sua regola d'uso). Mai dati Google.
Un indirizzo vale solo se il comune che dà OpenStreetMap è quello del luogo (o una sua frazione) e c'è la via; il numero
se manca resta vuoto. Le risposte restano in dati/indirizzi_dal_punto.json e non si richiedono più.

Uso:  python3 scripts/indirizzi_dal_punto.py [--minuti 300]    (rete, nel flusso «Indirizzi dei luoghi»)
      python3 scripts/indirizzi_dal_punto.py --conta           quanti luoghi hanno punto e indirizzo (senza rete)
Prova: scripts/prova_indirizzi_dal_punto.py
"""
import json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, "dati")
OUT = os.path.join(D, "indirizzi_dal_punto.json")
UA = "achevents-indirizzi/1.0 (redazione@achplaces.com)"


def norma(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def carica(n, vuoto):
    p = os.path.join(D, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else vuoto


def gia_noti():
    noti = {k for k in carica("indirizzi_manuali.json", {}) if not k.startswith("_")}
    noti |= set(carica("indirizzi_luoghi.json", {}))
    return noti


def stesso_comune(a, comune_luogo):
    """a: indirizzo di Nominatim; vale se uno dei suoi nomi di comune/frazione è il comune del luogo."""
    nomi = set()
    for k in ("city", "town", "village", "municipality", "hamlet", "suburb", "city_district"):
        # 13/12/2026: nomi doppi nelle zone bilingui («Casteddu/Cagliari», «Bozen - Bolzano»): vale ogni metà
        for n in re.split(r"\s*/\s*|\s+-\s+", a.get(k, "") or ""):
            nomi.add(norma(n))
    return norma(comune_luogo) in nomi


def da_nominatim(a, comune_luogo):
    if not a.get("road") or not stesso_comune(a, comune_luogo): return None
    civ = (a.get("house_number") or "").strip()
    if civ and not re.match(r"^\d{1,4}[A-Za-z]?(/\w{1,3})?$", civ): civ = ""
    return {"via": a["road"], "civico": civ, "cap": a.get("postcode", ""), "comune": comune_luogo,
            "fonte": "OpenStreetMap (Nominatim, dal punto del luogo)"}


def chiede(lat, lon):
    u = "https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&" + urllib.parse.urlencode({"lat": lat, "lon": lon})
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30)).get("address", {})


def conta():
    coo = carica("coordinate_luoghi.json", {}); noti = gia_noti(); dp = carica("indirizzi_dal_punto.json", {})
    luogo = [k for k, v in coo.items() if len(v) > 2 and v[2] == "luogo"]
    con = [k for k in luogo if k in noti or (dp.get(k) or {}).get("via")]
    print(f"luoghi con il punto del luogo: {len(luogo)}; con l'indirizzo: {len(con)}; senza: {len(luogo) - len(con)}")
    return len(luogo), len(con)


def main():
    if "--conta" in sys.argv: conta(); return
    minuti = float(sys.argv[sys.argv.index("--minuti") + 1]) if "--minuti" in sys.argv else 300
    fine = time.time() + minuti * 60
    coo = carica("coordinate_luoghi.json", {}); noti = gia_noti(); out = carica("indirizzi_dal_punto.json", {})
    da_fare = [k for k, v in coo.items() if len(v) > 2 and v[2] == "luogo" and k not in noti and (k not in out or (not out[k].get("via") and out[k].get("v", 1) < 2))]
    print(f"da chiedere: {len(da_fare)}")
    n = 0
    for k in da_fare:
        if time.time() > fine: print("tempo finito: si riprende al prossimo giro"); break
        lat, lon = coo[k][0], coo[k][1]
        try: a = chiede(lat, lon)
        except Exception as ex:
            print("non letto", k, ex); time.sleep(5); continue
        out[k] = da_nominatim(a, k.split("|", 1)[1]) or {"via": "", "nota": "OpenStreetMap non dà una via in quel comune", "v": 2}
        n += 1
        if n % 25 == 0: json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        time.sleep(1.1)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    conta()


if __name__ == "__main__":
    main()
