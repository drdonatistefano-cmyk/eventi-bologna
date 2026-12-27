#!/usr/bin/env python3
"""Tutte le date di uno spettacolo su TicketOne (27/12/2026, Stefano: «Sì» alla correzione della raccolta).

L'elenco che cartelloni.py legge ogni domenica (v2/productGroups) mostra al massimo 5 date per artista: delle tournée lunghe la
guida conosceva solo le prime, e una serie di repliche finiva alla quinta. L'elenco dei singoli biglietti (v1/products) le dà
tutte, chiedendolo per gruppo (product_group_id, 50 per pagina).

  completa(g, provincia)  riempie g["products"] con tutte le date in quella provincia; g["productCount"] diventa il loro numero
  serie(P)                raggruppa i biglietti in schede: repliche di fila nella stessa sala = una scheda «dal… al…»
Uso: python3 scripts/ticketone_date.py --git FILE.json   tutte le date dei gruppi già raccolti (ramo cartelloni), per i confronti
Prova: scripts/prova_ticketone_date.py."""
import ast, datetime, json, os, re, sys, time, unicodedata, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
API = "https://public-api.eventim.com/websearch/search/api/exploration/v1/products?webId=web__ticketone-it&language=it&top=50&sort=DateAsc&in_stock=true&product_group_id={}&page={}"
PAGINE = 12        # 600 date: oltre è un museo, non uno spettacolo
GIORNI_FERMI = 2   # fra due repliche della stessa serie possono passare due giorni (il lunedì di riposo)


def _le(p): return ((p.get("typeAttributes") or {}).get("liveEntertainment") or {})
def giorno(p): return (_le(p).get("startDate") or "")[:10]
def sala(p): return ((_le(p).get("location") or {}).get("name") or "").strip()
def citta(p): return ((_le(p).get("location") or {}).get("city") or "").strip()
def provincia(p): return ((_le(p).get("location") or {}).get("state") or "").strip()


