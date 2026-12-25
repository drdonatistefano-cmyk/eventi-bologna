"""Descrizioni «gemelle», 8/12/2026: lo stesso spettacolo in tournée ha spesso una buona descrizione in una città e una
scheda vuota in un'altra («Shamzy - Wasabi» scritto a Bologna, vuoto a Bari, Milano, Napoli e Roma).
Stefano 8/12: «Devi completare le schede vuote.»

Per ogni scheda degli Spettacoli vuota (schede_vuote.vuota) si cerca, in tutte le città, una scheda con lo stesso titolo
(lettere e cifre, senza maiuscole) e una descrizione buona; se c'è, la si copia. Non si copiano descrizioni che nominano
una sala («al Teatro Verdi», «porta al …», «produzione Teatro …»): in un'altra città sarebbero sbagliate.

Prima delle descrizioni delle altre città vale dati/spettacoli_a_mano.json (titolo → descrizione verificata, scritta a
mano per gli spettacoli in tournée che nessuna fonte descrive; oppure titolo → {"descrizione", "chi"} quando serve anche chi
è in scena): resta anche quando i giri rifanno le schede.

Uso: import descrizioni_gemelle; descrizioni_gemelle.applica(eventi)   (aggiorna.py lo fa a ogni giro)
     python3 scripts/descrizioni_gemelle.py      applica a tutti gli eventi.js delle città
Prova: scripts/prova_descrizioni_gemelle.py.
"""
import glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schede_vuote as SV  # noqa: E402

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOMINA_SALA = re.compile(r"\b(al|alla|all'|allo|nel|nella|presso|produzione)\s+(teatro|cinema|auditorium|palazzetto|"
                         r"pala\w*|arena|sala|club|circolo|piazza|stadio|forum)\b|\bporta al\b", re.I)
