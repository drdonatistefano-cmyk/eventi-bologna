"""Prova (3/12/2026): una risposta vuota di Nominatim non resta per sempre. Senza data o più vecchia di 14 giorni si
richiede; recente no; quando la risposta arriva piena la data della vuota sparisce. Niente rete: la richiesta è finta.
Uso: python3 scripts/prova_nominatim_vuote.py"""
import datetime
import io
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coordinate_luoghi as CL  # noqa: E402

chiamate = []


def finta(req, timeout=30):
    if "photon" in req.full_url:          # 3/12/2026: la seconda strada (Photon) qui risponde vuoto e non si conta
        return io.BytesIO(b'{"features": []}')
    chiamate.append(req.full_url)
    return io.BytesIO(json.dumps([{"lat": "43.768", "lon": "11.253", "type": "square", "name": "Piazza di Santo Stefano",
                                   "category": "highway", "address": {"city": "Firenze"}}]).encode())


def main():
    tmp = tempfile.mkdtemp()
    CL.CACHE_P = os.path.join(tmp, "cache.json")
    CL.RETE = True
    CL.time.sleep = lambda s: None
    CL.urllib.request.urlopen = finta
    oggi = datetime.date.today()
    vecchia = (oggi - datetime.timedelta(days=CL.GIORNI_VUOTE + 1)).isoformat()
    CL._cache = {"senza data": [], "recente": [], "vecchia": [], "piena": [{"lat": 1, "lon": 2, "nome": "x"}],
                 "S2|Via|1|Firenze": [],
                 "_vuote": {"recente": oggi.isoformat(), "vecchia": vecchia}}
    errori = []
    CL.nominatim("recente")
    CL.nominatim("piena")
    if chiamate:
        errori.append("ha richiesto una risposta vuota recente o una piena: " + str(chiamate))
    r = CL.nominatim("senza data")
    if len(chiamate) != 1 or not r:
        errori.append("una risposta vuota senza data non è stata richiesta")
    CL.nominatim("vecchia")
    if len(chiamate) != 2:
        errori.append("una risposta vuota più vecchia di %d giorni non è stata richiesta" % CL.GIORNI_VUOTE)
    if "vecchia" in CL._cache["_vuote"] or "senza data" in CL._cache["_vuote"]:
        errori.append("la data della risposta vuota resta anche ora che la risposta è piena")
    CL.nominatim_strutturato("Via", "1", "Firenze")
    if len(chiamate) != 3:
        errori.append("la ricerca per campi non richiede le risposte vuote senza data")
    CL.RETE = False
    n = len(chiamate)
    CL._cache["nuova vuota"] = []
    CL.nominatim("nuova vuota")
    if len(chiamate) != n:
        errori.append("senza rete ha provato a richiedere")
    if errori:
        print("prova_nominatim_vuote: FALLITA\n- " + "\n- ".join(errori)); sys.exit(1)
    print("prova_nominatim_vuote: riuscita (vuote senza data o vecchie si richiedono, recenti no)")


if __name__ == "__main__":
    main()
