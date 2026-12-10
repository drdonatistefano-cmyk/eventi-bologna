#!/usr/bin/env python3
"""Prova di scripts/istantanea.py (10/12/2026): dove si scrive la prima schermata, quando non si mostra, che non si
scrive due volte, che una pagina senza i contenitori resta com'era; e, se c'è il browser, una pagina vera."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import istantanea as I  # noqa: E402

errori = []


def ok(c, cosa):
    print(("ok   " if c else "NO   ") + cosa)
    if not c:
        errori.append(cosa)


PAG = ('<html><head></head><body><div id="sezioni"></div><div id="vista"><div class="pagina"></div></div>'
       '<div class="carica" id="carica"><p id="caricaT">Carico…</p></div><script>/*programma*/</script></body></html>')
C = {"vista": '<div class="pagina"><div class="voce">A</div></div>', "sezioni": "<button>Tutto</button>"}
h = I.inserisci(PAG, C, "ach-x", ("carica",))
ok(I.SEGNO in h, "la prima schermata entra nella pagina")
ok(h.index(I.SEGNO) > h.index('id="carica"') and h.index(I.SEGNO) < h.index("/*programma*/"),
   "lo script sta dopo i contenitori e prima del programma della pagina")
ok("location.search||location.hash" in h and '"ach-x"' in h, "non si mostra con un link o una zona ricordata")
ok("setAttribute('inert','')" in h, "la copia non si tocca finché la pagina vera non la sostituisce")
ok("ist-via" in h and "MutationObserver" in h, "il velo di caricamento si nasconde e torna dopo il primo disegno")
ok(I.inserisci(h, C, "ach-x") == h, "non si scrive due volte")
ok(I.inserisci(PAG.replace('id="vista"', 'id="altro"'), C) == PAG.replace('id="vista"', 'id="altro"'),
   "contenitore mancante: pagina invariata")
ok("<\\/div>" in I.inserisci(PAG, C) and I.inserisci(PAG, C).count("</script>") == PAG.count("</script>") + 1,
   "l'HTML copiato non chiude lo script per sbaglio")
ok(I.inserisci(PAG, {}) == PAG, "senza copia niente cambia")

try:
    import playwright  # noqa: F401
    con_browser = True
except ImportError:
    con_browser = False
if con_browser:
    with tempfile.TemporaryDirectory() as d:
        pagina = PAG.replace("/*programma*/", "setTimeout(function(){var v=document.getElementById('vista');"
                             "v.innerHTML='<div class=\"pagina\">'+'<div class=\"voce\">x</div>'.repeat(8)+'</div>'},50)")
        (Path(d) / "index.html").write_text(pagina, encoding="utf-8")
        copie = I.copia(d, "index.html", ("vista",), "#vista .voce", minimo=6, voci=3, attesa_ms=20000)
        ok(bool(copie) and copie["vista"].count('class="voce"') == 3, "nel browser: copiate solo le prime schede")
else:
    print("(senza Playwright: la prova nel browser si salta)")
print("TUTTO OK" if not errori else f"{len(errori)} prove fallite")
sys.exit(1 if errori else 0)
