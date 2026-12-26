#!/usr/bin/env python3
"""Mappa delle fonti di Events: consultarla, tenerla in ordine, sapere che cosa guardare (28/11/2026).

Stefano, 28/11 14:26: «Lavora per mappare tutte le fonti affinché possano essere consultate agevolmente ogni volta che si
cerca aggiornamenti. Organizzale in modo efficiente. Fai in modo che il controllo sia gratis o super economico».

La mappa è dati/fonti.json (elenco unico). Il controllo costa zero:
  - le pagine con «sorveglia»: true le legge la sentinella la domenica e il mercoledì sera su GitHub (repository pubblico, minuti gratuiti)
    e dice quali sono cambiate e quali link sono comparsi; poi il flusso Cartelloni le apre con un browser;
  - Claude apre solo le pagine cambiate (--novita); le altre fonti si leggono dall'officina, gratis, solo quando servono (--url).

Uso:
  python3 scripts/fonti.py                 riepilogo per città: quante fonti, di che tipo, che cosa coprono
  python3 scripts/fonti.py --citta fi      tutte le fonti di una città (pagine, flussi, buchi noti)
  python3 scripts/fonti.py --novita [fi]   che cosa è cambiato all'ultima sentinella (pagine cambiate e link nuovi)
  python3 scripts/fonti.py --url fi        gli indirizzi da passare all'officina (segnaposti già riempiti per oggi)
  python3 scripts/fonti.py --md            scrive il registro: dati/FONTI.md (indice e che cosa guardare) e dati/registro/<regione>.md
  python3 scripts/fonti.py --scrivi        rigenera dati/sentinella.json dalla mappa (lo usano sentinella e cartelloni)
  python3 scripts/fonti.py --controlla     la mappa è in ordine? (esce con 1 se no; lo usa prova_verifica.py)
"""
import datetime
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402

MAPPA = os.path.join(RADICE, "dati", "fonti.json")
SENTINELLA = os.path.join(RADICE, "dati", "sentinella.json")
STATO = os.path.join(RADICE, "dati", "sentinella_stato.json")
TIPI = {"aggregatore", "portale", "teatro", "locale", "palazzetto", "cinema", "sport", "biglietteria", "museo", "biblioteca"}   # museo: 6/12/2026, mostre dei musei civici fuori dai portali; biblioteca: 6/12/2026, incontri e presentazioni
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()


def carica(rad=RADICE):
    return json.load(open(os.path.join(rad, "dati", "fonti.json"), encoding="utf-8"))


def pagine(citta=None, sorveglia=None, mappa=None):
    """Pagine della mappa, filtrate per città (sigla) e per «sorveglia». Le voci «tutte» valgono per ogni città."""
    m = mappa or carica()
    return [p for p in m["pagine"]
            if (citta is None or p["citta"] in (citta, "tutte")) and (sorveglia is None or bool(p.get("sorveglia")) == sorveglia)]


def nome_citta(k):
    return "tutte le città" if k == "tutte" else CC.TUTTE.get(k, (k,))[0]


def riempi(u, k, oggi=None):
    """Segnaposti dell'indirizzo per la città k e per oggi ({arte}, {aaaa}, {mm}, {mese_nome}, {provincia}, …)."""
    oggi = oggi or datetime.date.today()
    cfg = CC.CITTA.get(k, {})
    v = {"arte": cfg.get("arte", {"bo": "bologna", "mi": "milano"}.get(k, "")),
         "movieplayer": cfg.get("movieplayer", {"bo": "bologna", "mi": "milano"}.get(k, "")),
         "aaaa": str(oggi.year), "mm": f"{oggi.month:02d}", "mese_nome": MESI[oggi.month - 1],
         "provincia": (cfg.get("cartella") or CC.TUTTE.get(k, ("", ""))[1] or "bologna"),
         "comune": re.sub(r"[^a-z0-9]+", "-", (cfg.get("capo") or CC.TUTTE.get(k, ("",))[0]).lower().replace("ì", "i")).strip("-"),
         "stagione": str(oggi.year if oggi.month >= 7 else oggi.year - 1)}
    return re.sub(r"\{(\w+)\}", lambda m_: v.get(m_.group(1), m_.group(0)), u)


