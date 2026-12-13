#!/usr/bin/env python3
"""Provincia nuova «chiavi in mano» (6/12/2026, Stefano: «quando andiamo a inserire altre province tutto venga in modo
estremamente efficace con tutti gli eventi, mostre, cinema perfettamente inseriti. Deve essere una roba plug and play,
costruisci tutti i meccanismi»).

Prima, a mano, una provincia nuova voleva una dozzina di file (PROCEDURA «Aprire una provincia nuova»): bastava
dimenticarne uno perché la città restasse vuota o non si aggiornasse. Questo programma li scrive tutti, copiando quello che
c'è per la provincia modello (Firenze, l'ultima preparata), e prepara le sale del cinema dal censimento dei luoghi.

Passi:
  1. censimento (rete, nel flusso «Censimento dei luoghi»): gh workflow run censimento_luoghi.yml -f citta="nuova:re:Reggio Emilia"
     → dati/censimento_luoghi/re.json con i comuni della provincia, cinema, teatri, locali, musei e le prove delle fonti;
  2. python3 scripts/nuova_provincia.py re "Reggio Emilia" [--cartella reggio-emilia] [--capoluogo "Reggio nell'Emilia"]
     [--modello fi] [--prova]   (--prova: dice che cosa cambierebbe, non scrive)
     → citta_cfg.py (perimetro: tutti i comuni), citta.py (testi della pagina), cartelloni.py, salva.sh, i flussi
       (eventi, mostre, incontri, cinema, protagonisti, pagine, versioni, cartelloni), la cartella coi dati vuoti e
       <cartella>/dati/cinema.json con le sale trovate (MyMovies, CineMap, OpenStreetMap, Wikidata);
  3. python3 scripts/controlla_citta.py: deve dare zero errori (la città resta spenta: noindex, fuori dal selettore);
  4. i flussi raccolgono da soli eventi, mostre, cinema; quando ci sono almeno 40 eventi e Stefano dice di accenderla,
     la sigla va in dati/citta_attive.json.
Prova: scripts/prova_nuova_provincia.py (su una copia del repository).
"""
import json, os, re, sys, unicodedata

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def leggi(rad, p):
    return open(os.path.join(rad, p), encoding="utf-8").read()


class Cambi:
    def __init__(self, rad, prova):
        self.rad, self.prova, self.fatti, self.avvisi = rad, prova, [], []

    def scrivi(self, p, nuovo, cosa):
        f = os.path.join(self.rad, p)
        vecchio = open(f, encoding="utf-8").read() if os.path.exists(f) else None
        if vecchio == nuovo:
            return
        self.fatti.append(f"{p}: {cosa}")
        if not self.prova:
            os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
            open(f, "w", encoding="utf-8").write(nuovo)


def duplica_token(riga, mc, c, ms, s):
    """in una riga di elenchi di file: accanto a ogni «firenze/x» aggiunge «<c>/x», accanto a «dati/x_fi.json» «dati/x_<s>.json»."""
    pezzi = riga.split(" ")
    out = []
    for p in pezzi:
        out.append(p)
        nuovo = None
        if p.startswith(mc + "/") or p.startswith('"' + mc + "/"):
            nuovo = p.replace(mc + "/", c + "/", 1)
        elif re.search(r"_" + ms + r"\.json\b", p):
            nuovo = re.sub(r"_" + ms + r"\.json\b", f"_{s}.json", p)
        if nuovo and nuovo not in pezzi:
            # 6/12/2026: «firenze/x;» (fine di un elenco della shell) diventava «firenze/x; rimini/x;» e salva.sh non
            # partiva più: il segno di chiusura resta solo in fondo, dopo l'ultimo nome
            coda = re.search(r"[;,)]+$", p)
            if coda:
                out[-1] = p[:coda.start()]
                nuovo = nuovo[:len(nuovo) - len(coda.group(0))] + coda.group(0) if nuovo.endswith(coda.group(0)) else nuovo
            out.append(nuovo)
    return " ".join(out)


