#!/usr/bin/env python3
"""Resa delle fonti (8/12/2026, Stefano: «le ricerche del lunedì siano sempre a costo basso e super efficaci»).
Dopo ogni giro della lettura automatica legge dati/auto_<sigla>.json (fonti → «siti dei locali») e tiene in
dati/resa_fonti.json gli ultimi 10 giri di ogni fonte: eventi sul sito e secondi spesi. Una fonte che ha dato 0 eventi negli
ultimi giri (almeno 3, lungo almeno 7 giorni) va in dati/fonti_in_pausa.json e il giro normale la salta (scripts/locali_sito.py, config()). Nella prima
settimana di ogni mese le fonti in pausa si rileggono tutte: chi torna a dare eventi esce da sola dalla pausa.
Stampa il riassunto: fonti attive, in pausa, secondi risparmiati.
uso: python3 scripts/resa_fonti.py [sigle…]   (senza sigle: tutte quelle con dati/auto_<sigla>.json)"""
import datetime, glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESA, PAUSA = os.path.join(R, "dati", "resa_fonti.json"), os.path.join(R, "dati", "fonti_in_pausa.json")
GIRI, VUOTI = 10, 3
GIORNI_VUOTI = 7   # 30/12/2026: col giro di ogni giorno 3 giri vuoti sono 3 giorni, troppo pochi (prima, lunedì e giovedì, erano 7)


def carica(p, vuoto):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return vuoto


def aggiorna(sigle, resa, oggi):
    for s in sigle:
        a = carica(os.path.join(R, "dati", f"auto_{s}.json"), {})
        rep = (a.get("fonti") or {}).get("siti dei locali") or {}
        data = a.get("data") or oggi
        for nome, v in rep.items():
            nome = nome.replace(" (2)", "")
            st = resa.setdefault(s, {}).setdefault(nome, [])
            if st and st[-1]["data"][:10] == data[:10]: st.pop()   # 8/12/2026: un giro al giorno (le prove ripetute non contano)
            st.append({"data": data, "sul_sito": int(v.get("sul_sito") or 0), "secondi": int(v.get("secondi") or 0), "esito": str(v.get("esito", ""))[:40]})
            del st[:-GIRI]
    return resa


def circuiti():
    """26/12/2026: i circuiti regionali non vanno mai in pausa (una provincia oggi senza date può averne a ottobre, e la
    pagina si legge comunque per le altre province della regione)."""
    conf = carica(os.path.join(R, "dati", "locali_sito.json"), {})
    return {c["nome"] for v in conf.values() if isinstance(v, list) for c in v if c.get("metodo") in ("circuito", "atcl", "ertfvg", "modello")}


def vuota_da(st):
    """giorni coperti dai giri vuoti di fila in fondo alla storia (0 se l'ultimo ha dato eventi o ha avuto un errore)"""
    v = []
    for x in reversed(st):
        if x["sul_sito"] or not str(x.get("esito", "ok")).startswith("ok"): break
        v.append(datetime.date.fromisoformat(x["data"][:10]))
    return (v[0] - v[-1]).days if v else 0


def in_pausa(resa, mai=None, gia=None):
    """gia = le fonti già in pausa: ci restano finché non danno eventi, anche se la loro storia copre meno di 7 giorni"""
    gia = gia or {}
    pausa, mai = {}, circuiti() if mai is None else mai
    for s, fonti in resa.items():
        for nome, st in fonti.items():
            # 27/12/2026: una fonte che non costa tempo (Oooh.events: una pagina per tutta Italia, letta una volta) non va in
            # pausa: non si risparmia niente e la provincia perdeva le date nuove fino al mese dopo. Un errore non è una fonte vuota: Erios e Palazzo Minerva, il cui errore era già
            # corretto il 26/12, restavano spenti perché in pausa
            if nome not in mai and len(st) >= VUOTI and (vuota_da(st) >= GIORNI_VUOTI or nome in gia.get(s, [])) and all(x["sul_sito"] == 0 and str(x.get("esito", "ok")).startswith("ok") for x in st[-VUOTI:]) and sum(x.get("secondi") or 0 for x in st[-VUOTI:]) > 1:
                pausa.setdefault(s, []).append(nome)
    return {s: sorted(v) for s, v in pausa.items()}


def riassunto(resa, pausa):
    tot = sum(len(f) for f in resa.values()); np = sum(len(v) for v in pausa.values())
    sec = sum(st[-1]["secondi"] for s, v in pausa.items() for n in v for st in [resa[s][n]])
    return f"Resa delle fonti: {tot} fonti seguite, {tot - np} attive, {np} in pausa (0 eventi per almeno {GIORNI_VUOTI} giorni), circa {sec} secondi risparmiati a giro"


if __name__ == "__main__":
    oggi = datetime.date.today().isoformat()
    sigle = sys.argv[1:] or sorted(os.path.basename(p)[5:7] for p in glob.glob(os.path.join(R, "dati", "auto_??.json")))
    resa = aggiorna(sigle, carica(RESA, {}), oggi)
    pausa = in_pausa(resa, gia=carica(PAUSA, {}))
    json.dump(resa, open(RESA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(pausa, open(PAUSA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(riassunto(resa, pausa))