def controlla(rad=RADICE):
    """Errori della mappa: [testo]. Vuota = in ordine."""
    err = []
    try:
        m = carica(rad)
    except Exception as e:
        return [f"dati/fonti.json non si legge: {e}"]
    visti = set()
    for p in m.get("pagine", []):
        for k in ("citta", "nome", "url", "tipo", "copre"):
            if not p.get(k):
                err.append(f"voce senza «{k}»: {p.get('nome') or p.get('url')}")
        if p.get("citta") not in CC.TUTTE and p.get("citta") != "tutte":
            err.append(f"città sconosciuta «{p.get('citta')}»: {p.get('nome')}")
        if p.get("tipo") and p["tipo"] not in TIPI:
            err.append(f"tipo «{p['tipo']}» non previsto: {p.get('nome')}")
        if not str(p.get("url", "")).startswith("https://"):
            err.append(f"indirizzo non https: {p.get('nome')}")
        if p.get("sorveglia") and "{" in p.get("url", ""):
            err.append(f"una pagina sorvegliata non può avere segnaposti: {p.get('nome')}")
        chiave = (p.get("citta"), p.get("url"))
        if p.get("sorveglia") and chiave in visti:
            err.append(f"pagina doppia: {p.get('url')}")
        visti.add(chiave)
    for k in CC.attive(rad):
        if not any(p["citta"] == k and p.get("sorveglia") for p in m.get("pagine", [])):
            err.append(f"{nome_citta(k)}: città accesa senza nessuna pagina sorvegliata")
    err += doppie(letture(rad))   # 26/12/2026: la stessa pagina letta due volte
    for f in m.get("flussi", []):
        if not os.path.exists(os.path.join(rad, ".github", "workflows", f["flusso"])):
            err.append(f"flusso inesistente: {f['flusso']}")
        if not os.path.exists(os.path.join(rad, f["script"])):
            err.append(f"programma inesistente: {f['script']}")
    return err


def sentinella_da_mappa(m):
    """Il contenuto di dati/sentinella.json generato dalla mappa (solo le pagine sorvegliate, con i campi che servono)."""
    out = []
    for p in m["pagine"]:
        if p.get("sorveglia"):
            v = {"citta": p["citta"], "nome": p["nome"], "url": p["url"]}
            if p.get("pdf"):
                v["pdf"] = p["pdf"]
            out.append(v)
    return {"nota": "GENERATO da dati/fonti.json con python3 scripts/fonti.py --scrivi: non cambiarlo a mano. "
                    "Pagine controllate ogni settimana dalla sentinella (scripts/sentinella.py) e aperte dal flusso Cartelloni.",
            "pagine": out}


def riepilogo(m):
    righe = ["Mappa delle fonti di Events (dati/fonti.json)", ""]
    for k in list(CC.TUTTE) + ["tutte"]:
        ps = [p for p in m["pagine"] if p["citta"] == k]
        if not ps:
            continue
        sv = sum(1 for p in ps if p.get("sorveglia"))
        tipi = sorted({p["tipo"] for p in ps})
        copre = sorted({c for p in ps for c in p["copre"]})
        righe.append(f"- {nome_citta(k)}: {len(ps)} fonti ({sv} sorvegliate due volte a settimana) · {', '.join(tipi)} · copre {', '.join(copre)}")
    righe += ["", f"Flussi automatici: {len(m['flussi'])} · buchi noti: {len(m.get('buchi', []))}",
              "Dettaglio: --citta XX · cosa è cambiato: --novita · indirizzi per l'officina: --url XX"]
    return "\n".join(righe)


def dettaglio(m, k):
    r = [f"# Fonti di {nome_citta(k)}", ""]
    for p in pagine(k, mappa=m):
        come = "sorvegliata domenica e mercoledì" if p.get("sorveglia") else "a mano dall'officina"
        r.append(f"- [{p['tipo']}] {p['nome']} — {riempi(p['url'], k)} ({', '.join(p['copre'])}; {come})" + (f"\n    {p['note']}" if p.get("note") else ""))
    r += ["", "Flussi automatici:"]
    for f in m["flussi"]:
        if f["citta"] == "tutte" or k in f["citta"].split():
            r.append(f"- {f['flusso']} ({f['quando']}): {'; '.join(f['fonti'])}")
    b = [x["cosa"] for x in m.get("buchi", []) if x["citta"] in (k, "tutte")]
    if b:
        r += ["", "Buchi noti:"] + [f"- {x}" for x in b]
    return "\n".join(r)


