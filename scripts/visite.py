"""Sezione «Visite guidate» (8/12/2026, Stefano: «crea una categoria anche visite guidate … dopo mostre. Visite guidate che
devono essere solo laddove non ci sono già mostre. … rivedi tutte le città»).

Scrive visite.js (Bologna) o <città>/visite.js: window.VISITE_DATA={"aggiornato","visite":[...]}, schede nel formato degli
spettacoli (data, fino, ora, artista, luogo, citta, genere, descrizione, biglietti, fonte; «date» per le visite che si
ripetono solo in certi giorni: {"2026-12-12":"10:30", ...}).

Da dove vengono:
  1. le visite guidate che incontri_auto.py trova nei portali (genere «Visite guidate»): incontri_auto le passa qui e non
     le mette più negli Incontri;
  2. i siti di dati/visite_fonti.json, letti da scripts/visite_siti.py (dati/visite_siti_<sigla>.json);
  3. dati/visite_a_mano.json: visite cercate e verificate a mano (chiave = sigla della città, lista di schede).
Non entrano le visite a una mostra che è già nella sezione Mostre della stessa città (la mostra c'è già: «solo laddove
non ci sono già mostre»), né le visite passate.

Uso: python3 scripts/visite.py [sigla ...]      rifà visite.js delle città (senza sigle: tutte)
     import visite; visite.scrivi(sigla, visite_dai_portali)
Prova: scripts/prova_visite.py."""
import datetime, glob, html, json, os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import citta_cfg as CC  # noqa: E402

A_MANO = os.path.join(R, "dati", "visite_a_mano.json")
AUTO = os.path.join(R, "dati", "visite_auto_{}.json")   # ultime visite dai portali, per rifare visite.js senza rileggerli
GENERE = "Visite guidate"
# una visita che parla di una mostra («protagonista della mostra», «è visitabile l'esposizione», «visita alla mostra»): la
# mostra va nelle Mostre, non qui; se la mostra non c'è ancora, finisce in dati/visite_mostre_da_aggiungere.json
PARLA_DI_MOSTRA = re.compile(r"(?i)\b(della|alla|nella|in|la|una) (mostra|esposizione)\b|\bvisitabile l.esposizione|\bmostra (temporanea|dedicata|allestita)")
CODA_TITOLO = re.compile(r"\s*\|\s*(eventi|appuntamenti|attivit[aà]|calendario|programma|iniziative)\b[^|]*$", re.I)
ALLA_MOSTRA = re.compile(r"\b(visit[ae] guidat[ae]|percors[oi] guidat[oi]|tour guidat[oi])\b.{0,25}\bmostr[ae]\b", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())


def _leggi(p, chiave):
    try:
        s = open(p, encoding="utf-8").read()
        return json.loads(s[s.index("{"):s.rindex("}") + 1].replace("<\\/", "</")).get(chiave, [])
    except (OSError, ValueError):
        return []


def titoli_mostre(sigla):
    return [norm(m.get("titolo")) for m in _leggi(os.path.join(R, CC.file_di(sigla, "mostre.js")), "mostre") if len(norm(m.get("titolo"))) >= 8]


def e_mostra(v, mostre):
    """La visita è a una mostra già in Mostre: il titolo della mostra compare nel titolo o nella descrizione."""
    t = norm((v.get("artista") or "") + " " + (v.get("descrizione") or ""))
    if any(m in t for m in mostre): return True
    a = norm(v.get("artista"))
    if len(a) >= 10 and any(a in m for m in mostre): return True   # «Natura in nummis» dentro «Il Medagliere si rivela. Natura in nummis»
    if PARLA_DI_MOSTRA.search((v.get("artista") or "") + " " + (v.get("descrizione") or "")): return True
    return bool(ALLA_MOSTRA.search(v.get("artista") or "")) and bool(mostre) and any(m[:12] in t for m in mostre)


def siti(sigla):
    """Le visite lette dai siti di dati/visite_fonti.json (scripts/visite_siti.py)."""
    try: return json.load(open(os.path.join(R, "dati", f"visite_siti_{sigla}.json"), encoding="utf-8"))
    except (OSError, ValueError): return []


def a_mano(sigla):
    try: d = json.load(open(A_MANO, encoding="utf-8"))
    except (OSError, ValueError): return []
    return [dict(v) for v in d.get(sigla, [])]


MOSTRE_MANCANTI = {}


def sciogli(t):
    """8/12/2026 (Balarm: «Castello&amp;#x20;dei&amp;#x20;Ventimiglia»): via le entità HTML anche quando sono codificate due o tre volte."""
    for _ in range(4):
        u = html.unescape(t)
        if u == t: break
        t = u
    return t


