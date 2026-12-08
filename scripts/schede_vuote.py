"""Schede senza descrizione, in TUTTE le città e in TUTTE le sezioni di Events, film compresi (5/12/2026).

Stefano 5/12: «Ci sono cinema tipo "È andata così" a Ravenna che non hanno nessun tipo di descrizione. Ce ne sono altri.
Fai una verifica complessiva su tutto e scrivi le regole affinché non avvenga più.»
Fino al 5/12 si contavano solo le frasi generiche degli Spettacoli (descrizioni.py); i film, le mostre, i club e gli
incontri non li contava nessuno.

Una scheda è «vuota» quando chi la apre non impara niente oltre al titolo e al luogo:
- Spettacoli, Incontri, Club: descrizione assente o più corta di 20 caratteri, frase generica di descrizioni.py, oppure
  una frase che ripete solo il tipo («Spettacolo di prosa.», «Concerto rock.», «Serata di musica elettronica.»);
- Mostre: descrizione assente, solo la categoria («Mostra fotografica», «Mostra di pittura») o solo la sede («Mostra a
  Palazzo Fava.»);
- Sport: descrizione assente (le righe brevi «Serie A, 15ª giornata.» bastano);
- Cinema: film senza genere, senza regia e senza descrizione (la scheda mostra solo il titolo).
Si contano le schede che la guida mostra (da oggi in poi), una volta sola anche se il film è in più sale.

Uso:
  python3 scripts/schede_vuote.py            tabella città × sezione e l'elenco delle schede vuote
  python3 scripts/schede_vuote.py --conta    solo la tabella
  python3 scripts/schede_vuote.py --json     tutto in JSON (per i programmi)
Esce con 1 se c'è anche una sola scheda vuota. Lo stesso conto lo fanno verifica.py (ogni giorno) e aggiorna.py (a ogni giro).
Prova: scripts/prova_schede_vuote.py.
"""
import datetime, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import descrizioni as _DS  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORTA = 20
SOGLIA_ERRORE = 0.10      # verifica.py: errore se in una città una sezione ha più del 10% di schede vuote (e almeno 5)
SEZIONI = [("Spettacoli", "eventi.js", "eventi"), ("Club", "serate.js", "serate"), ("Incontri", "incontri.js", "incontri"), ("Visite guidate", "visite.js", "visite"),
           ("Mostre", "mostre.js", "mostre"), ("Sport", "sport.js", "eventi"), ("Cinema", "cinema.js", "sale")]

SOLO_TIPO = re.compile(
    r"^(spettacolo( di (prosa|danza|teatro|magia|cabaret))?|spettacolo comico|monologo( comico)?|commedia|prosa|"
    r"live( nei teatri| dal vivo)?|concerto( (rock|indie|pop|jazz|metal|punk|rap|hip hop|blues|folk|elettronico|sinfonico|"
    r"di musica classica|dal vivo|lirico))?|serata( di musica elettronica| techno| house| dj)?|dj set|"
    r"talk|incontro|conferenza|presentazione( del libro)?|laboratorio|visita guidata|mostra|evento|festa)\.?$", re.I)
SOLO_LUOGO = re.compile(r"^(serata|evento diurno) di musica elettronica (al |all'|alla |allo |a |in )[^,;]{1,60}\.?$", re.I)
MOSTRA_VUOTA = re.compile(
    r"^mostra( (di|d'|del|della|dei) ?[a-zàèéìòù' ]{0,40}| (fotografica|storica|collettiva|personale|antologica|"
    r"documentaria|d'arte( contemporanea| moderna| antica)?)( [a-zàèéìòù' ]{0,25})?)?\.?$"
    r"|^mostra (a|al|all'|alla|allo|ai|alle|presso|nella|nel) [^.,;]{1,90}\.?$", re.I)


def _carica(p):
    s = open(p, encoding="utf-8").read()
    return json.loads(s[s.index("{"):s.rindex("}") + 1])


