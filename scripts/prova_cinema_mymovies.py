"""Prova (6/12/2026): il lettore delle sale di mymovies in scripts/cinema_auto.py (leggi_mymovies_sala), su una pagina
ridotta con la stessa struttura di quella vera (blocchi «schedine-titolo», orari dopo «OGGI AL CINEMA», «Un film di …
Con …»), e la pagina di una sala senza film. È la fonte che il 6/12 copre le sale che movieplayer e CineMap non hanno."""
import os, sys
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]]
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import cinema_auto as C  # noqa: E402
PAGINA = """<html><head><title>Cinema Palazzo Vecchio</title></head><body><h1>Cinema Palazzo Vecchio</h1>
<p class="sottotitolo"> Via Vecchio 1 - Bagnacavallo (Ravenna). Telefono: 320</p>
<div class="schedine-titolo"> <a href="https://www.mymovies.it/film/2026/behemoth/" title="Behemoth! Una vita. Da ricomporre.">BEHEMOTH</a> </div>
<div class="mm-line-height-130 schedine-lancio">Bello. <a title="Film Drammatici" href="https://www.mymovies.it/film/drammatici/">Drammatico</a>,
<a href="http://www.mymovies.it/film/2026/">2026</a>. <strong>Durata 124 Minuti.</strong></div>
Un film di <a href="x">Tony Gilroy</a>. Con <a href="y">Pedro Pascal</a>, <a href="z">Olivia Wilde</a> Uscita 3 dicembre
<script>var a="12:00";</script> OGGI AL CINEMA tel: 320 Palazzo Vecchio 16:00 21.00 In provincia di Ravenna anche a: Faenza 18:30
<div class="schedine-titolo"> <a href="https://www.mymovies.it/film/2026/altro/" title="Senza orari">ALTRO</a> </div> niente oggi
</body></html>"""
D = []
f = C.leggi_mymovies_sala(PAGINA)
if len(f) != 1:
    D.append(f"attesi 1 film con orari, trovati {len(f)}")
else:
    f = f[0]
    for k, v in {"titolo": "Behemoth! Una vita. Da ricomporre.", "orari": ["16:00", "21:00"], "regia": "Tony Gilroy",
                 "interpreti": "Pedro Pascal e Olivia Wilde", "genere": "Drammatico", "durata": 124, "anno": 2026}.items():
        if f.get(k) != v:
            D.append(f"{k}: atteso {v!r}, trovato {f.get(k)!r}")
if C.leggi_mymovies_sala("<h1>X</h1> Non sono presenti film in programmazione.") != []:
    D.append("una sala senza film deve dare un elenco vuoto")
try:
    C.leggi_mymovies_sala("<html>pagina cambiata</html>")
    D.append("una pagina senza titolo deve dare errore (struttura cambiata), non un elenco vuoto")
except ValueError:
    pass
if D:
    print("prova_cinema_mymovies: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_cinema_mymovies: riuscita")