# 8/12/2026 (primo controllo: «Alla scoperta di Morricone» al Teatro Golden, «Il Tenace Soldatino di Stagno» al Goldoni): in un
# teatro o un auditorium è una visita solo se il titolo parla di visita, tour, percorso o dietro le quinte
IN_TEATRO = re.compile(r"(?i)\b(teatro|auditorium|palazzetto|arena|cinema)\b")
DA_VISITA = re.compile(r"(?i)visit[ae]|\btour\b|percors|dietro le quinte|backstage|passeggiat|alla scoperta del teatro|sale della|segret|porte aperte|open day|guidat")


def prepara(sigla, auto, oggi=None, mostre=None):
    oggi = oggi or datetime.date.today().isoformat()
    mostre = titoli_mostre(sigla) if mostre is None else mostre
    nome = CC.TUTTE[sigla][0] if sigla in CC.TUTTE else ""
    out, visti, tolte = [], set(), 0
    for v in list(auto) + siti(sigla) + a_mano(sigla):
        v = {k: (sciogli(x) if isinstance(x, str) else x) for k, x in v.items() if k != "_f"}
        if IN_TEATRO.search(v.get("luogo") or "") and not DA_VISITA.search(v.get("artista") or ""): continue
        v["genere"] = GENERE; v["artista"] = CODA_TITOLO.sub("", v.get("artista") or "").strip(); v.setdefault("citta", nome); v.setdefault("fino", v.get("data"))
        if isinstance(v.get("date"), dict):
            v["date"] = {g: o for g, o in v["date"].items() if g >= oggi}
            if not v["date"]: continue
            g = sorted(v["date"]); v["data"], v["fino"] = g[0], g[-1]
        if not v.get("data") or (v.get("fino") or v["data"]) < oggi: continue
        if v["data"] < oggi: v["data"] = oggi
        if e_mostra(v, mostre):
            tolte += 1
            gia = any(m in norm(v["artista"] + " " + (v.get("descrizione") or "")) or (len(norm(v["artista"])) >= 10 and norm(v["artista"]) in m) for m in mostre)
            if not gia: MOSTRE_MANCANTI.setdefault(sigla, []).append(
                {"titolo": v["artista"], "luogo": v.get("luogo"), "data": v["data"], "fonte": v.get("fonte") or v.get("biglietti")})
            continue
        k = (v["data"], (v.get("ora") or "")[:5], norm(v.get("artista")))
        if k in visti: continue
        visti.add(k); out.append(v)
    out.sort(key=lambda v: (v["data"], v.get("ora") or "99", v.get("artista") or ""))
    for i, v in enumerate(out): v["id"] = f"v{i + 1:03d}"
    return out, tolte


def scrivi(sigla, auto=None, oggi=None):
    """auto=None: riusa le ultime visite dei portali salvate in dati/visite_auto_<sigla>.json."""
    pa = AUTO.format(sigla)
    if auto is None:
        try: auto = json.load(open(pa, encoding="utf-8"))
        except (OSError, ValueError): auto = []
    else:
        json.dump(auto, open(pa, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out, tolte = prepara(sigla, auto, oggi)
    d = {"aggiornato": oggi or datetime.date.today().isoformat(), "visite": [{k: v[k] for k in ["id"] + [x for x in v if x != "id"]} for v in out]}
    open(os.path.join(R, CC.file_di(sigla, "visite.js")), "w", encoding="utf-8").write(
        "window.VISITE_DATA=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n")
    pm = os.path.join(R, "dati", "visite_mostre_da_aggiungere.json")
    try: tutte = json.load(open(pm, encoding="utf-8"))
    except (OSError, ValueError): tutte = {}
    tutte[sigla] = MOSTRE_MANCANTI.get(sigla, [])
    json.dump(tutte, open(pm, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"visite {sigla}: {len(out)} visite guidate" + (f" ({tolte} tolte perché la mostra è già in Mostre)" if tolte else ""))
    return out


def main():
    sigle = sys.argv[1:] or list(CC.TUTTE)
    for s in sigle:
        if s not in CC.TUTTE: print("città sconosciuta:", s); continue
        auto = None
        if not os.path.exists(AUTO.format(s)):   # prima volta: le visite che stanno ancora negli Incontri
            auto = [v for v in _leggi(os.path.join(R, CC.file_di(s, "incontri.js")), "incontri") if v.get("genere") == GENERE]
        scrivi(s, auto)


if __name__ == "__main__":
    main()
