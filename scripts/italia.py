"""«Tutta Italia»: i dati di tutte le province accese in una cartella sola (italia/), per la scelta «Tutta Italia» del menu.

10/12/2026 20:06, Stefano: «pubblica la nuova versione di Events» (il prototipo con il menu delle province, l'opzione Italia e
l'ordine «vicino a me»), «fai in modo che sia già attivato vicino a me, in modo che ognuno possa vedere la città in cui si trova».

La pagina tratta Italia come una provincia qualsiasi: legge italia/eventi-presto.js, italia/serate.js, … Questo script li scrive
unendo i file delle province accese (dati/citta_attive.json). Ogni id prende davanti la cartella della provincia
(«milano-e012», «bologna-s003»): due province possono avere lo stesso id, e la pagina dal prefisso capisce la provincia
(l'ordine «vicino a me» mette prima la provincia in cui sei). Lo chiama versioni.py prima di fare le impronte, così Italia si
aggiorna ogni volta che cambia una provincia; i file si riscrivono solo se cambiano. italia/eventi.js è il file intero:
versioni.py lo divide in eventi-presto.js ed eventi-resto.js come per le altre province.
uso: python3 scripts/italia.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARTELLA = "italia"
FILE = {"eventi.js": ("EVENTI_DATA", "eventi"), "serate.js": ("SERATE_DATA", "serate"), "mostre.js": ("MOSTRE_DATA", "mostre"),
        "incontri.js": ("INCONTRI_DATA", "incontri"), "visite.js": ("VISITE_DATA", "visite"), "cinema.js": ("CINEMA_DATA", "sale"),
        "sport.js": ("SPORT_DATA", "eventi")}


def leggi(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("{"):t.rindex("}") + 1])


def prefisso(cartella):
    return cartella or "bologna"


def unisci(rad=RADICE, accese=None):
    """{nome del file: dati uniti}; accese = sigle delle province (di solito quelle di dati/citta_attive.json)"""
    accese = CC.attive(rad) if accese is None else accese
    out = {}
    for f, (var, lista) in FILE.items():
        tutti, agg = [], ""
        for k in accese:
            if k not in CC.TUTTE:
                continue
            cart = CC.TUTTE[k][1]
            p = os.path.join(rad, cart, f)
            if not os.path.exists(p):
                continue
            try:
                d = leggi(p)
            except Exception as e:
                print("italia: non leggo", os.path.relpath(p, rad), e)
                continue
            agg = max(agg, str(d.get("aggiornato") or ""))
            for x in d.get(lista) or []:
                if isinstance(x, dict):
                    y = dict(x)
                    if y.get("id"):
                        y["id"] = prefisso(cart) + "-" + str(y["id"])
                    tutti.append(y)
        out[f] = (var, {"aggiornato": agg, lista: tutti})
    return out


def scrivi(rad=RADICE, accese=None):
    d = os.path.join(rad, CARTELLA)
    os.makedirs(d, exist_ok=True)
    cambiati = []
    for f, (var, dati) in unisci(rad, accese).items():
        testo = f"window.{var}=" + json.dumps(dati, ensure_ascii=False, separators=(",", ":")) + ";\n"
        p = os.path.join(d, f)
        if not os.path.exists(p) or open(p, encoding="utf-8").read() != testo:
            open(p, "w", encoding="utf-8").write(testo)
            cambiati.append(f)
    print("italia:", ("aggiornati " + ", ".join(cambiati)) if cambiati else "invariata")
    return cambiati


if __name__ == "__main__":
    scrivi()
