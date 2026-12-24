"""Prova (7/12/2026) di scripts/unisci_auto.py, la raccolta della lettura automatica fatta in parallelo: i file di ogni città
vanno al loro posto, le memorie in comune si uniscono senza perdere voci, le città fallite si segnalano."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unisci_auto as U
D = []
t = tempfile.mkdtemp(); rad = os.path.join(t, "repo"); arr = os.path.join(t, "arrivi"); out = os.path.join(t, "out")
for p in (rad + "/dati", rad + "/piacenza", arr + "/citta-pc/piacenza", arr + "/citta-pc/dati", arr + "/citta-bo/dati", out): os.makedirs(p, exist_ok=True)
json.dump({"vecchio": "Rock"}, open(rad + "/dati/generi_artisti.json", "w"))
open(arr + "/citta-pc/piacenza/eventi.js", "w").write("window.EVENTI_DATA={};")
json.dump({"A": "Jazz"}, open(arr + "/citta-pc/dati/generi_artisti.json", "w"))
json.dump({"B": "Pop"}, open(arr + "/citta-bo/dati/generi_artisti.json", "w"))
open(arr + "/citta-pc/esito_pc.txt", "w").write("success\n"); open(arr + "/citta-bo/esito_bo.txt", "w").write("failure\n")
sal, fal = U.unisci(arr, rad, out)
if not os.path.exists(rad + "/piacenza/eventi.js"): D.append("eventi di Piacenza non copiati")
g = json.load(open(rad + "/dati/generi_artisti.json"))
if g != {"vecchio": "Rock", "A": "Jazz", "B": "Pop"}: D.append(f"memorie unite male: {g}")
if fal != ["bo"]: D.append(f"città fallite: {fal}")
if "piacenza/eventi.js" not in open(out + "/file_da_salvare.txt").read(): D.append("elenco dei file da salvare")
# 24/12/2026: un luogo che l'agenda regionale scrive senza comune resta in una provincia sola (quella «di casa»)
e = lambda art, luogo, citta, fonte, data="2027-02-26": {"id": "e1", "data": data, "artista": art, "luogo": luogo, "citta": citta, "fonte": fonte}
TB, TO = "https://iltaccodibacco.it/veneto/eventi/1.html", "https://www.ticketone.it/artist/x/"
prov = {"tv": [e("Paolo Rossi", "Teatro Corso", "Treviso", TB), e("Wasabi", "Teatro Corso", "Treviso", TB.replace("1", "2"), "2027-01-29"), e("Altro", "Teatro Comunale", "Treviso", TB.replace("1", "3"))],
        "ve": [e("Paolo Rossi", "Teatro Corso", "Venezia", TB), e("Anna Oxa", "Teatro Corso", "Venezia", TO, "2027-01-16")],
        "co": [e("Via Gluck", "Teatro Fumagalli Cantu'", "Como", TB.replace("1", "9"))], "mi": [e("Via Gluck", "Teatro Fumagalli Cantu'", "Milano", TB.replace("1", "9"))],
        "pi": [e("Gori", "Anfiteatro aperto", "Pontedera", "https://t.it/gori")], "fi": [e("Gori", "Teatro della Pergola", "Firenze", "https://t.it/gori")],
        "lc": [e("Pari", "Teatro Nuovo", "Lecco", TB.replace("1", "7"))], "so": [e("Pari", "Teatro Nuovo", "Sondrio", TB.replace("1", "7"))]}
com = {"tv": ["Treviso", "Conegliano"], "ve": ["Venezia", "Chioggia"], "co": ["Como", "Cantù"], "mi": ["Milano"], "pi": ["Pisa", "Pontedera"], "fi": ["Firenze"], "lc": ["Lecco"], "so": ["Sondrio"]}
casa, togli, pari = U.luoghi_di_casa(prov, com)
if casa != {"teatro corso": "ve", "teatro fumagalli cantu": "co"}: D.append(f"case dei luoghi: {casa}")
if sorted(x["artista"] for x in togli.get("tv", [])) != ["Paolo Rossi", "Wasabi"]: D.append(f"Treviso deve perdere tutti gli spettacoli del Tacco al Teatro Corso: {togli.get('tv')}")
if [x["artista"] for x in togli.get("mi", [])] != ["Via Gluck"] or "ve" in togli or "co" in togli or "pi" in togli or "fi" in togli: D.append(f"tolti sbagliati: {togli}")
if pari != ["teatro nuovo"] or "lc" in togli or "so" in togli: D.append(f"in parità non si tocca niente: {pari} {togli}")
import locali_sito as LS
fm = os.path.join(t, "casa.json"); json.dump({"luoghi": casa}, open(fm, "w"))
if LS.casa_del_luogo("Teatro Córso", fm) != "ve" or LS.casa_del_luogo("Teatro Fumagalli Cantu'", fm) != "co" or LS.casa_del_luogo("Teatro Sconosciuto", fm) != "": D.append("memoria dei luoghi di casa letta male")
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "locali_sito.py"), encoding="utf-8").read()
if 'casa_del_luogo(luogo) not in ("", c["citta"])' not in src: D.append("chi legge non usa la memoria dei luoghi di casa")
# la memoria dei luoghi di casa va nell'elenco dei file da salvare anche quando non cambia (il salvataggio rifà l'unione due volte)
os.makedirs(rad + "/treviso", exist_ok=True); os.makedirs(rad + "/venezia", exist_ok=True)
open(rad + "/treviso/eventi.js", "w").write("window.EVENTI=" + json.dumps(prov["tv"]) + ";\n"); open(rad + "/venezia/eventi.js", "w").write("window.EVENTI=" + json.dumps(prov["ve"]) + ";\n")
uno = U.una_casa_sola(rad); due = U.una_casa_sola(rad)
if "dati/luoghi_di_casa.json" not in uno or "treviso/eventi.js" not in uno: D.append(f"primo passaggio: {uno}")
if due != ["dati/luoghi_di_casa.json"]: D.append(f"secondo passaggio (niente più da togliere, memoria comunque da salvare): {due}")
if json.load(open(rad + "/dati/luoghi_di_casa.json"))["luoghi"] != {"teatro corso": "ve"}: D.append("memoria scritta male")
if [x["artista"] for x in U.leggi_js(rad + "/treviso/eventi.js")[1]] != ["Altro"]: D.append("Treviso doveva tenere solo lo spettacolo del suo teatro")
# chi legge: un'agenda che non scrive il comune non mette più il luogo nella provincia sbagliata, e in quella giusta sì
import datetime
fra = (datetime.date.today() + datetime.timedelta(days=20)).isoformat()
voce = {"nome": "Il Tacco di Bacco – spettacoli", "url": "https://iltaccodibacco.it/treviso/spettacoli/", "metodo": "jsonld", "luogo_da_evento": True, "titolo_dopo_barra": True, "genere": "Teatro"}
grezzi = [{"titolo": "Paolo Rossi", "data": fra, "fino": fra, "ora": "21:15", "fonte": TB, "biglietti": "", "descrizione": "", "stato": "", "sede": "Teatro Corso"},
          {"titolo": "Altro spettacolo", "data": fra, "fino": fra, "ora": "21:00", "fonte": TB.replace("1", "5"), "biglietti": "", "descrizione": "", "stato": "", "sede": "Teatro Comunale Mario Del Monaco"}]
vero, memoria = LS.METODI["jsonld"], dict(LS._CASA)
LS.METODI["jsonld"] = lambda c: [dict(x) for x in grezzi]; LS._CASA.clear(); LS._CASA.update({"": "", "teatro corso": "ve"})
try:
    a_tv = [x["titolo"] for x in LS.leggi(dict(voce, citta="tv"))[0]]; a_ve = [x["titolo"] for x in LS.leggi(dict(voce, citta="ve"))[0]]
finally:
    LS.METODI["jsonld"] = vero; LS._CASA.clear(); LS._CASA.update(memoria)
if a_tv != ["Altro spettacolo"]: D.append(f"a Treviso il Teatro Corso (di Mestre) non deve entrare: {a_tv}")
if "Paolo Rossi" not in a_ve: D.append(f"a Venezia il Teatro Corso deve restare: {a_ve}")
for x in D: print("FALLITA", x)
print("prova_unisci_auto:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
