"""Prova (22/12/2026) della memoria delle pagine degli eventi (locali_sito.pagina_evento), senza rete.
Stefano 11:43: «lavora anche sull'ottimizzazione del meccanismo di rilevazione ed aggiornamento»."""
import datetime, os, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402

G = 86400
lette = []
PAG = {}
LS.get = lambda u, n=0: (lette.append(u), (u, PAG.get(u, "")))[1]
LS.permesso = lambda u: True

# 1. senza cartella tutto come prima: ogni volta dal sito
LS.RICORDO = ""
PAG["https://t.example/e/uno"] = "<h1>Uno</h1>"
LS.pagina_evento("https://t.example/e/uno"); LS.pagina_evento("https://t.example/e/uno")
assert len(lette) == 2, lette

# 2. con la cartella: la seconda lettura viene dalla memoria; dopo la scadenza (da 6 a 11 giorni) si rilegge dal sito
LS.RICORDO = tempfile.mkdtemp(); LS._IND.clear(); lette.clear()
t0 = time.time(); u = "https://t.example/e/uno"
assert LS.pagina_evento(u, t0) == (u, "<h1>Uno</h1>") and lette == [u]
PAG[u] = "<h1>Uno cambiato</h1>"
assert LS.pagina_evento(u, t0 + 2 * G) == (u, "<h1>Uno</h1>") and lette == [u], "entro la scadenza vale la memoria"
assert LS.pagina_evento(u, t0 + 5.9 * G)[1] == "<h1>Uno</h1>", "la scadenza non è mai sotto i 6 giorni"
assert LS.pagina_evento(u, t0 + 12 * G)[1] == "<h1>Uno cambiato</h1>" and len(lette) == 2, "oltre gli 11 giorni si rilegge sempre"

# 3. un evento dei prossimi 3 giorni si rilegge dopo un giorno e mezzo
v = "https://t.example/e/vicino"; PAG[v] = "<h1>Domani</h1>"; lette.clear()
LS.pagina_evento(v, t0)
LS.ricorda_data(v, (datetime.date.fromtimestamp(t0) + datetime.timedelta(days=2)).isoformat())
LS.pagina_evento(v, t0 + 1 * G)
assert lette == [v], "a un giorno vale ancora la memoria"
PAG[v] = "<h1>ANNULLATO</h1>"
assert LS.pagina_evento(v, t0 + 1.6 * G)[1] == "<h1>ANNULLATO</h1>" and len(lette) == 2, "evento vicino: riletto dopo un giorno e mezzo"

# 4. il sito non risponde: vale la copia ricordata fino a 30 giorni, poi niente
d = "https://t.example/e/giu"; PAG[d] = "<h1>Concerto</h1>"; lette.clear()
LS.pagina_evento(d, t0); PAG[d] = ""
assert LS.pagina_evento(d, t0 + 14 * G) == (d, "<h1>Concerto</h1>") and LS.CONTI["salvagente"] >= 1, "sito giù: resta la pagina ricordata"
assert LS.pagina_evento(d, t0 + 31 * G) == (d, ""), "oltre 30 giorni la copia non vale più"
assert LS.pagina_evento("https://t.example/e/mai", t0) == ("https://t.example/e/mai", ""), "pagina mai letta e sito giù: vuoto"

# 5. l'indice si salva, si ricarica e si pulisce da solo (pagine non rilette da più di 30 giorni)
assert os.path.exists(LS._file_ricordo(LS._chiave(d)))
assert LS.salva_ricordo(t0 + 40 * G) >= 1 and not os.path.exists(LS._file_ricordo(LS._chiave(d))), "le pagine vecchie si tolgono"
LS.pagina_evento(u, t0 + 41 * G); LS.salva_ricordo(t0 + 41 * G)
LS._IND.clear(); lette.clear()
LS.pagina_evento(u, t0 + 42 * G)
assert lette == [], "l'indice riletto dal file ricorda la pagina"

# 6. due giri di un sito a elenco: l'elenco si apre sempre, le pagine degli eventi una volta sola; l'evento nuovo si vede subito
LS.RICORDO = tempfile.mkdtemp(); LS._IND.clear(); lette.clear()
fra = (datetime.date.today() + datetime.timedelta(days=40)).isoformat()
ld = '<script type="application/ld+json">{"@type":"Event","name":"%s","startDate":"%sT21:00"}</script>'
PAG.update({"https://s.example/eventi/": '<a href="/evento/alfa/">a</a> <a href="/evento/beta/">b</a>',
            "https://s.example/evento/alfa/": ld % ("Alfa", fra), "https://s.example/evento/beta/": ld % ("Beta", fra)})
