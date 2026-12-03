"""Prova (3/12/2026): quando Nominatim risponde vuoto, coordinate_luoghi chiede a Photon (dati OpenStreetMap) e ne usa la
risposta con la stessa forma; il risultato passa gli stessi controlli. Niente rete: risposte finte.
Uso: python3 scripts/prova_photon.py"""
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coordinate_luoghi as CL  # noqa: E402

chiamate = []


def finta(req, timeout=30):
    u = req.full_url
    chiamate.append(u)
    if "nominatim" in u:
        return io.BytesIO(b"[]")
    return io.BytesIO(json.dumps({"features": [
        {"geometry": {"coordinates": [11.3523, 44.5036]},
         "properties": {"name": "MAMbo", "osm_key": "tourism", "osm_value": "museum", "city": "Bologna", "countrycode": "IT"}},
        {"geometry": {"coordinates": [2.35, 48.85]},
         "properties": {"name": "MAMbo", "osm_key": "tourism", "osm_value": "museum", "city": "Paris", "countrycode": "FR"}}
    ]}).encode())


def main():
    CL.CACHE_P = os.path.join(tempfile.mkdtemp(), "c.json")
    CL._cache = {}
    CL.RETE = True
    CL.time.sleep = lambda s: None
    CL.urllib.request.urlopen = finta
    errori = []
    r = CL.nominatim("MAMbo, Bologna")
    if not any("photon" in u for u in chiamate):
        errori.append("con Nominatim vuoto non ha chiesto a Photon")
    if len(r or []) != 1 or r[0]["comune"] != "Bologna" or r[0]["nome"] != "MAMbo":
        errori.append("risposta di Photon letta male (o tenuto un risultato fuori Italia): %r" % r)
    n = len(chiamate)
    CL.nominatim("MAMbo, Bologna")
    if len(chiamate) != n:
        errori.append("ha richiesto di nuovo una risposta già in memoria")
    import datetime
    CL._cache["X, Bologna"] = []
    CL._cache.setdefault("_vuote", {})["X, Bologna"] = datetime.date.today().isoformat()
    if not CL.nominatim("X, Bologna"):
        errori.append("con una vuota recente di Nominatim in memoria non chiede a Photon")
    CL.RETE = False
    if CL.nominatim("MAMbo, Bologna") != [] and not CL.photon("MAMbo, Bologna"):
        errori.append("senza rete non usa la memoria di Photon")
    if errori:
        print("prova_photon: FALLITA\n- " + "\n- ".join(errori)); sys.exit(1)
    print("prova_photon: riuscita (Nominatim vuoto → Photon, solo Italia, in memoria)")


if __name__ == "__main__":
    main()