def blocco_passo(testo, ms, s, mnome, nome):
    """duplica il passo del flusso della città modello (- name: Firenze… con «… fi …») per la città nuova."""
    righe = testo.split("\n")
    for i, r in enumerate(righe):
        if re.match(r"\s+- name: " + re.escape(mnome) + r"\b", r):
            j = i + 1
            while j < len(righe) and not re.match(r"\s+- (name|uses):", righe[j]):
                j += 1
            blocco = righe[i:j]
            if not any(re.search(r"(\s|^)" + ms + r"(\s|$)", x) or f"--citta {ms}" in x or f"id: {ms}" in x for x in blocco):
                continue
            if any(f"- name: {nome}" in x for x in righe):
                return testo
            nuovo = [x.replace(f"- name: {mnome}", f"- name: {nome}").replace(f"id: {ms}", f"id: {s}")
                      .replace(f"--citta {ms}", f"--citta {s}") for x in blocco]
            nuovo = [re.sub(r"(\.py) " + ms + r"(\s|$)", r"\1 " + s + r"\2", x) for x in nuovo]
            # 13/12/2026: anche il filtro «solo» del lancio (inputs.solo == 'fi'), se no la provincia nuova non gira mai da sola
            nuovo = [x.replace(f"inputs.solo == '{ms}'", f"inputs.solo == '{s}'") for x in nuovo]
            return "\n".join(righe[:j] + nuovo + righe[j:])
    return testo


def blocco_citta_cfg(s, cartella, nome, capoluogo, comuni, codici):
    resto = sorted([c for c in comuni if c != capoluogo], key=lambda x: slug(x))
    z = f'            "{capoluogo}": ["{capoluogo}"],\n'
    if resto:
        righe, riga = [], '            "Provincia": ['
        for c in resto:
            pezzo = json.dumps(c, ensure_ascii=False) + ", "
            if len(riga) + len(pezzo) > 118:
                righe.append(riga.rstrip())
                riga = "                          "
            riga += pezzo
        righe.append(riga.rstrip().rstrip(",") + "],")
        z += "\n".join(righe) + "\n"
    return (f'    # {codici.get("nota", "preparata con scripts/nuova_provincia.py")}\n'
            f'    "{s}": {{\n'
            f'        "cartella": "{cartella}", "nome": "{nome}", "minimo": 5,\n'
            f'        "dice": "{codici["dice"]}", "arte": "{codici["arte"]}", "tm": "{codici["tm"]}", '
            f'"movieplayer": "{codici["movieplayer"]}", "mymovies": "{codici["mymovies"]}"'
            + (f', "techno": "{codici["techno"]}"' if codici.get("techno") else "") + ',\n'
            f'        "zone": {{\n{z}        }},\n'
            f'        "alias": {{"{slug(nome).replace("-", " ")} ({s})": "{capoluogo}"}},\n'
            f'    }},\n')


def sale_dal_censimento(cen):
    """sale del cinema per <cartella>/dati/cinema.json: quelle con una pagina da cui cinema_auto legge gli orari."""
    sale, n = [], 0
    for l in cen.get("luoghi", []):
        if l["cat"] != "cinema" or l.get("film_oggi") == 0:
            continue
        fonte = l.get("mymovies") or ""
        if not fonte:
            continue      # niente pagina con gli orari: la cercherà la scoperta del lunedì (movieplayer, CineMap)
        n += 1
        nome = l["nome"]
        tipo = "Multisala" if re.search(r"multi|plex|uci|space|cinecity|cinema city|notorious|arcadia", nome, re.I) else \
               "Arena" if re.search(r"arena", nome, re.I) else "Sala di comunità" if re.search(r"parrocch|oratorio|san |santa ", nome, re.I) \
               else "D'essai"
        sale.append({"id": "c%03d" % n, "nome": nome, "citta": l.get("comune", ""), "indirizzo": l.get("indirizzo", ""),
                     "tipo": tipo, "sito": l.get("sito", "") if str(l.get("sito", "")).startswith("https://") else "",
                     "fonte": fonte, "mymovies": fonte, "film": [], "auto": True})
    return sale


