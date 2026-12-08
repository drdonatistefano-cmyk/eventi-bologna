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
import datetime, html, json, os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402

FONTI = os.path.join(R, "dati", "visite_fonti.json")
SITI = os.path.join(R, "dati", "visite_siti_{}.json")
# 8/12/2026 (primo giro: concerti «in tour», teatri e musei sempre aperti finivano fra le visite): nel titolo una parola
# di visita; nella sola descrizione vale solo «visita guidata» e simili; fuori i titoli da concerto e da spettacolo e le
# aperture lunghe dei musei (più di 90 giorni) che non dicono «visita» nel titolo
VISITA_T = re.compile(r"(?i)\bvisit[ae]\b|tour guidat|walking tour|welcome tour|city tour|royal community tour|percors[oi] guidat|"
                      r"passeggiat|itinerari|escursion|trekking|aperture? straordinari|porte aperte|alla scoperta d|caccia al tesoro")
VISITA_D = re.compile(r"(?i)visit[ae] guidat|tour guidat|percors[oi] guidat|accompagnat[ie] da una guida|con la guida")
SPETTACOLO = re.compile(r"(?i)\bconcert|\blive\b|\bshow\b|spettacol|musical|\bin scena\b|\btour 20\d\d|palasport|domenica al museo|musei aperti")


def schede(c, eventi, nome_citta):
    """Le visite di una fonte nel formato delle schede di visite.js."""
    out = []
    for e in eventi:
        tit, desc = html.unescape(html.unescape(e["titolo"])), e.get("descrizione") or ""
        if c.get("solo_visite", True):
            nel_titolo = VISITA_T.search(tit)
            if not nel_titolo and (SPETTACOLO.search(tit) or not VISITA_D.search(desc)): continue
            if SPETTACOLO.search(tit) and not re.search(r"(?i)visit[ae]|tour guidat", tit): continue
            try: lungo = (datetime.date.fromisoformat(e.get("fino") or e["data"]) - datetime.date.fromisoformat(e["data"])).days > 90
            except ValueError: lungo = False
            if lungo and not re.search(r"(?i)visit[ae]|tour|passeggiat|percors", tit): continue
        luogo = html.unescape(html.unescape(e.get("luogo") or "")) or c.get("luogo") or c["nome"]
        out.append({"data": e["data"], "fino": e.get("fino") or e["data"], "ora": e.get("ora") or "", "artista": tit,
                    "luogo": luogo, "citta": e.get("comune") or c.get("comune") or nome_citta,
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


MESI_IT = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def espandi(c, oggi=None):
    """8/12/2026 (Stefano: «8 visite guidate a Roma?»): un indirizzo con {inizio:%m/%d/%Y} e {fine:...} diventa una serie
    di finestre di date a partire da oggi («finestre»: [giorni in tutto, giorni per finestra], predefinito [60, 4]);
    {giorno_it} diventa «8-dicembre-2026», un indirizzo per ogni giorno dei «giorni» seguenti (predefinito 14);
    {p0} diventa 0, 1, 2… («pagine0», predefinito 3)."""
    oggi = oggi or datetime.date.today()
    urls = c["url"] if isinstance(c["url"], list) else [c["url"]]
    out = []
    for u in urls:
        if "{inizio" in u or "{fine" in u:
            tot, passo = c.get("finestre", [60, 4])
            for k in range(0, tot, passo):
                d = {"inizio": oggi + datetime.timedelta(days=k), "fine": oggi + datetime.timedelta(days=k + passo - 1)}
                out.append(re.sub(r"\{(inizio|fine):([^}]+)\}", lambda m: d[m.group(1)].strftime(m.group(2)), u))
        elif "{giorno_it}" in u:
            for k in range(c.get("giorni", 14)):
                g = oggi + datetime.timedelta(days=k)
                out.append(u.replace("{giorno_it}", f"{g.day}-{MESI_IT[g.month - 1]}-{g.year}"))
        else:
            out.append(u)
    if any("{p0}" in u for u in out):   # pagine contate da 0 (Drupal: ?page=0, 1, 2…)
        out = [u.replace("{p0}", str(k)) for u in out for k in range(int(c.get("pagine0", 3)))]
    return dict(c, url=out if len(out) > 1 or isinstance(c["url"], list) else out[0])


def main(a):
    import locali_sito as LS
    import visite
    conf = json.load(open(FONTI, encoding="utf-8")) if os.path.exists(FONTI) else {}
    if "--prova" not in a: print(f"mappa delle fonti: {in_mappa(conf)} pagine di visite aggiunte")
    sigle = [s for s in conf if not s.startswith("_")] if "--tutte" in a else [a[i + 1] for i, x in enumerate(a) if x == "--citta"]
    # 8/12/2026 21:23 (Stefano: «reingegnerizza in modo che sia veloce»): tutte le fonti di tutte le città lette INSIEME
    # (16 alla volta; ogni sito resta con la sua pausa, vedi locali_sito.get), poi divise per città. Prima: una città dopo
    # l'altra, circa due ore.
    coppie = [(s, c) for s in sigle for c in conf.get(s, [])]
    letti = dict(zip(range(len(coppie)), LS.leggi_tutti([dict(espandi(c), citta=s) for s, c in coppie], lavori=16)))
    for s in sigle:
        fonti = conf.get(s, [])
        if not fonti: continue
        nome = CC.TUTTE[s][0]
        tutte, esiti = [], []
        for i, (s2, c) in enumerate(coppie):
            if s2 != s: continue
            ev, esito, dt = letti[i]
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
