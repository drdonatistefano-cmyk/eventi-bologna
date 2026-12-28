"""Prova dei salvataggi dei giri (28/12/2026): due giri insieme sugli stessi file, con modifiche non salvate in conflitto.
spingi.sh e salva.sh devono finire con il lavoro sul ramo, senza file in conflitto; se il ramo non risponde escono con errore."""
import os, shutil, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = tempfile.mkdtemp(); E = {**os.environ, "GITHUB_REF_NAME": "main", "PAUSA": "0", "GIT_CONFIG_GLOBAL": "/dev/null", **{f"GIT_{a}_{b}": "p@example.org" for a in ("AUTHOR", "COMMITTER") for b in ("NAME", "EMAIL")}}
def g(d, *a, ok=True):
    p = subprocess.run(a, cwd=d, env=E, capture_output=True, text=True)
    assert not ok or p.returncode == 0, (a, p.stdout[-400:], p.stderr[-400:]); return p
def scrivi(d, f, s): os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True); open(os.path.join(d, f), "w").write(s)
def leggi(d, f): return g(d, "git", "show", "origin/main:" + f).stdout
try:
    o, a, b = (os.path.join(t, x) for x in "oab")
    g(t, "git", "init", "-q", "--bare", "-b", "main", o); g(t, "git", "clone", "-q", o, a)
    for f in ("spingi.sh", "salva.sh", "titoli.py"): os.makedirs(a + "/scripts", exist_ok=True); shutil.copy(os.path.join(R, "scripts", f), a + "/scripts/" + f)
    scrivi(a, "scripts/versioni.py", "import hashlib;open('versioni.js','w').write(hashlib.md5(open('eventi.js','rb').read()).hexdigest()+'\\n')\n")
    for f in ("eventi.js", "versioni.js", "mappa.js", "italia/cinema.js"): scrivi(a, f, "uno\n")
    g(a, "git", "add", "-A"); g(a, "git", "commit", "-qm", "inizio"); g(a, "git", "push", "-q", "origin", "HEAD:main"); g(t, "git", "clone", "-q", o, b)
    for prog in ("spingi", "salva"):
        g(a, "git", "fetch", "-q"); g(a, "git", "reset", "-q", "--hard", "origin/main"); g(b, "git", "fetch", "-q"); g(b, "git", "reset", "-q", "--hard", "origin/main")
        scrivi(a, "mappa.js", prog + " altro giro\n"); scrivi(a, "italia/cinema.js", prog + " altro giro\n"); g(a, "git", "commit", "-qam", "altro giro"); g(a, "git", "push", "-q", "origin", "HEAD:main")
        scrivi(b, "mappa.js", prog + " mio\n"); scrivi(b, "italia/cinema.js", "rifatto e non salvato\n")
        if prog == "spingi": g(b, "git", "add", "mappa.js"); g(b, "git", "commit", "-qm", "mio"); p = g(b, "bash", "scripts/spingi.sh")
        else: scrivi(b, "eventi.js", "nuovi\n"); p = g(b, "bash", "scripts/salva.sh", "mio", "mappa.js", "eventi.js")
        assert "salvato al tentativo" in p.stdout, p.stdout
        g(b, "git", "fetch", "-q"); assert leggi(b, "mappa.js") == prog + " mio\n" and leggi(b, "italia/cinema.js") == prog + " altro giro\n", prog
        assert not g(b, "git", "ls-files", "-u").stdout, prog + ": file rimasti in conflitto"
    import hashlib
    assert leggi(b, "versioni.js").strip() == hashlib.md5(b"nuovi\n").hexdigest(), "le impronte non sono quelle dei file salvati"
    g(b, "git", "remote", "set-url", "origin", t + "/manca"); scrivi(b, "mappa.js", "x\n"); g(b, "git", "commit", "-qam", "x")
    assert g(b, "bash", "scripts/spingi.sh", ok=False).returncode == 1, "senza salvataggio deve uscire con errore"
finally: shutil.rmtree(t, ignore_errors=True)
w = lambda n: open(os.path.join(R, ".github", "workflows", n + ".yml"), encoding="utf-8").read()
for n in ("coordinate_luoghi", "cerca_mappa", "sentinella", "generi", "guide_vicine", "indirizzi_luoghi", "citta"): assert "scripts/spingi.sh" in w(n), n
print("prova_spingi: riuscita")
