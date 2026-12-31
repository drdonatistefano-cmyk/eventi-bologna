#!/usr/bin/env python3
"""Sonda (15/12/2026, mostre di Matera): prova richieste che l'esplorazione semplice non sa fare — moduli con il «gettone»
di sicurezza (_token), richieste POST, chiamate ajax di WordPress — e stampa dove compare un testo nella risposta.
Legge dati/sonda.json: [{"nome":..., "passi":[{"url":..., "metodo":"GET|POST", "dati":{...}, "cerca":"testo"}]}]
Nei dati, il valore «@token» prende il _token dell'ultima pagina letta (Laravel). I biscotti restano fra i passi.
Non salva niente: serve solo a capire come leggere una fonte prima di scriverne il lettore.
22/12/2026: in un passo, «lungo» (quanto testo mostrare), «segui» N con «cerca_dopo» [testi] (apre le prime N pagine trovate)."""
import base64, http.cookiejar, json, os, re, sys, urllib.parse, urllib.request, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402


def gettone(h):
    m = re.search(r'name="_token"[^>]*value="([^"]+)"', h) or re.search(r'value="([^"]+)"[^>]*name="_token"', h)
    return m.group(1) if m else ""


def _uno(x):
    """Un'espressione con più gruppi (a|b) dà una tupla: vale il primo gruppo pieno."""
    return x if isinstance(x, str) else next((g for g in x if g), "")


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
                ultimo = r.read(int(p.get("massimo", 3_000_000))).decode("utf-8", "replace"); stato = r.status
        except Exception as ex:
            stampa(f"   {p.get('metodo','GET')} {u[:120]} → errore {str(ex)[:120]}"); ultimo = ""; continue
        stampa(f"   {p.get('metodo','GET')} {u[:120]} → {stato}, {len(ultimo)} caratteri")
        if p.get("intera"):   # 26/12/2026: la pagina intera, compressa (per scrivere il lettore e la sua prova senza tornare sul sito)
            stampa("   INTERA " + u + " " + base64.b64encode(zlib.compress(ultimo.encode(), 9)).decode())
        lungo = int(p.get("lungo", 1500))   # 22/12/2026: quanto testo mostrare dopo il punto trovato
        if p.get("trova"):   # 17/12/2026: tutte le corrispondenze diverse di un'espressione (es. le province di un sito)
            tutte = sorted(set(_uno(x) for x in re.findall(p["trova"], ultimo)))
            stampa(f"   TROVATI {len(tutte)}: " + " ".join(tutte)[:int(p.get("trovati_max", 20000))])
        cerca, i = p.get("cerca"), 0
        for _ in range(p.get("volte", 3)):
            if not cerca: break
            j = ultimo.find(cerca, i)
            if j < 0: break
            stampa("   CAMPIONE " + re.sub(r"\s+", " ", ultimo[max(0, j - 500): j + lungo])); i = j + lungo
        # 22/12/2026 (modello unico dei siti dei comuni): «segui» apre le prime N pagine trovate da «trova» (nell'ordine della
        # pagina) e mostra il testo intorno a ogni voce di «cerca_dopo»: serve a vedere com'è fatta la scheda di un evento
        if p.get("segui") and p.get("trova"):
            ordine = []
            for x in re.findall(p["trova"], ultimo):
                x = _uno(x)
                if x and x not in ordine: ordine.append(x)
            for x in ordine[:int(p["segui"])]:
                u2 = urllib.parse.urljoin(u, x.replace("\\/", "/"))
                try:
                    with op.open(urllib.request.Request(u2, headers={"User-Agent": LS.UA, "Accept-Language": "it-IT,it;q=0.9"}), timeout=40) as r:
                        h2 = r.read(3_000_000).decode("utf-8", "replace")
                except Exception as ex:
                    stampa(f"   SEGUE {u2[:140]} → errore {str(ex)[:100]}"); continue
                stampa(f"   SEGUE {u2[:140]} → {len(h2)} caratteri")
                for c2 in p.get("cerca_dopo", []):
                    j = h2.find(c2)
                    stampa(f"   DOPO «{c2}» " + (re.sub(r"\s+", " ", h2[max(0, j - 150): j + lungo]) if j >= 0 else "(non c'è)"))
    return ultimo


if __name__ == "__main__":
    for prova in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "dati/sonda.json", encoding="utf-8")):
        print("\n=== " + prova["nome"], flush=True)
        if prova.get("esplora"):   # 26/12/2026: tanti teatri insieme, vedi esplora_teatri.py
            import esplora_teatri; esplora_teatri.tutti(prova["esplora"]); continue
        if prova.get("nazionali"):   # 31/12/2026: legge le agende nazionali e stampa il risultato intero, compresso
            import agende_nazionali as AN, datetime as dt
            fonti = [f for f in json.load(open(AN.STD, encoding="utf-8"))["nazionali"] if f["id"] in prova["nazionali"]]
            ev, err = AN.leggi_fonti(fonti, LS.METODI, dt.date.today().isoformat())
            for n, e in ev.items(): print(n, len(e), "eventi in", len(AN.comuni_scritti(e)), "comuni")
            print("errori:", err); import agende_serate as AS
            print("RISULTATO " + base64.b64encode(zlib.compress(json.dumps({"fonti": ev, "locali": AS.luoghi_noti()}, ensure_ascii=False).encode(), 9)).decode()); continue
        if prova.get("assaggia"):   # 31/12/2026: tante fonti insieme, col giudizio, vedi assaggia.py
            import assaggia; assaggia.tutti(prova["assaggia"]); continue
        esegui(prova)