def leggi(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; AchEvents/1.0; +https://achevents.com)", "Accept": "application/json", "Accept-Language": "it-IT"})
    with urllib.request.urlopen(r, timeout=40) as x: return json.loads(x.read())


def tutte(gid, leggi=leggi, pausa=.4):
    """Tutti i biglietti di un gruppo, o None se una pagina non si legge (meglio l'elenco corto che uno a metà)."""
    out = []
    for pag in range(1, PAGINE + 1):
        try: d = leggi(API.format(gid, pag))
        except Exception as e:
            print(f"ticketone_date: gruppo {gid} p.{pag} non letto ({type(e).__name__})"); return None
        out += d.get("products") or []
        time.sleep(pausa)
        if pag >= int(d.get("totalPages") or 1): break
    return out


def mostra(g):
    return any(c.get("name", "").startswith(("Mostre", "Musei")) or (c.get("parentCategory") or {}).get("name", "").startswith("Mostre") for c in g.get("categories") or [])


def completa(g, tiene=lambda p: True, leggi=leggi):
    """Riempie il gruppo con tutte le sue date. tiene: quali restano (quelle in provincia). Restituisce quante ne ha aggiunte."""
    if mostra(g) or (g.get("productCount") or 0) <= len(g.get("products") or []): return 0
    P = tutte(g["productGroupId"], leggi)
    if P is None: return 0
    P = [p for p in P if tiene(p)]
    prima = {p.get("productId") for p in g.get("products") or []}
    P += [p for p in g.get("products") or [] if p.get("productId") not in {x.get("productId") for x in P} and tiene(p)]
    P.sort(key=lambda p: _le(p).get("startDate") or "")
    if not P: return 0
    g["products"], g["productCount"] = P, len(P)
    return len({p.get("productId") for p in P} - prima)


def serie(P):
    """I biglietti di uno spettacolo → liste, una per scheda. Stessa sala e giorni vicini: una serie sola se i giorni sono
    almeno tre; altrimenti una scheda per giorno. Due spettacoli nello stesso giorno contano una volta."""
    per_sala = {}
    for p in sorted(P, key=lambda p: _le(p).get("startDate") or ""):
        L = per_sala.setdefault((sala(p).lower(), citta(p).lower()), [])
        if not L or giorno(L[-1]) != giorno(p): L.append(p)
    out = []
    d = datetime.date.fromisoformat
    for L in per_sala.values():
        blocco = [L[0]]
        for p in L[1:] + [None]:
            if p is not None and (d(giorno(p)) - d(giorno(blocco[-1]))).days <= GIORNI_FERMI + 1: blocco.append(p); continue
            out += [blocco] if len(blocco) >= 3 else [[x] for x in blocco]
            blocco = [p]
    return sorted(out, key=lambda b: giorno(b[0]))


# ---- da qui: come si scrive in guida ciò che TicketOne vende (prima in ticketone_abbina.py)
# 8/12/2026 (Venezia: «Verona» e «Bibione» tra le date di un gruppo): si tengono solo le date nei comuni della provincia;
# le frazioni note diventano il loro comune. Province senza perimetro in citta_cfg: nessun filtro.
FRAZIONI = {"Bibione": "San Michele al Tagliamento", "Mestre": "Venezia", "Lido di Venezia": "Venezia", "Marghera": "Venezia",
            "Jesolo Lido": "Jesolo", "Sottomarina": "Chioggia", "Pompei Scavi": "Pompei", "Ostia": "Roma", "Mondello": "Palermo",
            "Nervi": "Genova", "Sampierdarena": "Genova", "Torre a Mare": "Bari", "San Giorgio a Cremano": "San Giorgio a Cremano"}
CAT = {"Pop & Rock": ("Pop e altra musica", ""), "Night life": ("Pop e altra musica", ""), "Jazz": ("Jazz", ""), "Metal": ("Rock", ""),
       "Festival": ("Pop e altra musica", "Festival"), "Altri eventi musicali": ("Pop e altra musica", ""),
       "Prosa": ("Teatro", "Prosa"), "Musical e varietà": ("Teatro", "Musical"), "Cabaret": ("Teatro", "Comicità"),
       "Stand Up Comedy": ("Teatro", "Comicità"), "Talk e Creator": ("Teatro", "Incontro"), "Balletto classico e moderno": ("Teatro", "Danza"),
       "Concerti di musica classica": ("Classica", ""), "Teatro lirico": ("Classica", "Opera"), "Altri eventi teatrali": ("Teatro", "")}
# 8/12/2026: Roma («Brancaccio Card - Stagione 2026-27», «Sala Umberto - Abbonamenti Stagione 26-27»): fuori i non spettacoli
NON_SPETTACOLO = re.compile(r"(?i)\babbonament|\bcard\b|\bcarnet\b|\bgift\b|\bvoucher\b|buono regalo|\bpacchetto\b")
def apostrofo(s):   # TicketOne toglie gli apostrofi: «Teatro dellOpera di Roma», «Stadio DallAra»
    return re.sub(r"\b([DdNnSs][ae]ll|[Uu]n)(?=[AEIOU][a-z])", r"\1'", s)

SALE = {"Teatro Arcimboldi Milano": "Teatro Arcimboldi", "Allo Sbagliato - Teatro Principe": "Teatro Principe", "Ippodromo Snai - San Siro": "Ippodromo SNAI San Siro",
        "Kozel Carroponte": "Carroponte", "teatro oscar": "Teatro Oscar", "Blue Note": "Blue Note Milano", "Stadio DallAra": "Stadio Dall'Ara"}


def nome_sala(n):
    n = apostrofo(re.sub(r"^TAM - |\s*\(Ex[^)]*\)$", "", n)).replace(" - ING", "").replace(" (Arena Milano)", "").replace("SantA", "Sant'A")
    return SALE.get(n, n)


def citta_di(luogo, c):
    return {"Unipol Forum": "Assago", "Circolo Magnolia": "Segrate", "Carroponte": "Sesto San Giovanni", "Fiera Milano Live": "Rho"}.get(luogo, c)


def _nudo(t):
    t = unicodedata.normalize("NFD", (t or "").lower().replace("’", "'")); return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


FRAZIONI.update({"Paestum": "Capaccio Paestum", "Figline Valdarno": "Figline e Incisa Valdarno", "Castiglioncello": "Rosignano Marittimo", "Bruneck": "Brunico", "Sterzing": "Vipiteno", "Schlanders": "Silandro", "Roccella Jonica": "Roccella Ionica", "Arcavacata di Rende": "Rende", "Baia Domizia": "Cellole", "Aqui Terme": "Acqui Terme", "Botticino Sera": "Botticino", "S.giovanni in Persiceto": "San Giovanni in Persiceto", "San Casciano Val di Pesa": "San Casciano in Val di Pesa", "Cervere Fraz. Grinzano": "Cervere", "Meran": "Merano", "Bozen": "Bolzano", "Brixen": "Bressanone", "Lido di Camaiore": "Camaiore", "Pinarella di Cervia": "Cervia", "Milano Marittima": "Cervia", "Reggio Calabira": "Reggio Calabria",
                 "Marina di Pietrasanta": "Pietrasanta", "Reggio nell'Emilia": "Reggio Emilia", "Bitritto - Bari": "Bitritto", "Lido di Jesolo": "Jesolo", "Marina di Ravenna": "Ravenna"})


def comune(p, sigla, memoria={}):
    """Il comune di quel biglietto, se è in quella provincia; altrimenti "". Conta il comune: TicketOne sbaglia la sigla (Verona
    scritta VE) e «CH» è la Svizzera, non Chieti."""
    if sigla not in memoria:
        import citta_cfg as CC
        if sigla in CC.CITTA: L = CC.comuni(sigla)
        else:   # Bologna e Milano: i comuni stanno in aggiorna.py
            t = open(os.path.join(QUI, "aggiorna.py"), encoding="utf-8").read(); n = "\nZONE_MI = {" if sigla == "mi" else "\nZONE = {"
            i = t.index(n) + len(n) - 1; L = [c for z in ast.literal_eval(t[i:t.index("\n}", i) + 2]).values() for c in z]
        memoria[sigla] = {_nudo(c): c for c in L}; memoria[sigla][_nudo(CC.TUTTE[sigla][0])] = CC.TUTTE[sigla][0]
    c = re.sub(r"\s*\([^)]*\)|/.*$", "", citta(p)).strip(); return memoria[sigla].get(_nudo(FRAZIONI.get(c, c)), "")


PACCO = re.compile(r"(?i)\bpackage|\bpack\b|\bvip\b|\bpremium\b|\bupgrade\b|early entry|meet ?(?:&|and|e) ?greet|^\W*(?:parcheggio|parking)\b|backstage|experience:|prova generale|posti riservati")
RACCOLTA = re.compile(r"(?i)\bstagione\b|\brassegna\b|^concerti\b|\bfestival\b|accademia nazionale di santa cecilia|open mic|\bcartellone\b|\bincontri\b|\blezioni\b|20\d\d/(?:20)?\d\d")
NON = re.compile(r"(?i)visit[ae] (?:guidat|al|a )|tour guidat|\bmuse[oi]\b|\bmostra\b|laborator|\bworkshop\b|\babb\.|\bturno [a-z]\b")


PROMO = re.compile(r"(?i)annunciat|non perder|biglietti|nuov[aei] dat[ae]|due date|raddopp|sold out|posticipat|rinviat|!$|^(?:il )?tour\b")   # réclame, non dice che cos'è


def titolo(g, p):
    """Il nome dello spettacolo: quello del gruppo, o del singolo biglietto se il gruppo è una stagione o una rassegna. "" se
    nemmeno il biglietto dice che cosa va in scena."""
    n, b = (g.get("name") or "").strip(), (p.get("name") or "").strip()
    if RACCOLTA.search(n):
        if not b or RACCOLTA.search(b) or _nudo(b) == _nudo(n): return ""
        n = b
    n = re.sub(r"\s+-\s+(?:Teatro|Auditorium|Arena)\b[^-]*$", "", n)   # «Iphigénie en Tauride - Teatro dell'Opera di Roma»
    return apostrofo(n).strip()


def _ora(p):
    o = (_le(p).get("startDate") or "")[11:16]; return "n.d." if o in ("", "00:00") else o


def _numero(u):
    m = re.search(r"ticketone\.it/(?:[a-z]{2}/)?(?:noapp/)?event/[^#?]*-(\d+)/?(?:[?#].*)?$", u or ""); return m.group(1) if m else ""


def stesso(e, nome, luogo, com=""):
    """La scheda è quello spettacolo in quella sala? Il titolo intero di uno sta nell'altro, o ne ha metà delle parole."""
    import ticketone_ponte as TP
    a, b = TP._parole(e.get("artista")), TP._parole(nome)
    if not a or not b: return False
    if TP.stesso_titolo(e.get("luogo"), luogo): return a <= b or b <= a or TP.stesso_titolo(e.get("artista"), nome) and (len(a & b) > 1 or min(len(a), len(b)) == 1)
    return bool(com) and _nudo(e.get("citta")) == _nudo(com) and (a <= b or b <= a) and (len(a & b) > 1 or a == b and len("".join(a)) > 5)   # la sala scritta in un altro modo


def nuove_schede(G, eventi, sigla, oggi=None):
    """Confronta i gruppi (completi) con le schede della provincia. Restituisce (nuove, allungate): le schede da aggiungere e
    quelle in guida che continuano dopo la loro data finale (cambiate sul posto)."""
    import ticketone_ponte as TP, descrizioni as D
    oggi = oggi or datetime.date.today().isoformat(); d = datetime.date.fromisoformat
    nuove, allungate, numeri = [], [], {_numero(e.get("biglietti")) for e in eventi} - {""}
    for g in G:
        if mostra(g) or NON_SPETTACOLO.search(g.get("name") or "") or NON.search(g.get("name") or ""): continue
        k = next((c["name"] for c in g.get("categories") or [] if "parentCategory" in c and c["name"] in CAT), None)
        if not k: continue
        gen, tipo = CAT[k]; per = {}
        for p in g.get("products") or []:
            com = comune(p, sigla)
            if not com or giorno(p) < oggi or PACCO.search(p.get("name") or "") or NON.search(p.get("name") or "") or NON_SPETTACOLO.search(p.get("name") or ""): continue
            t = titolo(g, p)
            if t: per.setdefault((t, nome_sala(sala(p)), com), []).append(p)
        for (t, luogo, com), P in per.items():
            citt = citta_di(luogo, com); tutti = eventi + nuove
            nomi = [t] + [n for n in {p.get("name") or "" for p in P} if n and n != t]
            suoi = [e for e in tutti if any(stesso(e, n, luogo, com) for n in nomi)]
            mancano = []
            for p in P:
                g_, o = giorno(p), _ora(p)
                if str(p.get("productId")) in numeri or any(e["data"] <= g_ <= (e.get("fino") or e["data"]) for e in suoi): continue
                # nella stessa sala, quella sera, la guida ha già qualcosa alla stessa ora (o senza ora): è lo stesso, scritto in un altro modo
                if any(e["data"] == g_ == (e.get("fino") or e["data"]) and TP.stesso_titolo(e.get("luogo"), luogo) and (e.get("ora") in ("", "n.d.", None) or o == "n.d." or abs(int(e["ora"][:2]) - int(o[:2])) <= 1) for e in tutti): continue
                mancano.append(p)
            blocchi = serie(mancano) if mancano else []
            soli = [b for b in blocchi if len(b) == 1]
            if len(soli) >= 4:   # ogni domenica, o giorni sparsi: una scheda sola con i suoi giorni
                blocchi = sorted([b for b in blocchi if len(b) > 1] + [[b[0] for b in soli]], key=lambda b: giorno(b[0]))
            for b in blocchi:
                da, a = giorno(b[0]), giorno(b[-1])
                prima = next((e for e in suoi if (e.get("fino") or e["data"]) > e["data"] and not e.get("date") and 0 < (d(da) - d(e.get("fino") or e["data"])).days <= GIORNI_FERMI + 1), None)
                if prima is not None:
                    if prima not in nuove: allungate.append((prima, prima["fino"], a))
                    prima["fino"] = a; continue
                desc = re.sub(r"(?i)\s*(acquista|scopri)[^.]*$", "", (g.get("description") or "").split(". ")[0].strip()).strip()
                if not desc or not 25 <= len(desc) <= 160 or PROMO.search(desc) or RACCOLTA.search(g.get("name") or ""): desc = {"Prosa": "Spettacolo di prosa", "Musical": "Musical", "Comicità": "Spettacolo comico", "Danza": "Spettacolo di danza", "Incontro": "Incontro dal vivo", "Opera": "Opera lirica"}.get(tipo, "Spettacolo teatrale" if gen == "Teatro" else "Concerto")
                u = lambda x: x["url"]["domain"] + x["url"]["path"]
                nuove.append({"id": "", "data": da, "fino": a, "ora": _ora(b[0]) if len(b) == 1 else "n.d.", "artista": t, "luogo": luogo, "citta": citt, "genere": gen, "tipo": tipo, "rassegna": "",
                              "descrizione": desc.rstrip(".") + ".", "fonte": u(g), "biglietti": u(b[0]) if len(b) == 1 or RACCOLTA.search(g.get("name") or "") else u(g), "biglietti_tipo": "Acquista", "disp": "disponibile", "disp_nota": "", "disp_verificata": oggi, "sito_luogo": ""})
                if 1 < len(b) < (d(a) - d(da)).days + 1: nuove[-1]["date"] = {giorno(p): (_ora(p) if _ora(p) != "n.d." else "") for p in b}   # c'è un giorno di riposo
                if D.generica(nuove[-1]["descrizione"]):
                    nuove[-1]["descrizione"] = D.dai_fatti(nuove[-1]) or nuove[-1]["descrizione"]
                    if a > da and "»" in nuove[-1]["descrizione"]:   # più giorni: «dal 4 febbraio al 7 febbraio», non solo il primo
                        gm = lambda x: f"{int(x[8:])} {D.MESI[int(x[5:7]) - 1]}"
                        nuove[-1]["descrizione"] = nuove[-1]["descrizione"].rsplit(", ", 1)[0] + f", dal {gm(da)} al {gm(a)}."
                suoi.append(nuove[-1])
    return nuove, allungate


def main():
    import citta_cfg as CC, ticketone_ponte as TP
    G = {}
    for s in CC.attive(os.path.dirname(QUI)):
        for g in TP.gruppi(s, "--git" in sys.argv):
            if not mostra(g): G.setdefault(str(g["productGroupId"]), g)
    out, t0 = {}, time.time()
    for i, k in enumerate(G):
        P = tutte(k, pausa=.15)
        if P is not None: out[k] = [[p.get("productId"), _le(p).get("startDate", "")[:16], p.get("name", ""), sala(p), citta(p), provincia(p), p.get("status", ""), p["url"]["path"]] for p in P]
        if i % 200 == 0: print(i, len(G), round(time.time() - t0), flush=True)
    json.dump(out, open(sys.argv[-1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("gruppi", len(G), "letti", len(out), "date", sum(map(len, out.values())))


if __name__ == "__main__": main()