DEBOLE = re.compile(r"^spettacolo dal vivo di ", re.I)
# un ciclo («lezione del ciclo 4Dummies») ha lo stesso titolo ma un tema diverso a ogni data: non si copia
CICLO = re.compile(r"\b(ciclo|rassegna|serie|puntata|appuntamento)\b", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def _carica(p):
    s = open(p, encoding="utf-8").read()
    return json.loads(s[s.index("{"):s.rindex("}") + 1]).get("eventi", [])


def buona(e):
    d = (e.get("descrizione") or "").strip()
    import regole_auto as RA   # 25/12/2026: gli orari della cassa tornavano copiati dall'elenco di tutta Italia
    return bool(d) and not RA.CASSA.match(d) and not SV.vuota("Spettacoli", e) and not NOMINA_SALA.search(d) and not DEBOLE.match(d) and not CICLO.search(d)


def libreria(altri=None):
    """titolo normalizzato → descrizione buona, da tutti gli eventi.js (o dall'elenco dato)."""
    if altri is None:
        altri = []
        for p in [os.path.join(R, "eventi.js")] + sorted(glob.glob(os.path.join(R, "*", "eventi.js"))):
            try: altri += _carica(p)
            except Exception: pass
    lib = {}
    try:
        for t, d in json.load(open(os.path.join(R, "dati", "spettacoli_a_mano.json"), encoding="utf-8")).items():
            if not t.startswith("_"): lib[norm(t)] = (d["descrizione"], d.get("chi")) if isinstance(d, dict) else (d, None)
    except FileNotFoundError:
        pass
    for e in altri:
        k = norm(e.get("artista"))
        if len(k) >= 6 and buona(e): lib.setdefault(k, (e["descrizione"].strip(), e.get("chi")))
    return lib


def _altra_data(testo, e):
    """Il testo da copiare parla di un altro giorno: è un'altra occasione con lo stesso nome, non lo stesso spettacolo."""
    try:
        import locali_sito as _LS
        return _LS.altra_data(testo, e.get("data", ""), e.get("fino", ""))
    except ImportError:
        return False


def applica(eventi, lib=None):
    """Completa le schede vuote di eventi; restituisce quante."""
    lib = libreria() if lib is None else lib
    n = 0
    for e in eventi:
        if SV.vuota("Spettacoli", e):
            d = lib.get(norm(e.get("artista")))
            if isinstance(d, str): d = (d, None)
            if d and _altra_data(d[0], e):   # 15/12/2026 (Laura Morante a Potenza col testo della presentazione romana del 16 dicembre)
                continue
            if d:
                e["descrizione"] = d[0]; n += 1
                if d[1] and not e.get("chi"): e["chi"] = d[1]   # chi è in scena: la regola dei nomi vuole il riquadro
    for e in eventi:   # schede già completate a un giro precedente senza «chi»
        d = lib.get(norm(e.get("artista")))
        if isinstance(d, tuple) and d[1] and not e.get("chi") and (e.get("descrizione") or "").strip() == d[0]: e["chi"] = d[1]
    return n


# 8/12/2026 23:50 (Stefano: «trova quelle info e fai le sintesi nelle schede»): le descrizioni scritte a mano valgono anche
# per Mostre (titolo), Visite guidate e Club (artista); qui solo quelle a mano, mai copiate da altre città.
FILE_SEZIONI = (("mostre.js", "mostre", "Mostre", "titolo"), ("visite.js", "visite", "Visite guidate", "artista"),
                ("serate.js", "serate", "Club", "artista"), ("incontri.js", "incontri", "Incontri", "artista"))


def a_mano():
    lib = {}
    try:
        for t, d in json.load(open(os.path.join(R, "dati", "spettacoli_a_mano.json"), encoding="utf-8")).items():
            if not t.startswith("_"): lib[norm(t)] = d["descrizione"] if isinstance(d, dict) else d
    except FileNotFoundError:
        pass
    return lib


def applica_sezione(schede, sezione, campo, lib=None):
    """Completa con le descrizioni a mano le schede vuote di una sezione diversa dagli Spettacoli; quante."""
    lib = a_mano() if lib is None else lib
    n = 0
    for e in schede:
        if SV.vuota(sezione, e) and lib.get(norm(e.get(campo))):
            e["descrizione"] = lib[norm(e.get(campo))]; n += 1
    return n


def main_sezioni():
    lib = a_mano(); tot = 0
    for nome, chiave, sezione, campo in FILE_SEZIONI:
        for p in [os.path.join(R, nome)] + sorted(glob.glob(os.path.join(R, "*", nome))):
            if not os.path.exists(p): continue
            s = open(p, encoding="utf-8").read(); pre = s[:s.index("{")]
            d = json.loads(s[s.index("{"):s.rindex("}") + 1].replace("<\\/", "</"))
            n = applica_sezione(d.get(chiave, []), sezione, campo, lib)
            if not n: continue
            open(p, "w", encoding="utf-8").write(pre + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
            j = p[:-3] + ".json"
            if os.path.exists(j): json.dump(d[chiave], open(j, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"{os.path.relpath(p, R)}: {n} descrizioni a mano"); tot += n
    return tot


def main():
    lib = libreria(); tot = 0
    for p in [os.path.join(R, "eventi.js")] + sorted(glob.glob(os.path.join(R, "*", "eventi.js"))):
        s = open(p, encoding="utf-8").read(); d = json.loads(s[s.index("{"):s.rindex("}") + 1].replace("<\\/", "</"))
        prima = json.dumps(d["eventi"], ensure_ascii=False)
        n = applica(d["eventi"], lib)
        if json.dumps(d["eventi"], ensure_ascii=False) != prima:
            blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            open(p, "w", encoding="utf-8").write("window.EVENTI_DATA=" + blob + ";\n")
            j = os.path.join(os.path.dirname(p), "eventi.json")
            if os.path.exists(j): json.dump(d["eventi"], open(j, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"{os.path.relpath(p, R)}: {n} descrizioni copiate"); tot += n
    print(f"descrizioni_gemelle: {tot} schede completate")
    print(f"descrizioni_gemelle: {main_sezioni()} schede di mostre, visite e club completate a mano")


if __name__ == "__main__":
    main()