def novita(k=None, rad=RADICE):
    if not os.path.exists(os.path.join(rad, "dati", "sentinella_stato.json")):
        return "La sentinella non ha ancora girato."
    s = json.load(open(os.path.join(rad, "dati", "sentinella_stato.json"), encoding="utf-8"))
    r = [f"Sentinella del {s.get('giorno', '?')}: apri solo queste pagine.", ""]
    for p in s.get("pagine", []):
        if k and p.get("citta") != k:
            continue
        if p.get("esito") in ("cambiata", "nuova"):
            nuovi = p.get("novita", [])
            r.append(f"- [{p.get('citta')}] {p.get('nome')} ({p.get('esito')}) {p.get('url')}")
            for t in nuovi[:12]:
                r.append(f"    + {t}")
    nl = [p for p in s.get("pagine", []) if (not k or p.get("citta") == k) and (str(p.get("esito", "")).startswith("non letta") or "vietata" in str(p.get("esito", "")))]
    if nl:
        r += ["", "Non lette (riprovare dall'officina):"] + [f"- [{p.get('citta')}] {p.get('nome')}: {p.get('esito')}" for p in nl]
    return "\n".join(r) if len(r) > 2 else r[0] + "\nNessuna pagina cambiata."


# ---------------------------------------------------------------- registro di tutte le letture (26/12/2026)
# Stefano: «Mi raccomando organizzazione puntuale delle fonti». La mappa (dati/fonti.json) conosceva le pagine sorvegliate ma non le
# circa 2.000 letture automatiche (dati/locali_sito.json) né le stagioni lette in chat (dati/stagioni_lette.txt): tre elenchi separati.
# Il registro li mette insieme, regione per regione, con lo stato vero preso dagli ultimi giri (dati/resa_fonti.json).
GRUPPI = ["Teatri e luoghi", "Circuiti regionali", "Agende, giornali e biglietterie", "Stagioni lette in chat"]
STATI = {"viva": "🟢 dà spettacoli", "vuota": "🟡 letta, 0 spettacoli", "pausa": "⚪ in pausa", "guasta": "🔴 errore", "nuova": "🔵 nuova", "ferma": "⛔ ferma", "a mano": "✍️ letta in chat", "scaduta": "🔴 da rileggere"}


def _json(rad, nome, vuoto):
    p = os.path.join(rad, "dati", nome)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else vuoto


def gruppo(c):
    if c.get("metodo") in ("circuito", "atcl", "ertfvg"): return GRUPPI[1]
    if c.get("metodo") in ("nazionale", "citynews", "comune", "opencity", "sardegna_turismo") or c.get("luogo_da_evento") and c.get("metodo") != "modello" or \
       re.search(r"(?i)tacco di bacco|xceed|songkick|mentelocale|ticket|giornale|biglietteria|agenda", c["nome"]): return GRUPPI[2]
    return GRUPPI[0]


def letture(rad=RADICE, oggi=None):
    """Ogni lettura automatica e ogni stagione letta in chat: {citta, nome, comune, url, gruppo, stato, spettacoli, letta, nota}."""
    oggi = (oggi or datetime.date.today()).isoformat()
    conf, resa, pausa = _json(rad, "locali_sito.json", {}), _json(rad, "resa_fonti.json", {}), _json(rad, "fonti_in_pausa.json", {})
    out = []
    for k, voci in conf.items():
        if not isinstance(voci, list): continue
        for c in voci:
            if c.get("circuito") == "letti": continue   # il contenitore: le stagioni si scrivono una per una, sotto
            g = (resa.get(k, {}).get(c["nome"]) or [])[-3:]; u = c["url"][0] if isinstance(c["url"], list) else c["url"]
            esito, n = (g[-1].get("esito") or "" if g else ""), (g[-1].get("sul_sito") or 0 if g else 0)
            st = "ferma" if c.get("ferma") else "nuova" if not g else "guasta" if not esito.startswith("ok") else "viva" if n else "pausa" if c["nome"] in pausa.get(k, []) else "vuota"
            out.append({"citta": k, "nome": c["nome"], "comune": c.get("comune") or "", "url": u, "gruppo": gruppo(c), "stato": st, "spettacoli": n,
                        "letta": g[-1]["data"][:10] if g else "", "nota": c.get("ferma") or (esito if st == "guasta" else ""), "stessa_pagina": c.get("stessa_pagina", ""), "pagina": json.dumps(c["url"])})
    p = os.path.join(rad, "dati", "stagioni_lette.txt")
    if os.path.exists(p):
        import locali_sito as LS
        testa = None
        for r in open(p, encoding="utf-8").read().split("\n") + ["# "]:
            if r.startswith("# "):
                if testa: out.append(dict(testa, stato="a mano" if testa["ultima"] >= oggi else "scaduta"))
                v = [x.strip() for x in r[2:].split("|")]
                testa = None if len(v) < 4 else {"citta": next((k for k in CC.TUTTE if v[1].lower().replace("’", "'") in {x.lower().replace("’", "'") for x in LS.comuni_di(k)}), ""), "nome": v[0], "comune": v[1], "url": v[2],
                                                 "gruppo": GRUPPI[3], "spettacoli": 0, "letta": v[3], "nota": "", "ultima": "", "stessa_pagina": "", "pagina": ""}
            elif testa and re.match(r"20\d\d-\d\d-\d\d", r):
                giorni = r.split("|")[0].strip(); testa["spettacoli"] += giorni.count("+") + 1
                testa["ultima"] = max(testa["ultima"], giorni[:8] + giorni[8:].split("+")[-1])
    return out


