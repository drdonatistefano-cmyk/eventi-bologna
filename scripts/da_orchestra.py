"""Indirizzi e punti sulla carta dei luoghi di Events dalle risposte di Orchestra (17/12/2026).

Stefano 16:24: «sistema tutti gli indirizzi, trova gli indirizzi email, gli indirizzi postali, georeferenzia tutto, usa
orchestra, potenzia orchestra». Orchestra (Cobra, Sweb, Xweb… insieme) per «indirizzo | Luogo @ Comune» legge il sito del
luogo e le pagine trovate, ne ricava via, civico e CAP e mette il punto con Nominatim (OpenStreetMap) solo se cade nel
comune chiesto. Le risposte stanno nel repository privato (contatti/letture/AAAA-MM-GG-xweb-NOME.json). Qui si portano
nella guida:
  - il punto va in dati/coordinate_manuali.json solo per i luoghi che finora avevano il centro del comune (o niente);
    un punto già preciso non si tocca;
  - l'indirizzo va in dati/indirizzi_manuali.json solo se il luogo non ne ha già uno, con la fonte;
  - mai dati Google; i punti fuori dal comune o presi da un nome diverso dal luogo restano fuori (li scarta già Orchestra).
Le email trovate non vengono qui: restano nell'archivio dei contatti (strumenti/events_contatti.py).

Uso:  python3 scripts/da_orchestra.py FILE.json [FILE.json…] [--prova]   (--prova: dice cosa farebbe, non scrive)
Prova: scripts/prova_da_orchestra.py"""
import datetime, json, os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, "dati")


def carica(n):
    return json.load(open(os.path.join(D, n), encoding="utf-8"))


def chiave(domanda):
    nome, _, comune = (domanda or "").partition(" @ ")
    return f"{nome.strip()}|{comune.strip()}" if comune.strip() else ""


def porta(risposte, coord, coord_man, ind_man, ind_osm=None, oggi=None):
    """Aggiorna coord_man e ind_man (dizionari) con le risposte «indirizzo» di Orchestra. Torna i conti."""
    oggi = oggi or datetime.date.today().isoformat()
    ind_osm = ind_osm or {}
    conti = {"punti": 0, "indirizzi": 0, "punti già precisi": 0, "senza punto": 0, "non nella guida": 0}
    for r in risposte:
        if r.get("tipo") != "indirizzo": continue
        k = chiave(r.get("domanda"))
        if not k: continue
        if k not in coord and k not in coord_man:
            conti["non nella guida"] += 1; continue
        p = r.get("punto")
        prima = coord.get(k)
        preciso = bool(prima) and (len(prima) < 3 or prima[2] != "comune")
        if p and not preciso and k not in coord_man:
            coord_man[k] = [round(float(p["lat"]), 5), round(float(p["lon"]), 5)]
            conti["punti"] += 1
        elif p:
            conti["punti già precisi"] += 1
        else:
            conti["senza punto"] += 1
        i = r.get("indirizzo")
        if i and i.get("via") and k not in ind_man and k not in ind_osm:
            ind_man[k] = {"via": i["via"], "civico": i.get("civico") or "", "cap": i.get("cap") or "",
                          "comune": i.get("comune") or k.split("|", 1)[1],
                          "fonte": f"Orchestra ({i.get('fonte') or 'sito del luogo'}), letto il {oggi}"}
            conti["indirizzi"] += 1
    return conti


def main(argv):
    prova = "--prova" in argv
    file = [a for a in argv if not a.startswith("--")]
    risposte = []
    for f in file:
        d = json.load(open(f, encoding="utf-8"))
        risposte += d if isinstance(d, list) else d.get("risposte", [])
    coord, cm, im = carica("coordinate_luoghi.json"), carica("coordinate_manuali.json"), carica("indirizzi_manuali.json")
    io = carica("indirizzi_luoghi.json")
    conti = porta(risposte, coord, cm, im, io)
    print("Orchestra → guida:", conti)
    if not prova:
        json.dump(cm, open(os.path.join(D, "coordinate_manuali.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(im, open(os.path.join(D, "indirizzi_manuali.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
