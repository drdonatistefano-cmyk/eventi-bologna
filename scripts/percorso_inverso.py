#!/usr/bin/env python3
"""Percorso inverso (15/12/2026, Stefano: «Ti devi concentrare su tutte le piccole province e comuni con poche mostre. Fai il
percorso inverso: cerca teatri, musei, palazzi, usa quelli di Places e vedi se ci sono rassegne, spettacoli, mostre o concerti»
e «palazzetti sport, multisale, chiese sconsacrate ecc»).

Invece di partire dalle agende, si parte dai LUOGHI: quelli del censimento di Events (dati/censimento_luoghi/<sigla>.json:
teatri, musei, biblioteche, cinema e multisale, locali, luoghi di eventi, palazzetti, ex chiese) e quelli di Ach's Places
(dati/luoghi_places.json). Per ognuno con un sito proprio, non ancora letto da Events, si guarda se il sito pubblica un
calendario che il programma sa leggere da solo ogni lunedì:
  - «tribe»: l'elenco eventi di WordPress (The Events Calendar), /wp-json/tribe/events/v1/events;
  - «ics»: il calendario da importare nel telefono (?ical=1, /events/?ical=1);
  - «wp»: un tipo di contenuto «evento/mostra/spettacolo» nell'elenco ufficiale di WordPress (/wp-json/wp/v2/types);
  - «jsonld»: dati schema.org «Event» con date future nella pagina principale o nelle pagine eventi/mostre/stagione/agenda.
Scrive dati/percorso_inverso.json: per provincia, i luoghi guardati e i calendari trovati (metodo, indirizzo, eventi futuri).
Una memoria evita di riguardare un sito già guardato negli ultimi 60 giorni. Le province più povere passano per prime.
Uso: python3 scripts/percorso_inverso.py [--sigle "mt aq kr"] [--massimo 900] [--rivedi: solo i luoghi già trovati, con i titoli]"""
import concurrent.futures as CF, datetime, json, os, re, sys, time, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
OUT = os.path.join(R, "dati", "percorso_inverso.json")
PAGINE = ["", "eventi/", "mostre/", "agenda/", "calendario/", "stagione/", "spettacoli/", "events/"]
NON_SITI = re.compile(r"mymovies|comingsoon|facebook|instagram|wikipedia|tripadvisor|google\.|italia\.it|cultura\.gov\.it|"
                      r"beniculturali|ticketone|vivaticket|eventbrite|booking\.|youtube|linktr\.ee")


def dominio(u):
    return re.sub(r"^https?://(www\.)?", "", u or "").split("/")[0].lower()


def base(u):
    m = re.match(r"(https?://[^/]+)", u or "")
    return (m.group(1) + "/") if m else ""


def candidati(sigla, censimento, places, coperti):
    """I luoghi da guardare di una provincia: con sito proprio, non già letti da Events, un dominio una volta sola."""
    visti, out = set(coperti), []
    for x in censimento:
        s = (x.get("sito") or "").strip()
        if x.get("coperto") or not s.startswith("http") or NON_SITI.search(s): continue
        d = dominio(s)
        if d in visti: continue
        visti.add(d); out.append({"nome": x.get("nome", ""), "comune": x.get("comune", ""), "cat": x.get("cat", ""), "sito": s, "da": "censimento"})
    for x in places:
        s = (x.get("sito") or "").strip()
        d = dominio(s)
        if not s.startswith("http") or NON_SITI.search(s) or d in visti: continue
        visti.add(d); out.append({"nome": x.get("nome", ""), "comune": x.get("comune_places", ""), "cat": "places", "sito": s, "da": "places"})
    # prima teatri, luoghi di eventi, musei; poi il resto
    ordine = {"teatro": 0, "evento": 1, "museo": 2, "musica": 3, "places": 4, "cinema": 5, "biblioteca": 6}
    return sorted(out, key=lambda x: ordine.get(x["cat"], 9))


def eventi_ld(h, oggi):
    """Quanti eventi schema.org con una data da oggi in poi ci sono in una pagina."""
    n = 0
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if isinstance(e, dict) and "Event" in str(e.get("@type", "")) and max(str(e.get("endDate") or ""), str(e.get("startDate") or ""))[:10] >= oggi:
                n += 1
    return n


