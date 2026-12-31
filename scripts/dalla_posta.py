#!/usr/bin/env python3
"""Aggiornamenti degli eventi arrivati per posta dai locali e dagli organizzatori (10/12/2026).

Stefano, 10/12/2026 13:43: «leggi posta in modo che aggiornamenti come il teatro carcano e jazz club avvengano in automatico,
non passare più dal sottoscritto: recepiscili, aggiorna e via». Un comunicato del Jazz Club Ferrara dice l'ora che in guida
mancava, il Carcano allunga le repliche: la correzione si scrive qui e resta, anche quando le fonti si rileggono (prima si
correggeva eventi.js a mano e il giro dopo poteva rimettere «n.d.»).

dati/dalla_posta.json:
  {"correzioni": [{"cartella": "ferrara", "id": "e194", "luogo": "Jazz Club Ferrara", "data": "2026-12-12",
                   "titolo": "Root 70", "campi": {"ora": "21:30"}, "da": "press@jazzclubferrara.com", "quando": "..."}],
   "aggiunte":   [{"cartella": "milano", "evento": {...campi di eventi.js...}, "da": "...", "quando": "..."}],
   "rimozioni":  [{"cartella": "roma", "id": "e022", "luogo": "OFF/OFF Theatre", "data": "2026-12-19", "titolo": "...",
                   "perche": "non è nel calendario del teatro", "da": "...", "quando": "..."}],
   "mostre":     [{"cartella": "varese", "mostra": {...campi di mostre.js...}, "da": "...", "quando": "..."}]}
11/12/2026 (Stefano: «organizzati per leggere ed aggiornare in automatico programmi che arrivano via mail con programma
nel testo o in allegato»): anche le rimozioni (un evento che il locale dice non suo) e le mostre (mostre.js).
Una correzione trova l'evento per id; se l'id non c'è più, per luogo + data + una parola del titolo. Le correzioni e le
aggiunte di eventi passati si ignorano da sole (aggiorna.py toglie i passati).

Uso da aggiorna.py: ev = applica(ev, out)   (out = percorso di eventi.js: «eventi.js» è Bologna, «milano/eventi.js» Milano)
Uso a mano (o dal giro automatico della posta):
  python3 scripts/dalla_posta.py correggi CARTELLA ID campo=valore ... --da EMAIL
  python3 scripts/dalla_posta.py aggiungi CARTELLA '{"data":..., "artista":..., "luogo":..., ...}' --da EMAIL
  python3 scripts/dalla_posta.py togli CARTELLA ID --perche "…" --da EMAIL
  python3 scripts/dalla_posta.py aggiungi-mostra CARTELLA '{"titolo":..., "sede":..., "inizio":..., "fine":..., ...}' --da EMAIL
  python3 scripts/dalla_posta.py applica CARTELLA      # riscrive subito eventi.js della città (senza aspettare il giro)
Prova: scripts/prova_dalla_posta.py
"""
import datetime
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)
FILE = os.path.join(CASA, "dati", "dalla_posta.json")


def carica(f=FILE):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (OSError, ValueError):
        d = {}
    d.setdefault("_nota", "Aggiornamenti degli eventi arrivati per posta (scripts/dalla_posta.py, Stefano 10/12/2026).")
    d.setdefault("correzioni", [])
    d.setdefault("aggiunte", [])
    d.setdefault("rimozioni", [])
    d.setdefault("mostre", [])
    return d


def salva(d, f=FILE):
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def cartella_di(out):
    """«…/eventi-bologna/eventi.js» → «bologna», «…/milano/eventi.js» → «milano» (Bologna sta nella radice)."""
    d = os.path.dirname(os.path.abspath(out or "eventi.js"))
    # 16/12/2026 (Cobra): un file scritto FUORI dalla copia (cartella temporanea delle prove) non è di nessuna città:
    # prima contava come Bologna e gli eventi arrivati per posta (Scott Hamilton, 15/12) facevano cadere prova_verifica
    if os.path.commonpath([os.path.normpath(d), os.path.normpath(CASA)]) != os.path.normpath(CASA):
        return ""
    if os.path.normpath(d) == os.path.normpath(CASA) or not os.path.exists(os.path.join(CASA, os.path.basename(d))):
        return "bologna"
    return os.path.basename(d)


def _parole(s):
    return {w for w in re.findall(r"[a-zà-ü0-9]{3,}", (s or "").lower())}


def trova(ev, c):
    for e in ev:
        if isinstance(e, dict) and c.get("id") and e.get("id") == c["id"]:
            return e
    pt = _parole(c.get("titolo"))
    for e in ev:
        if not isinstance(e, dict):
            continue
        if (c.get("luogo") or "").lower() == (e.get("luogo") or "").lower() and c.get("data") in (e.get("data"), None) \
                and (not pt or pt & _parole((e.get("artista") or "") + " " + (e.get("chi") or ""))):
            return e
    return None


def applica(ev, out="eventi.js", f=FILE):
    """Applica correzioni e aggiunte della città di «out» all'elenco degli eventi (prima dei controlli di aggiorna.py)."""
    d = carica(f)
    cart = cartella_di(out)
    for c in d["correzioni"]:
        if c.get("cartella", "bologna") != cart:
            continue
        e = trova(ev, c)
        if e is not None:
            e.update(c.get("campi") or {})
            # 29/12/2026 (TaG Teatro a Granarolo): cambiata l'ora, la frase «… domenica 14 febbraio alle 17:00» restava vecchia
            if (c.get("campi") or {}).get("ora") and "descrizione" not in c["campi"]:
                e["descrizione"] = re.sub(r"\balle \d{1,2}[:.]\d{2}(?=\.?$)", "alle " + c["campi"]["ora"], e.get("descrizione") or "")
    for a in d["aggiunte"]:
        if a.get("cartella", "bologna") != cart or not isinstance(a.get("evento"), dict):
            continue
        n = a["evento"]
        if trova(ev, {"luogo": n.get("luogo"), "data": n.get("data"), "titolo": n.get("artista")}) is None:
            ev.append(dict(n))
    for r in d["rimozioni"]:   # 11/12/2026: un evento che il locale dice non suo (o annullato) esce e non torna
        if r.get("cartella", "bologna") != cart:
            continue
        e = trova(ev, r)
        while e is not None:
            ev.remove(e)
            e = trova(ev, {k: v for k, v in r.items() if k != "id"})
    return ev


