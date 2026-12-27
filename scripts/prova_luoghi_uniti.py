#!/usr/bin/env python3
"""27/12/2026: lo stesso teatro scritto in due o tre modi diventa un luogo solo (dati/luoghi_uniti.json, aggiorna.luogo_unico), i
luoghi davvero diversi restano separati, il nome vecchio resta leggibile dal link e dalla ricerca."""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.dirname(QUI)
sys.path.insert(0, QUI); os.chdir(RAD); sys.argv = ["aggiorna.py"]
import aggiorna as A, citta_cfg as C
male = []
def prova(cosa, ok):
    print(("ok   " if ok else "NO   ") + cosa)
    if not ok: male.append(cosa)

T = {"Reggio": {"Teatro Cilea": "Teatro Francesco Cilea"}, "La Spezia": {"Teatro degli Impavidi": "Teatro degli Impavidi|Sarzana"}}
e = {"luogo": "Teatro Cilea", "citta": "Reggio", "descrizione": "In scena al Teatro Cilea."}; A.luogo_unico(e, T)
prova("nome unico, anche nella descrizione", (e["luogo"], e["descrizione"], e["luogo_anche"]) == ("Teatro Francesco Cilea", "In scena al Teatro Francesco Cilea.", "Teatro Cilea"))
prima = dict(e); A.luogo_unico(e, T); prova("rifatto due volte non cambia niente", e == prima)
e = {"luogo": "Teatro degli Impavidi", "citta": "La Spezia", "descrizione": ""}; A.luogo_unico(e, T)
prova("corregge anche il comune", (e["luogo"], e["citta"]) == ("Teatro degli Impavidi", "Sarzana"))
e = {"luogo": "Teatro Cilea", "citta": "Messina", "descrizione": ""}; A.luogo_unico(e, T)
prova("in un altro comune non si tocca", e["luogo"] == "Teatro Cilea" and "luogo_anche" not in e)
# lo stesso spettacolo dato da due fonti, una col titolo e una col protagonista
def ev(t, d="", ora="21:00", chi=""): return {"artista": t, "descrizione": d, "ora": ora, "chi": chi, "data": "2098-02-10", "fino": "2098-02-10", "luogo": "Teatro Esempio", "citta": "Latina"}
a, b = ev("Bancàl", ora="n.d."), ev("Virginia Raffaele", "Bancàl con Virginia Raffaele al Teatro Esempio.")
prova("titolo e protagonista: una scheda sola", A.stesso_spettacolo(a, b) and A.titolo_unito(a, b) == "Virginia Raffaele - Bancàl")
prova("due concerti diversi alla stessa ora restano due", not A.stesso_spettacolo(ev("Eugenio Bennato", "Concerto al Teatro Esempio."), ev("Kay McCarthy", "Concerto al Teatro Esempio.")))
prova("stesso titolo in due orari (replica) resta due", not A.stesso_spettacolo(ev("Frozen Musical", ora="16:00"), ev("Frozen Musical", ora="21:00")))
prova("il pacchetto premium non dà il titolo", A.titolo_unito(ev("Marracash - Premium Packages"), ev("Marracash - Palasport")) == "Marracash - Palasport")
U = A.LUOGHI_UNITI
prova("tabella letta", len(U) > 100)
catene = [f"{c}: {k}" for c, t in U.items() for k, v in t.items() if v.partition("|")[0] in U.get(v.partition("|")[2] or c, {})]
prova(f"nessun nome porta a un altro nome da cambiare {catene[:3]}", not catene)
DIVERSI = [("Venezia", "Sale Apollinee Del Teatro La Fenice"), ("Milano", "Q Club Milano"), ("Lecce", "Nuovo Caffè Paisiello"), ("Messina", "Foyer Teatro Vittorio Emanuele"), ("Viterbo", "Thierra Theatro"), ("Terni", "Auditorium Gazzoli")]
prova("sale davvero diverse restano separate", not [x for x in DIVERSI if x[1] in U.get(x[0], {})])
vecchi = []
for s in C.TUTTE:
    try: t = open(C.file_di(s, "eventi.js"), encoding="utf-8").read()
    except OSError: continue   # muto: nella copia leggera la provincia può mancare
    vecchi += [f"{s} {x['id']} {x['luogo']}" for x in json.JSONDecoder().raw_decode(t[t.index("{"):])[0]["eventi"] if x.get("sezione") != "v" and x.get("luogo") in U.get(x.get("citta"), {})]
prova(f"nessuna scheda col nome vecchio {vecchi[:4]}", not vecchi)
P = open("scorri/index.html", encoding="utf-8").read()
prova("la pagina legge i nomi vecchi nel link e nella ricerca", P.count("luogoAnche") >= 4)
print("RIUSCITA" if not male else f"FALLITA: {len(male)}"); sys.exit(bool(male))
