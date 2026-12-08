#!/usr/bin/env python3
"""Controllo inverso delle visite guidate partendo dai luoghi di Ach's Places (8/12/2026).

Stefano 8/12 16:10: «parti dalle province che sono su events in places, guarda tutti i luoghi di places delle province di
events e verifica se in tutti i luoghi di places ci sono visite guidate».

Per ogni luogo di achplaces.com nelle province di Events (pagine luogo/<slug>/ con addressRegion = sigla della provincia):
  1. dalla pagina Places prende nome, comune, sito ufficiale (sameAs e link esterni delle fonti) e il campo «Ingresso»;
  2. apre il sito ufficiale e cerca fra i link dello stesso sito quelli delle visite (visite guidate, visita guidata, tour,
     percorsi, prenota una visita, aperture straordinarie, calendario, eventi), preferendo quelli con «visit»;
  3. apre i due migliori e conta le date dei prossimi sei mesi in una pagina che parla di visite guidate.
Esito per luogo:
  «calendario»      una pagina del sito con visite guidate e almeno 2 date future → fonte da leggere (dati/fonti.json)
  «su prenotazione» Places o il sito parlano di visita guidata ma senza date (visita a richiesta, a orari fissi)
  «nessuna»         niente visite trovate
  «sito non letto»  il sito non risponde o non c'è
Scrive dati/visite_places/<sigla>.json e un riepilogo per provincia. Con --applica le pagine «calendario» entrano in
dati/fonti.json con tipo «museo», copre ["visite"] e «sorveglia»: true, come fa calendari_luoghi.py per mostre e incontri.

Uso (rete, nel flusso «Visite guidate dai luoghi di Places», .github/workflows/visite_places.yml):
    python3 scripts/visite_places.py --places <cartella del clone di achplaces> --citta bo [--citta mi] | --tutte [--applica]
    python3 scripts/visite_places.py --tutte --solo-applica   (unisce i file già scritti nella mappa delle fonti)
Prova: scripts/prova_visite_places.py."""
import datetime, glob, html, json, os, re, sys, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402
import calendari_luoghi as CL  # noqa: E402

OUT = os.path.join(RADICE, "dati", "visite_places")
PAROLE_VISITE = [("visite-guidate", 7), ("visite guidate", 7), ("visita guidata", 6), ("visite", 5), ("visita", 4), ("tour", 4),
                 ("percors", 3), ("prenota", 3), ("aperture", 3), ("calendario", 2), ("eventi", 2), ("agenda", 2), ("news", 0)]
PARLA_DI_VISITE = re.compile(r"(?i)visit[ae] guidat[ae]|tour guidat|percors[oi] guidat|guided tour|visita con (la )?guida")
NO = re.compile(r"achplaces\.com|achevents\.com|achdinners\.com|achdishes\.com|goatcounter|schema\.org|wikimedia|wikipedia|"
                r"creativecommons|openstreetmap|google\.|facebook\.|instagram\.|tripadvisor\.|youtube\.")


def luoghi_places(cartella, sigle):
    """Le pagine luogo/ di Places nelle province date: [{slug, nome, comune, sigla, siti[], ingresso}]."""
    out = []
    for p in sorted(glob.glob(os.path.join(cartella, "luogo", "*", "index.html"))):
        slug = os.path.basename(os.path.dirname(p))
        m = re.search(r"-([a-z]{2})--", slug)
        if not m or m.group(1) not in sigle: continue
        s = open(p, encoding="utf-8", errors="replace").read()
        j = {}
        for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try:
                x = json.loads(b)
                if isinstance(x, dict) and x.get("name") and x.get("address"): j = x; break
            except ValueError:
                pass
        siti = []
        for u in ([j.get("sameAs")] if isinstance(j.get("sameAs"), str) else (j.get("sameAs") or [])) + re.findall(r'href="(https?://[^"#]+)"', s):
            if u and not NO.search(u) and u not in siti: siti.append(html.unescape(u))
        t = CL.testo(s)
        ing = re.search(r"Ingresso (.{0,220}?) (Tempo consigliato|Accessibilità|Sito ufficiale|Fonti)", t)
        out.append({"slug": slug, "nome": j.get("name") or slug, "comune": (j.get("address") or {}).get("addressLocality", ""),
                    "sigla": m.group(1), "siti": siti[:4], "ingresso": ing.group(1) if ing else ""})
    return out


def visite_del_sito(sito, oggi):
    """(esito, pagina, date future) per un sito ufficiale."""
    try:
        base, h = CL.scarica(sito)
    except Exception:
        return "sito non letto", "", 0
    t = CL.testo(h)
    cand = CL.link_programma(base, h, oggi, PAROLE_VISITE)[:2]
    meglio = ("", 0)
    for u in [base] + cand:
        try:
            uu, hh = (base, h) if u == base else CL.scarica(u)
        except Exception:
            continue
        tt = CL.testo(hh)
        if not PARLA_DI_VISITE.search(tt): continue
        n = CL.date_future(tt, oggi)
        if n > meglio[1]: meglio = (uu, n)
    if meglio[1] >= 2: return "calendario", meglio[0], meglio[1]
    if PARLA_DI_VISITE.search(t) or meglio[0]: return "su prenotazione", meglio[0] or base, meglio[1]
    return "nessuna", "", 0