def prepara(s, nome, cartella=None, capoluogo=None, modello="fi", rad=RADICE, prova=False):
    sys.path.insert(0, os.path.join(rad, "scripts"))
    import importlib
    CC = importlib.import_module("citta_cfg")
    importlib.reload(CC)
    cartella = cartella or slug(nome)
    capoluogo = capoluogo or nome
    k = Cambi(rad, prova)
    if s in CC.TUTTE:
        k.avvisi.append(f"{s} c'è già in citta_cfg.py: si completano solo i file che mancano")
    mc, mnome = CC.TUTTE[modello][1], CC.TUTTE[modello][0]
    cen = {}
    pc = os.path.join(rad, "dati", "censimento_luoghi", f"{s}.json")
    if os.path.exists(pc):
        cen = json.load(open(pc, encoding="utf-8"))
    else:
        k.avvisi.append(f"manca dati/censimento_luoghi/{s}.json: prima il flusso «Censimento dei luoghi» con citta=nuova:{s}:{nome}"
                        " (comuni della provincia e sale del cinema); intanto il perimetro è solo il capoluogo")
    comuni = cen.get("comuni") or [capoluogo]
    if capoluogo not in comuni:
        comuni = [capoluogo] + comuni
    son = cen.get("sonde", {})
    codici = {"dice": son.get("dice", ""), "arte": son.get("arte", slug(nome)), "tm": nome,
              "movieplayer": son.get("movieplayer", slug(nome)), "mymovies": son.get("mymovies", re.sub(r"-", "", slug(nome))), "techno": son.get("techno", ""),
              "nota": f"preparata con scripts/nuova_provincia.py il {cen.get('data', 'giorno del censimento')}: perimetro dal censimento (OpenStreetMap)"}

    # 1. perimetro
    t = leggi(rad, "scripts/citta_cfg.py")
    if f'\n    "{s}": {{' not in t:
        i = t.index("\n}\n\n\ndef comuni")
        t = t[:i + 1] + blocco_citta_cfg(s, cartella, nome, capoluogo, comuni, codici) + t[i + 1:]
        k.scrivi("scripts/citta_cfg.py", t, f"perimetro con {len(comuni)} comuni")
    # 2. testi della pagina
    t = leggi(rad, "scripts/citta.py")
    if f'\n    "{cartella}": {{' not in t:
        i = t.index("\n}\nVUOTI")
        voce = (f'    "{cartella}": {{\n        "nome": "{nome}",\n        "area": "a {capoluogo} e in tutta la provincia",\n'
                f'        "meta": "{nome} e provincia",\n        "url": "https://achevents.com/{cartella}/",\n    }},\n')   # 6/12: a capo, se no la seconda provincia non trova la fine
        t = t[:i + 1] + voce + t[i + 1:]
        k.scrivi("scripts/citta.py", t, "testi della pagina (da rileggere)")
    # 3. cartelloni del sabato/domenica: TicketOne per nome e sigla di provincia
    t = leggi(rad, "scripts/cartelloni.py")
    if f'\n    "{s}": {{' not in t:
        m = re.search(r'\n    "' + modello + r'": \{[^\n]*\},?\n', t)
        if m:
            # 7/12/2026: TicketOne si cerca per nome del comune; oltre al capoluogo (nome ISTAT e nome d'uso: «Reggio
            # nell'Emilia» non trova nulla, «Reggio Emilia» sì) i 5 comuni con più luoghi del censimento (Riccione, Moncalieri…)
            conta = {}
            for l in cen.get("luoghi", []):
                if l.get("comune") and l["comune"] not in (capoluogo, nome):
                    conta[l["comune"]] = conta.get(l["comune"], 0) + 1
            nomi = list(dict.fromkeys([nome, capoluogo] + [c for c, _ in sorted(conta.items(), key=lambda x: -x[1])[:5]]))
            voce = (f'    "{s}": {{"nome": "{nome}", "eventi": "{cartella}/eventi.js", "eventim": None, "cerca": {json.dumps(nomi, ensure_ascii=False)}, '
                    f'"provincia": "{s.upper()}", "songkick": None}},\n')
            t = t[:m.end()] + voce + t[m.end():]
            k.scrivi("scripts/cartelloni.py", t, "TicketOne per nome e sigla di provincia")
    # 4. file fissi di salva.sh e flussi
    for p in ["scripts/salva.sh", ".github/workflows/versioni.yml", ".github/workflows/eventi_auto.yml", ".github/workflows/incontri.yml",
              ".github/workflows/cinema.yml", ".github/workflows/protagonisti.yml", ".github/workflows/cartelloni.yml",
              ".github/workflows/citta.yml"]:
        if not os.path.exists(os.path.join(rad, p)):
            continue
        t0 = leggi(rad, p)
        t = "\n".join(duplica_token(r, mc, cartella, modello, s) if ((mc + "/") in r or re.search(r"_" + modello + r"\.json", r))
                      and not re.match(r'\s*- "', r) else r
                      for r in t0.split("\n"))
        if p.endswith("versioni.yml"):
            t = re.sub(r'(\n(\s+)- "' + mc + r'/\*\.js")', lambda m: m.group(1) + f'\n{m.group(2)}- "{cartella}/*.js"'
                       if f'"{cartella}/*.js"' not in t else m.group(1), t, count=1)
        if p.endswith("citta.yml"):
            t = re.sub(r"(git add [^\n]*\b" + mc + r")\b", lambda m: m.group(1) + ("" if re.search(r"git add[^\n]*\b" + cartella + r"\b", t)
                       else " " + cartella), t, count=1)
        if p.endswith("cartelloni.yml"):
            t = re.sub(r"(\b(?:bo mi[a-z ]*?))\b" + modello + r"\b(?! " + s + r")", lambda m: m.group(0) + f" {s}", t)
        for ms_nome in (mnome,):
            t = blocco_passo(t, modello, s, ms_nome, nome)
        if p.endswith("cinema.yml"):
            t = blocco_passo(t, modello, s, f"{mnome} (film e orari di oggi)", f"{nome} (film e orari di oggi)")
        k.scrivi(p, t, "città aggiunta accanto a " + mnome)
    # 5. cartella e dati vuoti (come scripts/citta.py), sale del cinema dal censimento
    cv = importlib.import_module("citta")
    for f, v in cv.VUOTI.items():
        if not os.path.exists(os.path.join(rad, cartella, f)):
            k.scrivi(f"{cartella}/{f}", v, "dati vuoti")
    pcin = f"{cartella}/dati/cinema.json"
    if not os.path.exists(os.path.join(rad, pcin)):
        sale = sale_dal_censimento(cen)
        k.scrivi(pcin, json.dumps({"aggiornato": "", "giorno_orari": "", "sale": sale}, ensure_ascii=False, indent=1) + "\n",
                 f"{len(sale)} sale del cinema dal censimento")
    # 6. famiglie di fonti del catalogo: quali si accendono da sole e quali vanno cercate a mano per questa provincia
    try:
        cat = json.load(open(os.path.join(rad, "dati", "catalogo_fonti.json"), encoding="utf-8"))
        a_mano = [f for f in cat["famiglie"] if not f["province"].startswith("tutte") and not f["accensione"].startswith("solo ")]
        if a_mano:
            k.avvisi.append("famiglie di fonti da cercare per questa provincia (dati/catalogo_fonti.json): " +
                            "; ".join(f"{f['nome']} → {f['accensione']}" for f in a_mano))
    except (OSError, ValueError, KeyError):
        pass
    # 7. che cosa resta da guardare
    altri = [l for l in cen.get("luoghi", []) if l["cat"] in ("teatro", "musica") and l.get("sito")]
    if altri:
        k.avvisi.append(f"{len(altri)} teatri e locali con sito nel censimento: le pagine del calendario vanno in dati/fonti.json "
                        f"(sorveglia: true) dopo averle viste; elenco in dati/censimento_luoghi/LEGGIMI.md")
    return k


