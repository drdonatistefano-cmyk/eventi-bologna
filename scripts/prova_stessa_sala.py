"""Prova (29/12/2026): una data in più non prende il luogo della scheda da cui è copiata. In guida c'erano Max Pezzali «al Forum di
Assago» col biglietto per l'Unipol Dome di Milano e Shen Yun «al Teatro dell'Opera» col biglietto per la Conciliazione."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ticketone_ponte as TP
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = []
SI = [("Teatro dell'Opera di Roma", "Teatro dellOpera di Roma"), ("Stadio Renato Dall'Ara", "Stadio DallAra"), ("Teatro Comunale Claudio Abbado", "Teatro Comunale"), ("Unipol Dome", "Unipol Dome - Milano Santa Giulia"),
      ("Centro Servizi Culturali Santa Chiara", "Teatro Auditorium Santa Chiara"), ("Auditorium della Conciliazione", "Auditorium Conciliazione"), ("Teatro dell'Unione", "Teatro dellUnione")]
NO = [("Unipol Forum", "Unipol Dome - Milano Santa Giulia"), ("Teatro dell'Opera di Roma", "Auditorium Conciliazione"), ("CMP Arena", "Teatro Astra"), ("Teatro Manzoni", "Teatro Galleria"), ("Teatro Alfieri", "Teatro del Giglio"), ("", "Teatro Astra")]
D += [f"sono la stessa sala: {a} / {b}" for a, b in SI if not TP.stessa_sala(a, b)] + [f"non sono la stessa sala: {a} / {b}" for a, b in NO if TP.stessa_sala(a, b)]
G = [{"products": [{"url": {"domain": "https://www.ticketone.it", "path": "/event/max-pezzali-unipol-dome-21343718/"}, "typeAttributes": {"liveEntertainment": {"location": {"name": "Unipol Dome - Milano Santa Giulia"}}}}]}]
sale = TP.sale_vere(G); b = "https://www.ticketone.it/event/max-pezzali-unipol-dome-21343718/"
if not TP.posto_sbagliato({"luogo": "Unipol Forum", "biglietti": b}, sale): D.append("il Forum col biglietto del Dome passa")
if TP.posto_sbagliato({"luogo": "Unipol Dome", "biglietti": b}, sale) or TP.posto_sbagliato({"luogo": "X", "biglietti": "https://altro.it/"}, sale): D.append("una scheda giusta viene fermata")
s = open(os.path.join(R, "scripts", "cartelloni.py"), encoding="utf-8").read()
if "E1 = [e for e in E if any(TP.stessa_sala(" not in s or "min(E, key=" not in s.split("E = E1")[-1]: D.append("cartelloni.py copia ancora la scheda senza guardare la sala")
if "if posto_sbagliato(p, sale)" not in open(os.path.join(R, "scripts", "ticketone_ponte.py"), encoding="utf-8").read(): D.append("le schede pronte entrano senza il controllo del posto")
# i dati di oggi: i casi trovati non devono tornare
for c, luogo, slug in (("milano", "Unipol Forum", "unipol-dome"), ("roma", "Teatro dell'Opera di Roma", "conciliazione"), ("milano", "Teatro Manzoni", "teatro-galleria"), ("vicenza", "CMP Arena", "teatro-astra")):
    t = open(os.path.join(R, c, "eventi.js"), encoding="utf-8").read()
    for e in json.loads(t[t.index("{"):t.rindex("}") + 1])["eventi"]:
        if e["luogo"] == luogo and slug in (e.get("biglietti") or ""): D.append(f"{c}: {e['id']} {e['data']} {e['artista']}: {luogo} col biglietto per {slug}")
for d in D: print("DIFETTO:", d)
print(f"prova_stessa_sala: {'riuscita' if not D else str(len(D)) + ' difetti'}"); sys.exit(1 if D else 0)
