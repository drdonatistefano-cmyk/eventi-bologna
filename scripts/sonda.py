#!/usr/bin/env python3
"""Sonda (15/12/2026, mostre di Matera): prova richieste che l'esplorazione semplice non sa fare — moduli con il «gettone»
di sicurezza (_token), richieste POST, chiamate ajax di WordPress — e stampa dove compare un testo nella risposta.
Legge dati/sonda.json: [{"nome":..., "passi":[{"url":..., "metodo":"GET|POST", "dati":{...}, "cerca":"testo"}]}]
Nei dati, il valore «@token» prende il _token dell'ultima pagina letta (Laravel). I biscotti restano fra i passi.
Non salva niente: serve solo a capire come leggere una fonte prima di scriverne il lettore."""
import http.cookiejar, json, os, re, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402


def gettone(h):
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', h) or re.search(r'value="([^"]+)"[^>]*name="_token"', h)
    return m.group(1) if m else ""


def esegui(prova, stampa=print):
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    ultimo = ""
    for p in prova["passi"]:
        dati = {k: (gettone(ultimo) if v == "@token" else v) for k, v in (p.get("dati") or {}).items()}
        corpo = urllib.parse.urlencode(dati).encode() if p.get("metodo") == "POST" else None
        u = p["url"] if corpo is not None or not dati else p["url"] + ("&" if "?" in p["url"] else "?") + urllib.parse.urlencode(dati)
        req = urllib.request.Request(u, data=corpo, headers={"User-Agent": LS.UA, "Accept-Language": "it-IT,it;q=0.9",
                                                             "Referer": p.get("referer", p["url"])})
        try:
            with op.open(req, timeout=40) as r:
                ultimo = r.read(3_000_000).decode("utf-8", "replace"); stato = r.status
        except Exception as ex:
            stampa(f"   {p.get('metodo','GET')} {u[:120]} → errore {str(ex)[:120]}"); ultimo = ""; continue
        stampa(f"   {p.get('metodo','GET')} {u[:120]} → {stato}, {len(ultimo)} caratteri")
        if p.get("trova"):   # 17/12/2026: tutte le corrispondenze diverse di un'espressione (es. le province di un sito)
            tutte = sorted(set(re.findall(p["trova"], ultimo)))
            stampa(f"   TROVATI {len(tutte)}: " + " ".join(tutte)[:20000])
        cerca, i = p.get("cerca"), 0
        for _ in range(p.get("volte", 3)):
            if not cerca: break
            j = ultimo.find(cerca, i)
            if j < 0: break
            stampa("   CAMPIONE " + re.sub(r"\s+", " ", ultimo[max(0, j - 500): j + 1500])); i = j + 1500
    return ultimo


if __name__ == "__main__":
    for prova in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "dati/sonda.json", encoding="utf-8")):
        print("\n=== " + prova["nome"], flush=True)
        esegui(prova)
