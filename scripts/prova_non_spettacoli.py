#!/usr/bin/env python3
"""Prova: negli Spettacoli non entrano mostre, mercatini, laboratori e visite guidate.

19/12/2026 (Stefano: «riverifica tutta la guida e sistema»): in Tutta Italia, Spettacoli, c'erano mostre e mercatini segnati
«Pop · Concerto» (Eppen di Bergamo, zero.eu, Visit Pistoia…) e una descrizione fatta di nomi di icone (Club Modà).
"""
import json, os, subprocess, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import regole_auto as RA

err = []
def atteso(nome, v, a):
    if v != a: err.append(f"{nome}: {v!r} (atteso {a!r})")

# fuori dagli Spettacoli
for t, d in [("Segno e colore", "La mostra «segno e colore» riunisce le opere di due artisti"),
             ("Luigi Angelini. Ingegnere e architetto", "L'esposizione si svolge presso il Museo delle Armi Bianche"),
             ("Charly Xmas Market", "Nel cortile opere e prodotti unici"),
             ("Christmas postcard", "Laboratorio permanente dedicato alla creazione di cartoline natalizie"),
             ("Musica da vedere", "Musica da vedere propone una visita guidata alle collezioni del Museo"),
             ("Acque fragili", "Una mostra fotografica che invita a riflettere")]:
    atteso(f"fuori: {t}", RA.fuori_spettacoli(t, d), True)
# restano Spettacoli
for t, d in [("Max Angioni - Fingersi morti", "Max Angioni mostra il suo lato più irriverente in un nuovo show."),
             ("Zelig Lab", "La serata del laboratorio comico di Zelig con i nuovi talenti."),
             ("Modest Musorgskij", "Il terzo appuntamento porta al centro della stagione Quadri di un’esposizione di Musorgskij"),
             ("Mozart, 1770: il Principe, il Frate e il Cavaliere", "appuntamento speciale collegato alla mostra dossier su Charles Burney"),
             ("Concerto di Natale", "In mostra le voci del coro"),
             ("Miracolo - Les Moustaches - Laboratorio Puccini", "Una parabola nera e popolare su due genitori.")]:
    atteso(f"resta: {t}", RA.fuori_spettacoli(t, d), False)

atteso("descrizione di icone", RA.sporca("clock-o facebook-square phone location-arrow calendar-o dollar instagram tiktok Cosa stai aspettando?"), True)
atteso("descrizione vera", RA.sporca("La voce dei CCCP e dei CSI, in un concerto in basilica."), False)

src = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
atteso("il giro automatico toglie i non spettacoli", "fuori_spettacoli(" in src, True)
L = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
ep = [x for x in L.get("bg", []) if "Eppen" in x.get("nome", "")]
atteso("Eppen: solo musica e spettacoli", bool(ep) and "musica|spettacoli" in ep[0].get("link", ""), True)

# i file pubblicati delle province
fs = [f for f in subprocess.check_output(["git", "ls-files", "*eventi.js"], cwd=R).decode().split() if not f.startswith("italia/")]
n = 0
for f in fs:
    p = os.path.join(R, f)
    if not os.path.exists(p):
        continue
    t = open(p, encoding="utf-8").read()
    d = json.loads(t[len("window.EVENTI_DATA="):].rstrip().rstrip(";"))
    for e in d["eventi"]:
        n += 1
        if RA.fuori_spettacoli(e.get("artista", ""), e.get("descrizione", "")):
            err.append(f"{f}: «{e.get('artista')}» non è uno spettacolo")
        if "clock-o" in (e.get("descrizione") or ""):
            err.append(f"{f}: «{e.get('artista')}» ha una descrizione di icone")

for e in err:
    print("DIFETTO:", e)
print(f"prova_non_spettacoli: {n} spettacoli guardati, {len(err)} difetti")
sys.exit(1 if err else 0)
