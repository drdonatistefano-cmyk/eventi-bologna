#!/usr/bin/env python3
"""Biglietterie e agende NAZIONALI lette una volta sola per giro (24/12/2026, Stefano: «fai un assessment di tutte le fonti,
vedi se trovi altro e ricontrolla che tutto sia in ordine per un'ottima gestione degli aggiornamenti»).

Una biglietteria nazionale (oooh.events) ha in una pagina gli spettacoli di tutta Italia, col teatro e il comune scritti nei
dati schema.org. Leggerla una volta per provincia sarebbero 107 richieste uguali allo stesso sito: qui si legge UNA volta
(passo «aperture» del flusso «Eventi e mostre automatici»), si scrive dati/agende_nazionali.json e ogni provincia prende i
suoi eventi dal file (lettore «nazionale» di scripts/locali_sito.py: tiene solo i comuni della provincia).

L'elenco delle fonti è in dati/fonti_standard.json, voce «nazionali»: «accesa»: true = entra in ogni provincia
(scripts/fonti_standard.py); senza = solo contata qui nel registro, per decidere se accenderla.
Uso: python3 scripts/agende_nazionali.py        Prova: scripts/prova_agende_nazionali.py"""
import collections, concurrent.futures, datetime, json, os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
STD, OUT = os.path.join(R, "dati", "fonti_standard.json"), os.path.join(R, "dati", "agende_nazionali.json")


def leggi_fonti(fonti, metodi, oggi):
    """{nome: [eventi grezzi futuri con la sede]} e l'elenco degli errori (una fonte che cade non ferma le altre)."""
    out, errori = {}, []
    # 31/12/2026: siti diversi insieme (ognuno resta letto con le sue pause): il passo dura quanto la fonte più lunga
    def una(f):
        try: return metodi[f.get("leggi_come") or f["metodo"]](dict(f)), ""
        except Exception as ex: return None, f"{f['nome']}: {type(ex).__name__}: {str(ex)[:100]}"
    with concurrent.futures.ThreadPoolExecutor(8) as ex: letti = list(ex.map(una, fonti))
    for f, (ev, err) in zip(fonti, letti):
        if err: errori.append(err); continue
        out[f["nome"]] = [e for e in ev if e.get("sede") and (e.get("fino") or e.get("data") or "") >= oggi]
    return out, errori


def comuni_scritti(eventi):
    """L'ultima parte della sede («Teatro San Domenico, Via Verdelli 6, Crema» → Crema): serve solo al conto nel registro."""
    return collections.Counter(e["sede"].split(",")[-1].strip() for e in eventi)


if __name__ == "__main__":
    import locali_sito as LS
    oggi = datetime.date.today().isoformat()
    fonti = (json.load(open(STD, encoding="utf-8")).get("nazionali") or [])
    out, errori = leggi_fonti(fonti, LS.METODI, oggi)
    for n, ev in out.items():
        c = comuni_scritti(ev)
        print(f"{n}: {len(ev)} eventi futuri con la sede, {len(c)} comuni · " + ", ".join(f"{k} {v}" for k, v in c.most_common(25)))
    for e in errori: print("ERRORE", e)
    accese = {f["nome"] for f in fonti if f.get("accesa")}
    json.dump({"_nota": "Scritto da scripts/agende_nazionali.py a ogni giro; lo legge il lettore «nazionale» di scripts/locali_sito.py.",
               "_letto": oggi, "fonti": {n: ev for n, ev in out.items() if n in accese}, "errori": errori},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    sys.exit(1 if errori and not out else 0)