def doppie(voci):
    """La stessa pagina letta due volte nella stessa provincia senza un perché scritto («stessa_pagina»)."""
    visti, err = {}, []
    for x in voci:
        if x["stato"] == "ferma" or not x["pagina"] or x["stessa_pagina"]: continue
        k = (x["citta"], x["pagina"].rstrip('/"'))
        if k in visti: err.append(f"{nome_citta(x['citta'])}: «{x['nome']}» e «{visti[k]}» leggono la stessa pagina {x['url']}")
        visti.setdefault(k, x["nome"])
    return err


def _riga(x):
    nota = x["nota"] or (f"ultima data {x['ultima']}" if x.get("ultima") else "")
    return f"| {x['comune'] or '—'} | [{x['nome'].replace('|', '/')}]({x['url'].replace(' ', '%20').replace('|', '%7C')}) | {STATI[x['stato']]} | {x['spettacoli'] or ''} | {x['letta']} | {nota.replace('|', '/')} |"


def registro(m, voci):
    """{percorso: testo}: l'indice (dati/FONTI.md) e un foglio per regione (dati/registro/<regione>.md)."""
    file_, conta = {}, lambda vv: {s: sum(1 for x in vv if x["stato"] == s) for s in STATI}
    regioni = {}
    for k in CC.TUTTE: regioni.setdefault(CC.regione(k) or "Altro", []).append(k)
    ind = ["# Registro delle fonti di Events", "",
           "Lo scrive da solo `python3 scripts/fonti.py --md` dopo ogni lettura automatica (lunedì e giovedì): non si corregge a mano. Si cambiano "
           "`dati/locali_sito.json` (letture automatiche), `dati/stagioni_lette.txt` (stagioni lette in chat, da rifare a ottobre) e `dati/fonti.json` (pagine sorvegliate).", "",
           "Stati: " + " · ".join(STATI.values()) + ". In pausa = 0 spettacoli per tre giri di fila: si rilegge da sola nella prima settimana del mese.", "",
           "| Regione | Province | Fonti | Danno spettacoli | Lette in chat | Vuote | In pausa | Errori o da rileggere | Ferme |", "|---|---|---|---|---|---|---|---|---|"]
    tot = conta(voci)
    riga = lambda a, b, vv, c: f"| {a} | {b} | {len(vv)} | {c['viva']} | {c['a mano']} | {c['vuota'] + c['nuova']} | {c['pausa']} | {c['guasta'] + c['scaduta']} | {c['ferma']} |"
    for reg in sorted(regioni):
        vr = [x for x in voci if x["citta"] in regioni[reg]]; slug = re.sub(r"[^a-z]+", "-", reg.lower().replace("'", "-")).strip("-")
        ind.append(riga(f"[{reg}](registro/{slug}.md)", len(regioni[reg]), vr, conta(vr)))
        r = [f"# Fonti di Events: {reg}", "", "Scritto da `python3 scripts/fonti.py --md`; indice in [FONTI.md](../FONTI.md).", ""]
        for k in sorted(regioni[reg], key=nome_citta):
            vk = [x for x in vr if x["citta"] == k]; ps = [p for p in m["pagine"] if p["citta"] == k]
            if not vk and not ps: continue
            r += [f"## {nome_citta(k)}", "", f"{sum(1 for x in vk if x['stato'] in ('viva', 'a mano'))} fonti danno spettacoli su {len(vk)}.", ""]
            for g in GRUPPI:
                vg = sorted((x for x in vk if x["gruppo"] == g), key=lambda x: (list(STATI).index(x["stato"]), x["comune"], x["nome"]))
                if vg: r += [f"### {g}", "", "| comune | fonte | stato | spettacoli | letta il | nota |", "|---|---|---|---|---|---|"] + [_riga(x) for x in vg] + [""]
            if ps:
                r += ["### Pagine sorvegliate (la sentinella dice se cambiano)", "", "| fonte | tipo | copre | controllo | nota |", "|---|---|---|---|---|"]
                r += [f"| [{p['nome'].replace('|', '/')}]({p['url']}) | {p['tipo']} | {', '.join(p['copre'])} | {'domenica e mercoledì' if p.get('sorveglia') else 'a mano'} | {(p.get('note') or '').replace('|', '/').replace(chr(10), ' ')} |" for p in ps] + [""]
        file_[os.path.join("dati", "registro", slug + ".md")] = "\n".join(r).rstrip() + "\n"
    ind += [riga("**Italia**", sum(len(x) for x in regioni.values()), voci, tot), "", "## Da guardare", ""]
    guai = [x for x in voci if x["stato"] in ("guasta", "scaduta")]
    ind += [f"- {STATI[x['stato']]} · {nome_citta(x['citta']) if x['citta'] else x['comune']}: [{x['nome']}]({x['url']}) {x['nota']}" for x in guai] or ["- Nessun errore nell'ultimo giro."]
    ind += [f"- Pagina doppia · {x}" for x in doppie(voci)]
    muti = [x for x in voci if x["gruppo"] == GRUPPI[0] and x["stato"] in ("pausa", "vuota")]
    ind += ["", f"## Teatri e luoghi muti ({len(muti)})", "", "Il sito si legge ma non dà date: indirizzo da cambiare, stagione non uscita o luogo senza spettacoli. Si riesplorano con `scripts/esplora_teatri.py`.", ""]
    ind += [f"- {nome_citta(x['citta'])}, {x['comune'] or '—'}: [{x['nome']}]({x['url'].replace(' ', '%20')})" for x in sorted(muti, key=lambda x: (nome_citta(x["citta"]), x["comune"]))]
    tutte = [p for p in m["pagine"] if p["citta"] == "tutte"]
    ind += ["", "## Fonti per tutta Italia", ""] + [f"- [{p['nome']}]({p['url']}) ({', '.join(p['copre'])})" for p in tutte]
    ind += ["", "## Flussi automatici", "", "| flusso | quando | città | fonti |", "|---|---|---|---|"]
    ind += [f"| `{f['flusso']}` | {f['quando']} | {f['citta']} | {'; '.join(f['fonti'])} |" for f in m["flussi"]]
    ind += ["", "## Buchi noti", ""] + [f"- **{nome_citta(x['citta'])}**: {x['cosa']}" for x in m.get("buchi", [])]
    file_[os.path.join("dati", "FONTI.md")] = "\n".join(ind) + "\n"
    return file_


