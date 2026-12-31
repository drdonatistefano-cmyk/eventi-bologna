"""Impronte dei file dei dati, per far scaricare al telefono solo i file cambiati (8/11/2026).

Uso: python3 scripts/versioni.py
Scrive versioni.js nella cartella principale (Bologna) e in ogni cartella di città (milano/):
window.ACH_VERSIONI={"eventi":"<impronta>","serate":"…","mostre":"…","cinema":"…"}
La pagina carica versioni.js sempre fresco (è piccolissimo) e poi i file dei dati con ?h=<impronta>:
finché un file non cambia, il telefono usa la copia che ha già, senza riscaricarla.
Se versioni.js manca o è incompleto, la pagina torna al metodo di prima (numero che cambia ogni 10 minuti).
Dal 14/11 al 3/12/2026 scriveva le impronte anche dentro la guida di prima (marcatore /*V0*/); la guida è stata eliminata.
Lo lanciano i flussi che scrivono i dati (cinema, serate) e il flusso «Versioni dei dati» a ogni push.
"""
import hashlib
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)

FILE = ["eventi", "eventi-presto", "eventi-resto", "serate", "mostre", "cinema", "incontri", "visite", "conteggi"]
PRIMA = ["eventi", "eventi-presto", "serate", "mostre"]
GIORNI_PRESTO = 14   # 18/11/2026: all'apertura arrivano solo i prossimi 14 giorni (eventi-presto.js), il resto dopo   # dal 14/11/2026 le loro impronte stanno anche in index.html (marcatore /*V0*/…/*V0*/)
CARTELLE = [c or "." for n, c in _CC.TUTTE.values()] + ["italia"]   # 28/11/2026: tutte le città; 10/12/2026: e «Tutta Italia» (italia.py)