def esempi_ld(h, oggi):
    """Fino a cinque (data, titolo) futuri dai dati schema.org di una pagina: per far vedere che cosa c'è davvero."""
    out = []
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h or ""):
        try: x = json.loads(b)
        except ValueError: continue
        el = x.get("@graph", [x]) if isinstance(x, dict) else x
        if isinstance(el, dict): el = [el]
        for e in el if isinstance(el, list) else []:
            if isinstance(e, dict) and "Event" in str(e.get("@type", "")):
                d = str(e.get("startDate") or "")[:10]
                if max(str(e.get("endDate") or ""), d)[:10] >= oggi: out.append([d, re.sub(r"\s+", " ", str(e.get("name") or ""))[:90]])
    return out[:5]


def esempi_ics(t, oggi):
    out = []
    for v in re.findall(r"(?s)BEGIN:VEVENT(.*?)END:VEVENT", t or ""):
        d = re.search(r"DTSTART[^:\n]*:(\d{8})", v); s = re.search(r"\nSUMMARY[^:\n]*:(.*)", v)
        if d and d.group(1) >= oggi.replace("-", ""):
            g = d.group(1); out.append([f"{g[:4]}-{g[4:6]}-{g[6:]}", (s.group(1).strip() if s else "")[:90]])
    return sorted(out)[:5]


def ics_futuri(t, oggi):
    oggi8 = oggi.replace("-", "")
    return sum(1 for d in re.findall(r"DTSTART[^:\n]*:(\d{8})", t or "") if d >= oggi8) if "BEGIN:VCALENDAR" in (t or "") else 0


def guarda(luogo, get, oggi):
    """Prova i quattro modi su un sito; restituisce i calendari trovati [{metodo, url, futuri}]."""
    b, trovati = base(luogo["sito"]), []
    if not b: return trovati
    _, t = get(b + "wp-json/tribe/events/v1/events?per_page=20&start_date=" + oggi)
    try:
        j = json.loads(t or "")
        ev = j.get("events", []) if isinstance(j, dict) else []
        if ev: trovati.append({"metodo": "tribe", "url": b, "futuri": len(ev),
                               "esempi": [[str(e.get("start_date", ""))[:10], re.sub(r"<[^>]+>", "", str(e.get("title", "")))[:90]] for e in ev[:5]]})
    except ValueError: pass
    for u in (b + "?ical=1", b + "events/?ical=1", b + "eventi/?ical=1"):
        _, t = get(u)
        n = ics_futuri(t, oggi)
        if n: trovati.append({"metodo": "ics", "url": u, "futuri": n, "esempi": esempi_ics(t, oggi)}); break
    _, t = get(b + "wp-json/wp/v2/types")
    try:
        j = json.loads(t or "")
        tipi = [k for k in (j if isinstance(j, dict) else {}) if re.search(r"event|evento|mostr|spettacol|concert|show|rassegn", k, re.I)]
        tipi = [k for k in tipi if k not in ("tribe_events",)]
        if tipi:
            # 15/12: un tipo «evento» vuoto o fermo da anni non serve; si guarda la data dell'ultima scheda e i titoli
            u = b + "wp-json/wp/v2/" + (j[tipi[0]].get("rest_base") or tipi[0])
            _, t2 = get(u + "?per_page=5&_fields=title,modified,link")
            try: sch = json.loads(t2 or "[]")
            except ValueError: sch = []
            sch = [s for s in sch if isinstance(s, dict)] if isinstance(sch, list) else []
            ult = max((str(s.get("modified", ""))[:10] for s in sch), default="")
            if ult: trovati.append({"metodo": "wp", "url": u, "futuri": 0, "tipo": tipi[0], "ultima": ult,
                                    "esempi": [[str(s.get("modified", ""))[:10], re.sub(r"<[^>]+>", "", str((s.get("title") or {}).get("rendered", "")))[:90]] for s in sch]})
    except (ValueError, AttributeError): pass
    for p in [luogo["sito"]] + [b + x for x in PAGINE[1:]]:
        _, h = get(p)
        n = eventi_ld(h, oggi)
        if n: trovati.append({"metodo": "jsonld", "url": p, "futuri": n, "esempi": esempi_ld(h, oggi)}); break
    return trovati


