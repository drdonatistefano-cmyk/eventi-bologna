"""Prova di regole_auto.anno_vecchio (28/12/2026): le stagioni finite non tornano, quelle in corso e i codici restano."""
import glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "scripts"))
import regole_auto as RA
def e(d, p, t="Titolo", x=""): return {"data": d, "fonte": "https://sito.example" + p, "artista": t, "descrizione": x}
SI = [e("2027-04-21", "/stagione/2016-2017/prosa.html"), e("2027-07-22", "/stagione/2015-2016.html"), e("2027-05-13", "/stagione/stagione-2020-21/"), e("2027-06-25", "/eventi/estate-2022-98"),
      e("2027-03-06", "/spettacoli/stagione-2025-2026/tour/"), e("2027-03-28", "/eventi/sabato-28-marzo-visite/")]
NO = [e("2027-04-21", "/stagione/2026-2027/prosa.html"), e("2027-11-08", "/it/stagione/2026-2027/concerti/jaroussky.html"), e("2027-01-28", "/spettacoli/2013-r-osa"), e("2027-02-08", "/spettacolo/2025-2026-ditegli-sempre-di-si/"),
      e("2026-12-20", "/it/eventi/natale-a-peschiera-2025-733304", "Natale a Peschiera 2026"), e("2027-01-08", "/evento/journey-through-2000s-techno"), e("2027-01-16", "/event/6b2011a2c797"), e("2027-01-09", "/eventi/sabato-9-gennaio-festa/"),
      e("2027-02-03", "/eventi/concerto-2026/"), e("2027-01-05", "")]
for x in SI: assert RA.anno_vecchio(x), x
for x in NO: assert not RA.anno_vecchio(x), x
assert RA.tipo_scheda({"artista": "Language switcher", "fonte": "https://a.it/x"}) == "altro"
v = []
for f in [os.path.join(R, "eventi.js")] + glob.glob(os.path.join(R, "*", "eventi.js")):
    if os.sep + "italia" + os.sep in f: continue
    t = open(f, encoding="utf-8").read(); v += [f"{os.path.relpath(f, R)} {x['id']} {x['data']} {x['artista'][:40]}" for x in json.JSONDecoder().raw_decode(t[t.index("{"):])[0]["eventi"] if RA.anno_vecchio(x)]
assert not v, f"{len(v)} schede con l'anno sbagliato: {v[:5]}"
print("prova_anno_vecchio: riuscita")
