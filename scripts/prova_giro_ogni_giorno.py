#!/usr/bin/env python3
"""Prova del giro degli eventi di ogni giorno (30/12/2026, Stefano «Sì»): l'orario è quotidiano, il giro programmato non si
ripete se quello di oggi è già riuscito (i parziali non contano), e la riserva lo rilancia ogni giorno se manca, mentre
incontri e serate restano di lunedì e giovedì. Il programma della riserva si esegue davvero, con GitHub e l'ora finti."""
import datetime, json, os, re, subprocess, sys, types, zoneinfo
import yaml
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
leggi = lambda n: yaml.safe_load(open(os.path.join(R, ".github", "workflows", n), encoding="utf-8"))
ROMA, male = zoneinfo.ZoneInfo("Europe/Rome"), []


def atteso(che, vero):
    print(("ok   " if vero else "NO   ") + che)
    if not vero: male.append(che)


g = leggi("eventi_auto.yml")
atteso("orario di ogni giorno", [c["cron"].split()[2:] for c in g[True]["schedule"]] == [["*", "*", "*"]])
for j in ("aperture", "leggi", "salva"):
    atteso(f"«{j}» si ferma se il giro di oggi è già fatto", "needs.elenco.outputs.fatto != 'si'" in g["jobs"][j]["if"])
passo = next(p for p in g["jobs"]["elenco"]["steps"] if p.get("id") == "g")
atteso("il controllo vale solo per il giro programmato", "schedule" in passo["if"])
conta = re.search(r'python3 -c "(.*?)" "\$OGGI"', passo["run"], re.S).group(1)
iso = lambda t: t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
G = lambda t, tit="Eventi e mostre automatici": {"createdAt": iso(t), "displayTitle": tit, "conclusion": "success", "status": "completed"}
mar = datetime.datetime(2026, 12, 29, 12, 0, tzinfo=ROMA)   # martedì: prima non c'era giro


def n(giri): return subprocess.run([sys.executable, "-c", conta, "2026-12-29"], input=json.dumps(giri), capture_output=True, text=True).stdout.strip()


atteso("giro di oggi riuscito: contato", n([G(mar)]) == "1")
atteso("giro di mezzanotte e mezza di Roma: è di oggi", n([G(mar.replace(hour=0, minute=30))]) == "1")
atteso("giro di ieri o parziale di oggi: non contato", n([G(mar - datetime.timedelta(days=1)), G(mar, "Parziale (prova o alcune città)")]) == "0")

prog = leggi("riserva.yml")["jobs"]["controlla"]["steps"][-1]["run"].split("<<'PY'\n", 1)[1].rsplit("PY", 1)[0]


def riserva(adesso, giri):
    """i flussi che la riserva rilancia, con l'ora «adesso» e i giri riusciti «giri» {flusso: [giro]}"""
    lanciati = []

    def run(a, **k):
        if a[:3] == ["gh", "workflow", "run"]: lanciati.append(a[3]); testo = ""
        else: testo = json.dumps(giri.get(a[a.index("--workflow") + 1], []))
        return types.SimpleNamespace(stdout=testo, stderr="", returncode=0)

    class Ora(datetime.datetime):
        @classmethod
        def now(cls, tz=None): return adesso
    dt = types.SimpleNamespace(datetime=Ora, timedelta=datetime.timedelta, time=datetime.time, timezone=datetime.timezone)
    codice = prog.replace("import json, os, subprocess, datetime, zoneinfo", "import json, os, zoneinfo")
    vecchia = os.environ.get("REPO"); os.environ["REPO"] = "x/y"
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(codice, "riserva", "exec"), {"subprocess": types.SimpleNamespace(run=run), "datetime": dt})
    if vecchia is None: os.environ.pop("REPO")
    return sorted(x for x in lanciati if x != "cinema.yml")


lun = mar - datetime.timedelta(days=1)
tutti = {f: [G(lun)] for f in ("eventi_auto.yml", "incontri.yml", "serate.yml")}
atteso("martedì senza il giro di oggi: rilancia solo gli eventi", riserva(mar, tutti) == ["eventi_auto.yml"])
atteso("martedì col giro di oggi: niente", riserva(mar, dict(tutti, **{"eventi_auto.yml": [G(mar)]})) == [])
atteso("un giro parziale non basta", riserva(mar, dict(tutti, **{"eventi_auto.yml": [G(mar, "Parziale (prova o alcune città)")]})) == ["eventi_auto.yml"])
atteso("prima delle 7: niente", riserva(mar.replace(hour=5), tutti) == [])
atteso("martedì recupera incontri e serate del lunedì", riserva(mar, {}) == ["eventi_auto.yml", "incontri.yml", "serate.yml"])
atteso("mercoledì niente incontri e serate", riserva(mar + datetime.timedelta(days=1), {}) == ["eventi_auto.yml"])
print("prova_giro_ogni_giorno:", "riuscita" if not male else f"{len(male)} problemi"); sys.exit(1 if male else 0)