def main(a):
    m = carica()
    if "--controlla" in a:
        e = controlla()
        print("\n".join(e) if e else "Mappa delle fonti in ordine.")
        sys.exit(1 if e else 0)
    if "--scrivi" in a:
        nuovo = json.dumps(sentinella_da_mappa(m), ensure_ascii=False, indent=1) + "\n"
        vecchio = open(SENTINELLA, encoding="utf-8").read() if os.path.exists(SENTINELLA) else ""
        if nuovo != vecchio:
            open(SENTINELLA, "w", encoding="utf-8").write(nuovo)
        print(f"dati/sentinella.json: {len(sentinella_da_mappa(m)['pagine'])} pagine ({'riscritto' if nuovo != vecchio else 'invariato'})")
        return
    if "--md" in a:
        os.makedirs(os.path.join(RADICE, "dati", "registro"), exist_ok=True)
        voci = letture(); file_ = registro(m, voci)
        for p, testo in file_.items(): open(os.path.join(RADICE, p), "w", encoding="utf-8").write(testo)
        print(f"registro scritto: {len(voci)} fonti, {len(file_)} file (indice dati/FONTI.md)")
        return
    k = next((x for x in a if not x.startswith("--")), None)
    if "--novita" in a:
        print(novita(k))
    elif "--url" in a:
        print("\n".join(riempi(p["url"], k) for p in pagine(k, mappa=m) if p["citta"] == k or "{" in p["url"]))
    elif "--citta" in a and k:
        print(dettaglio(m, k))
    else:
        print(riepilogo(m))


if __name__ == "__main__":
    main(sys.argv[1:])
