"""Dove sta ogni luogo, in parole da cercare (11/12/2026 10:29, Stefano: «Sociale di Piangipane a Ravenna non l'hai trovato?»).

Il Teatro Socjale ha comune Ravenna ma sta a Piangipane: la ricerca della guida non lo trovava cercando «Piangipane». Questo
script scrive dati/luoghi_dove.json, {"luogo|comune": "via e frazione"}, dagli indirizzi noti (indirizzi_luoghi.json e
indirizzi_manuali.json; la frazione dalla nota «(frazione X)» della fonte). La pagina lo legge solo quando si cerca.
uso: python3 scripts/luoghi_dove.py (lo chiama anche pagine_scorri.py)"""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dove(v):
    if not isinstance(v, dict):
        return ""
    p = [v.get("via") or ""]
    m = re.search(r"frazione ([^)]+)\)", v.get("fonte") or "")
    if m:
        p.append(m.group(1))
    return " ".join(x for x in p if x).strip()


def costruisci(rad=R):
    out = {}
    for f in ("indirizzi_luoghi.json", "indirizzi_manuali.json"):
        p = os.path.join(rad, "dati", f)
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8")).items():
                d = dove(v)
                if d:
                    out[k] = d
    return out


def scrivi(rad=R):
    d = costruisci(rad)
    p = os.path.join(rad, "dati", "luoghi_dove.json")
    t = json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"
    if not os.path.exists(p) or open(p, encoding="utf-8").read() != t:
        open(p, "w", encoding="utf-8").write(t)
    return len(d)


if __name__ == "__main__":
    print("luoghi_dove:", scrivi(), "luoghi")