if __name__ == "__main__":
    import citta_cfg as CC, locali_sito as LS
    a = sys.argv[1:]
    sigle = a[a.index("--sigle") + 1].split() if "--sigle" in a else None
    massimo = int(a[a.index("--massimo") + 1]) if "--massimo" in a else 900
    rivedi = "--rivedi" in a   # 15/12: riguarda solo i luoghi già trovati (con i titoli degli eventi), senza la memoria dei 60 giorni
    oggi = datetime.date.today().isoformat()
    try: memoria = json.load(open(OUT, encoding="utf-8"))
    except (OSError, ValueError): memoria = {"province": {}, "guardati": {}}
    guardati = memoria.setdefault("guardati", {})
    limite = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    attive = json.load(open(os.path.join(R, "dati", "citta_attive.json"), encoding="utf-8"))["attive"]
    places = json.load(open(os.path.join(R, "dati", "luoghi_places.json"), encoding="utf-8")).get("province", {})
    letti = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
    coperti = {dominio(u) for v in letti.values() for e in v for u in (e["url"] if isinstance(e.get("url"), list) else [e.get("url", "")])}
    try: coperti |= {dominio(m["url"]) for v in json.load(open(os.path.join(R, "dati", "musei_sito.json"), encoding="utf-8")).values() if isinstance(v, list) for m in v}
    except (OSError, ValueError): pass

    def povertà(s):   # le province più povere prima: mostre + spettacoli già in guida
        cart = CC.TUTTE[s][1].strip("./")   # Bologna sta nella cartella principale (15/12: prima risultava «vuota» e passava prima)
        n = 0
        for f in ("mostre.js", "eventi.js"):
            try:
                t = open(os.path.join(R, cart, f), encoding="utf-8").read(); n += len(json.JSONDecoder().raw_decode(t[t.index("["):])[0])
            except (OSError, ValueError): pass
        return n
    ordine = sigle or sorted(attive, key=povertà)
    lavoro = []
    for s in ordine:
        try: cen = json.load(open(os.path.join(R, "dati", "censimento_luoghi", s + ".json"), encoding="utf-8")).get("luoghi", [])
        except (OSError, ValueError): cen = []
        for x in candidati(s, cen, places.get(s, []), coperti):
            if rivedi or guardati.get(dominio(x["sito"]), "") >= limite: continue
            lavoro.append((s, x))
    lavoro = lavoro[:massimo]
    if rivedi:
        lavoro = [(s, {k: v for k, v in x.items() if k not in ("trovati", "visto")}) for s, el in memoria["province"].items() for x in el]
    print(f"percorso inverso: {len(lavoro)} siti da guardare ({len(ordine)} province)", flush=True)

    def get(u):
        if not LS.permesso(u): return 0, ""
        try: return LS.get(u)
        except Exception: return 0, ""

    def uno(sx):
        s, x = sx
        try: return s, x, guarda(x, get, oggi)
        except Exception: return s, x, []
    fatti = 0
    with CF.ThreadPoolExecutor(max_workers=12) as ex:
        for s, x, tr in ex.map(uno, lavoro):
            fatti += 1
            guardati[dominio(x["sito"])] = oggi
            if tr:
                el = memoria["province"].setdefault(s, [])
                el[:] = [y for y in el if dominio(y["sito"]) != dominio(x["sito"])] + [dict(x, trovati=tr, visto=oggi)]
                print(f"  {s} {x['nome']} ({x['comune']}): " + ", ".join(f"{t['metodo']} {t['futuri']}" + (f" (ultima {t['ultima']})" if t.get("ultima") else "") for t in tr), flush=True)
                for t in tr:
                    for d, ti in t.get("esempi", []): print(f"      {t['metodo']} {d} {ti}", flush=True)
            elif rivedi:
                el = memoria["province"].get(s, []); el[:] = [y for y in el if dominio(y["sito"]) != dominio(x["sito"])]
            if fatti % 100 == 0:
                print(f"  … {fatti}/{len(lavoro)}", flush=True)
                json.dump(memoria, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    memoria["_nota"] = ("Percorso inverso (scripts/percorso_inverso.py): per provincia, i luoghi con un calendario leggibile dal "
                        "programma (tribe, ics, wp, jsonld) e quanti eventi futuri; «guardati»: domini già visti (non si rivedono per 60 giorni).")
    memoria["_aggiornato"] = oggi
    json.dump(memoria, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"percorso inverso: {fatti} siti guardati, {sum(len(v) for v in memoria['province'].values())} luoghi con un calendario in memoria")
