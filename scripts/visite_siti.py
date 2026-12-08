#!/usr/bin/env python3
"""Visite guidate lette dai siti (8/12/2026, Stefano: «Fai anche una ricerca accurata perché ce ne sono molte, anche a
Bologna, Milano, Roma, Napoli, pieno di visite guidate»).

Configurazione: dati/visite_fonti.json → {"bo": [ {...}, ... ], ...}, voci nello stesso formato di dati/locali_sito.json
(nome, comune, metodo tribe|ics|jsonld|elenco, url, link, scopri, max, luogo_da_evento, solo, escludi…): le legge
locali_sito.leggi(). In più:
  luogo    luogo da scrivere sulla scheda quando la pagina non lo dice (predefinito: «nome»)
Ogni visita trovata va in dati/visite_siti_<sigla>.json; poi visite.scrivi() rifà visite.js unendo portali, siti e
dati/visite_a_mano.json (e togliendo le visite a mostre che sono già nelle Mostre).

Uso (rete: nel flusso «Incontri automatici», dopo gli incontri):
    python3 scripts/visite_siti.py --citta bo [--citta rm] | --tutte [--prova]
Prova: scripts/prova_visite_siti.py."""
import datetime, json, os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402

FONTI = os.path.join(R, "dati", "visite_fonti.json")
SITI = os.path.join(R, "dati", "visite_siti_{}.json")
VISITA = re.compile(r"(?i)visit[ae]|tour\b|percors|passeggiat|itinerar|aperture? straordinari|alla scoperta|guidat")


def schede(c, eventi, nome_citta):
    """Le visite di una fonte nel formato delle schede di visite.js."""
    out = []
    for e in eventi:
        if c.get("solo_visite", True) and not VISITA.search(e["titolo"] + " " + (e.get("descrizione") or "") + " " + (e.get("categorie") or "")):
            continue
        out.append({"data": e["data"], "fino": e.get("fino") or e["data"], "ora": e.get("ora") or "", "artista": e["titolo"],
                    "luogo": e.get("luogo") or c.get("luogo") or c["nome"], "citta": e.get("comune") or c.get("comune") or nome_citta,
                    "descrizione": e.get("descrizione") or "", "biglietti": e.get("biglietti") or e.get("fonte") or "",
                    "fonte": e.get("fonte") or (c["url"] if isinstance(c["url"], str) else c["url"][0]), "_f": c["nome"]})
    return out


def in_mappa(conf=None, mappa=None):
    """8/12/2026 (Stefano: «organizza tutte le fonti che hai trovato all'interno della mappa, per cui poi diventa
    semplicissimo aggiornare tutte le settimane gratis»): ogni pagina di dati/visite_fonti.json sta anche nella mappa
    delle fonti (dati/fonti.json) con copre ["visite"] e «sorveglia»: true. Restituisce quante pagine ha aggiunto."""
    conf = json.load(open(FONTI, encoding="utf-8")) if conf is None else conf
    pm = os.path.join(R, "dati", "fonti.json")
    m = json.load(open(pm, encoding="utf-8")) if mappa is None else mappa
    noti = {(p["citta"], p["url"].rstrip("/")) for p in m["pagine"]}
    n = 0
    for s, fonti in conf.items():
        if s.startswith("_"): continue
        for c in fonti:
            for u in ([c["url"]] if isinstance(c["url"], str) else c["url"]):
                if not u.startswith("https://") or (s, u.rstrip("/")) in noti: continue
                noti.add((s, u.rstrip("/"))); n += 1
                m["pagine"].append({"citta": s, "nome": c["nome"], "url": u, "tipo": c.get("tipo_mappa", "portale"), "copre": ["visite"],
                                    "sorveglia": True, "note": "visite guidate, lette da scripts/visite_siti.py (dati/visite_fonti.json)"})
    if n and mappa is None:
        json.dump(m, open(pm, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(pm, "a", encoding="utf-8").write("\n")
    return n


def main(a):
    import locali_sito as LS
    import visite
    conf = json.load(open(FONTI, encoding="utf-8")) if os.path.exists(FONTI) else {}
    if "--prova" not in a: print(f"mappa delle fonti: {in_mappa(conf)} pagine di visite aggiunte")
    sigle = [s for s in conf if not s.startswith("_")] if "--tutte" in a else [a[i + 1] for i, x in enumerate(a) if x == "--citta"]
    for s in sigle:
        fonti = conf.get(s, [])
        if not fonti: continue
        nome = CC.TUTTE[s][0]
        tutte, esiti = [], []
        for c, (ev, esito, dt) in zip(fonti, LS.leggi_tutti([dict(c, citta=s) for c in fonti])):
            v = schede(c, ev, nome)
            esiti.append(f"{c['nome']}: {len(v)} visite ({esito}, {dt:.0f}s)")
            tutte += v
        print(f"{s}: " + " · ".join(esiti), flush=True)
        if "--prova" in a:
            for v in tutte[:30]: print("   ", v["data"], v["ora"] or "--:--", v["artista"][:60], "|", v["luogo"][:30])
            continue
        # una fonte che stavolta non ha dato nulla tiene le sue visite ancora future (come gli incontri)
        try: vecchie = json.load(open(SITI.format(s), encoding="utf-8"))
        except (OSError, ValueError): vecchie = []
        ok = {v["_f"] for v in tutte}
        oggi = datetime.date.today().isoformat()
        tutte += [v for v in vecchie if v.get("_f") not in ok and (v.get("fino") or v["data"]) >= oggi]
        json.dump(tutte, open(SITI.format(s), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        visite.scrivi(s)


if __name__ == "__main__":
    main(sys.argv[1:])
