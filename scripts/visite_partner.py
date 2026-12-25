"""Visite guidate e biglietti dei musei dei partner affiliati nella sezione «Visite guidate» (11/12/2026).

Stefano 11/12/2026 16:45: «Siamo affiliati a Get Your Guide. Come … a Matera non hai una … visita guidata e se vado sul loro
sito sono pieni di visite guidate ovunque?»; 16:50: «Fallo anche con tutte le altre province, guarda anche sui musei, e in
più fai la stessa cosa anche con Tickets e Viva Ticket e quell'altro che abbiamo … Fai le controprove.»

Da dove vengono (tutto con il nostro link affiliato):
  - GetYourGuide: l'elenco dei prodotti che Places scarica ogni mese dalle sitemap (achplaces, sorgenti/gyg/prodotti.json:
    [url, città, id città, slug, id]); si tengono visite e tour guidati e i biglietti di musei, palazzi, castelli, scavi;
    niente corsi di cucina, degustazioni, laboratori, gite che partono da altre città.
  - Tiqets (Awin 12427): l'elenco di Places (achplaces, sorgenti/tiqets/prodotti.json: [url, città, slug, id]), già in
    italiano; si tengono musei, monumenti, visite guidate.
  - TicketOne (Awin 9567): gli elenchi per città del ramo «cartelloni» (<sigla>/ticketone.json), categoria «Mostre e Musei».
  - Vivaticket: non ancora (Awin non ha approvato il programma: un link verso un programma non approvato non paga,
    vedi scripts/prova_affiliazioni.py). Si aggiunge quando AWIN_MID di Vivaticket non è più 0.
Il comune viene dal nome della città nel link; una visita che comincia col nome di un altro comune va a quel comune
(«forli-walking-tour» sotto Bologna → Forlì); nei posti con poche voci il nome del comune deve comparire nella voce (Castro
in Cile non finisce a Lecce). Copia piccola in dati/visite_partner.json: {sigla: [[url, comune, titolo, partner], ...]}.

Ogni voce è una scheda senza data fissa (si prenota tutti i giorni): da oggi a fra 60 giorni.

Uso: python3 scripts/visite_partner.py --gyg FILE --tiqets FILE [--cartelloni CARTELLA]   rifà dati/visite_partner.json
     import visite_partner; visite_partner.schede(sigla, oggi)                             le schede per visite.py
Prova: scripts/prova_visite_partner.py."""
import argparse, datetime, glob, json, os, re, sys, unicodedata, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
FILE = os.path.join(R, "dati", "visite_partner.json")
FILE_IT = os.path.join(R, "dati", "visite_partner_it.json")   # titoli tradotti (scripts/traduci_visite.py)
GYG = "Y9VWGXI"              # lo stesso di Places (sorgenti/build.py)
AWIN = "3146807"
MID = {"Tiqets": 12427, "TicketOne": 9567}
GIORNI = 60
MASSIMO = {"GetYourGuide": 40, "Tiqets": 25, "TicketOne": 15}   # per provincia, per non riempire la sezione

INGLESE = {"rome": "Roma", "florence": "Firenze", "naples": "Napoli", "venice": "Venezia", "milan": "Milano",
           "turin": "Torino", "genoa": "Genova", "padua": "Padova", "mantua": "Mantova", "syracuse": "Siracusa",
           "leghorn": "Livorno", "sienna": "Siena", "bolzano-bozen": "Bolzano", "reggio-calabria": "Reggio di Calabria",
           "reggio-emilia": "Reggio nell'Emilia", "forli": "Forlì"}
REGIONI = {"molise", "basilicata", "calabria", "sardegna", "toscana", "liguria", "puglia", "sicilia", "campania", "umbria",
           "lazio", "veneto", "piemonte", "lombardia", "abruzzo", "marche"}
ESTERO = re.compile(r"(chiloe|chile|argentin|peru|mexic|spain|spagna|france|francia|croatia|malta|greece|albania|tunisia)")
VISITA = re.compile(r"(tour|guided|guide|visit|walk|sightseeing|underground|catacomb|cave|sassi|guidat|a-piedi|percorso)")
MUSEO = re.compile(r"(museum|museo|musei|gallery|galleria|pinacoteca|palace|palazzo|castle|castello|castel-|villa-|"
                   r"basilica|cathedral|duomo|cattedrale|abbey|abbazia|archaeolog|archeolog|excavation|scavi|ruins|"
                   r"parco-archeo|necropol|amphitheat|anfiteatro|colosseum|colosseo|pantheon|reggia|royal|tower|torre|"
                   r"ingresso|entry|entrance|templi|tempio|temple|pompei|ercolano|herculaneum|paestum|ostia-antica|"
                   r"cenacolo|last-supper|uffizi|vatican|vaticani|grotte|grotta|church|chiesa|monaster|cripta|crypt|fortezza|rocca)")