c = {"nome": "Sala", "url": "https://s.example/eventi/", "metodo": "elenco", "link": "/evento/"}
ev1 = LS.m_elenco(dict(c)); n1 = len(lette)
assert [e["titolo"] for e in ev1] == ["Alfa", "Beta"] and n1 == 3, (ev1, lette)
PAG["https://s.example/eventi/"] += ' <a href="/evento/gamma/">g</a>'; PAG["https://s.example/evento/gamma/"] = ld % ("Gamma", fra)
ev2 = LS.m_elenco(dict(c))
assert [e["titolo"] for e in ev2] == ["Alfa", "Beta", "Gamma"], ev2
assert lette[n1:] == ["https://s.example/eventi/", "https://s.example/evento/gamma/"], "al secondo giro: solo l'elenco e la pagina nuova"

# 7. le «schede» (elenco di pagine di eventi): dalla memoria; tre senza risposta di fila fermano la lettura
LS.RICORDO = tempfile.mkdtemp(); LS._IND.clear(); lette.clear()
sch = ["https://m.example/s/%d" % i for i in range(6)]
for x in sch[:2]: PAG[x] = ld % ("S", fra)
cs = {"nome": "Schede", "url": sch, "metodo": "jsonld", "schede": True}
assert len(LS.pagine_calendario(cs)) == 2 and len(lette) == 5, lette     # 2 buone + 3 mute, la sesta non si prova
lette.clear(); LS.pagine_calendario(cs)
assert lette == sch[2:5], "al secondo giro le due buone vengono dalla memoria"
print("prova_memoria_pagine: riuscita")

# 8. pulizia della cache: resta la copia più recente di ogni provincia e ramo; le altre chiavi non si toccano
import pulizia_memoria as PM  # noqa: E402
copie = [{"id": 1, "key": "ricordo-bo-100", "ref": "refs/heads/main", "createdAt": "2026-12-21T05:00:00Z"},
         {"id": 2, "key": "ricordo-bo-200", "ref": "refs/heads/main", "createdAt": "2026-12-24T05:00:00Z"},
         {"id": 3, "key": "ricordo-mi-200", "ref": "refs/heads/main", "createdAt": "2026-12-24T05:00:00Z"},
         {"id": 4, "key": "ricordo-bo-150", "ref": "refs/heads/claude/events-fonti-x", "createdAt": "2026-12-22T05:00:00Z"},
         {"id": 5, "key": "pip-cache-xyz", "ref": "refs/heads/main", "createdAt": "2026-12-01T05:00:00Z"}]
assert PM.da_togliere(copie) == [1], PM.da_togliere(copie)
print("prova_memoria_pagine: pulizia della cache riuscita")

# 9. link fisso del modello della pagina: lo stesso link su tre spettacoli diversi si toglie; la biglietteria generale resta
ev = [{"titolo": t, "biglietti": "https://www.eventbrite.it/e/tre-sorelle-1"} for t in ("Arpagone", "Extrema Ratio", "Caivano")]
ev += [{"titolo": "Amleto", "biglietti": "https://www.vivaticket.com/it/ticket/amleto/1"}, {"titolo": "Amleto", "biglietti": "https://www.vivaticket.com/it/ticket/amleto/1"}]
ev += [{"titolo": t, "biglietti": "https://teatro.example/biglietti/"} for t in ("A", "B", "C")]
assert LS.link_del_modello(ev) == 1
assert [e["biglietti"] for e in ev[:3]] == ["", "", ""] and ev[3]["biglietti"] and ev[5]["biglietti"] == "https://teatro.example/biglietti/"
print("prova_memoria_pagine: link del modello riuscita")

# 10. titoli tutti in maiuscolo: le paroline dell'italiano non restano maiuscole come le sigle (Teatro delle Muse, 22/12)
assert LS.pulisci_titolo("FISICAMENTE MI PIACCIONO TUTTI! con Michela Giraud", "x.it")[0] == "Fisicamente mi Piacciono Tutti! con Michela Giraud"
assert LS.pulisci_titolo("NON MI SOMIGLIA PER NIENTE", "x.it")[0] == "Non mi Somiglia per Niente"
assert LS.pulisci_titolo("DJ SET CON MC HAMMER", "x.it")[0] == "DJ Set con MC Hammer", "le sigle restano sigle"
print("prova_memoria_pagine: titoli in maiuscolo riuscita")
