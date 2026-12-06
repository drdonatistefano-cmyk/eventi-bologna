"""Prova (6/12/2026): il lettore di visitromagna.it (scripts/visitromagna.py), senza rete, su una scheda ridotta con la
struttura vera, e la cache: una scheda finita non si rilegge, una letta da meno di 7 giorni nemmeno, una nuova sì.
Caso vero: «In ponta d'pì» a Bagnacavallo, mancata il 6/12 perché nessuna fonte copriva la Bassa Romagna."""
import json, os, sys, tempfile
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "scripts"))
import visitromagna as V  # noqa: E402
SCHEDA = """<div><h1>In ponta d&#039;pì</h1> <h2>Mostra fotografica della scuola Guido Guidi</h2></div>
<li><div class="info"> <div class="title"> Luogo </div> <div class="value text-break"> Museo Civico delle Cappuccine </div></div></li>
<li><div class="info"> <div class="title"> Eventi </div> <div class="value text-break"> Mostre ed Arte </div></div></li>
<li><div class="info"> <div class="title"> Data </div> <div class="value text-break"> 24 set 2026 - 9 gen 2027 </div></div></li>
<li><div class="info"> <div class="title"> Costo </div> <div class="value text-break"> Gratuito </div></div></li>
<div id="descrizione" class="content-box"><p><strong>Dal 24 settembre 2026 al 10 gennaio 2027</strong> il museo di
<a href="https://emiliaromagnaturismo.it/it/localita/bagnacavallo">Bagnacavallo</a> ospita la mostra.</p></div>
<div id="more-info"><span itemprop="url"><a href="https://www.bassaromagnamia.it/events/x/"> official</a></span>
<script> dates: ["2026-09-24","2026-09-25","2027-01-09"], </script></div>"""
D = []
U = "https://www.visitromagna.it/eventi/40017/bagnacavallo-mostra-museo-civico-cappuccine"
s = V.scheda(SCHEDA, U)
for k, v in {"titolo": "In ponta d'pì", "sottotitolo": "Mostra fotografica della scuola Guido Guidi", "luogo": "Museo Civico delle Cappuccine",
             "categoria": "Mostre ed Arte", "costo": "Gratuito", "inizio": "2026-09-24", "fine": "2027-01-10", "localita": "bagnacavallo",
             "sito": "https://www.bassaromagnamia.it/events/x/"}.items():
    if s.get(k) != v:
        D.append(f"{k}: atteso {v!r}, trovato {s.get(k)!r}")
try:
    V.scheda("<html>cambiata</html>", U); D.append("una pagina senza h1 deve dare errore")
except ValueError:
    pass
# cache
tmp = tempfile.mkdtemp(); cf = os.path.join(tmp, "c.json")
FINITA, VECCHIA, NUOVA = U.replace("40017", "1"), U.replace("40017", "2"), U
json.dump({FINITA: {"fine": "2026-01-01", "letto": "2026-01-01"}, VECCHIA: dict(s, url=VECCHIA, letto="2026-12-03")}, open(cf, "w"))
chieste = []
def get(u):
    chieste.append(u)
    if u == V.SITEMAP:
        return "".join(f"<loc>{x}</loc>" for x in (FINITA, VECCHIA, NUOVA))
    return SCHEDA
V.MAX_NUOVE = 10
voci, nuove = V.leggi(get, cf, oggi="2026-12-06", pausa=0)
if chieste != [V.SITEMAP, NUOVA]:
    D.append(f"pagine lette sbagliate: {chieste}")
if sorted(v["url"] for v in voci) != sorted([VECCHIA, NUOVA]):
    D.append(f"schede vive sbagliate: {[v['url'] for v in voci]}")
if FINITA in json.load(open(cf)):
    D.append("la scheda finita deve uscire dalla cache")
if D:
    print("prova_visitromagna: FALLITA"); [print("  -", d) for d in D]; sys.exit(1)
print("prova_visitromagna: riuscita")