def applica_mostre(ms, out="mostre.js", f=FILE):
    """11/12/2026: mostre arrivate per posta (es. i Presepi in mostra di Angera) aggiunte a mostre.js della loro città."""
    d = carica(f)
    cart = cartella_di(out)
    for a in d["mostre"]:
        n = a.get("mostra")
        if a.get("cartella", "bologna") != cart or not isinstance(n, dict):
            continue
        pt = _parole(n.get("titolo"))
        gia = [m for m in ms if isinstance(m, dict) and (m.get("sede") or "").lower() == (n.get("sede") or "").lower()
               and pt & _parole(m.get("titolo"))]
        if not gia:
            ms.append(dict(n))
        # 30/12/2026 (Antonacci Lapiccirella: orari e link ufficiale): la mostra c'è già → vale ciò che scrive la sede, ma
        # solo se il titolo è proprio lo stesso (una parola in comune non basta per riscrivere una scheda)
        for m in gia:
            if pt == _parole(m.get("titolo")):
                m.update({k: v for k, v in n.items() if v and k != "id"})
        # 31/12/2026 (Rerum, Livorno): la stessa mostra due volte, la seconda col titolo dell'articolo («"Cinque teste", dal 14
        # novembre al…»): stessa sede, stesso inizio e tutto il titolo della sede dentro → resta solo la scheda della sede
        if len(pt) >= 2 and any(pt == _parole(m.get("titolo")) for m in gia):
            via = [m for m in gia if pt < _parole(m.get("titolo")) and m.get("inizio") == n.get("inizio")]
            ms[:] = [m for m in ms if not any(m is v for v in via)]
    return ms


def _sigla(cart):
    """«milano» → «mi» (dati/citta_pubbliche.json: sigla -> [nome, cartella], «» = Bologna)."""
    try:
        c = json.load(open(os.path.join(CASA, "dati", "citta_pubbliche.json"), encoding="utf-8"))["citta"]
        return next((k for k, v in c.items() if (v[1] or "bologna") == cart), "")
    except (OSError, ValueError, KeyError):
        return ""


def _file_citta(cart):
    return os.path.join(CASA, "eventi.js" if cart == "bologna" else os.path.join(cart, "eventi.js"))


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cosa, cart = argv[1], argv[2]
    da = argv[argv.index("--da") + 1] if "--da" in argv else ""
    quando = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    d = carica()
    if cosa == "correggi":
        campi = dict(x.split("=", 1) for x in argv[4:] if "=" in x and not x.startswith("--"))
        f = _file_citta(cart)
        t = open(f, encoding="utf-8").read()
        ev = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
        e = trova(ev, {"id": argv[3]})
        if e is None:
            print(f"{argv[3]} non c'è in {f}")
            return 1
        d["correzioni"].append({"cartella": cart, "id": argv[3], "luogo": e.get("luogo"), "data": e.get("data"),
                                "titolo": e.get("artista"), "campi": campi, "da": da, "quando": quando})
    elif cosa == "aggiungi":
        n = json.loads(argv[3])
        for k in ("data", "artista", "luogo", "citta"):
            if not n.get(k):
                print(f"manca «{k}»")
                return 1
        d["aggiunte"].append({"cartella": cart, "evento": n, "da": da, "quando": quando})
    elif cosa == "togli":
        f = _file_citta(cart)
        t = open(f, encoding="utf-8").read()
        ev = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["eventi"]
        e = trova(ev, {"id": argv[3]})
        if e is None:
            print(f"{argv[3]} non c'è in {f}")
            return 1
        perche = argv[argv.index("--perche") + 1] if "--perche" in argv else ""
        d["rimozioni"].append({"cartella": cart, "id": argv[3], "luogo": e.get("luogo"), "data": e.get("data"),
                               "titolo": e.get("artista"), "perche": perche, "da": da, "quando": quando})
    elif cosa == "aggiungi-mostra":
        n = json.loads(argv[3])
        for k in ("titolo", "sede", "citta", "inizio", "fine", "categoria"):
            if not n.get(k):
                print(f"manca «{k}»")
                return 1
        d["mostre"].append({"cartella": cart, "mostra": n, "da": da, "quando": quando})
        salva(d)
        print("mostra salvata: entra in mostre.js al prossimo giro della città")
        return 0
    elif cosa != "applica":
        print(__doc__)
        return 2
    salva(d)
    if cosa in ("correggi", "aggiungi", "applica"):
        # riscrive subito la città con aggiorna.py (stessi controlli del giro di ogni giorno)
        f = _file_citta(cart)
        sig = _sigla(cart)
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            q = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), f, "--out", f]
                               + (["--citta", sig] if sig and cart != "bologna" else []),
                               capture_output=True, text=True, cwd=tmp)
        print(q.stdout[-600:])
        if q.returncode:
            print("aggiorna.py non ha scritto niente (vedi sopra): l'aggiornamento è salvato e vale dal prossimo giro")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
