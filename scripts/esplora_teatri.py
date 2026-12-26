#!/usr/bin/env python3
"""Esplora i siti dei teatri che in guida non danno niente (26/12/2026, Stefano: «continua a cercare fonti, batti minuziosamente
comuni, province, zone»). Per ogni sito: la home e le pagine che si chiamano stagione, cartellone, calendario, programma, spettacoli,
eventi (al massimo 6, robots.txt rispettato), e quante date future ci sono scritte. Non salva niente: dice dove c'è un programma da leggere.

  esplora_teatri.py --elenco [sigle]   scrive dati/sonda.json coi teatri del censimento che hanno un sito e nessuno spettacolo in guida
  (la sonda, sul ramo claude/events-fonti-…, li apre: voce {"esplora": [...]})"""
import base64, datetime, html, json, os, re, sys, urllib.parse, zlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circuiti as CI, locali_sito as LS  # noqa: E402

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAROLE = re.compile(r"(?i)stagion|cartellon|calendari|programm|spettacol|eventi|in[- ]scena|agenda|rassegn|2026|2027|teatro")
FUORI = re.compile(r"(?i)\.(?:jpe?g|png|webp|gif|zip|docx?|mp4|ics|pdf|css|js)(?:\?|$)|facebook|instagram|youtube|mailto:|tel:|#|login|carrello|cart|privacy|cookie|archivi|202[0-4]|2025(?!.?2[67])")
NON_SITO = re.compile(r"(?i)facebook\.|instagram\.|wikipedia\.|youtube\.|google\.|tripadvisor|fondoambiente|beniculturali|mymovies")


def righe(h):
    h = re.sub(r"(?s)<(script|style|svg|noscript|head)\b.*?</\1>", " ", h or "")
    h = re.sub(r"(?i)<(?:br|/?(?:p|div|li|ul|h\d|tr|td|section|article|header|a))\b[^>]*>", "\n", h)
    h = html.unescape(re.sub(r"<[^>]+>", "", h))
    return [r for r in (re.sub(r"\s+", " ", x).strip() for x in h.split("\n")) if r]


def date_future(h, oggi=None):
    """I giorni futuri scritti in una pagina (col mese vicino), oltre a quelli dei dati per i programmi (jsonld)."""
    oggi = oggi or datetime.date.today(); out = set()
    for r in righe(h):
        if len(r) < 400 and re.search(r"\d", r):
            for d in CI.date_it(r, oggi):
                if d > oggi: out.add(d.isoformat())
    for m in re.finditer(r'"startDate"\s*:\s*"(20\d\d-\d\d-\d\d)', h or ""):
        if m.group(1) > oggi.isoformat(): out.add(m.group(1))
    return sorted(out)


def collegamenti(base, h):
    """Le pagine dello stesso sito che promettono un programma, le più promettenti prima."""
    casa = urllib.parse.urlparse(base).netloc.replace("www.", ""); voti = {}
    for u, t in re.findall(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', h or ""):
        u = urllib.parse.urljoin(base, html.unescape(u.strip())); t = re.sub(r"<[^>]+>", " ", t)
        if urllib.parse.urlparse(u).netloc.replace("www.", "") != casa or FUORI.search(u) or u.rstrip("/") == base.rstrip("/"): continue
        s = u.split("//", 1)[-1].split("/", 1)[-1] + " " + t
        if not PAROLE.search(s): continue
        v = 3 * bool(re.search(r"2026.{0,3}2?0?27|2027", s)) + 2 * bool(re.search(r"(?i)stagion|cartellon|calendari", s)) + bool(re.search(r"(?i)programm|spettacol|eventi", s))
        voti[u] = max(v, voti.get(u, 0))
    return [u for u, v in sorted(voti.items(), key=lambda x: (-x[1], len(x[0]))) if v][:5]


def pagina(u):
    return LS.get(u)[1]


def esplora(t):
    u = t["sito"]; u = u if u.startswith("http") else "http://" + u; r = dict(t, pagine=[])
    try:
        if not LS.permesso(u): return dict(r, esito="robots.txt vieta")
        h = pagina(u)
    except Exception as ex: return dict(r, esito=f"errore {str(ex)[:60]}")
    if not h: return dict(r, esito="non risponde")
    pagine = [(u, h)]
    for x in collegamenti(u, h):
        try:
            if LS.permesso(x): pagine.append((x, pagina(x)))
        except Exception: continue   # muto: una pagina che non si apre non ferma le altre dello stesso teatro
    for x, p in pagine:
        d = date_future(p); r["pagine"].append([x, len(d), d[-1] if d else "", p.count('"startDate"'), len(p)])
    r["pagine"].sort(key=lambda y: -y[1]); r["esito"] = "letto"
    migliore = next((p for x, p in pagine if x == r["pagine"][0][0]), "")
    if r["pagine"][0][1] >= 2: r["testo"] = base64.b64encode(zlib.compress("\n".join(righe(migliore)).encode(), 9)).decode()
    return r


def tutti(elenco, stampa=print):
    with ThreadPoolExecutor(24) as ex:
        for r in ex.map(esplora, elenco): stampa("   ESPLORA " + json.dumps(r, ensure_ascii=False))


def elenco(sigle):
    import copertura_comuni as K, citta_cfg as CC
    from censimento_luoghi import stesso_nome
    out, visti = [], set()
    for s in sigle or CC.TUTTE:
        p = os.path.join(R, "dati", "censimento_luoghi", f"{s}.json")
        if not os.path.exists(p): continue
        luoghi = {e.get("luogo", "") for e in K.dati_guida(s)[0]} - {""}
        for x in json.load(open(p, encoding="utf-8"))["luoghi"]:
            u = x.get("sito", "")
            if x.get("cat") != "teatro" or not u or u in visti or NON_SITO.search(u) or any(stesso_nome(x["nome"], l) for l in luoghi): continue
            visti.add(u); out.append({"s": s, "nome": x["nome"], "comune": x.get("comune", ""), "sito": u})
    return out


if __name__ == "__main__":
    e = elenco([a for a in sys.argv[1:] if not a.startswith("--")])
    json.dump([{"nome": "teatri senza spettacoli in guida", "esplora": e}], open(os.path.join(R, "dati", "sonda.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(e), "siti")
