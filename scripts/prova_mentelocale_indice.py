"""Prova (17/12/2026): indice delle schede di Mentelocale (scripts/mentelocale_indice.py) e suo uso negli spettacoli e negli
incontri. Stefano 09:50: «fai la stessa cosa con le 10 ottiche per spettacoli ed incontri». Senza rete."""
import datetime, os, sys
import yaml

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import mentelocale_indice as MI

F = []
def prova(nome, ok):
    print(("ok    " if ok else "MALE  ") + nome)
    if not ok: F.append(nome)

ROBOTS = ("User-Agent: *\nAllow: /\nSitemap: https://www.mentelocale.it/sitemap/0.xml\n"
          "Sitemap: https://www.mentelocale.it/sitemap/1.xml\nSitemap: https://www.mentelocale.it/sitemap/2.xml\n"
          "Sitemap: https://www.mentelocale.it/sitemap-news.xml\n")
def url(prov, n, slug, quando):
    return f"<url> <loc>https://www.mentelocale.it/{prov}/{n}-{slug}.htm</loc> <lastmod>{quando}T10:00:00.000Z</lastmod> </url>"
M2 = ("<urlset>" + url("campobasso", 135848, "tim-burton-music-experience", "2026-11-10")
      + url("campobasso", 120676, "dire-straits-over-gold", "2025-12-01")          # vecchia: fuori
      + url("nuoro", 143097, "diva-scala", "2026-10-20")
      + url("nuoro", 143200, "presentazione-del-libro-di-marco-rossi", "2026-12-01")
      + url("magazine", 143300, "dieci-cose-da-fare", "2026-12-01") + "</urlset>")
PAG = {"https://www.mentelocale.it/robots.txt": ROBOTS, "https://www.mentelocale.it/sitemap/2.xml": M2,
       "https://www.mentelocale.it/sitemap/1.xml": "<urlset></urlset>"}
OGGI = datetime.date(2026, 12, 17)

prova("mappe: dalle numerate più nuove, senza la 0 e le notizie", MI.mappe(ROBOTS) == [
    "https://www.mentelocale.it/sitemap/2.xml", "https://www.mentelocale.it/sitemap/1.xml"])
r = MI.leggi(OGGI, prendi=lambda u: PAG.get(u, ""))
prova("indice: province lette", set(r["province"]) == {"campobasso", "nuoro"})
prova("indice: le schede vecchie restano fuori", r["province"]["campobasso"] == ["https://www.mentelocale.it/campobasso/135848-tim-burton-music-experience.htm"])
prova("indice: niente magazine", "magazine" not in r["province"])
prova("indice: dalla più nuova", r["province"]["nuoro"][0].endswith("143200-presentazione-del-libro-di-marco-rossi.htm"))
prova("incontri: solo le schede col nome da incontro", MI.di_provincia(r, "nuoro", solo_incontri=True) == [
    "https://www.mentelocale.it/nuoro/143200-presentazione-del-libro-di-marco-rossi.htm"])
prova("spettacoli: tutte le schede", len(MI.di_provincia(r, "nuoro")) == 2)
prova("provincia assente: lista vuota", MI.di_provincia(r, "aosta") == [] and MI.di_provincia({}, "nuoro") == [])
r2 = MI.leggi(OGGI, prendi=lambda u: "User-agent: *\nDisallow: /\n" if u.endswith("robots.txt") else M2)
prova("robots.txt che vieta: niente indice", r2["province"] == {} and r2.get("errore"))

s = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
prova("spettacoli: siti_locali usa le schede di Mentelocale", "mentelocale_schede(LS.config(CITTA, tutte=True))" in s)
prova("spettacoli: agenda mista (si scarta ciò che non è spettacolo)", '"Mentelocale – schede degli ultimi mesi", "metodo": "jsonld", "url": pagine, "misto": True' in s)
i = open(os.path.join(R, "scripts", "incontri_auto.py"), encoding="utf-8").read()
prova("incontri: leggono le schede da incontro", "solo_incontri=True" in i and '"Mentelocale – incontri"' in i)
ag = i[i.index("def agende():"):i.index("def citynews():")]
prova("incontri: anche senza il Tacco di Bacco", "if not base: return out" not in ag)
y = yaml.safe_load(open(os.path.join(R, ".github", "workflows", "eventi_auto.yml"), encoding="utf-8"))
passi = " ".join(str(p.get("run", "")) for p in y["jobs"]["aperture"]["steps"])
prova("giro degli spettacoli: indice nel passo «aperture»", "mentelocale_indice.py" in passi)
prova("giro degli spettacoli: l'indice va alle province", "mentelocale_indice.json" in str(y["jobs"]["aperture"]["steps"]))
y = yaml.safe_load(open(os.path.join(R, ".github", "workflows", "incontri.yml"), encoding="utf-8"))
prova("giro degli incontri: indice prima delle province", (lambda p: next(i for i, x in enumerate(p) if "mentelocale_indice.py" in x) < next(i for i, x in enumerate(p) if "incontri_auto.py" in x))([str(x.get("run", "")) for x in y["jobs"]["incontri"]["steps"]]))

import json, re
LOC = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
sbagliate = sorted({f"{k}:{m.group(1)}" for k, v in LOC.items() for c in v if str(c.get("nome", "")).startswith("Mentelocale")
                    for m in [re.search(r"mentelocale\.it/([a-z0-9-]+)/", str(c.get("url")))] if m and m.group(1) not in MI.PROVINCE_ML})
prova("fonti Mentelocale: nome di provincia giusto (" + (", ".join(sbagliate) or "tutte") + ")", not sbagliate)
prova("Crotone: niente Mentelocale (non c'è)", not any(str(c.get("nome", "")).startswith("Mentelocale") for c in LOC.get("kr", [])))

if F: print(f"{len(F)} prove fallite"); sys.exit(1)
print("prova_mentelocale_indice: riuscita")
