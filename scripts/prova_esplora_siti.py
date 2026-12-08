"""Prova (7/12/2026) di scripts/esplora_siti.py senza rete: conta gli eventi JSON-LD, tiene solo i link dello stesso sito
(anche con e senza www), riconosce le pagine del programma e legge il file dati/esplora.txt (sigla|nome|comune|url)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esplora_siti as E
D = []
h = ('<script type="application/ld+json">[{"@type":"TheaterEvent","name":"A"},{"@type":"Event","name":"B"},{"@type":"Place"}]</script>'
     '<a href="/stagione-2026/">Stagione</a><a href="https://www.esempio.it/eventi/concerto-x/">X</a><a href="https://altro.it/eventi/">fuori</a>')
if E.evento_jsonld(h) != 2: D.append(f"JSON-LD: contati {E.evento_jsonld(h)} eventi invece di 2")
l = E.collegamenti("https://esempio.it/", h)
if [u for u, _ in l] != ["https://esempio.it/stagione-2026/", "https://www.esempio.it/eventi/concerto-x/"]: D.append(f"collegamenti: {l}")
if not all(re.search(E.PAROLE, (u + t).lower()) for u, t in l): D.append("pagine del programma non riconosciute")
m = E.moduli('<form><select name="tipo"><option value="">Tutte</option><option value="visita-guidata">Visita</option></select>'
             '<input name="data_inizio"><input name="_token"></form><script>fetch("/api/eventi?citta=vr")</script>')
if m != ["select tipo: visita-guidata", "input data_inizio", "api: /api/eventi?citta=vr"]: D.append(f"moduli: {m}")
if E.campione("aaa<b>bbb</b>ccc", "<b>", 9) != "aaa<b>bbb</b": D.append(f"campione: {E.campione('aaa<b>bbb</b>ccc', '<b>', 9)}")
f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "esplora.txt")
if os.path.exists(f):
    for r in open(f, encoding="utf-8"):
        if r.strip() and not r.startswith("#") and (len(r.split("|")) != 4 or not r.split("|")[3].strip().startswith("http")):
            D.append(f"esplora.txt: riga non valida {r.strip()[:60]}"); break
for x in D: print("FALLITA", x)
print("prova_esplora_siti:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
