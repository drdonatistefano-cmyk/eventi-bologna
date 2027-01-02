#!/usr/bin/env python3
"""Controllo di qualità dei dati di TUTTE le città (8/12/2026, Stefano: «fai un ultimo controllo… fai in modo che non
accada più»). Ogni voce è un errore trovato davvero l'8/12; se torna, questo controllo lo dice per nome.

Errori (escono con 1, bloccano le prove):
  - descrizione a metà frase            (478 l'8/12: fonti tagliate a ~150 caratteri; rimedio: testi.chiudi in aggiorna.py)
  - dati grezzi nel testo                ('"TitoloCompleto": …', '{ "Id": …' a Genova)
  - entità o tag HTML nel testo          ('&amp;', '<br>')
  - data rotta                           (data non AAAA-MM-GG, «fino» prima di «data»)
  - doppione                             (stesso titolo, stesso giorno, stesso luogo)
  - riquadro dai crediti non verificato  (crediti_pagine.json: un nome letto da una pagina entra solo dopo il controllo a mano)
  - titolo = nome di una città           (8/12: «Palermo», «Mestre», «Lecce» come titolo, letti dalle pagine-sala del Tacco senza
                                          titolo_dopo_barra; rimedio: titolo_dopo_barra in locali_sito.json)
Avvisi (non bloccano, si contano):
  - descrizione non in italiano          (contata anche come generica da descrizioni.py)
Uso: python3 scripts/qualita_dati.py [--elenco]
"""
import glob, json, os, re, sys, collections
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import testi as TX

GREZZO = re.compile(r'"[A-Za-z_]{2,30}"\s*:|^\s*[{\[]')
HTML = re.compile(r"&(amp|quot|lt|gt|nbsp|#\d+|#x[0-9a-f]+);|</?(br|p|div|span|strong|em|a)\b", re.I)


def leggi(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))


ARTISTI_COME_COMUNI = {"norma", "stella", "ultimo", "bono", "bianco", "delia", "medea", "caravaggio", "tricarico"}   # Tricarico il cantautore (Druso di Ranica, 24/1/2027), non il comune di Matera; Ultimo il cantante; Bono il duo krautrock (Bono/Burattini), non il comune sardo; «Bianco» la commedia in tournée (12/12/2026), non il comune calabrese; 13/12/2026: Delia la cantautrice, «Medea» e «Caravaggio» spettacoli in tournée (comuni delle province nuove)


def _nomi_citta():
    try:
        import citta_cfg as C
        out = set()
        for k in C.TUTTE:
            out.add(C.TUTTE[k][0].lower())
            try: out |= {c.lower() for c in C.comuni(k)}
            except Exception: pass
        # comuni che sono anche nomi d'arte: Ultimo (BZ) è il cantante, entrato con la provincia di Bolzano (10/12/2026)
        return (out | {"mestre", "marghera", "lido", "ostia"}) - ARTISTI_COME_COMUNI
    except Exception:
        return set()
CITTA_NOMI = _nomi_citta()


def controlla(eventi, crediti=None):
    """[(tipo, grave, id, testo)] per una lista di eventi."""
    crediti = crediti or {}
    out, visti = [], collections.Counter()
    for e in eventi:
        i, d = e.get("id", "?"), (e.get("descrizione") or "").strip()
        if d and TX.chiudi(d) != d: out.append(("descrizione a metà frase", True, i, d[-60:]))
        if GREZZO.search(d): out.append(("dati grezzi nel testo", True, i, d[:60]))
        if HTML.search(d + " " + (e.get("artista") or "")): out.append(("entità o tag HTML", True, i, d[:60]))
        if d and not TX.italiano(d): out.append(("descrizione non in italiano", False, i, d[:60]))
        if (e.get("artista") or "").strip().lower() in CITTA_NOMI: out.append(("titolo = nome di una città", True, i, e.get("artista")))
        da, fi = e.get("data") or "", e.get("fino") or e.get("data") or ""
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", da) or not re.fullmatch(r"\d{4}-\d\d-\d\d", fi) or fi < da:
            out.append(("data rotta", True, i, f"{da} → {fi}"))
        visti[(TX.re.sub(r"\W+", " ", (e.get("artista") or "").lower()).strip(), da, (e.get("luogo") or "").lower().strip())] += 1
        k = crediti.get(e.get("fonte") or "")
        if k and k.get("chi") and e.get("chi") == k["chi"] and not (k.get("verificato") or k.get("a_mano")):
            out.append(("riquadro dai crediti non verificato", True, i, k["chi"]))
    for (t, da, lu), n in visti.items():
        if n > 1 and t: out.append(("doppione", True, f"{t[:30]}|{da}", lu[:30]))
    return out


def tutte():
    try:
        crediti = json.load(open(os.path.join(RADICE, "dati", "crediti_pagine.json"), encoding="utf-8"))
    except (OSError, ValueError):
        crediti = {}
    res = {}
    for p in [os.path.join(RADICE, "eventi.js")] + sorted(glob.glob(os.path.join(RADICE, "*", "eventi.js"))):
        nome = os.path.basename(os.path.dirname(p)) if os.path.dirname(p) != RADICE else "bologna"
        res[nome] = controlla(leggi(p)["eventi"], crediti)
    return res


if __name__ == "__main__":
    res = tutte()
    gravi = 0
    conto = collections.Counter()
    for c, v in res.items():
        for tipo, grave, i, t in v:
            conto[(tipo, grave)] += 1
            gravi += grave
            if "--elenco" in sys.argv or grave: print(f"{'ERRORE' if grave else 'avviso'}  {c} {i}: {tipo} · {t}")
    for (tipo, grave), n in sorted(conto.items()):
        print(f"{'ERRORI' if grave else 'avvisi'} «{tipo}»: {n}")
    print(f"qualità dei dati: {gravi} errori in {len(res)} città")
    sys.exit(1 if gravi else 0)
