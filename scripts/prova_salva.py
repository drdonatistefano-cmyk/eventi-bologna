"""Prova di scripts/salva.sh (3/12/2026): un file chiesto che non esiste non deve fermare il salvataggio degli altri,
e un file cambiato fuori elenco non deve bloccare il rebase. Lavora in una cartella temporanea con un «origin» finto."""
import os
import shutil
import subprocess
import sys
import tempfile

os.environ.pop("GITHUB_REF_NAME", None)   # 29/12/2026: su GitHub, da un ramo di prova, salva.sh salverebbe sul nome di quel ramo
QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(*a, cwd):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


def main():
    tmp = tempfile.mkdtemp()
    try:
        orig = os.path.join(tmp, "orig.git"); lav = os.path.join(tmp, "lav")
        sh("git", "init", "-q", "--bare", "-b", "main", orig, cwd=tmp)
        sh("git", "clone", "-q", orig, lav, cwd=tmp)
        os.makedirs(os.path.join(lav, "scripts"))
        shutil.copy(os.path.join(QUI, "scripts", "salva.sh"), os.path.join(lav, "scripts"))
        open(os.path.join(lav, "scripts", "versioni.py"), "w").write("")   # le impronte qui non servono
        for f in ("incontri.js", "altro.txt"):
            open(os.path.join(lav, f), "w").write("vecchio\n")
        for c in (("config", "user.email", "p@p"), ("config", "user.name", "p"), ("add", "."), ("commit", "-qm", "inizio"),
                  ("push", "-q", "origin", "HEAD:main")):
            sh("git", *c, cwd=lav)
        open(os.path.join(lav, "incontri.js"), "w").write("nuovo\n")
        open(os.path.join(lav, "altro.txt"), "w").write("cambiato fuori elenco\n")
        r = sh("bash", "scripts/salva.sh", "prova", "incontri.js", "dati/manca.json", cwd=lav)
        errori = []
        if r.returncode != 0:
            errori.append("salva.sh è uscito con errore: " + (r.stdout + r.stderr)[-300:])
        mostra = sh("git", "show", "main:incontri.js", cwd=orig).stdout
        if mostra != "nuovo\n":
            errori.append("incontri.js non è arrivato su origin (c'è: %r)" % mostra)
        if sh("git", "show", "main:altro.txt", cwd=orig).stdout != "vecchio\n":
            errori.append("altro.txt (fuori elenco) è stato salvato: non doveva")
        if errori:
            print("prova_salva: FALLITA\n- " + "\n- ".join(errori)); sys.exit(1)
        print("prova_salva: riuscita (file mancante saltato, file fuori elenco non blocca il rebase)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
