#!/usr/bin/env python3
"""Prova: negli Spettacoli non restano mostre, mercatini, laboratori e visite guidate: mostre in Mostre, visite in Visite guidate.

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
atteso("il giro automatico smista i non spettacoli", "tipo_scheda(" in src and "come_mostra(" in src and 'e["sezione"] = "v"' in src, True)
atteso("tipo: mostra", RA.tipo_non_spettacolo("Segno e colore", "La mostra «segno e colore» riunisce"), "mostra")
atteso("tipo: visita", RA.tipo_non_spettacolo("Musica da vedere", "propone una visita guidata alle collezioni"), "visita")
atteso("tipo: altro", RA.tipo_non_spettacolo("Rail Market", ""), "altro")
atteso("come_mostra", {k: RA.come_mostra({"artista": "Acque fragili", "luogo": "Moon Gallery", "citta": "Pistoia", "data": "2026-12-19", "fino": "2027-03-23",
       "descrizione": "Una mostra fotografica"}, [(r"fotograf", "Fotografia")])[k] for k in ("titolo", "sede", "inizio", "fine", "categoria")},
       {"titolo": "Acque fragili", "sede": "Moon Gallery", "inizio": "2026-12-19", "fine": "2027-03-23", "categoria": "Fotografia"})
pag = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
atteso("la pagina toglie le visite segnate dagli Spettacoli", 'e.sezione!=="v"' in pag, True)
vs = open(os.path.join(R, "scripts", "visite.py"), encoding="utf-8").read()
atteso("visite.py prende le visite segnate", '"sezione") if e.get(k)}' in vs and 'v.get("sezione") == "v"' in vs, True)
ag = open(os.path.join(R, "scripts", "aggiorna.py"), encoding="utf-8").read()
atteso("aggiorna.py tiene il campo sezione", '"sezione"]' in ag, True)
L = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
ep = [x for x in L.get("bg", []) if "Eppen" in x.get("nome", "")]
atteso("Eppen: solo musica e spettacoli", bool(ep) and "musica|spettacoli" in ep[0].get("link", ""), True)

# 26/12/2026: la categoria scritta da Mentelocale sopra il titolo, l'indirizzo della pagina, le schede controllate alla fonte
def _ml(cat, tit): return RA.tipo_mentelocale(f'<h1>logo</h1><main><article class="a"><div><span class="t">{cat}</span></div><h1>{tit}</h1><p>Mostre</p></article>'.replace("<h1>logo</h1>", ""), tit)
atteso("Mentelocale: monumento", _ml("Mostre", "Complesso Dei Musei Civici"), "visita")
atteso("Mentelocale: rocca", _ml("Mostre", "Rocca Janula - Teatro Romano"), "visita")
atteso("Mentelocale: mostra", _ml("Mostre", "Japan Pop"), "mostra")
atteso("Mentelocale: itinerario", _ml("Itinerari", "Castello di Babbo Natale"), "visita")
atteso("Mentelocale: concerto al museo resta", _ml("Musica", "Concerto al Museo"), "")
atteso("indirizzo di una mostra", RA.tipo_scheda({"artista": "Yu Nishimura. Pause", "fonte": "https://centropecci.it/programma/mostre/yu-nishimura-pause/"}), "mostra")
atteso("indirizzo di un concerto", RA.tipo_scheda({"artista": "Carl Brave", "fonte": "https://centropecci.it/programma/musica/carl-brave/"}), "")
_n = lambda tit, da, a, g="Pop e altra musica", de="": RA.tipo_scheda({"artista": tit, "data": da, "fino": a, "genere": g, "descrizione": de, "fonte": ""})
atteso("programma di Natale di un comune", _n("Natale a Oliena", "2026-12-08", "2027-01-06"), "altro")
atteso("programma di Natale in sardo", _n("Naddali a l’Isthintini", "2026-12-05", "2026-12-31"), "altro")
atteso("una sera di Capodanno resta", _n("Capodanno a Iglesias", "2026-12-31", "2026-12-31"), "")
atteso("Canto di Natale a teatro resta", _n("Canto di Natale", "2026-12-05", "2026-12-30", "Teatro"), "")
atteso("festival di circo a Natale resta", _n("Trac Festival: teatro e circo nel periodo natalizio", "2026-12-25", "2027-01-17"), "")
atteso("rassegna di concerti di Natale resta", _n("Natale in Jazz", "2026-12-05", "2027-01-06", de="Dodici concerti in città"), "")
atteso("schede controllate alla fonte", all(v.get("tipo") in ("mostra", "visita", "altro") and v.get("perche") for v in RA.SEZIONI_VERIFICATE.values()) and len(RA.SEZIONI_VERIFICATE) > 0, True)

# Incontri (19/12/2026): mostre e visite fuori, incontri veri dentro
atteso("incontro: mostra", RA.tipo_non_incontro("Cleopatra: The Truth", "è una mostra immersiva dove storia e tecnologia si incontrano"), "mostra")
atteso("incontro: visita", RA.tipo_non_incontro("Musica da vedere", "propone una visita guidata alle collezioni"), "visita")
atteso("incontro: resta", RA.tipo_non_incontro("Public Program «Allenare lo sguardo»", "ciclo di incontri. Con la mostra"), "")
atteso("incontro: presentazione", RA.tipo_non_incontro("Presentazione del libro X", "in mostra le illustrazioni"), "")
atteso("doppione di mostra (Klimt al Muvec)", RA.mostra_gia({"titolo": "Klimt, Schiele, Kokoschka e il corpo nell’arte contemporanea", "sede": "Muvec"},
       [{"titolo": "Klimt, Schiele e Kokoschka: il corpo diventa protagonista nella nuova mostra del MUVEC", "sede": "MUVEC – Casa delle Contemporaneità"}]), True)
ia = open(os.path.join(R, "scripts", "incontri_auto.py"), encoding="utf-8").read()
atteso("incontri_auto smista mostre e visite", "tipo_non_incontro(" in ia and "mostra_gia(" in ia, True)
atteso("il giro degli incontri salva le mostre", "*/mostre.js" in open(os.path.join(R, ".github", "workflows", "incontri.yml"), encoding="utf-8").read(), True)
for f in [f for f in subprocess.check_output(["git", "ls-files", "*incontri.js"], cwd=R).decode().split() if not f.startswith("italia/")]:
    p = os.path.join(R, f)
    if not os.path.exists(p): continue
    t2 = open(p, encoding="utf-8").read(); d2 = json.loads(t2[t2.index("=") + 1:].strip().rstrip(";"))
    for e in d2.get("incontri", []):
        k = RA.tipo_non_incontro(e.get("artista", ""), e.get("descrizione", ""))
        if k: err.append(f"{f}: «{e.get('artista')}» è {k}, non un incontro")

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
        k = RA.tipo_scheda(e)
        if k and not (k == "visita" and e.get("sezione") == "v"):
            err.append(f"{f}: «{e.get('artista')}» è {k}, non uno spettacolo")
        if "clock-o" in (e.get("descrizione") or ""):
            err.append(f"{f}: «{e.get('artista')}» ha una descrizione di icone")

for e in err:
    print("DIFETTO:", e)
print(f"prova_non_spettacoli: {n} spettacoli guardati, {len(err)} difetti")
sys.exit(1 if err else 0)