NO = re.compile(r"(cooking|class|dinner|lunch|tasting|wine|food|gastronom|aperitif|cheese|eat-like|soap|shopper|workshop|"
                r"photo|shoot|rafting|kayak|transfer|horseback|riding|4x4|snorkel|swim|dinghy|day-trip|from-|"
                r"exclusive-full-day|tourpass|e-?bike|bike|segway|tuk-tuk|boat|cruise|massage|spa-|yoga|pet-friendly|"
                r"degustaz|cucina|cena|pranzo|vino|crociera|barca|bici|trasferiment|hotel|parcheggio|parking|"
                r"gita|pub-crawl|city-pass|-pass-|-pass$|golf-cart|suite|stay|soggiorno|scooter|shopping|treasure-hunt|caccia-al-tesoro|terme|voucher|zipline|gardaland|acquapark|water-park|parco-divertimenti|-da-napoli|-da-roma|-da-firenze|-da-milano|-da-sorrento|ferrata|"
                r"sim-card|esim|airport|aeroporto|bus-hop|hop-on|bus-turistico|treno|train)")


def norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def comuni_per_slug():
    d = json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]
    m = {norm(c): (c, s.lower()) for c, s in d.items()}
    for en, c in INGLESE.items():
        if c in d: m[en] = (c, d[c].lower())
    return m


def tenere(slug):
    """Visita guidata o biglietto di un museo/monumento, non cucina, gite o servizi."""
    return bool(VISITA.search(slug) or MUSEO.search(slug)) and not NO.search(slug) and not ESTERO.search(slug)


AMBIGUI = {"opera", "sole", "ponte", "fondo", "terme", "villa", "castello", "magenta", "lago", "vino", "concerto", "gallo", "bosco", "arte"}


def dove(citta, slug, m, quante, sicura=False):
    """(comune, sigla) della voce, o None se non è in Italia o non si sa dove sia."""
    if citta not in m: return None
    p = [x for x in slug.split("-") if x not in ("biglietti", "per", "tickets")]
    # 12/12/2026: con Tiqets la città della pagina è sicura; una sola parola in testa non basta a spostare la voce
    # («altare-della-patria» di Roma era finito ad Altare, in provincia di Savona)
    primo = next((m["-".join(p[:n])] for n in ((3, 2) if sicura else (3, 2, 1)) if "-".join(p[:n]) in m and len("-".join(p[:n])) > 3), None)
    # 25/12/2026: «Opera Concert in Verona Palace» era finito a Opera (Milano): una parola comune in testa non è un comune
    if primo and primo[0].lower() in AMBIGUI: primo = None
    if primo and primo != m[citta] and primo[0].lower() not in REGIONI:
        return primo
    # (25/12/2026: vedi AMBIGUI)
    comune = m[citta]
    if not sicura and quante.get(citta, 0) < 30 and norm(comune[0]) not in slug and citta not in slug:
        return None
    return comune


def memoria_it():
    try: return json.load(open(FILE_IT, encoding="utf-8"))
    except (OSError, ValueError): return {}


def _nomi():
    """Per ogni comune, i nomi dei comuni della stessa provincia (per rimettere la maiuscola: «stilo» → «Stilo»)."""
    try: d = json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]
    except (OSError, ValueError): return {}
    per = {}
    for c, s in d.items():
        if len(c) >= 4: per.setdefault(s, set()).add(c)
    return {c: per[s] for c, s in d.items()}


NOMI = _nomi()
APOSTROFO = re.compile(r"\b(d|l|dell|all|nell|sull|dall|un|quell|sant|c)\s+(?=[aeiouhàèéìòù])", re.I)


def pulisci(t, comune=""):
    """Titolo leggibile: apostrofi («d ingresso» → «d'ingresso»), comune con la maiuscola, prima lettera maiuscola."""
    t = APOSTROFO.sub(lambda x: x.group(1) + "'", t)
    for c in ({comune, "Sassi", "Murgia", "Unesco", "Reggio"} | {x.title() for x in REGIONI} | NOMI.get(comune, set())) - {""}:
        if c: t = re.sub(r"(?i)\b" + re.escape(c) + r"\b", c.upper() if c == "Unesco" else c, t)
    t = re.sub(r"(?i)\b(\w+) \1\b", r"\1", t)          # «Museo Museo»
    t = re.sub(r"\s+", " ", t).strip()
    return t[:1].upper() + t[1:]


def titolo_da_slug(slug):
    s = re.sub(r"^biglietti-per-", "", slug)
    t = re.sub(r"\s+", " ", s.replace("-", " ")).strip()
    return t[:1].upper() + t[1:]


def da_gyg(prodotti, m):
    quante = {}
    for x in prodotti: quante[x[1]] = quante.get(x[1], 0) + 1
    out = []
    for url, citta, _id, slug, _p in prodotti:
        if not tenere(slug): continue
        d = dove(citta, slug, m, quante)
        if d: out.append((d, [url, d[0], titolo_da_slug(slug), "GetYourGuide"]))
    return out


