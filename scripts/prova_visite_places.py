import datetime, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visite_places as VP

d = tempfile.mkdtemp()
def pagina(slug, nome, citta, sito, ingresso):
    os.makedirs(os.path.join(d, "luogo", slug))
    open(os.path.join(d, "luogo", slug, "index.html"), "w").write(
        '<script type="application/ld+json">{"@type":"TouristAttraction","name":"%s","address":{"addressLocality":"%s"},"sameAs":"%s"}</script>'
        '<a href="https://achplaces.com/x">x</a><p>Ingresso %s Tempo consigliato 1 h</p>' % (nome, citta, sito, ingresso))
pagina("bologna-bo--torre", "Torre", "Bologna", "https://torre.it/", "Solo con visita guidata €5")
pagina("bologna-bo--chiesa", "Chiesa", "Bologna", "https://chiesa.it/", "Gratuito")
pagina("padova-pd--altro", "Altro", "Padova", "https://altro.it/", "")
L = VP.luoghi_places(d, {"bo"})
ok = [l["nome"] for l in L] == ["Chiesa", "Torre"] and L[1]["siti"] == ["https://torre.it/"] and "visita guidata" in L[1]["ingresso"]
finto = {"https://torre.it/": ("nessuna", "", 0), "https://chiesa.it/": ("calendario", "https://chiesa.it/visite", 5)}
r = {l["nome"]: VP.esito_luogo(l, datetime.date(2026, 12, 8), lambda s, o: finto[s]) for l in L}
ok = ok and r["Torre"]["esito"] == "su prenotazione" and r["Chiesa"]["esito"] == "calendario" and r["Chiesa"]["pagina"].endswith("/visite")
ok = ok and VP.CL.date_future("Visite guidate: 12 dicembre, 19 dicembre 2026", datetime.date(2026, 12, 8)) == 2
pf = os.path.join(d, "vf.json")
n = VP.in_lettura("bo", list(r.values()), pf) + VP.in_lettura("bo", list(r.values()), pf)
import json as _j
c = _j.load(open(pf))["bo"]
ok = ok and n == 1 and len(c) == 1 and c[0]["luogo"] == "Chiesa" and c[0]["url"].endswith("/visite") and c[0]["max"] == 12
r2 = [dict(r["Chiesa"], nome="A", pagina="https://portale.it/natale"), dict(r["Chiesa"], nome="B", pagina="https://portale.it/natale")]
pf2 = os.path.join(d, "vf2.json"); VP.in_lettura("fi", r2, pf2)
c2 = _j.load(open(pf2))["fi"]
ok = ok and len(c2) == 1 and c2[0].get("luogo_da_evento") and "luogo" not in c2[0]
shutil.rmtree(d)
print("prova_visite_places: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