def main(a):
    if len(a) < 2 or a[0].startswith("-"):
        print(__doc__)
        sys.exit(2)
    op = lambda n, d=None: a[a.index(n) + 1] if n in a else d
    k = prepara(a[0], a[1], op("--cartella"), op("--capoluogo"), op("--modello", "fi"), prova="--prova" in a)
    for f in k.fatti:
        print(("da cambiare: " if k.prova else "cambiato: ") + f)
    for v in k.avvisi:
        print("ATTENZIONE: " + v)
    if not k.prova:   # pagine, impronte e controllo, come fanno i flussi
        import subprocess
        # 8/12/2026 (Stefano: «plug and play ogni volta che si aggiunge una provincia»): le fonti standard (Tacco, Xceed)
        r = subprocess.run([sys.executable, "scripts/fonti_standard.py", a[0]], cwd=RADICE, capture_output=True, text=True)
        print(r.stdout.strip())
        for c in (["scripts/citta.py"], ["scripts/versioni.py"], ["scripts/pagine_scorri.py"], ["scripts/controlla_citta.py"]):
            r = subprocess.run([sys.executable, *c], cwd=RADICE, capture_output=True, text=True)
            if c[0].endswith("controlla_citta.py"):
                print(r.stdout.strip())


if __name__ == "__main__":
    main(sys.argv[1:])
