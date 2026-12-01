"""Prova del prototipo «Serate speciali» (30/11/2026, Stefano 21:13): sezione promozionale dei locali.

Controlla che la pagina:
- non vada su Google finché è un prototipo (noindex) e non sia nella mappa del sito;
- dica chiaramente che è uno spazio promozionale e che le serate mostrate sono esempi;
- usi i dati dell'indirizzo (nome del locale, comune…) solo come testo (mai innerHTML con quei dati);
- abbia una proposta per ogni tipo di locale a cui scriveremo e un ripiego per gli altri;
- usi la mappa locale (lib/mappa) e le mappe di OpenStreetMap come il resto della guida.
Uso: python3 scripts/prova_serate_speciali.py
"""
import re
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent.parent
PAGINA = QUI / "serate-speciali" / "index.html"


def main():
    errori = []
    t = PAGINA.read_text(encoding="utf-8")
    if 'name="robots" content="noindex' not in t:
        errori.append("manca noindex: il prototipo non deve finire su Google")
    mappa_sito = QUI / "sitemap.xml"
    if mappa_sito.exists() and "serate-speciali" in mappa_sito.read_text(encoding="utf-8"):
        errori.append("il prototipo è nella mappa del sito")
    for frase in ("Prototipo", "Locale e serata di esempio"):  # 1/12 18:48 Stefano: niente «Promosso» né «spazio promozionale»
        if frase not in t:
            errori.append(f"manca la scritta «{frase}»")
    if "innerHTML" in t:
        errori.append("innerHTML nella pagina: i dati dell'indirizzo vanno messi solo come testo")
    for tipo in ("bar", "pub", "ristorante", "pizzeria", "trattoria", "enoteca", "cantina", "pasticceria", "gelateria",
                 "caffe", "birreria", "locale", "cocktail", "barpaese", "circolo", "sportbar", "pesce", "giapponese",
                 "etnico", "griglia", "vegetariano", "agriturismo", "brunch"):
        if not re.search(rf"\b{tipo}:\{{tipo:", t):
            errori.append(f"manca la proposta per il tipo «{tipo}»")
    if "PROPOSTE[t]||PROPOSTE.locale" not in t:
        errori.append("manca il ripiego per i tipi sconosciuti")
    if 'src="../lib/mappa/leaflet.js"' not in t or "tile.openstreetmap.org" not in t:
        errori.append("la mappa non usa ../lib/mappa (percorso relativo: l'anteprima vive in una sottocartella) e OpenStreetMap")
    if re.search(r'(src|href)="/(lib|chi-siamo|privacy)', t):
        errori.append("percorsi che cominciano con «/»: nell'anteprima non si trovano (30/11: pagina vuota)")
    if "HA_MAPPA" not in t:
        errori.append("se la mappa non si carica le serate devono vedersi lo stesso")
    if "15 €" not in t:
        errori.append("manca il prezzo proposto")
    import json
    es = QUI / "serate-speciali" / "esempi.json"
    if 'fetch("esempi.json")' not in t or not es.exists():
        errori.append("manca il link corto ?l=codice con serate-speciali/esempi.json")
    else:
        for cod, v in json.loads(es.read_text(encoding="utf-8")).items():
            if not re.fullmatch(r"[a-z0-9-]{1,60}", cod) or not v.get("n"):
                errori.append(f"esempi.json: codice o nome non valido ({cod})")
    # 1/12/2026: un file per locale in serate-speciali/e/<codice>.json, mai l'email (dati pubblici del locale)
    if 'fetch("e/"+cod+".json")' not in t:
        errori.append("la pagina non legge serate-speciali/e/<codice>.json")
    cart = QUI / "serate-speciali" / "e"
    for f in (sorted(cart.glob("*.json")) if cart.exists() else []):
        v = json.loads(f.read_text(encoding="utf-8"))
        if not re.fullmatch(r"[a-z0-9]{7}", f.stem) or not v.get("n"):
            errori.append(f"e/{f.name}: codice o nome non valido")
        if "@" in json.dumps(v):
            errori.append(f"e/{f.name}: contiene un'email")
    if errori:
        print("prova serate speciali: " + str(len(errori)) + " errori")
        for e in errori:
            print("  - " + e)
        return 1
    print("prova serate speciali: tutto a posto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
