#!/usr/bin/env python3
"""Unisce i risultati della lettura automatica fatta in parallelo, una macchina per città (7/12/2026, Stefano: «ho bisogno di
operazioni veloci»). Uso: python3 scripts/unisci_auto.py <cartella con citta-xx/…>
- i file di una città (eventi.js, mostre.js, dati/auto_xx.json, dati/portale_xx.json) si copiano al loro posto;
- le memorie in comune (dati/generi_artisti.json, dati/visitromagna.json: dizionari) si uniscono: si tengono le voci di tutti;
- scrive /tmp/file_da_salvare.txt (per salva.sh) e /tmp/citta_fallite.txt (sigle la cui lettura non è riuscita)."""
import glob, json, os, re, shutil, sys, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN_COMUNE = {"dati/generi_artisti.json", "dati/visitromagna.json"}


# 8/12/2026 (Bologna: le descrizioni scritte a mano mentre la lettura girava sono state ricoperte dal giro): eventi.js e
# mostre.js non si copiano più sopra, si uniscono a tre vie. Base = il file da cui la lettura è partita (base/… nell'artefatto).
# Una modifica fatta a mano dopo la base vince (descrizione, genere, titolo, luogo…); uno spettacolo tolto a mano non torna;
# gli spettacoli nuovi della lettura entrano; quelli che la lettura ha tolto (finiti, fuori provincia) escono.
CAMPI = {"eventi": "eventi", "mostre": "mostre"}


