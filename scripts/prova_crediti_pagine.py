#!/usr/bin/env python3
"""Prova di scripts/crediti_pagine.py (8/12/2026, Stefano: «guarda che ci siano gli autori e gli interpreti»), senza rete:
si prendono solo i nomi con un ruolo esplicito, solo dalla parte di pagina che parla dello spettacolo, e mai da una pagina
che non lo nomina; il riquadro dei protagonisti li usa solo per lo stesso titolo."""
import os, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crediti_pagine as C
import protagonisti as P

DIFETTI = []

def prova(nome, cond):
    print(("ok    " if cond else "FALLITA ") + nome)
    if not cond: DIFETTI.append(nome)

PAGINA = """<html><head><title>Teatro</title><script>var x="regia di Mario Finto";</script></head><body>
<nav>Home Stagione Biglietti con Carlo Menu</nav>
<main><h1>Il giardino dei ciliegi</h1><p>di Anton Čechov</p>
<p>regia di Leonardo Lidi</p><p>con Giuliana Vigogna, Christian La Rosa e Orietta Notari</p>
<p>In collaborazione con Fondazione Teatro Due. Biglietti da 15 euro.</p></main>
<footer>con Paolo Piede</footer></body></html>"""

t = C.testo_pagina(PAGINA)
prova("testo della pagina senza script, menu e piede", "Mario Finto" not in t and "Carlo Menu" not in t and "Paolo Piede" not in t)
c = C.crediti(t, "Il giardino dei ciliegi", "Teatro")
prova(f"interpreti e regia dalla pagina: «{c}»", c == "Giuliana Vigogna, Christian La Rosa e Orietta Notari, regia di Leonardo Lidi")
prova("l'autore («di Anton Čechov») non diventa un interprete", "Čechov" not in c)
prova("un ente («con Fondazione Teatro Due») non è una persona", "Fondazione" not in c)
prova("pagina che non nomina lo spettacolo: niente", C.crediti(t, "Amleto", "Teatro") == "")
prova("titolo «Nome - Titolo»: si cerca la parte prima del trattino",
      C.crediti(C.testo_pagina("<main><h2>Gli Uccelli</h2><p>di e con Aldo Bianchi</p></main>"), "Gli Uccelli - nuova produzione", "Teatro") == "Aldo Bianchi")
prova("titolo con accenti e maiuscole diverse",
      C.crediti(C.testo_pagina("<main><h2>CITTÀ DI VETRO</h2><p>regia di Anna Verdi</p></main>"), "Città di vetro", "Teatro") == "regia di Anna Verdi")
cl = C.crediti(C.testo_pagina("<main><h2>Concerto di Natale</h2><p>Orchestra del Teatro, direttore Riccardo Frizza</p></main>"), "Concerto di Natale", "Classica")
prova(f"classica: «dirige» («{cl}»)", cl == "dirige Riccardo Frizza")

prova("«il film di Roman Polanski» non è la regia dello spettacolo",
      "Polanski" not in C.crediti(C.testo_pagina("<main><h2>Le Dieu du carnage</h2><p>con Alessia Giuliani e Andrea Di Casa</p><p>Dal testo portato al cinema nel film di Roman Polanski</p></main>"), "Le Dieu du carnage", "Teatro"))
prova("personaggio storico con gli anni fra parentesi: no",
      C.crediti(C.testo_pagina("<main><h2>Boemia</h2><p>diretta da Hans von Bülow (1830-1894) nella prima</p></main>"), "Boemia", "Classica") == "")
mem = {"https://s.it/a": {"chi": "dirige Nikolai Lugansky", "titolo": "Uno"}, "https://s.it/b": {"chi": "dirige Nikolai Lugansky", "titolo": "Due"},
       "https://s.it/c": {"chi": "regia di Anna Verdi", "titolo": "Tre"}, "https://altro.it/d": {"chi": "dirige Nikolai Lugansky", "titolo": "Quattro"}}
prova("nome ripetuto su due spettacoli dello stesso sito: scartato da tutti e due", C.scarta_ripetuti(mem) == 2
      and not mem["https://s.it/a"]["chi"] and mem["https://s.it/a"]["scartato"] and mem["https://s.it/c"]["chi"] and mem["https://altro.it/d"]["chi"])
prova("una pagina scartata non si rilegge mai", C.da_leggere([{"artista": "Uno", "genere": "Teatro", "fonte": "https://s.it/a", "descrizione": "x"}], mem, "2027-06-01") == [])
prova("mentelocale non si apre (colonna con gli altri spettacoli)", any("mentelocale" in x for x in C.MAI))

