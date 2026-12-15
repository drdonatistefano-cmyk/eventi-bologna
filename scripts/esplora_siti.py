#!/usr/bin/env python3
"""Esplorazione dei siti di teatri e locali per la mappa delle fonti (7/12/2026, regola di Stefano: «quando implementiamo una
nuova provincia … prepari il calendario, leggi il calendario per tutte»). Per ogni sito dice come si può leggere il programma:
- risposta (codice HTTP), titolo, robots.txt;
- API di The Events Calendar (WordPress «tribe»): quanti eventi;
- eventi schema.org (JSON-LD) nella pagina, link a calendari ICS;
- le pagine che sembrano il programma (stagione, cartellone, calendario, eventi, spettacoli, concerti, agenda…) e, per le prime
  tre, quanti link a pagine di singoli eventi e quanti eventi JSON-LD contengono.
Non salva niente: stampa una riga «CONSIGLIO» per sito, da copiare in dati/locali_sito.json dopo averla provata.
Uso: python3 scripts/esplora_siti.py URL [URL …]   oppure   --file dati/esplora.txt (una riga: sigla|nome|comune|url)
"""
import json, re, sys, time, urllib.parse
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import locali_sito as LS  # noqa: E402

PAROLE = r"stagion|cartellon|calendar|programm|eventi|events|spettacol|concert|agenda|rassegn|in-scena|appuntament|prossim|biglietteria|teatro-"


def evento_jsonld(h):
    n = 0
    for b in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h):
        n += len(re.findall(r'"@type"\s*:\s*"(?:\w+)?Event"', b))
    return n


def moduli(h):
    """8/12/2026 (Visite guidate): campi dei moduli di ricerca (select/input con name e valori) e indirizzi di API
    trovati negli script (fetch/ajax/json), per leggere i calendari che si caricano con JavaScript."""
    out = []
    for nome, corpo in re.findall(r'(?is)<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', h):
        val = [v for v in re.findall(r'(?i)<option[^>]*value="([^"]*)"', corpo) if v][:25]
        out.append(f"select {nome}: {', '.join(val)}")
    for nome in re.findall(r'(?i)<input[^>]*name="([^"]+)"', h):
        if not re.match(r"(?i)(form_|_token|csrf)", nome): out.append(f"input {nome}")
    api = sorted(set(re.findall(r'["\'](/?(?:[\w.-]+/)*(?:api|ajax|json|wp-json|graphql)[\w./?=&%-]*)["\']', h)))[:15]
    if api: out.append("api: " + " ".join(api))
    return list(dict.fromkeys(out))


