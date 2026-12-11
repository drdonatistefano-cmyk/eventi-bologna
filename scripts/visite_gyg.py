"""Visite guidate di GetYourGuide nella sezione «Visite guidate» (11/12/2026, Stefano: «Siamo affiliati a Get Your Guide.
Come … a Matera non hai una … visita guidata e se vado sul loro sito sono pieni di visite guidate ovunque?»).

Da dove vengono: l'elenco dei prodotti GetYourGuide che Places scarica ogni mese dalle loro sitemap
(achplaces, sorgenti/gyg/prodotti.json: [url, città, id città, slug, id]). Qui si tengono solo le visite e i tour guidati
nei comuni italiani (niente corsi di cucina, cene, laboratori, servizi fotografici, gite che partono da altre città) e si
salva la copia piccola in dati/gyg_visite.json: {sigla provincia: [[url, comune, slug], ...]}.

Ogni visita è una scheda senza data fissa: si prenota tutti i giorni, quindi va da oggi a fra 60 giorni, col link
affiliato (partner_id di Ach) nel bottone dei biglietti.

Uso: python3 scripts/visite_gyg.py --da PERCORSO/prodotti.json    rifà dati/gyg_visite.json
     import visite_gyg; visite_gyg.schede(sigla, oggi)              le schede per visite.py
Prova: scripts/prova_visite_gyg.py."""
import datetime, json, os, re, sys, unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
FILE = os.path.join(R, "dati", "gyg_visite.json")
PARTNER = "Y9VWGXI"          # lo stesso di Places (sorgenti/build.py)
GIORNI = 60
MASSIMO = 40                 # visite per provincia, per non riempire la sezione

# nomi inglesi che GetYourGuide usa nelle sue pagine → comune
INGLESE = {"rome": "Roma", "florence": "Firenze", "naples": "Napoli", "venice": "Venezia", "milan": "Milano",
           "turin": "Torino", "genoa": "Genova", "padua": "Padova", "mantua": "Mantova", "syracuse": "Siracusa",
           "leghorn": "Livorno", "sienna": "Siena", "bolzano-bozen": "Bolzano", "reggio-calabria": "Reggio di Calabria",
           "reggio-emilia": "Reggio nell'Emilia", "forli": "Forlì", "cagliari-sardinia": "Cagliari"}
SI = re.compile(r"(tour|guided|guide|visit|walk|sightseeing|underground|catacomb|cave|sassi)")
NO = re.compile(r"(cooking|class|dinner|lunch|tasting|wine|food|gastronom|aperitif|cheese|eat-like|soap|shopper|workshop|photo|shoot|"
                r"rafting|kayak|transfer|horseback|riding|4x4|snorkel|swim|dinghy|"
                r"day-trip|from-|exclusive-full-day|ticket-only|entry-ticket|skip-the-line|tourpass|pass|"
                r"e-?bike|bike|segway|tuk-tuk|boat|cruise|massage|spa|yoga|pet-friendly)")


ESTERO = re.compile(r"(chiloe|chile|argentin|peru|mexic|spain|france|croatia|malta|greece|albania|tunisia)")


REGIONI = {"molise", "basilicata", "calabria", "sardegna", "toscana", "liguria", "puglia", "sicilia", "campania", "umbria"}


def norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def comuni_per_slug():
    d = json.load(open(os.path.join(R, "dati", "comuni_italia.json"), encoding="utf-8"))["comuni"]
    m = {norm(c): (c, s.lower()) for c, s in d.items()}
    for en, c in INGLESE.items():
        if c in d: m[en] = (c, d[c].lower())
    return m


def e_visita(slug):
    return bool(SI.search(slug)) and not NO.search(slug)


def filtra(prodotti):
    """Dalla lista di Places ai soli tour guidati nei comuni italiani, per provincia.
    Una visita il cui nome comincia con un altro comune va a quel comune (forli-walking-tour sotto «bologna» → Forlì);
    nei posti con poche visite il nome del comune deve comparire nella visita (Castro: niente «castro… chiloe» del Cile)."""
    m = comuni_per_slug()
    quante = {}
    for x in prodotti: quante[x[1]] = quante.get(x[1], 0) + 1
    out = {}
    for x in prodotti:
        url, citta, slug = x[0], x[1], x[3]
        if citta not in m or not e_visita(slug) or ESTERO.search(slug):
            continue
        p = slug.split("-")
        primo = next((m["-".join(p[:n])] for n in (3, 2, 1) if "-".join(p[:n]) in m and len("-".join(p[:n])) > 3), None)
        if primo and primo != m[citta] and primo[0].lower() not in REGIONI:
            comune, sigla = primo
        else:
            comune, sigla = m[citta]
            if quante[citta] < 30 and norm(comune) not in slug and citta not in slug:
                continue
        out.setdefault(sigla, []).append([url, comune, slug])
    for v in out.values():   # prima quelle che nominano il comune
        v.sort(key=lambda r: 0 if norm(r[1]) in r[2] else 1)
    return {k: v[:MASSIMO] for k, v in sorted(out.items())}


def titolo(slug, comune):
    t = re.sub(r"\s+", " ", slug.replace("-", " ")).strip()
    t = t[:1].upper() + t[1:]
    return t


def link(url):
    return url + ("&" if "?" in url else "?") + f"partner_id={PARTNER}&utm_medium=online_publisher"


def schede(sigla, oggi=None, dati=None):
    oggi = oggi or datetime.date.today().isoformat()
    fino = (datetime.date.fromisoformat(oggi) + datetime.timedelta(days=GIORNI)).isoformat()
    if dati is None:
        try: dati = json.load(open(FILE, encoding="utf-8"))
        except (OSError, ValueError): dati = {}
    out = []
    for url, comune, slug in dati.get(sigla, []):
        out.append({"data": oggi, "fino": fino, "ora": "", "artista": titolo(slug, comune), "luogo": comune,
                    "comune": comune, "genere": "Visite guidate", "tipo": "", "rassegna": "",
                    "descrizione": f"Visita guidata a {comune}, prenotabile tutti i giorni su GetYourGuide: date, orari e prezzi sul sito.",
                    "fonte": url, "biglietti": link(url), "biglietti_tipo": "GetYourGuide", "disp": "",
                    "sito_luogo": "", "sempre": True, "_f": "GetYourGuide"})
    return out


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--da":
        d = filtra(json.load(open(sys.argv[2], encoding="utf-8")))
        json.dump(d, open(FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print(f"visite_gyg: {sum(len(v) for v in d.values())} visite in {len(d)} province → {os.path.relpath(FILE, R)}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