ev = [{"id": "e1", "artista": "Il giardino dei ciliegi", "genere": "Teatro", "fonte": "https://teatro.it/ciliegi", "descrizione": "Spettacolo."},
      {"id": "e2", "artista": "Rossi - Il monologo", "genere": "Teatro", "fonte": "https://teatro.it/rossi", "descrizione": "Spettacolo."},
      {"id": "e3", "artista": "Stagione", "genere": "Teatro", "fonte": "https://teatro.it/stagione", "descrizione": "x"},
      {"id": "e4", "artista": "Altro", "genere": "Teatro", "fonte": "https://teatro.it/stagione", "descrizione": "x"},
      {"id": "e5", "artista": "Un concerto", "genere": "Pop e altra musica", "fonte": "https://teatro.it/pop", "descrizione": "x"},
      {"id": "e6", "artista": "Sul biglietto", "genere": "Teatro", "fonte": "https://www.ticketone.it/x", "descrizione": "x"}]
dl = [e["id"] for e in C.da_leggere(ev, {}, "2026-12-08")]
prova(f"si leggono solo le pagine giuste ({dl})", dl == ["e1"])
prova("una pagina già letta con nomi non si rilegge",
      C.da_leggere(ev[:1], {"https://teatro.it/ciliegi": {"chi": "X Y", "visto": "2026-12-01"}}, "2026-12-08") == [])
prova("una pagina senza nomi si riprova dopo 14 giorni",
      len(C.da_leggere(ev[:1], {"https://teatro.it/ciliegi": {"chi": "", "visto": "2026-11-20"}}, "2026-12-08")) == 1
      and C.da_leggere(ev[:1], {"https://teatro.it/ciliegi": {"chi": "", "visto": "2026-12-01"}}, "2026-12-08") == [])

# il riquadro dei protagonisti usa i crediti solo per lo stesso titolo
vecchio = P.CREDITI
P.CREDITI = {"https://teatro.it/ciliegi": {"chi": "Giuliana Vigogna, regia di Leonardo Lidi", "titolo": "Il giardino dei ciliegi"}}
prova("un credito NON verificato a mano non si mostra", P.chi(dict(ev[0])) == "")
P.CREDITI["https://teatro.it/ciliegi"]["verificato"] = True
prova("protagonisti.chi usa i crediti della pagina", P.chi(dict(ev[0])) == "Giuliana Vigogna, regia di Leonardo Lidi")
prova("…ma non per un altro titolo sulla stessa pagina", P.chi({"artista": "Amleto", "fonte": "https://teatro.it/ciliegi", "descrizione": "x"}) == "")
prova("…e un «chi» scritto a mano vince", P.chi({"chi": "Tizio Caio", "artista": "Il giardino dei ciliegi", "fonte": "https://teatro.it/ciliegi"}) == "Tizio Caio")
P.CREDITI = vecchio

# giro completo con rete finta: memoria scritta, pagine rilette mai
with tempfile.TemporaryDirectory() as tmp:
    C.FILE = os.path.join(tmp, "crediti_pagine.json")
    import citta_cfg as CC
    vero = CC.file_di
    os.makedirs(os.path.join(tmp, "x"))
    open(os.path.join(tmp, "x", "eventi.js"), "w").write("const EVENTI_DATA = " + json.dumps({"eventi": ev}) + ";")
    CC.file_di = lambda s, f: os.path.join(tmp, "x", f)
    lette = []
    def scarica(u): lette.append(u); return PAGINA
    n = C.principale(["bo"], scarica, lambda u: True, attesa=0)
    prova(f"giro: una pagina letta, nomi trovati ({n})", n == 1 and lette == ["https://teatro.it/ciliegi"])
    m = json.load(open(C.FILE))
    prova("giro: memoria scritta col titolo", m["https://teatro.it/ciliegi"]["titolo"] == "Il giardino dei ciliegi")
    C.principale(["bo"], scarica, lambda u: True, attesa=0)
    prova("giro: la seconda volta niente da rileggere", lette == ["https://teatro.it/ciliegi"])
    CC.file_di = vero

mm = {"https://a.it/1": {"chi": "Anna Verdi", "titolo": "Uno"}, "https://a.it/2": {"chi": "Luca Neri", "titolo": "Due", "verificato": True}}
prova("elenco dei crediti da verificare", list(C.da_verificare(mm)) == ["https://a.it/1"])
C.segna(mm, ["https://a.it/1"], "scartato")
prova("uno scartato a mano non è più da verificare e non si rilegge", C.da_verificare(mm) == {} and mm["https://a.it/1"]["scartato"])
print("prova_crediti_pagine: " + ("riuscita" if not DIFETTI else "FALLITA"))
sys.exit(1 if DIFETTI else 0)