def vuota(sezione, e):
    """Il motivo per cui la scheda è vuota, o "" se va bene."""
    t = re.sub(r"\s+", " ", (e.get("descrizione") or "").strip())
    if sezione == "Cinema":
        return "" if (e.get("genere") or e.get("regia") or len(e.get("descrizione") or "") >= CORTA) else "film senza genere, regia e descrizione"
    if not t:
        return "senza descrizione"
    if sezione == "Sport":
        return ""
    if sezione == "Mostre":
        if len(t) < CORTA: return "descrizione di poche parole"
        return "dice solo il tipo o la sede della mostra" if MOSTRA_VUOTA.match(t) else ""
    if len(t) < CORTA: return "descrizione di poche parole"
    if SOLO_TIPO.match(t): return "dice solo il tipo di spettacolo"
    if SOLO_LUOGO.match(t): return "dice solo il tipo di serata e il locale"
    if _DS.generica(t): return "frase generica (descrizioni.py)"
    return ""


def _fine(e):
    return str(e.get("fino") or e.get("fino_a") or e.get("fine") or e.get("data") or "")[:10]


def citta():
    """(nome della cartella, cartella) di ogni città: Bologna è la radice."""
    out = [("bologna", RADICE)]
    for d in sorted(glob.glob(os.path.join(RADICE, "*", "eventi.js"))):
        out.append((os.path.basename(os.path.dirname(d)), os.path.dirname(d)))
    return out


def conta(oggi=None):
    """{città: {sezione: {"tot": n, "vuote": [(titolo, luogo, motivo, id), ...]}}}"""
    oggi = oggi or datetime.date.today().isoformat()
    out = {}
    for nome, cart in citta():
        for sez, f, lista in SEZIONI:
            p = os.path.join(cart, f)
            if not os.path.exists(p):
                continue
            d = _carica(p)
            r = out.setdefault(nome, {}).setdefault(sez, {"tot": 0, "vuote": []})
            if sez == "Cinema":
                visti = {}
                for s in d.get("sale", []):
                    for x in s.get("film", []):
                        g = [k for k in (x.get("giorni") or {}) if k >= oggi] or (x.get("orari") and [oggi]) or []
                        if not g:
                            continue
                        k = x.get("titolo", "").lower().strip()
                        prima = visti.get(k)
                        if prima is None or (not vuota("Cinema", x) and vuota("Cinema", prima[0])):
                            visti[k] = (x, s.get("nome", ""))
                for x, sala in visti.values():
                    r["tot"] += 1
                    m = vuota("Cinema", x)
                    if m: r["vuote"].append((x.get("titolo"), sala, m, ""))
                continue
            for e in d.get(lista, []):
                if not isinstance(e, dict): continue
                fi = _fine(e)
                if fi and fi < oggi: continue
                r["tot"] += 1
                m = vuota(sez, e)
                if m: r["vuote"].append((e.get("titolo") or e.get("artista") or e.get("nome"), e.get("luogo") or e.get("sede") or "", m, e.get("id", "")))
    return out


def totale(c):
    return sum(len(r["vuote"]) for s in c.values() for r in s.values())


def giudizio(r):
    """(esito, grave) di una sezione di una città: ok / avviso (almeno una) / errore (oltre il 10% e almeno 5)."""
    n, t = len(r["vuote"]), r["tot"]
    if not n: return "ok", False
    return "avviso", (n >= 5 and n / max(t, 1) > SOGLIA_ERRORE)


if __name__ == "__main__":
    c = conta()
    if "--json" in sys.argv:
        print(json.dumps(c, ensure_ascii=False, indent=1)); sys.exit(1 if totale(c) else 0)
    for nome, sez in c.items():
        for s, r in sez.items():
            if r["vuote"]:
                print(f"{nome:13} {s:11} {len(r['vuote']):4} vuote su {r['tot']:5}" + ("   ← oltre il 10%" if giudizio(r)[1] else ""))
    print(f"TOTALE: {totale(c)} schede vuote")
    if "--conta" not in sys.argv:
        for nome, sez in c.items():
            for s, r in sez.items():
                for t, l, m, i in r["vuote"]:
                    print(f"  {nome} · {s} · {i} {t} | {l} | {m}")
    sys.exit(1 if totale(c) else 0)