def impronta(percorso):
    with open(percorso, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


NON_IN_PAGINA = ("disp_verificata",)   # campi che la pagina non usa mai


def per_pagina(e):
    """l'evento come serve alla pagina: senza campi vuoti e senza quelli che la pagina non legge"""
    if not isinstance(e, dict):
        return e
    return {k: v for k, v in e.items() if v not in ("", None, [], {}) and k not in NON_IN_PAGINA}


def dividi_eventi(d):
    """18/11/2026: eventi.js resta il file vero (lo scrivono i flussi e il giro del lunedì). Da lì si ricavano
    eventi-presto.js (quello che si vede nei prossimi 14 giorni, arriva all'apertura) ed eventi-resto.js (tutto il
    resto, arriva a pagina già visibile). I due file insieme sono sempre esattamente eventi.js, qualunque giorno li si
    apra: la divisione cambia solo che cosa arriva prima. Riscritti solo se cambiano."""
    import datetime
    from zoneinfo import ZoneInfo
    src = os.path.join(d, "eventi.js")
    if not os.path.exists(src):
        return
    t = open(src, encoding="utf-8").read()
    try:
        dati = json.loads(t[t.index("{"):t.rindex("}") + 1])
    except Exception as e:
        print("eventi.js non leggibile, non divido:", d, e)
        return
    oggi = datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    a, b = oggi.isoformat(), (oggi + datetime.timedelta(days=GIORNI_PRESTO - 1)).isoformat()
    tutti = dati.get("eventi") or []
    presto = [e for e in tutti if isinstance(e, dict) and (e.get("data") or "") <= b and (e.get("fino") or e.get("data") or "") >= a]
    ids = {id(e) for e in presto}
    resto = [e for e in tutti if id(e) not in ids]
    # 8/12/2026 (Stefano: «velocizza il sito»): nei due file per la pagina niente campi vuoti (l'11% del file) né campi che la
    # pagina non legge; la pagina li legge sempre con un valore di riserva (e.rassegna||""). eventi.js resta intero.
    presto, resto = [per_pagina(e) for e in presto], [per_pagina(e) for e in resto]
    testa = {k: v for k, v in dati.items() if k != "eventi"}
    uscite = {
        "eventi-presto.js": "window.EVENTI_DATA=" + json.dumps({**testa, "parziale": True, "fino_a": b, "eventi": presto},
                                                               ensure_ascii=False, separators=(",", ":")) + ";\n",
        "eventi-resto.js": "window.EVENTI_RESTO=" + json.dumps({**testa, "dal": a, "eventi": resto},
                                                               ensure_ascii=False, separators=(",", ":")) + ";\n",
    }
    for nome, testo in uscite.items():
        dest = os.path.join(d, nome)
        if not os.path.exists(dest) or open(dest, encoding="utf-8").read() != testo:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(testo)
            print("diviso", os.path.relpath(dest, os.path.dirname(d)) if d != "." else nome, len(presto) if "presto" in nome else len(resto), "eventi")


def conteggi_italia(base):
    """12/12/2026 (Stefano: «velocità della guida in rosso»): italia/conteggi.js, i numeri delle sezioni della pagina Italia
    mentre eventi-resto, cinema e visite arrivano solo quando servono. Li conta scripts/conteggi_italia.js con le stesse
    funzioni della pagina; senza node il file manca e la pagina Italia carica tutto come prima."""
    import shutil, subprocess
    if not shutil.which("node"):
        print("conteggi Italia: node non c'è, la pagina Italia carica tutto come prima")
        return
    r = subprocess.run(["node", os.path.join(base, "scripts", "conteggi_italia.js"), base], capture_output=True, text=True)
    print((r.stdout or r.stderr).strip())



_IND = None


def indirizzi():
    """12/12/2026 (Stefano: «metti tutto su mappa con indirizzo»): «luogo|comune» → «Via X 12», dagli indirizzi scritti a
    mano, poi da OpenStreetMap per nome (indirizzi_luoghi.json), poi da OpenStreetMap dal punto (indirizzi_dal_punto.json)."""
    global _IND
    if _IND is not None: return _IND
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati")
    _IND = {}
    for n in ("indirizzi_dal_punto.json", "indirizzi_luoghi.json", "indirizzi_manuali.json"):   # l'ultimo vale sopra gli altri
        p = os.path.join(base, n)
        if not os.path.exists(p): continue
        for k, v in json.load(open(p, encoding="utf-8")).items():
            if k.startswith("_") or not isinstance(v, dict) or not v.get("via"): continue
            _IND[k.lower()] = (v["via"] + (" " + v["civico"] if v.get("civico") else "")).strip()
    # 31/12/2026 (Rerum, Livorno: 32/B scritto dalla galleria, rimesso a «34» dal punto della mappa): l'indirizzo scritto dalla sede vale su tutti
    p = os.path.join(base, "dalla_posta.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        for v in [a.get("mostra") for a in d.get("mostre") or []] + [a.get("evento") for a in d.get("aggiunte") or []]:
            if isinstance(v, dict) and v.get("indirizzo") and (v.get("sede") or v.get("luogo")) and v.get("citta"):
                _IND[f"{v.get('sede') or v.get('luogo')}|{v['citta']}".lower()] = v["indirizzo"].strip()
    return _IND


def metti_indirizzi(d, capo):
    """Scrive il campo «indirizzo» in ogni voce dei file dei dati della cartella d, se il luogo ha un indirizzo noto."""
    I = indirizzi()
    for f, chiavi in (("eventi", ("eventi",)), ("serate", ("serate",)), ("mostre", ("mostre",)), ("incontri", ("incontri",)),
                      ("visite", ("visite",))):
        p = os.path.join(d, f + ".js")
        if not os.path.exists(p): continue
        s = open(p, encoding="utf-8").read()
        try: i = s.index("="); dati = json.loads(s[i + 1:].rstrip().rstrip(";"))
        except Exception: continue
        cambiati = 0
        for k in chiavi:
            for e in dati.get(k) or []:
                luogo = e.get("luogo") or e.get("sede") or ""
                citta = e.get("citta") or capo
                ind = I.get(f"{luogo}|{citta}".lower()) or I.get(f"{luogo}|{capo}".lower())
                if ind and e.get("indirizzo") != ind:
                    e["indirizzo"] = ind; cambiati += 1
        if cambiati:
            open(p, "w", encoding="utf-8").write(s[:i + 1] + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n")

def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for c in CARTELLE:   # 12/12/2026: prima gli indirizzi nelle province, così entrano anche in «Tutta Italia»
        if c != "italia" and os.path.isdir(os.path.join(base, c)):
            capo = next((v.get("capo", v["nome"]) for v in _CC.CITTA.values() if v["cartella"] == c), "Milano" if c == "milano" else "Bologna")
            metti_indirizzi(os.path.join(base, c), capo)
    import italia as _IT   # 10/12/2026 (Stefano: «pubblica la nuova versione»): prima Italia, unione delle province accese
    _IT.scrivi(base)
    for c in CARTELLE:
        d = os.path.join(base, c)
        if not os.path.isdir(d):
            continue
        dividi_eventi(d)
        if c == "italia":
            conteggi_italia(base)
        v = {f: impronta(os.path.join(d, f + ".js")) for f in FILE if os.path.exists(os.path.join(d, f + ".js"))}
        testo = "window.ACH_VERSIONI=" + json.dumps(v, separators=(",", ":")) + ";\n"
        dest = os.path.join(d, "versioni.js")
        vecchio = open(dest, encoding="utf-8").read() if os.path.exists(dest) else ""
        if testo != vecchio:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(testo)
            print("aggiornato", os.path.relpath(dest, base), v)
        else:
            print("invariato", os.path.relpath(dest, base))
        # 3/12/2026: niente più impronte dentro la pagina (la guida di prima con il marcatore /*V0*/ è stata eliminata)


if __name__ == "__main__":
    main()