def campione(h, cerca, n=2500):
    """8/12/2026: il pezzo di HTML intorno alla prima volta che compare «cerca» (per scrivere un lettore nuovo)."""
    i = h.find(cerca)
    return "" if i < 0 else re.sub(r"\s+", " ", h[max(0, i - n // 3): i + n])


def collegamenti(base, h):
    out = []
    for href, txt in re.findall(r'(?is)<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', h):
        u = urllib.parse.urljoin(base, href.strip())
        if urllib.parse.urlparse(u).netloc.replace("www.", "") != urllib.parse.urlparse(base).netloc.replace("www.", ""): continue
        t = re.sub(r"<[^>]+>|\s+", " ", txt).strip()[:40]
        out.append((u, t))
    return out


def esplora(riga):
    parti = riga.split("|")
    url = parti[-1].strip()
    # 15/12/2026 (mostre di Matera): «URL ##TESTO» stampa l'HTML intorno alle prime tre volte che compare TESTO in quella pagina
    cerca_qui = ""
    if " ##" in url: url, cerca_qui = [x.strip() for x in url.split(" ##", 1)]
    if not url.startswith("http"): url = "https://" + url
    nome = " | ".join(p.strip() for p in parti[:-1])
    print(f"\n=== {nome} {url}", flush=True)
    try: ok = LS.permesso(url)
    except Exception: ok = True
    if not ok:
        print("   robots.txt vieta la lettura"); print("   CONSIGLIO: nessuno (robots)"); return
    fin, h = LS.get(url)
    if not h:
        print("   nessuna risposta (sito giù, bloccato o indirizzo sbagliato)"); print("   CONSIGLIO: cercare l'indirizzo giusto"); return
    tit = re.sub(r"\s+", " ", (re.search(r"(?is)<title>(.*?)</title>", h) or [None, ""])[1]).strip()[:80]
    base = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(fin))
    print(f"   arrivo {fin} · «{tit}» · JSON-LD eventi {evento_jsonld(h)} · WordPress {'sì' if 'wp-content' in h else 'no'}")
    if "--ld" in sys.argv:   # 7/12/2026: mostra il primo blocco schema.org con un evento (per capire dove stanno titolo e luogo)
        for blk in re.findall(r'(?s)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h):
            if "Event" in blk: print("   LD:", re.sub(r"\s+", " ", blk)[:1500]); break
    if CAMPIONE:
        print("   CAMPIONE", campione(h, CAMPIONE))
    if cerca_qui:
        i = 0
        for _ in range(3):
            j = h.find(cerca_qui, i)
            if j < 0: break
            print("   CAMPIONE", re.sub(r"\s+", " ", h[max(0, j - 700): j + 1800])); i = j + 1800
    if "--moduli" in sys.argv:
        for r in moduli(h): print("   MODULO", r[:400])
    trib = 0
    _, t = LS.get(base + "/wp-json/tribe/events/v1/events?per_page=50")
    if t.strip().startswith("{"):
        try: trib = len(json.loads(t).get("events", []))
        except Exception: trib = 0
    ics = re.findall(r'href="([^"]+(?:\.ics|ical=1)[^"]*)"', h)
    print(f"   tribe: {trib} eventi · ICS: {ics[:2]}")
    cand, visti = [], set()
    for u, tx in collegamenti(fin, h):
        if u in visti: continue
        visti.add(u)
        if re.search(PAROLE, (u + " " + tx).lower()): cand.append((u, tx))
    print(f"   pagine del programma: {len(cand)}")
    migliore, mn = None, -1
    for u, tx in cand[:4]:
        _, h2 = LS.get(u)
        ev = len(set(re.findall(LS.EVLINK, h2, re.I))) if h2 else 0
        jl = evento_jsonld(h2) if h2 else 0
        print(f"     - {u} «{tx}» · link a eventi {ev} · JSON-LD {jl}")
        if ev + 3 * jl > mn: migliore, mn, mj = u, ev + 3 * jl, jl
    ev0 = len(set(re.findall(LS.EVLINK, h, re.I)))
    if trib: c = {"metodo": "tribe", "url": base}
    elif ics: c = {"metodo": "ics", "url": urllib.parse.urljoin(fin, ics[0])}
    elif migliore and mn > max(ev0, 0): c = {"metodo": "jsonld" if mj >= 3 else "elenco", "url": migliore}
    elif ev0 or evento_jsonld(h): c = {"metodo": "jsonld" if evento_jsonld(h) >= 3 else "elenco", "url": fin}
    else: c = None
    print("   CONSIGLIO:", json.dumps(c, ensure_ascii=False) if c else "nessun programma leggibile trovato: pagina a mano (cartelloni)")


CAMPIONE = ""
if __name__ == "__main__":
    if "--campione" in sys.argv:   # --campione TESTO: stampa l'HTML intorno a TESTO
        k = sys.argv.index("--campione"); CAMPIONE = sys.argv[k + 1]; del sys.argv[k:k + 2]
    righe = []
    a = sys.argv[1:]
    if a[:1] == ["--file"]:
        righe = [r.strip() for r in open(a[1], encoding="utf-8") if r.strip() and not r.startswith("#")]
        a = [x for x in a if x not in ("--ld", "--moduli")]
    else: righe = a
    t0 = time.time()
    for r in righe:
        try: esplora(r)
        except Exception as ex: print("   errore:", str(ex)[:120])
    print(f"\nfatto: {len(righe)} siti in {time.time()-t0:.0f} s")
