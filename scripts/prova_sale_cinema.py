#!/usr/bin/env python3
"""Prova: una sala del cinema = una scheda, con comune e indirizzo (sale_cinema.py; 21/12/2026, Stefano: «a Bologna mancano
le sale Pop Up… trova perché sfuggono, sistemalo alla radice»)."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts")); sys.argv = sys.argv[:1]
import sale_cinema as SC
err = []
def atteso(nome, v, a):
    if v != a: err.append(f"{nome}: {v!r} (atteso {a!r})")

def s(nome, citta="Bologna", ind="", **k):
    return dict(nome=nome, citta=citta, indirizzo=ind, film=k.pop("film", []), **k)

# la stessa sala da fonti diverse: una scheda, con i film di tutte e due
sale = [s("Cinema Bristol", ind="Via Toscana 146, 40141 Bologna", fonte="https://movieplayer.it/cinema/bristol_2370/",
          film=[{"titolo": "Scrooge", "orari": ["15:00"], "giorni": {"2026-12-21": ["15:00"]}}]),
        s("Pop Up Cinema Bristol", fonte="https://movieplayer.it/cinema/pop-up-cinema-bristol_2890/", cinemap="https://www.cinemap.it/b",
          film=[{"titolo": "Scrooge", "orari": ["17:30"], "giorni": {"2026-12-21": ["17:30"]}}, {"titolo": "Altro", "orari": ["20:00"]}], auto=True)]
f = SC.unisci_doppioni(sale)
atteso("Bristol: una scheda", len(sale), 1)
b = sale[0]
atteso("Bristol: indirizzo e CineMap", (b["indirizzo"][:13], b.get("cinemap")), ("Via Toscana 1", "https://www.cinemap.it/b"))
atteso("Bristol: film uniti", sorted((x["titolo"], tuple(x["orari"])) for x in b["film"]), [("Altro", ("20:00",)), ("Scrooge", ("15:00", "17:30"))])
atteso("Bristol: altro nome", "Cinema Bristol" in [b["nome"]] + b.get("altri_nomi", []) and "Pop Up Cinema Bristol" in [b["nome"]] + b.get("altri_nomi", []), True)
# sale diverse restano diverse (prime prove del 21/12)
for a_, b_, c in [("The Space Cinema", "The Space Cinema Torino - Parco Dora", "Torino"),
                  ("Cinema Centrale Arthouse", "Cinema Due Giardini Arthouse - University Friendly", "Torino"),
                  ("Cineteatro Baretti", "Cineteatro Monterosa", "Torino"),
                  ("Cinema Ariosto", "Anteo Palazzo del Cinema", "Milano"),
                  ("Cineteca Milano MIC", "Cineteca Milano Arlecchino", "Milano"),
                  ("Cinema Vittoria", "Cinema Villa Vittoria Posillipo", "Napoli"),
                  ("Cinema Teatro Verdi", "Cinema Arena Verdi", "Cesena"),
                  ("Cinema Giulio Cesare", "Cinema Greenwich", "Roma")]:
    x = [s(a_, c), s(b_, c)]
    SC.unisci_doppioni(x)
    atteso(f"{a_} ≠ {b_}", len(x), 2)
x = [s("Cinema Giulio Cesare", "Roma", "Viale Giulio Cesare, 229 - Prati - Roma"), s("Cinema Greenwich", "Roma", "Via Giovan Battista Bodoni, 59 - Roma")]
SC.unisci_doppioni(x); atteso("vie diverse", len(x), 2)
x = [s("UCI Cinemas", "Reggio Emilia", "Piazzale Atleti Azzurri d'Italia 1"), s("Uci Cinemas Reggio Emilia", "Reggio Emilia", "Piazzale Atleti Azzurri d'Italia 1")]
SC.unisci_doppioni(x); atteso("stesso indirizzo, nome generico", len(x), 1)
atteso("via", SC.via_civico("Viale Giulio Cesare, 229 - Prati - Roma"), ("giulio cesare", "229"))
# 27/12/2026: la stessa sala con due nomi (Arcobaleno = Modernissimo) e le catene doppie; i circuiti in vie diverse restano due
pr = lambda *oo: [{"titolo": t, "orari": [o], "giorni": {"2026-12-27": [o]}} for t, o in oo]
Q = pr(("Notting Hill", "10:30"), ("Look Back", "20:00"), ("Rocky Horror", "22:00"), ("Il Gatto", "16:00"))
x = [s("Cinema Arcobaleno", "Bologna", film=pr(("A", "10:00"))), s("Cinema Modernissimo", "Bologna", film=pr(("B", "11:00")))]
SC.unisci_doppioni(x, {"Cinema Modernissimo"}); atteso("Arcobaleno = Modernissimo", [y["nome"] for y in x], ["Cinema Modernissimo"])
x = [s("Sala Vecchia", "Imola", "Piazza Re Enzo 1", film=json.loads(json.dumps(Q))), s("Sala Bella", "Imola", "Piazza Re Enzo 1, Imola", film=json.loads(json.dumps(Q)))]
SC.unisci_doppioni(x); atteso("stesso indirizzo e stesse proiezioni", len(x), 1)
x = [s("The Space Cinema Surbo", "Surbo", "Via Rosanna Benzi 5", film=json.loads(json.dumps(Q))), s("Cinema The Space Cinema", "Surbo", film=json.loads(json.dumps(Q)))]
SC.unisci_doppioni(x); atteso("catena senza indirizzo, stesse proiezioni", len(x), 1)
x = [s("Cinema Eden", "Roma", "Piazza Cola di Rienzo, 74 - Roma", film=json.loads(json.dumps(Q))), s("Cinema Nuovo Sacher", "Roma", "Largo Ascianghi, 1 - Roma", film=json.loads(json.dumps(Q)))]
SC.unisci_doppioni(x); atteso("stessi film in due vie: due sale", len(x), 2)
# comune e indirizzo dall'indirizzo grezzo di MyMovies
x = [s("Olimpia", "", "Via Alessandro Tassoni, 4 - Reggio Emilia"), s("Garden", "", "Piazzale Medaglie d'Oro, 2 - Darfo (Brescia)")]
SC.completa_citta(x)
atteso("comune Olimpia", (x[0]["citta"], x[0]["indirizzo"]), ("Reggio Emilia", "Via Alessandro Tassoni 4, Reggio Emilia"))
atteso("comune Garden", x[1]["citta"], "Darfo Boario Terme")
# indirizzo dal censimento
x = [s("Pop Up Cinema Medica")]
SC.indirizzi_dal_censimento(x, [{"cat": "cinema", "nome": "Pop Up Cinema Medica 4K", "comune": "Bologna", "indirizzo": "Via Montegrappa, 9/B - Bologna"}])
atteso("indirizzo dal censimento", x[0]["indirizzo"], "Via Montegrappa 9/B, Bologna")
# indirizzo dal punto (senza rete: risposta finta di Nominatim)
x = [s("Cinema X", "Roma")]
SC.indirizzi_dal_punto(x, {"cinema x|roma": [41.9, 12.5]}, lambda u: json.dumps({"address": {"road": "Via Appia", "house_number": "7"}}), pausa=0)
atteso("indirizzo dal punto", x[0]["indirizzo"], "Via Appia 7, Roma")
# il giro del Cinema salva a metà strada
y = open(os.path.join(R, ".github", "workflows", "cinema.yml")).read()
atteso("salvataggi del giro", y.count("bash scripts/salva.sh"), 3)
c = open(os.path.join(R, "scripts", "cinema_auto.py")).read()
# 27/12/2026: sale guardate una per una (dati/sale_note.json): il nome vecchio o doppio entra nella scheda giusta
x = [{"nome": "Cinema Multisala Cinergia", "citta": "Rovigo", "fonte": "https://movieplayer.it/a", "film": []}, {"nome": "Notorious Cinemas - Rovigo", "citta": "Rovigo", "indirizzo": "Viale Porta Po, 209", "film": []}]
SC.unisci_doppioni(x); atteso("Cinergia di Rovigo oggi è Notorious", [y["nome"] for y in x], ["Notorious Cinemas - Rovigo"])
x = [{"nome": "Cinema Monviso", "citta": "Cuneo", "film": []}, {"nome": "Cinema Monviso", "citta": "Torino", "film": []}]
SC.indirizzi_a_mano(x); atteso("indirizzo a mano solo nel suo comune", [y.get("indirizzo") for y in x], ["Via XX Settembre, 14, Cuneo", None])
# 2/1/2027: la Multisala Roma di Andria era anche a Barletta (MoviePlayer): stessa via, stesso nome, stesse proiezioni
ff = [{"titolo": "A", "orari": [], "giorni": {"2027-01-02": ["16:00", "18:00", "20:00"]}}, {"titolo": "B", "orari": [], "giorni": {"2027-01-02": ["17:00", "19:00", "21:00"]}}]
cp = lambda: json.loads(json.dumps(ff))
x = [{"nome": "Multisala Roma", "citta": "Andria", "indirizzo": "via Flavio Giugno, 6 - Andria", "mymovies": "m", "film": cp()}, {"nome": "Cinema Multisala Roma", "citta": "Barletta", "indirizzo": "Via Flavio Giugno, Barletta", "film": cp()}]
SC.unisci_doppioni(x); atteso("stessa sala in due comuni", [y["citta"] for y in x], ["Andria"])
x = [{"nome": "Cinema Italia", "citta": "Andria", "indirizzo": "Via Roma 6", "film": cp()}, {"nome": "Cinema Italia", "citta": "Barletta", "indirizzo": "Via Mazzini 6", "film": cp()}]
SC.unisci_doppioni(x); atteso("vie diverse in due comuni: restano due", len(x), 2)
for k in ("SC.unisci_doppioni", "SC.stessa_sala", "SC.completa_citta", "SC.indirizzi_a_mano", "SC.indirizzi_dal_censimento"):
    if k not in c: err.append(f"cinema_auto.py non usa {k}")
# le sale senza la pagina CineMap la cercano nel loro comune a ogni giro (21/12: UCI Meridiana aveva solo oggi, niente Dune domani)
import datetime, cinema_auto as CA
dd = {"sale": [s("UCI Cinemas Meridiana", "Casalecchio di Reno", film=[{"titolo": "Dune"}]), s("Cinema Italia", "Castenaso")]}
pg = lambda u: '<a href="/casalecchio-di-reno/cinema/uci-meridiana-casalecchio">' if "casalecchio-di-reno/cinema" in u else (_ for _ in ()).throw(IOError())
atteso("CineMap del comune", CA.cinemap_mancanti(dd, [], datetime.date(2026, 12, 21), scarica=pg), ["UCI Cinemas Meridiana"])
atteso("CineMap: indirizzo", dd["sale"][0].get("cinemap"), "https://www.cinemap.it/casalecchio-di-reno/cinema/uci-meridiana-casalecchio")
atteso("CineMap: comune ricordato", sorted(dd["cinemap_cercati"]), ["Casalecchio di Reno", "Castenaso"])
atteso("CineMap: non si riprova prima di 14 giorni", CA.cinemap_mancanti(dd, [], datetime.date(2026, 12, 22), scarica=pg), [])
for k in ("cinemap_mancanti(d, log, oggi)", '"sale_solo_oggi"', "for c in UFFICIALI[1:] if c != capo"):
    if k not in c: err.append(f"cinema_auto.py: manca «{k}»")
if err:
    print(f"PROVA SALE CINEMA: {len(err)} errori"); [print("  " + e) for e in err]; sys.exit(1)
print("PROVA SALE CINEMA: tutto ok")