def citta_tiqets(s):
    """«attrazioni-matera-c71760» → «matera» (anche «roma-attractions-c1»)."""
    s = re.sub(r"-c\d+$", "", s)
    s = re.sub(r"^cose-da-fare-", "", s)
    return re.sub(r"^(attrazioni|attractions)-|-(attrazioni|attractions)$", "", s)


def da_tiqets(prodotti, m):
    quante = {}
    for x in prodotti: quante[citta_tiqets(x[1])] = quante.get(citta_tiqets(x[1]), 0) + 1
    out = []
    for url, c, slug, _id in prodotti:
        if NO.search(slug) or ESTERO.search(slug): continue    # Tiqets vende ingressi: si tiene tutto tranne gite e servizi
        d = dove(citta_tiqets(c), slug, m, quante, sicura=True)   # Tiqets scrive la città in italiano nella pagina
        if d: out.append((d, [url, d[0], titolo_da_slug(slug), "Tiqets"]))
    return out


def da_ticketone(cartella, m):
    """Gli elenchi TicketOne per città (ramo cartelloni): solo «Mostre e Musei»."""
    out = []
    for f in sorted(glob.glob(os.path.join(cartella, "*", "ticketone.json"))):
        sigla = os.path.basename(os.path.dirname(f))
        try: L = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError): continue
        for x in L:
            if not any((k.get("name") or "").lower().startswith(("mostre", "muse")) for k in x.get("categories", [])): continue
            if not x.get("link") or not x.get("name"): continue
            comune = ""
            for p in x.get("products") or []:
                comune = ((p.get("typeAttributes") or {}).get("liveEntertainment") or {}).get("location", {}).get("city", "") or comune
            c = m.get(norm(comune)) if comune else None
            d = c if c and c[1] == sigla else (comune or "", sigla)
            out.append((d, [x["link"], d[0], x["name"], "TicketOne"]))
    return out


def filtra(gyg=(), tiqets=(), cartelloni=None):
    m = comuni_per_slug()
    tutte = da_gyg(gyg, m) + da_tiqets(tiqets, m) + (da_ticketone(cartelloni, m) if cartelloni else [])
    out, viste = {}, set()
    for (comune, sigla), r in tutte:
        k = (sigla, norm(r[2]))
        if k in viste: continue
        viste.add(k)
        out.setdefault(sigla, []).append(r)
    for s, v in out.items():
        v.sort(key=lambda r: (0 if norm(r[1]) in norm(r[2]) else 1))      # prima quelle che nominano il comune
        tenute, per = [], {}
        for r in v:
            per[r[3]] = per.get(r[3], 0) + 1
            if per[r[3]] <= MASSIMO[r[3]]: tenute.append(r)
        out[s] = tenute
    return dict(sorted(out.items()))


def link(url, partner):
    if partner == "GetYourGuide":
        return url + ("&" if "?" in url else "?") + f"partner_id={GYG}&utm_medium=online_publisher"
    return f"https://www.awin1.com/cread.php?awinmid={MID[partner]}&awinaffid={AWIN}&ued=" + urllib.parse.quote(url, safe="")


def museo(titolo):
    return bool(MUSEO.search(norm(titolo))) and not VISITA.search(norm(titolo))


def schede(sigla, oggi=None, dati=None):
    oggi = oggi or datetime.date.today().isoformat()
    fino = (datetime.date.fromisoformat(oggi) + datetime.timedelta(days=GIORNI)).isoformat()
    if dati is None:
        try: dati = json.load(open(FILE, encoding="utf-8"))
        except (OSError, ValueError): dati = {}
    out, it = [], memoria_it()
    for url, comune, tit, partner in dati.get(sigla, []):
        tit = pulisci(it.get(tit, tit), comune)
        cosa = "Biglietto d'ingresso" if museo(tit) or (partner != "GetYourGuide" and not VISITA.search(norm(tit))) else "Visita guidata"
        out.append({"data": oggi, "fino": fino, "ora": "", "artista": tit, "luogo": comune or "", "comune": comune or "", **({"citta": comune} if comune else {}),
                    "genere": "Visite guidate", "tipo": "", "rassegna": "",
                    "descrizione": f"{cosa}" + (f" a {comune}" if comune else "") + f", prenotabile su {partner}: date, orari e prezzi sul sito.",
                    "fonte": url, "biglietti": link(url, partner), "biglietti_tipo": partner, "disp": "",
                    "sito_luogo": "", "sempre": True, "_f": partner})
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--gyg"); a.add_argument("--tiqets"); a.add_argument("--cartelloni")
    o = a.parse_args()
    if not (o.gyg or o.tiqets or o.cartelloni):
        print(__doc__); return
    ld = lambda p: json.load(open(p, encoding="utf-8")) if p else []
    d = filtra(ld(o.gyg), ld(o.tiqets), o.cartelloni)
    json.dump(d, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    from collections import Counter
    c = Counter(r[3] for v in d.values() for r in v)
    print(f"visite_partner: {sum(c.values())} voci in {len(d)} province ({dict(c)}) → {os.path.relpath(FILE, R)}")


if __name__ == "__main__":
    main()
