#!/usr/bin/env python3
"""Visite guidate del Ministero della Cultura (8/12/2026, Stefano: «Verifica le gite guidate di tutte le città … e soprattutto
anche tutti i comuni»).

cultura.gov.it/eventi/cerca-evento elenca gli eventi di tutti i luoghi statali d'Italia (musei, parchi archeologici,
archivi, biblioteche), anche nei comuni piccoli. Il filtro per provincia della pagina non funziona da indirizzo, quello per
date sì (daterange=gg/mm/aaaa - gg/mm/aaaa): si leggono tutte le pagine dei prossimi 60 giorni, si tengono le schede delle
nostre province (la sigla fra parentesi dopo il comune) e si apre la pagina di ognuna. Restano solo quelle con
«Tipo Evento: Visita Guidata». Date: le <time datetime> della sezione «apertura» (inizio e fine).

Le visite vanno in dati/visite_siti_<sigla>.json con _f «Ministero della Cultura» (si rifanno a ogni giro; le altre fonti
del file restano), poi visite.scrivi() rifà visite.js. Gratis, nessuna chiave.
Uso (rete, nel flusso visite_siti.yml): python3 scripts/visite_mic.py [--giorni 60] [--prova]
Prova senza rete: scripts/prova_visite_mic.py."""
import datetime, html, json, os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402

BASE = "https://cultura.gov.it/eventi/cerca-evento"
NOME = "Ministero della Cultura"
SITI = os.path.join(R, "dati", "visite_siti_{}.json")


