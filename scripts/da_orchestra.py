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


def prefissi_cap(*fonti, comuni=None):
    """{sigla provincia: {prime due cifre dei CAP}} dagli indirizzi già certi (OpenStreetMap, a mano, dal punto)."""
    comuni = comuni or {}
    out = {}
    for f in fonti:
        for k, v in (f or {}).items():
            if not isinstance(v, dict) or not str(v.get("cap") or "").isdigit(): continue
            sig = comuni.get(v.get("comune") or k.split("|", 1)[-1])
            if sig: out.setdefault(sig, set()).add(str(v["cap"])[:2])
    return out


GENERICO = __import__("re").compile(r"(?i)\b(sedi|vari[ei]?|diversi|chiese|borghi|piazze|luoghi|itinerant|online|da definire)\b|^\S+ e \S+$|^(sistema museale|musei civici)\b")
ESCLUSI = "orchestra_esclusi.json"   # 17/12/2026: luoghi tolti a mano dopo il controllo: non si rimettono ai giri dopo


def generico(k):
    nome, _, com = k.partition("|")
    return bool(GENERICO.search(nome)) or nome.strip().lower() == com.strip().lower()   # «Trapani|Trapani» → il municipio


def via_strana(v):
    """«Piazza dei Miracoli. Biglietti a» (Torre Piezometrica di Pisa): una frase presa dalla pagina, non una via."""
    if not v.strip(): return True
    return ". " in v or "\n" in v or "(" in v or len(v.split()) > 7 or any(c.isdigit() for c in v.split()[0])


def cap_comuni(*fonti):
    """{CAP: {comuni}} dagli indirizzi già certi: un CAP visto solo con un altro comune non vale per questo."""
    out = {}
    for f in fonti:
        for k, v in (f or {}).items():
            if isinstance(v, dict) and str(v.get("cap") or "").isdigit():
                out.setdefault(str(v["cap"]), set()).add((v.get("comune") or k.split("|", 1)[-1]).strip().lower())
    return out


def quanti_per_comune(*fonti):
    """{comune: numero di indirizzi certi con CAP}: con tanti indirizzi i CAP del comune sono tutti noti."""
    out = {}
    for f in fonti:
        for k, v in (f or {}).items():
            if isinstance(v, dict) and str(v.get("cap") or "").isdigit():
                c = (v.get("comune") or k.split("|", 1)[-1]).strip().lower(); out[c] = out.get(c, 0) + 1
    return out


def indirizzo_credibile(k, i, prefissi, comuni, capc=None, quanti=None):
    """17/12/2026: nella prima passata Orchestra aveva dato CAP di un'altra provincia (Accademia di Santa Cecilia, Roma, con
    24122 di Bergamo; Teatro Moruzzi di Noceto con 00175 di Roma; Bagno Mundial con 47042 di Cesenatico sotto Bologna).
    Si tiene un indirizzo solo se il comune è quello del luogo e il CAP, se c'è, è di quella provincia."""
    com = k.split("|", 1)[1]
    if generico(k): return False   # «Borghi e chiese dei Municipi di Milano», «Caraglio e Saluzzo», «Trapani|Trapani»
    if via_strana(i.get("via") or ""): return False
    if (i.get("comune") or com).strip().lower() != com.strip().lower(): return False
    cap = str(i.get("cap") or "")
    sig = comuni.get(com)
    if cap and not sig: return False
    if cap and not prefissi.get(sig): return False         # provincia senza CAP noti: si aspetta (ANTEAS di Martina Franca con 80142 di Napoli)
    if cap and cap[:2] not in prefissi[sig]: return False
    visti = (capc or {}).get(cap)
    if cap and visti and com.strip().lower() not in visti: return False   # 90046 è Monreale, non Palermo
    del_comune = {c for c, cc in (capc or {}).items() if com.strip().lower() in cc}
    if cap and len(del_comune) >= 3 and cap not in del_comune: return False   # Verona ha i suoi CAP 371xx: 37024 è Negrar
    # 18/12/2026: Siena ha un solo CAP (53100): con almeno 5 indirizzi certi un CAP mai visto è di un altro comune
    # (Fortezza di Montalcino 53024 sotto Siena, Teatro Verdi di Pollenza 62010 sotto Macerata)
    if cap and del_comune and cap not in del_comune and (quanti or {}).get(com.strip().lower(), 0) >= 5: return False
    return True


def porta(risposte, coord, coord_man, ind_man, ind_osm=None, oggi=None, prefissi=None, comuni=None, capc=None, esclusi=None, quanti=None):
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
        if k in (esclusi or ()):
            conti["tolti a mano"] = conti.get("tolti a mano", 0) + 1; continue
        if p and generico(k):
            conti["generici (sedi varie…)"] = conti.get("generici (sedi varie…)", 0) + 1; continue
        if p and not preciso and k not in coord_man:
            coord_man[k] = [round(float(p["lat"]), 5), round(float(p["lon"]), 5)]
            conti["punti"] += 1
        elif p:
            conti["punti già precisi"] += 1
        else:
            conti["senza punto"] += 1
        i = r.get("indirizzo")
        if i and i.get("via") and k not in ind_man and k not in ind_osm and prefissi is not None and not indirizzo_credibile(k, i, prefissi, comuni or {}, capc, quanti):
            conti["indirizzi scartati (comune o CAP di un'altra provincia)"] = conti.get("indirizzi scartati (comune o CAP di un'altra provincia)", 0) + 1
            continue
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
    comuni = carica("comuni_italia.json")["comuni"]
    dp = carica("indirizzi_dal_punto.json") if os.path.exists(os.path.join(D, "indirizzi_dal_punto.json")) else {}
    prefissi = prefissi_cap(io, im, dp if isinstance(dp, dict) else {}, comuni=comuni)
    capc = cap_comuni(io, im, dp if isinstance(dp, dict) else {})
    esclusi = set(carica(ESCLUSI)["luoghi"]) if os.path.exists(os.path.join(D, ESCLUSI)) else set()
    quanti = quanti_per_comune(io, im, dp if isinstance(dp, dict) else {})
    conti = porta(risposte, coord, cm, im, io, prefissi=prefissi, comuni=comuni, capc=capc, esclusi=esclusi, quanti=quanti)
    print("Orchestra → guida:", conti)
    if not prova:
        json.dump(cm, open(os.path.join(D, "coordinate_manuali.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(im, open(os.path.join(D, "indirizzi_manuali.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