def _n(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def chiave(x):
    if "titolo" in x: return ("m", _n(x.get("titolo"))[:40], _n(x.get("sede"))[:30])
    return ("e", x.get("data"), _n(x.get("luogo"))[:30], _n(x.get("artista"))[:30])


def leggi_js(p):
    t = open(p, encoding="utf-8").read()
    return t[:t.index("=") + 1], json.loads(t[t.index("=") + 1:].strip().rstrip(";"))


def elenco(d):
    if isinstance(d, list): return d, None
    k = next((k for k in ("eventi", "mostre") if isinstance(d.get(k), list)), None)
    return (d[k] if k else []), k


def tre_vie(cur, inc, base):
    """cur = file attuale del ramo, inc = file della lettura, base = file da cui la lettura è partita (liste di dizionari)."""
    mi, mb = {chiave(x): x for x in inc}, {chiave(x): x for x in base}
    out, visti = [], set()
    for c in cur:
        k = chiave(c); visti.add(k)
        if k in mi:
            i, b = mi[k], mb.get(k)
            m = dict(i)
            for f, v in c.items():
                if b is None or b.get(f) != v: m[f] = v   # cambiato a mano dopo la base: vince
            out.append(m)
        elif k not in mb: out.append(c)                    # aggiunto a mano dopo la base
    for k, i in mi.items():
        if k not in visti and k not in mb: out.append(i)  # nuovo della lettura (se era nella base e ora manca: tolto a mano)
    return out


def unisci_file(dest, nuovo, base):
    if not (os.path.exists(dest) and base and os.path.exists(base)):
        shutil.copyfile(nuovo, dest); return "copiato"
    try:
        pc, dc = leggi_js(dest); pn, dn = leggi_js(nuovo); _, db = leggi_js(base)
    except Exception:
        shutil.copyfile(nuovo, dest); return "copiato"
    lc, k = elenco(dc); ln, _ = elenco(dn); lb, _ = elenco(db)
    unito = tre_vie(lc, ln, lb)
    if k: dn[k] = unito
    else: dn = unito
    blob = json.dumps(dn, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(dest, "w", encoding="utf-8").write(pn + blob + ";\n")
    return "unito"


# 24/12/2026 (Stefano: «assessment di tutte le fonti… che tutto sia in ordine»): le agende regionali (le pagine del Tacco di
# Bacco per il Veneto o la Lombardia) scrivono a volte solo il nome del teatro, senza il comune; ogni provincia che legge
# quella pagina lo prendeva per suo e lo metteva nel capoluogo: 12 spettacoli del Teatro Corso di Mestre risultavano a
# Treviso, il Teatro Fumagalli di Cantù a Milano, Lecco e Varese. Qui, quando tutte le province sono state lette, lo stesso
# spettacolo (stessa pagina della fonte, stessa data, stesso luogo) in più province dice che il luogo è uno solo: resta
# nella provincia «di casa» e le altre lo perdono. La casa si decide coi fatti: il nome del luogo porta il nome di un comune
# di quella provincia, oppure solo lì il luogo ha spettacoli presi anche da ALTRE fonti. In parità non si tocca niente.
CASA = os.path.join("dati", "luoghi_di_casa.json")


def _dominio(u):
    return re.sub(r"^www\.", "", re.sub(r"^https?://([^/]+).*$", r"\1", str(u or "").lower()))


def luoghi_di_casa(province, comuni):
    """province: {sigla: [eventi]}; comuni: {sigla: nomi dei comuni}. → ({luogo normalizzato: sigla di casa},
    {sigla: [eventi da togliere]}, [luoghi in parità, lasciati come sono])."""
    insieme = {}   # luogo → {(fonte, data): {sigle}}
    for s, ev in province.items():
        for e in ev:
            if e.get("fonte") and e.get("luogo"): insieme.setdefault(_n(e["luogo"]), {}).setdefault((e["fonte"], e.get("data")), set()).add(s)
    casa, togli, pari = {}, {}, []
    for luogo, coppie in insieme.items():
        doppie = {k: v for k, v in coppie.items() if len(v) > 1}
        if not doppie or len(luogo) < 5: continue
        sigle = set().union(*doppie.values()); fonti = {_dominio(k[0]) for k in doppie}
        def punti(s):
            nome = any(len(c) >= 4 and re.search(r"\b" + re.escape(c) + r"\b", luogo) for c in (_n(x) for x in comuni.get(s, ())))
            altre = sum(1 for e in province[s] if _n(e.get("luogo")) == luogo and _dominio(e.get("fonte")) not in fonti)
            return (1 if nome else 0, min(altre, 1))
        voti = sorted(((punti(s), s) for s in sigle), reverse=True)
        if voti[0][0] == (0, 0) or voti[0][0] == voti[1][0]: pari.append(luogo); continue
        casa[luogo] = voti[0][1]
        for s in sigle - {voti[0][1]}:
            togli.setdefault(s, []).extend(e for e in province[s] if _n(e.get("luogo")) == luogo and _dominio(e.get("fonte")) in fonti)
    return casa, togli, pari


def una_casa_sola(radice=R):
    """Applica luoghi_di_casa ai file eventi.js di tutte le province e tiene la memoria in dati/luoghi_di_casa.json (la legge
    scripts/locali_sito.py al giro dopo: lo spettacolo non rientra nella provincia sbagliata). → file cambiati."""
    sys.path.insert(0, os.path.join(R, "scripts"))
    import citta_cfg as CC, locali_sito as LS
    file_di, province, teste = {}, {}, {}
    for s in CC.TUTTE:
        p = os.path.join(radice, CC.TUTTE[s][1].strip("./"), "eventi.js")
        try: teste[s], d = leggi_js(p)
        except (OSError, ValueError): continue   # muto: provincia senza file degli spettacoli
        province[s], _ = elenco(d); file_di[s] = (p, d)
    casa, togli, pari = luoghi_di_casa(province, {s: LS.comuni_di(s) for s in province})
    cambiati = []
    for s, via in togli.items():
        fuori = {id(e) for e in via}; p, d = file_di[s]
        tenuti = [e for e in province[s] if id(e) not in fuori]
        if isinstance(d, list): d = tenuti
        else: d[elenco(d)[1]] = tenuti
        open(p, "w", encoding="utf-8").write(teste[s] + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
        cambiati.append(os.path.relpath(p, radice))
        print(f"  una casa sola: {s} perde {len(via)} spettacoli di luoghi di un'altra provincia (" + ", ".join(sorted({e['luogo'] for e in via})[:6]) + ")")
    pm = os.path.join(radice, CASA)
    try: memoria = json.load(open(pm, encoding="utf-8"))
    except (OSError, ValueError): memoria = {}   # muto: primo giro, la memoria nasce ora
    nuova = dict(memoria.get("luoghi") or {}, **casa)
    if nuova != (memoria.get("luoghi") or {}):
        json.dump({"_nota": "Luoghi che un'agenda regionale scrive senza comune e la provincia in cui stanno davvero (scripts/unisci_auto.py, una_casa_sola): chi legge (scripts/locali_sito.py) non li mette più nelle altre province. Per correggere una voce sbagliata: cambiarla qui.",
                   "luoghi": dict(sorted(nuova.items()))}, open(pm, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(pm, "a").write("\n")
    # sempre nell'elenco dei file da salvare se c'è: il salvataggio rifà l'unione una seconda volta, e al secondo passaggio la
    # memoria appena scritta risulta «uguale» (giro di prova del 24/12: la memoria non veniva salvata)
    if os.path.exists(pm): cambiati.append(CASA)
    if pari: print("  una casa sola: in parità, lasciati come sono: " + ", ".join(sorted(pari)[:12]))
    return cambiati


def unisci(arrivi, radice=R, uscita="/tmp"):
    salvare, fallite, comuni = [], [], {}
    for d in sorted(glob.glob(os.path.join(arrivi, "citta-*"))):
        for f in glob.glob(os.path.join(d, "**", "*"), recursive=True):
            if os.path.isdir(f): continue
            rel = os.path.relpath(f, d)
            if rel.startswith("base/"): continue
            if rel.startswith("esito_"):
                if open(f).read().strip() != "success": fallite.append(rel[6:-4])
                continue
            if rel in IN_COMUNE:
                try: comuni.setdefault(rel, {}).update(json.load(open(f, encoding="utf-8")))
                except Exception: pass
                continue
            dest = os.path.join(radice, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if os.path.basename(rel) in ("eventi.js", "mostre.js"):
                print(f"  {rel}: {unisci_file(dest, f, os.path.join(d, 'base', rel))}")
            else:
                shutil.copyfile(f, dest)
            salvare.append(rel)
    for rel, nuovo in comuni.items():
        dest = os.path.join(radice, rel)
        vecchio = json.load(open(dest, encoding="utf-8")) if os.path.exists(dest) else {}
        vecchio.update(nuovo)
        json.dump(vecchio, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        salvare.append(rel)
    try: salvare += una_casa_sola(radice)
    except Exception as ex: print(f"  una casa sola: non riuscita ({type(ex).__name__}: {str(ex)[:120]}), i file restano come sono")
    open(os.path.join(uscita, "file_da_salvare.txt"), "w").write(" ".join(sorted(set(salvare))) + "\n")
    open(os.path.join(uscita, "citta_fallite.txt"), "w").write(" ".join(fallite) + ("\n" if fallite else ""))
    print(f"unisci_auto: {len(set(salvare))} file da salvare; letture non riuscite: {' '.join(fallite) or 'nessuna'}")
    return sorted(set(salvare)), fallite


if __name__ == "__main__":
    unisci(sys.argv[1])
