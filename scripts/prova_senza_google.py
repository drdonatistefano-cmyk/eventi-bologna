"""Prova (11/12/2026, chat Cobra, Stefano: «risolvi quei 15 problemi facendo in modo che non si verifichino più»).

Il controllo di coerenza del privato aveva trovato indirizzi di Google Maps in due file pubblici di Events:
dati/osm_luoghi_si.json (il «sito» di un luogo preso da OpenStreetMap era un link di Google Maps) e
dati/sentinella_stato.json (testi dei link letti sulle pagine dei programmi). Un repository pubblico non tiene dati di Google
(REGOLE 2.1). Qui si prova che i due programmi li scartano e che nessun file di dati/ ne contiene."""
import json
import os
import re
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
GOOGLE = re.compile(r"(maps\.google|google\.[a-z.]+/maps|maps\.app\.goo\.gl|goo\.gl/maps|\bChIJ[A-Za-z0-9_\-]{10,})", re.I)

esiti = []


def prova(nome, ok):
    esiti.append(bool(ok))
    print(("ok     " if ok else "ERRORE ") + nome)


import indirizzi_luoghi as IL  # noqa: E402
import sentinella as SE  # noqa: E402

el = {"type": "way", "id": 1, "center": {"lat": 43.3, "lon": 11.5},
      "tags": {"name": "Polisportiva", "website": "https://www.google.it/maps/place/polisportiva/@43.3,11.5,15z"}}
prova("OpenStreetMap: un sito che è Google Maps resta vuoto", IL.riduci(el)["sito"] == "")
el["tags"]["website"] = "https://www.teatro.it/"
prova("OpenStreetMap: un sito vero resta", IL.riduci(el)["sito"] == "https://www.teatro.it/")
_, testi = SE.impronta('<a href="x">https://maps.app.goo.gl/abcdef</a><a href="y">Concerto di Natale</a>')
prova("sentinella: i link di Google Maps non entrano fra i testi", testi == ["concerto di natale"])

sporchi = []
for nome in sorted(os.listdir(os.path.join(RADICE, "dati"))):
    if nome.endswith(".json"):
        with open(os.path.join(RADICE, "dati", nome), encoding="utf-8", errors="replace") as f:
            if GOOGLE.search(f.read()):
                sporchi.append(nome)
prova("nessun file di dati/ contiene link o codici di Google" + (": " + ", ".join(sporchi) if sporchi else ""), not sporchi)

print(f"prova_senza_google: {sum(esiti)} su {len(esiti)} riuscite")
sys.exit(0 if all(esiti) else 1)
