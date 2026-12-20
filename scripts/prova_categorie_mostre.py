#!/usr/bin/env python3
"""Prova: la categoria di una mostra viene dai fatti scritti nel titolo e nella descrizione (regole_auto.categoria_mostra).

20/12/2026 (Stefano 12:32: «Questa l'hai messa come pittura! Il mare d'inverno… gli scatti di Giampiero Corelli. Ma è
fotografia anche quella di Sant'Alberto. Riverifica tutte le categorie e rivedi i criteri»): «scatti» e «gigantografie» non
erano parole della fotografia e, senza nessuna parola guida, i programmi mettevano «Pittura». In più «tele» prendeva
«telefono», «romana» «pittrice romana», «Mostra a Cinema Capitol» dava «Cinema». La prova guarda anche tutte le mostre
pubblicate: nessuna resta in «Pittura» o «Arte contemporanea» se il testo dice chiaramente fotografia.
"""
import glob, json, os, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import regole_auto as RA

err = []
def atteso(nome, v, a):
    if v != a: err.append(f"{nome}: {v!r} (atteso {a!r})")

C = RA.categoria_mostra
# i due casi di Stefano (Ravenna), partiti da «Pittura»
atteso("mare d'inverno", C("Il mare d’inverno", "la mostra \"Il mare d'inverno\" con gli scatti di Giampiero Corelli.", "Pittura",
                           "Biblioteca Oriani"), "Fotografia")
atteso("Sant'Alberto", C("Sant’Alberto: il paese dei poeti", "35 gigantografie di Giampiero Corelli danno vita a Sant'Alberto",
                         "Pittura", "Casa Museo Olindo Guerrini"), "Fotografia")
atteso("Martin Parr", C("Martin Parr in mostra a Milano: 70 scatti cult", "", "Pittura"), "Fotografia")
atteso("reportage", C("Il mondo sottosopra", "Un reportage dall'alto di Massimo Sestini", "Arte contemporanea e installazioni"), "Fotografia")
# parole che prima ingannavano
atteso("telefono non è tela", C("Telefoni d'epoca", "La collezione di telefoni del museo", "Pittura"), "Pittura")
atteso("pittrice romana", C("Titina Maselli", "Antologica della pittrice romana Titina Maselli", "Pittura"), "Pittura")
atteso("sede non conta", C("Planta Sapiens", "Mostra a Cinema Capitol, a ingresso gratuito.", "Pittura", "Cinema Capitol"), "Pittura")
atteso("fumetto è disegno", C("Dino Buzzati. Poema a fumetti", "Le tavole del poema a fumetti", ""), "Disegno, grafica e illustrazione")
atteso("dipinti", C("Io chi?", "Dipinti di Alberto Demetri con figure femminili", "Arte contemporanea e installazioni"), "Pittura")
# una categoria precisa della fonte resta se gli indizi contrari sono deboli
atteso("fonte precisa", C("Il Monte Analogo. Antonioni e Ghirri", "l'opera dei due artisti, il regista e il pittore", "Fotografia"), "Fotografia")
# niente indizi: resta quella di prima; niente di prima: ""
atteso("senza indizi", C("Geografie minime", "Mostra a Centro d'arte.", "Scultura"), "Scultura")
atteso("vuota", C("Geografie minime", "", ""), "")
# come_mostra (Spettacoli che sono mostre) non mette più «Pittura» davanti a una mostra fotografica
atteso("come_mostra", RA.come_mostra({"artista": "Acque fragili", "descrizione": "Una mostra fotografica sul fiume", "luogo": "X"})["categoria"],
       "Fotografia")

# la memoria delle fonti (categorie_fonti.py): nomi nel titolo, frasi di servizio tolte, chiave stabile
import categorie_fonti as CF
atteso("nomi Carol Rama", "Carol Rama" in CF.nomi_artista("In Visita - Carol Rama"), True)
atteso("nomi maiuscolo", CF.nomi_artista("LUIGI CONCONI E LA SCAPIGLIATURA"), ["Luigi Conconi"])
atteso("nessun nome", CF.nomi_artista("Il mare d’inverno"), [])
t = CF.testo_pagina("<nav>Foto</nav><article><p>Gli orari di apertura, il costo dei biglietti, le foto e il comunicato stampa.</p>"
                    "<p>Venti dipinti a olio.</p></article>", "X")
atteso("servizio tolto", ("foto" in t.lower(), "dipinti" in t), (False, True))
atteso("chiave", RA.chiave_fonti({"fonte": "https://a.it/x", "titolo": "Il Mare, d'inverno"}), "https://a.it/x#il mare d inverno")
RA._MEM_FONTI = {RA.chiave_fonti({"fonte": "u", "titolo": "T"}): {"categoria": "Fotografia"}}
atteso("dalla memoria", RA.categoria_da_fonti({"fonte": "u", "titolo": "T"}), "Fotografia")
RA._MEM_FONTI = None
base = {"a.it": {"Fotografia": 2}}
atteso("a mano vince", CF.decidi({"a_mano": "Pittura", "wikidata": "Scultura", "punti": {}}, base, "", ""), ("Pittura", "a mano"))
atteso("riquadri tolti", CF.decidi({"punti": {"Fotografia": 2, "Pittura": 1}, "host": "a.it"}, base, "", "")[0], "")
atteso("pagina forte su wikidata", CF.decidi({"punti": {"Scultura": 5}, "host": "b.it", "wikidata": "Pittura"}, base, "", "")[0], "Scultura")
atteso("wikidata su pagina debole", CF.decidi({"punti": {"Scultura": 2}, "host": "b.it", "wikidata": "Pittura"}, base, "", "")[0], "Pittura")

# tutte le mostre pubblicate (dopo il giro di aggiorna.py): nessuna fotografia rimasta in un ripiego
for p in sorted(glob.glob(os.path.join(R, "*", "mostre.js"))):
    t = open(p, encoding="utf-8").read()
    try: ms = json.loads(t[t.index("{"): t.rindex("}") + 1].replace("<\\/", "</")).get("mostre", [])
    except ValueError: continue   # muto: file vuoto o in scrittura, lo guarda prova_dati_events
    for m in ms:
        if m.get("categoria") in RA.CAT_RIPIEGO and C(m.get("titolo"), m.get("descrizione"), m.get("categoria"), m.get("sede")) == "Fotografia":
            err.append(f"{os.path.relpath(p, R)} {m.get('id')} «{m.get('titolo')}»: {m.get('categoria')} ma il testo dice fotografia")

if err:
    print(f"PROVA CATEGORIE MOSTRE: {len(err)} errori"); [print("  " + e) for e in err[:40]]; sys.exit(1)
print("PROVA CATEGORIE MOSTRE: tutto ok")
