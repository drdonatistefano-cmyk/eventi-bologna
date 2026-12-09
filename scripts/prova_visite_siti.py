import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_siti as VS

c = {"nome": "Bologna Welcome", "url": "https://www.bolognawelcome.com/it/eventi/visite-guidate", "comune": "Bologna"}
ev = [{"titolo": "Discover Bologna - Visita guidata del centro storico", "data": "2026-12-12", "ora": "11:00", "fonte": "https://x/1", "luogo": None, "comune": None},
      {"titolo": "Concerto di Natale", "data": "2026-12-12", "fonte": "https://x/2"},
      {"titolo": "Le torri", "descrizione": "Una visita guidata fra le torri medievali.", "data": "2026-12-13", "fonte": "https://x/3", "luogo": "Torre Asinelli", "comune": "Bologna"}]
v = VS.schede(c, ev, "Bologna")
ok = [x["artista"] for x in v] == ["Discover Bologna - Visita guidata del centro storico", "Le torri"] and v[0]["luogo"] == "Bologna Welcome" \
     and v[1]["luogo"] == "Torre Asinelli" and v[0]["_f"] == "Bologna Welcome" and v[0]["biglietti"] == "https://x/1"
ev3 = [{"titolo": "Irama in concerto: A chi ci sarà sempre Palasport 2026", "descrizione": "Alla scoperta del tour.", "data": "2026-12-08", "fonte": "f"},
       {"titolo": "Imagine", "descrizione": "Una visita guidata alla galleria.", "data": "2026-12-08", "fino": "2027-11-13", "fonte": "f"},
       {"titolo": "Visite guidate al Teatro Massimo", "data": "2026-12-08", "fino": "2026-12-31", "fonte": "f", "luogo": "Teatro&amp;#x20;Massimo"},
       {"titolo": "La Buca", "descrizione": "Un percorso denso di sorprese.", "data": "2026-12-09", "fonte": "f"}]
v3 = VS.schede(c, ev3, "Palermo")
ok = ok and [x["artista"] for x in v3] == ["Visite guidate al Teatro Massimo"] and v3[0]["luogo"] == "Teatro Massimo"
v2 = VS.schede(dict(c, solo_visite=False, luogo="Centro storico"), ev, "Bologna")
ok = ok and len(v2) == 3 and v2[1]["luogo"] == "Centro storico"
m = {"pagine": [{"citta": "bo", "url": "https://www.bolognawelcome.com/it/eventi/visite-guidate/"}]}
conf = {"_nota": "x", "bo": [dict(c, url=["https://www.bolognawelcome.com/it/eventi/visite-guidate", "https://altro.it/visite"])]}
ok = ok and VS.in_mappa(conf, m) == 1 and m["pagine"][-1]["copre"] == ["visite"] and m["pagine"][-1]["sorveglia"] is True
import datetime
e = VS.espandi({"url": "https://t.it/d?a={fine:%m/%d/%Y}&b={inizio:%m/%d/%Y}&page={p}", "finestre": [8, 4]}, datetime.date(2026, 12, 30))
ok = ok and e["url"] == ["https://t.it/d?a=01/02/2027&b=12/30/2026&page={p}", "https://t.it/d?a=01/06/2027&b=01/03/2027&page={p}"]
e = VS.espandi({"url": "https://n.it/eventi-napoli-oggi-{giorno_it}", "giorni": 2}, datetime.date(2026, 12, 31))
ok = ok and e["url"] == ["https://n.it/eventi-napoli-oggi-31-dicembre-2026", "https://n.it/eventi-napoli-oggi-1-gennaio-2027"]
ok = ok and VS.espandi({"url": "https://a.it/x?page={p0}", "pagine0": 2})["url"] == ["https://a.it/x?page=0", "https://a.it/x?page=1"]
ok = ok and VS.espandi({"url": "https://a.it/x"})["url"] == "https://a.it/x"
# 8/12/2026 21:23: fonti di più città lette insieme, ma sullo stesso sito una richiesta ogni 1,5 s anche fra più fili
import threading, time
import locali_sito as LS
_vero = LS.urllib.request.urlopen
LS.urllib.request.urlopen = lambda *x, **k: (_ for _ in ()).throw(OSError("niente rete nella prova"))
t0 = time.time(); fili = [threading.Thread(target=LS.get, args=("https://stesso.example/p%d" % i,)) for i in range(3)]
[f.start() for f in fili]; [f.join() for f in fili]
ok = ok and time.time() - t0 >= 2.9
t0 = time.time(); fili = [threading.Thread(target=LS.get, args=("https://sito%d.example/" % i,)) for i in range(3)]
[f.start() for f in fili]; [f.join() for f in fili]
ok = ok and time.time() - t0 < 1.0
LS.urllib.request.urlopen = _vero
# le fonti lette insieme tornano alla città giusta
import json as _j, tempfile
_lt, _sc, _fo, _si = LS.leggi_tutti, VS.schede, VS.FONTI, VS.SITI
visto = {}
LS.leggi_tutti = lambda conf, lavori=8: [([{"titolo": "Visita guidata " + c["citta"], "data": "2099-01-01", "fonte": "f"}], "ok", 0) for c in conf]
with tempfile.TemporaryDirectory() as td:
    VS.FONTI = td + "/f.json"; VS.SITI = td + "/s_{}.json"
    _j.dump({"bo": [{"nome": "A", "url": "https://a.it"}], "rm": [{"nome": "B", "url": "https://b.it"}, {"nome": "C", "url": "https://c.it"}]}, open(VS.FONTI, "w"))
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): VS.main(["--citta", "bo", "--citta", "rm", "--prova"])
    ok = ok and "bo: A: 1 visite" in buf.getvalue() and "rm: B: 1 visite (ok, 0s) · C: 1 visite" in buf.getvalue() and "Visita guidata rm" in buf.getvalue()
LS.leggi_tutti, VS.FONTI, VS.SITI = _lt, _fo, _si
print("prova_visite_siti: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