def pulisci(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", t or ""))).strip()


def schede_elenco(h):
    """Le schede di una pagina dell'elenco: url, titolo, luogo, comune, sigla (minuscola)."""
    out = []
    for pezzo in re.split(r'<h3 class="h5 font-weight-bold card-title', h)[1:]:
        m = re.search(r'href="(https://cultura\.gov\.it/evento/[^"]+)"[^>]*>(.*?)</a>', pezzo, re.S)
        if not m: continue
        luogo = re.search(r'(?s)<strong[^>]*>(.*?)</strong>', pezzo)
        dove = re.search(r'(?s)<small[^>]*>\s*([^<]*?)\s*\(([A-Z]{2})\)\s*</small>', pezzo)
        out.append({"url": m.group(1), "titolo": pulisci(m.group(2)), "luogo": pulisci(luogo.group(1)) if luogo else "",
                    "comune": pulisci(dove.group(1)) if dove else "", "sigla": dove.group(2).lower() if dove else ""})
    return out


def dettaglio(h):
    """Dalla pagina di un evento: tipo, titolo, date (inizio, fine) e descrizione."""
    tipo = re.search(r'(?s)Tipo Evento:\s*</small>\s*<strong[^>]*>(.*?)</strong>', h)
    tit = re.search(r'(?s)<h1 class="print-text-title">(.*?)</h1>', h) or re.search(r'property="og:title" content="([^"]*)"', h)
    desc = re.search(r'(?:name|property)="(?:og:)?description" content="([^"]*)"', h)
    sez = re.search(r'(?s)<section id="apertura".*?(?=<!--EVENT-BOOKING|</section>\s*</div>\s*</section>)', h)
    date = re.findall(r'<time datetime="(\d{4}-\d\d-\d\d)', sez.group(0) if sez else "")
    return {"tipo": pulisci(tipo.group(1)) if tipo else "", "titolo": pulisci(tit.group(1)) if tit else "",
            "inizio": date[0] if date else "", "fine": date[-1] if date else "", "descrizione": pulisci(desc.group(1)) if desc else ""}


def titolo_pulito(t, luogo):
    """«Museo Archeologico Nazionale di Verona | 18 dicembre | Una notte, migliaia di anni fa» → «Una notte, migliaia di
    anni fa»: via il nome del luogo e la data quando il titolo è fatto a pezzi con «|»."""
    pezzi = [p.strip() for p in t.split("|") if p.strip()]
    tieni = [p for p in pezzi if not re.fullmatch(r"(?i)\d{1,2}\s+\w+(\s+\d{4})?", p) and p.lower() != luogo.lower()]
    return " | ".join(tieni) if len(pezzi) > 1 and tieni else t


def visita(s, d, oggi):
    """La scheda di visite.js, o None se non è una visita guidata o è già passata."""
    if d["tipo"].lower() != "visita guidata" or not d["inizio"]: return None
    fine = d["fine"] or d["inizio"]
    if fine < oggi: return None
    return {"data": max(d["inizio"], oggi) if fine > d["inizio"] else d["inizio"], "fino": fine, "ora": "",
            "artista": titolo_pulito(d["titolo"] or s["titolo"], s["luogo"]), "luogo": s["luogo"], "citta": s["comune"],
            "descrizione": d["descrizione"][:400], "biglietti": s["url"], "fonte": s["url"], "_f": NOME}


def leggi(get, sigle, oggi, giorni=60, max_pagine=60):
    """Tutte le visite dei prossimi «giorni», divise per sigla. get(url) → (url finale, html)."""
    a = (datetime.date.fromisoformat(oggi) + datetime.timedelta(days=giorni)).strftime("%d/%m/%Y")
    da = datetime.date.fromisoformat(oggi).strftime("%d/%m/%Y")
    visti, nostre = set(), []
    for p in range(1, max_pagine + 1):
        _, h = get(f"{BASE}?regione=tutte-le-regioni&tipo=tutte-le-tipologie&daterange={da}%20-%20{a}&grande_evento=0&page={p}")
        nuove = [s for s in schede_elenco(h or "") if s["url"] not in visti]
        if not nuove: break
        for s in nuove:
            visti.add(s["url"])
            if s["sigla"] in sigle: nostre.append(s)
    out = {}
    for s in nostre:
        _, h = get(s["url"])
        v = visita(s, dettaglio(h or ""), oggi)
        if v: out.setdefault(s["sigla"], []).append(v)
    print(f"{NOME}: {len(visti)} eventi letti, {len(nostre)} nelle nostre province, "
          f"{sum(len(x) for x in out.values())} visite guidate", flush=True)
    return out


def in_mappa(sigle, mappa):
    """Una pagina per provincia nella mappa delle fonti (dati/fonti.json). Restituisce quante ne ha aggiunte."""
    noti = {(p["citta"], p["url"].rstrip("/")) for p in mappa["pagine"]}
    n = 0
    for s in sigle:
        if (s, BASE) in noti: continue
        mappa["pagine"].append({"citta": s, "nome": NOME + " – eventi", "url": BASE, "tipo": "portale", "copre": ["visite"],
                                "sorveglia": True, "note": "visite guidate dei luoghi statali, lette da scripts/visite_mic.py"})
        n += 1
    return n


def main(a):
    import locali_sito as LS
    import visite
    sigle = set(CC.TUTTE)
    giorni = int(a[a.index("--giorni") + 1]) if "--giorni" in a else 60
    oggi = datetime.date.today().isoformat()
    tutte = leggi(LS.get, sigle, oggi, giorni)
    if "--prova" in a:
        for s, vv in sorted(tutte.items()):
            for v in vv: print("  ", s, v["data"], v["artista"][:60], "|", v["luogo"][:40], "|", v["citta"])
        return
    for s in sorted(sigle):
        try: vecchie = json.load(open(SITI.format(s), encoding="utf-8"))
        except (OSError, ValueError): vecchie = []
        nuove = [v for v in vecchie if v.get("_f") != NOME] + tutte.get(s, [])
        if nuove == vecchie: continue
        json.dump(nuove, open(SITI.format(s), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"visite {s}: {len(tutte.get(s, []))} dal {NOME}")
        visite.scrivi(s)
    pm = os.path.join(R, "dati", "fonti.json")
    m = json.load(open(pm, encoding="utf-8"))
    if in_mappa(sorted(sigle), m):
        json.dump(m, open(pm, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(pm, "a", encoding="utf-8").write("\n")


if __name__ == "__main__":
    main(sys.argv[1:])