def esito_luogo(l, oggi, leggi=visite_del_sito):
    r = dict(l); r["esito"], r["pagina"], r["date"] = "nessuna", "", 0
    letti = 0
    for s in l["siti"][:2]:
        e, p, n = leggi(s, oggi)
        if e == "sito non letto": continue
        letti += 1
        if e == "calendario" or (e == "su prenotazione" and r["esito"] == "nessuna"): r["esito"], r["pagina"], r["date"] = e, p, n
        if e == "calendario": break
    if not letti and l["siti"]: r["esito"] = "sito non letto"
    if r["esito"] == "nessuna" and PARLA_DI_VISITE.search(l.get("ingresso") or ""): r["esito"] = "su prenotazione"
    if not l["siti"] and r["esito"] == "nessuna": r["esito"] = "senza sito"
    return r


def applica(sigla, risultati):
    """Le pagine «calendario» in dati/fonti.json (copre ["visite"], sorvegliate); restituisce quante sono nuove."""
    f = json.load(open(CL.FONTI, encoding="utf-8"))
    dom = lambda u: urllib.parse.urlparse(u).netloc.replace("www.", "").lower()  # noqa: E731
    noti = {(p["citta"], p["url"].rstrip("/")) for p in f["pagine"]}
    nuovi = 0
    for r in risultati:
        if r["esito"] != "calendario" or not r["pagina"].startswith("https://") or (sigla, r["pagina"].rstrip("/")) in noti: continue
        noti.add((sigla, r["pagina"].rstrip("/"))); nuovi += 1
        f["pagine"].append({"citta": sigla, "nome": f"{r['nome']} ({r['comune']}) – visite guidate", "url": r["pagina"], "tipo": "museo",
                            "copre": ["visite"], "sorveglia": True,
                            "note": f"dai luoghi di Ach's Places, {datetime.date.today().isoformat()} ({r['date']} date nei prossimi sei mesi)"})
    if nuovi:
        json.dump(f, open(CL.FONTI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(CL.FONTI, "a", encoding="utf-8").write("\n")
    in_lettura(sigla, risultati)
    return nuovi


def in_lettura(sigla, risultati, percorso=None):
    """Le stesse pagine anche in dati/visite_fonti.json, così visite_siti.py le legge ogni settimana: metodo «elenco»
    con i link evento standard, al massimo 12 pagine, luogo = il luogo di Places. Restituisce quante ne ha aggiunte."""
    p = percorso or os.path.join(RADICE, "dati", "visite_fonti.json")
    conf = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    L = conf.setdefault(sigla, [])
    noti = {u.rstrip("/") for c in L for u in ([c["url"]] if isinstance(c["url"], str) else c["url"])}
    # una pagina trovata da più luoghi è un portale (es. l'articolo di Natale di destinationflorence.com per 94 luoghi):
    # lì il luogo si legge da ogni visita, non si scrive quello del primo luogo
    quanti = {}
    for r in risultati:
        if r["esito"] == "calendario": quanti[r["pagina"].rstrip("/")] = quanti.get(r["pagina"].rstrip("/"), 0) + 1
    n = 0
    for r in risultati:
        if r["esito"] != "calendario" or not r["pagina"].startswith("https://") or r["pagina"].rstrip("/") in noti: continue
        noti.add(r["pagina"].rstrip("/")); n += 1
        if quanti[r["pagina"].rstrip("/")] > 1:
            L.append({"nome": f"{urllib.parse.urlparse(r['pagina']).netloc.replace('www.', '')} – visite guidate", "comune": r["comune"],
                      "metodo": "elenco", "url": r["pagina"], "max": 30, "luogo_da_evento": True, "solo_visite": True, "da_places": "più luoghi"})
        else:
            L.append({"nome": f"{r['nome']} – visite guidate", "comune": r["comune"], "metodo": "elenco", "url": r["pagina"], "max": 12,
                      "luogo": r["nome"], "solo_visite": True, "da_places": r["slug"]})
    if n: json.dump(conf, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return n


def main(a):
    sigle = list(CC.TUTTE) if "--tutte" in a else [a[i + 1] for i, x in enumerate(a) if x == "--citta"]
    if "--solo-applica" in a:   # flusso: ogni provincia gira da sola, alla fine si uniscono le pagine buone
        rie = {}
        for s in sigle:
            p = os.path.join(OUT, f"{s}.json")
            if not os.path.exists(p): continue
            d = json.load(open(p, encoding="utf-8")); rie[s] = d["riepilogo"]
            print(f"{s}: {d['riepilogo']} · {applica(s, d['luoghi'])} pagine nuove nella mappa delle fonti")
        json.dump(rie, open(os.path.join(OUT, "riepilogo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return
    cart = a[a.index("--places") + 1]
    oggi = datetime.date.today()
    os.makedirs(OUT, exist_ok=True)
    tutti = luoghi_places(cart, set(sigle))
    rie = {}
    for s in sigle:
        ris = [esito_luogo(l, oggi) for l in tutti if l["sigla"] == s]
        cont = {}
        for r in ris: cont[r["esito"]] = cont.get(r["esito"], 0) + 1
        rie[s] = {"luoghi": len(ris), **cont}
        json.dump({"giorno": oggi.isoformat(), "riepilogo": rie[s], "luoghi": ris}, open(os.path.join(OUT, f"{s}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        n = applica(s, ris) if "--applica" in a else 0
        print(f"{s}: {rie[s]}" + (f" · {n} pagine nuove nella mappa delle fonti" if n else ""), flush=True)
    json.dump(rie, open(os.path.join(OUT, "riepilogo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
