#!/usr/bin/env python3
"""Fonti standard di ogni provincia (8/12/2026, Stefano: «le impostazioni di ricerca degli eventi, spettacoli e quant'altro
siano omogenee, plug and play ogni volta che si aggiunge una provincia»).
Ogni provincia ha le stesse fonti di base in dati/locali_sito.json:
  - Il Tacco di Bacco: concerti, spettacoli, classica, vita notturna, jazz, cabaret, danza, musical (le mostre del Tacco le
    legge tacco_mostre in scripts/eventi_auto.py per ogni città che ha il Tacco);
  - Xceed: serate e club (pagine degli eventi, JSON-LD);
  - Mentelocale: agenda della provincia (11/12/2026), spettacoli e concerti nei luoghi più piccoli.
Il nome della città negli indirizzi è il capoluogo in minuscolo (eccezioni e fonti assenti in dati/fonti_standard.json).
Le voci esistenti non si toccano; si aggiungono solo quelle che mancano. Lo chiama scripts/nuova_provincia.py.
uso: python3 scripts/fonti_standard.py [sigle…] [--prova]   (senza sigle: tutte le province di scripts/citta_cfg.py)"""
import json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as CC
LOC, STD = os.path.join(R, "dati", "locali_sito.json"), os.path.join(R, "dati", "fonti_standard.json")
ESC = "(?i)mercatin|sagra|visita guidata|escursion|laborator|scuol|corso di|degustazion|presentazione del libro|mostra"
TACCO = [("concerti", {"misto": True}), ("spettacoli", {"genere": "Teatro"}), ("classica-lirica-sinfonica", {"genere": "Classica"}),
         ("nightlife", {"genere": "Serate e club"}), ("jazz", {"genere": "Jazz"}), ("cabaret", {"genere": "Teatro", "tipo": "Comicità"}),
         ("danza", {"genere": "Teatro", "tipo": "Danza"}), ("musical", {"genere": "Teatro", "tipo": "Musical"})]


def slugify(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def slug(sigla, quale, cfg):
    o = (cfg.get("slug") or {}).get(sigla, {}).get(quale)
    if o: return o
    nome = CC.TUTTE[sigla][0]
    return slugify(nome.split("-")[0])


def voci(sigla, cfg):
    senza = set((cfg.get("senza") or {}).get(sigla, []))
    out = []
    if "tacco" not in senza:
        t = slug(sigla, "tacco", cfg)
        for cat, x in TACCO:
            e = {"nome": f"Il Tacco di Bacco – {cat}", "comune": "", "citta": sigla, "metodo": "jsonld", "url": f"https://iltaccodibacco.it/{t}/{cat}/",
                 "luogo_da_evento": True, "titolo_dopo_barra": True, "escludi": ESC, "standard": True}
            e.update(x); out.append(e)
    if "xceed" not in senza:
        x = slug(sigla, "xceed", cfg)
        out.append({"nome": "Xceed – serate e club", "comune": "", "citta": sigla, "metodo": "elenco", "url": f"https://xceed.me/it/{x}/events",
                    "link": f"/it/{x}/event/", "max": 80, "luogo_da_evento": True, "standard": True,
                    "escludi": "(?i)brunch|aperitiv|cena|pranzo|menu|tartufo|degustazion|food|wine|podcast|laborator|corso di"})
    if "mentelocale" not in senza and "mentelocale" not in cfg.get("spente", {}):   # 11/12/2026 (Stefano 22:21 e 22:31: gli schemi di ricerca per tutte le province)
        m = slug(sigla, "mentelocale", cfg)
        out.append({"nome": "Mentelocale – agenda della provincia", "comune": "", "citta": sigla, "metodo": "elenco",
                    "url": [f"https://www.mentelocale.it/{m}/", f"https://www.mentelocale.it/{m}/eventi/weekend/"],
                    "link": f"/{m}/\\d+-[a-z0-9-]+\\.htm", "max": 80, "luogo_da_evento": True, "standard": True, "titolo_taglia": TAGLIA_ML,
                    "escludi": ESC + "|itinerar|candlelight|\\blab\\b|garden|luminari|presepe|tombola|fiera|villaggio|village|pattinaggio|menu|esplora|museo|patrimonio|parco a tema|riapert|mercat|outlet|aperitiv|cena|degust"})
    if sigla in SICILIA and "balarm" not in senza and "balarm" not in cfg.get("spente", {}):   # 12/12/2026: agenda siciliana, pagine per provincia (sonda dell'11/12)
        b = slug(sigla, "balarm", cfg); a = "ad" if b[:1] in "aeiou" else "a"
        out.append({"nome": "Balarm – eventi della provincia", "comune": "", "citta": sigla, "metodo": "elenco",
                    "url": [f"https://www.balarm.it/tutti-gli-eventi-{a}-{b}-e-provincia-della-prossima-settimana",
                            f"https://www.balarm.it/tutti-gli-eventi-{a}-{b}-e-provincia-di-domani"],
                    "link": "/eventi/[a-z0-9-]+-\\d+", "max": 80, "luogo_da_evento": True, "standard": True,
                    "escludi": ESC + "|itinerar|candlelight|\\blab\\b|garden|luminari|presepe|tombola|fiera|villaggio|village|pattinaggio|menu|esplora|museo|patrimonio|parco a tema|riapert|mercat|outlet|aperitiv|cena|degust"})
    # 24/12/2026: biglietterie e agende nazionali (dati/fonti_standard.json, «nazionali» con «accesa»: true): una pagina per
    # tutta Italia, letta una volta per giro da scripts/agende_nazionali.py; qui ogni provincia ha la sua voce, che tiene
    # solo gli eventi coi comuni della provincia
    for n in cfg.get("nazionali") or []:
        if not n.get("accesa") or n.get("id") in senza: continue
        if n.get("solo_province") and sigla not in n["solo_province"]: continue   # 31/12/2026: un'agenda di una regione sola
        e = {"nome": n["nome"], "comune": "", "citta": sigla, "metodo": "nazionale", "leggi_come": n.get("leggi_come") or n["metodo"], "url": n["url"],
             "luogo_da_evento": True, "comune_obbligatorio": True, "misto": True, "standard": True, "escludi": n.get("escludi") or ESC}
        e.update({k: n[k] for k in ("peso", "pagine", "link", "max", "dai_fatti", "solo_nel_giro") if k in n}); out.append(e)
    return out


SICILIA = {"pa", "ct", "me", "sr", "rg", "tp", "ag", "cl", "en"}


TAGLIA_ML = '(?i)(?:,|:)\\s+(?:spettacolo|commedia|concerto|opera|lezione-spettacolo|monologo|musical|tragedia|reading|recital|il nuovo spettacolo|lo spettacolo|un concerto|uno spettacolo)\\b.*$'   # 12/12/2026: titoli di Mentelocale senza la coda «, spettacolo con…»


def mancanti(sigla, L, cfg):
    have = {e["nome"] for e in L.get(sigla, [])}
    return [e for e in voci(sigla, cfg) if e["nome"] not in have]


def applica(sigle=None, prova=False):
    L = json.load(open(LOC, encoding="utf-8")); cfg = json.load(open(STD, encoding="utf-8"))
    sigle = sigle or list(CC.TUTTE)
    agg = {}
    for s in sigle:
        m = mancanti(s, L, cfg)
        if m: agg[s] = len(m); L.setdefault(s, []).extend(m)
    if not prova: json.dump(L, open(LOC, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return agg


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    r = applica(a or None, prova="--prova" in sys.argv)
    print("Fonti standard aggiunte:", r or "nessuna (tutte le province sono già complete)")
