#!/usr/bin/env python3
"""Copertura comune per comune (7/12/2026, regola base di Stefano: «guarda bene anche che tutti i comuni della provincia siano
coperti … per quanto riguarda cinema, teatri, club, spettacoli»).

Per ogni provincia e per ogni comune ISTAT: quanti cinema, teatri e locali con musica ha il censimento
(dati/censimento_luoghi/<sigla>.json), quanti sono «coperti» (eventi o film nella guida in quel luogo, oppure un lettore in
dati/locali_sito.json, oppure una pagina nella mappa delle fonti dati/fonti.json) e quanti eventi ha la guida in quel comune.
Un luogo senza copertura è un buco da chiudere (giro del lunedì, agenda cittadina, sito del luogo).

Uso:  python3 scripts/copertura_comuni.py            tutte le province accese, riassunto
      python3 scripts/copertura_comuni.py pc pr       solo quelle, con l'elenco dei buchi
      python3 scripts/copertura_comuni.py --md        scrive dati/COPERTURA_COMUNI.md
"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402
from censimento_luoghi import chiave, stesso_nome  # noqa: E402

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = {"cinema": "Cinema", "teatro": "Teatri", "musica": "Club e locali"}
OGGI = datetime.date.today().isoformat()


def js(p, campo):
    if not os.path.exists(p): return []
    t = open(p, encoding="utf-8").read()
    try: return json.loads(t[t.index("=") + 1:].rstrip().rstrip(";")).get(campo, [])
    except Exception: return []


def cartella(s):
    return CC.TUTTE[s][1] or "."


def dati_guida(s):
    c = cartella(s)
    ev = [e for e in js(os.path.join(R, c, "eventi.js"), "eventi") if (e.get("fino") or e.get("data", "")) >= OGGI]
    ev += [e for e in js(os.path.join(R, c, "serate.js"), "serate") if e.get("data", "") >= OGGI]
    sale = [x for x in js(os.path.join(R, c, "cinema.js"), "sale") if x.get("film")]
    return ev, sale


def fonti_nomi(s):
    nomi = [x["nome"] for x in json.load(open(os.path.join(R, "dati", "locali_sito.json"))).get(s, [])]
    try:
        f = json.load(open(os.path.join(R, "dati", "fonti.json")))
        nomi += [p.get("nome", "") for p in f.get("pagine", []) if p.get("citta") == s]
    except Exception:
        pass
    return nomi


def copertura(s):
    p = os.path.join(R, "dati", "censimento_luoghi", f"{s}.json")
    if not os.path.exists(p): return None
    cen = json.load(open(p, encoding="utf-8"))
    luoghi = [x for x in cen.get("luoghi", []) if x.get("cat") in CAT]
    ev, sale = dati_guida(s)
    nomi_fonti = fonti_nomi(s)
    per = {}
    for com in cen.get("comuni") or (CC.comuni(s) if s in CC.CITTA else []):
        per[com] = {"luoghi": {k: 0 for k in CAT}, "coperti": {k: 0 for k in CAT}, "eventi": 0, "buchi": []}
    for e in ev:
        com = e.get("citta") or ""
        k = next((c for c in per if chiave(c) == chiave(com)), None)
        if k: per[k]["eventi"] += 1
    for x in luoghi:
        com = next((c for c in per if chiave(c) == chiave(x.get("comune", ""))), None)
        if not com: continue
        d = per[com]; d["luoghi"][x["cat"]] += 1
        nomi = [x["nome"]] + (x.get("altri_nomi") or [])
        if x["cat"] == "cinema":
            ok = any(any(stesso_nome(n, sl.get("nome", ""), com) for n in nomi) for sl in sale)
        else:
            ok = any(any(stesso_nome(n, e.get("luogo", ""), com) for n in nomi) and chiave(e.get("citta", "")) == chiave(com) for e in ev)
        ok = ok or any(any(stesso_nome(n, f, com) for n in nomi) for f in nomi_fonti)
        if ok: d["coperti"][x["cat"]] += 1
        else: d["buchi"].append(f"{CAT[x['cat']]}: {x['nome']}" + (f" ({x['sito']})" if x.get("sito") else " (senza sito)"))
    return per


def riassunto(s, per, dettagli=False):
    nome = CC.TUTTE[s][0] if s in CC.TUTTE else s
    tot = {k: sum(d["luoghi"][k] for d in per.values()) for k in CAT}
    cop = {k: sum(d["coperti"][k] for d in per.values()) for k in CAT}
    con_luoghi = [c for c, d in per.items() if sum(d["luoghi"].values())]
    scoperti = [c for c in con_luoghi if not per[c]["eventi"] and not sum(per[c]["coperti"].values())]
    righe = [f"## {nome} ({s}) — {len(per)} comuni ISTAT, {len(con_luoghi)} con cinema, teatri o locali; "
             f"{len(scoperti)} di questi senza niente in guida",
             "", "| | luoghi | coperti |", "|---|---|---|"]
    righe += [f"| {CAT[k]} | {tot[k]} | {cop[k]} |" for k in CAT]
    if dettagli:
        righe += ["", "| comune | cinema | teatri | locali | eventi in guida | buchi |", "|---|---|---|---|---|---|"]
        for c in sorted(con_luoghi, key=lambda c: (-len(per[c]["buchi"]), c)):
            d = per[c]
            cel = lambda k: f"{d['coperti'][k]}/{d['luoghi'][k]}" if d["luoghi"][k] else ""
            righe.append(f"| {c} | {cel('cinema')} | {cel('teatro')} | {cel('musica')} | {d['eventi']} | "
                         + "; ".join(d["buchi"][:6]) + (" …" if len(d["buchi"]) > 6 else "") + " |")
    return "\n".join(righe)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    attive = json.load(open(os.path.join(R, "dati", "citta_attive.json")))["attive"]
    sigle = a or attive
    out = [f"# Copertura comune per comune — {OGGI}", "",
           "Scritto da `scripts/copertura_comuni.py` (regola base di Stefano del 7/12/2026). «Coperto» = eventi o film in guida in "
           "quel luogo, oppure un lettore o una pagina nella mappa delle fonti.", ""]
    for s in sigle:
        per = copertura(s)
        if per is None: out.append(f"## {s}: censimento mancante\n"); continue
        out.append(riassunto(s, per, dettagli=bool(a) or "--md" in sys.argv)); out.append("")
    t = "\n".join(out)
    if "--md" in sys.argv:
        open(os.path.join(R, "dati", "COPERTURA_COMUNI.md"), "w", encoding="utf-8").write(t + "\n")
        print("scritto dati/COPERTURA_COMUNI.md")
    else:
        print(t)


if __name__ == "__main__":
    main()
