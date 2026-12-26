"""Prova (26/12/2026) dei circuiti teatrali regionali: scripts/circuiti.py, metodo «circuito» di locali_sito.py e nomi dei
teatri (regole_auto). Pagine finte con la stessa forma di quelle vere, senza rete."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circuiti as C, locali_sito as LS, regole_auto as RA  # noqa: E402,E401


def prende(r): return [(x["titolo"], x["data"], x["ora"], x["sede"]) for x in r]


# Sardegna: senza anno vale il primo giorno dopo la pubblicazione; due sere; sala fra parentesi; trattino attaccato
S = json.dumps([{"link": "https://www.cedacsardegna.it/x/", "date": "2026-10-05T10:00:00", "title": {"rendered": "Il gelo"}, "content": {"rendered":
     "<p>[et_pb_tab]<span>\u2666 </span>Carbonia, Teatro Centrale &#8211; 15 dicembre ore 20.30</p><p>\u2666 Sanluri, Teatro Akinu Congia- 12 gennaio ore 20.30</p>"
     "<p>\u2666 Cagliari, Teatro Massimo (sala M1), 6 e 7 aprile ore 20.30 [/et_pb_tab] testo</p><p>\u2666 Oristano, Teatro Garau &#8211; 14 novembre 2026 ore 21</p>"}}])
r = C.cedac([S])
assert prende(r) == [("Il gelo", "2026-12-15", "20:30", "Teatro Centrale, Carbonia"), ("Il gelo", "2027-01-12", "20:30", "Teatro Akinu Congia, Sanluri"),
                     ("Il gelo", "2027-04-06", "20:30", "Teatro Massimo, Cagliari"), ("Il gelo", "2027-04-07", "20:30", "Teatro Massimo, Cagliari"),
                     ("Il gelo", "2026-11-14", "21:00", "Teatro Garau, Oristano")], prende(r)

# Puglia: la recita delle 10:30 di un lunedì è per le scuole
P = "".join(f'''<div class="event-dates"><ul><li class="single_data"><div class="data_event_single" style="x">{g}<br><strong>H: {o}</strong> </div></li></ul></div>
 <div class="events_dati"><div class="sottosezione" style="x"><em>Anna Rossi</em></div><a class="title_event no-translate" href="https://www.pugliaculture.it/evento/{n}/">{n}</a>
 <a style="x" href="https://www.pugliaculture.it/categoria/prosa/">Prosa</a><strong>Teatro:</strong> <a href="t">Teatro Verdi</a> - <a href="c">San Severo</a></div><div class="event-details">'''
            for g, o, n in (("martedì 12 gen 2027", "21:00", "uno"), ("lunedì 18 gen 2027", "10:30", "scuole")))
r = C.leggi("puglia", "api", lambda u, d=None: json.dumps([{"link": "https://r/"}]) if u == "api" else P)
assert prende(r) == [("uno", "2027-01-12", "21:00", "Teatro Verdi, San Severo")] and r[0]["chi"] == "Anna Rossi", r

U = '<h4 class="date-card__title h4"><a href="https://u/s/">Antigone</a></h4> <p class="date-card__infos p6">Mar 12 Gen 2027 - 20:45 - Teatro Caio Melisso - Carla Fendi - <em>Spoleto</em></p>'
chiesto = []
r = C.leggi("umbria", "https://u/calendario/", lambda u, d=None: chiesto.append(d) or U)
assert prende(r) == [("Antigone", "2027-01-12", "20:45", "Teatro Caio Melisso - Carla Fendi, Spoleto")] and set(chiesto[0]) == {"from", "to"}, r

A1 = '<a href="https://www.ater.emr.it/it/teatri-e-stagioni/stagione-russi/12">x</a><a href="https://www.ater.emr.it/it/news/art-bonus">n</a>'
A2 = ('<div><img class="x" data-src="https://static.ater.emr.it/assets/a.jpg" alt="Figli" /><h3>Figli</h3><p>Edoardo Pesce</p><p>Correggio (RE), Teatro Asioli</p>'
      '<a href="https://www.ater.emr.it/it/teatri-e-stagioni/stagione-russi/12">Altre informazioni</a><p>Venerdì 20 Novembre 2026</p><p>Ore 20:30</p><p>Sabato 21 Novembre 2026</p><p>Ore 18:00</p><a href="https://b.it/1">Acquista</a></div>')
r = C.leggi("ater", "https://www.ater.emr.it/it", lambda u, d=None: A2 if u.endswith("stagione-russi") else A1)
assert prende(r) == [("Figli", "2026-11-20", "20:30", "Teatro Asioli, Correggio"), ("Figli", "2026-11-21", "18:00", "Teatro Asioli, Correggio")], r
assert r[0]["biglietti"] == "https://b.it/1" and r[0]["chi"] == "Edoardo Pesce", r[0]


def rapp(i, nome, teatro, comune, data="2027-02-19", ora="20.45", web=True):
    return json.dumps({"id": f"{i:08d}-0000-0000-0000-000000000000", "created_at": "a", "updated_at": "b", "name": nome, "orario": ora, "data_rapp": data, "stato_web": web,
                       "ref_spettacolo": {"name": nome, "slug": "s", "compagnia_teatrale": "Compagnia Alfa"}, "teatro_id": {"name": teatro, "comune_web": comune}}, separators=(",", ":"))


r = C.arteven(["<script>x([" + ",".join([rapp(1, "UNO", "TEATRO VILLA DEI LEONI - MIRA (VE)", "Mira"), rapp(2, "DUE", "TEATRO COMUNALE (SALA MAGGIORE) - VICENZA (VI)", None),
               rapp(3, "TRE", "PORTO TOLLE - TEATRO PARROCCHIALE DI SCARDOVARI (RO)", None), rapp(4, "NO", "TEATRO X - MIRA (VE)", "Mira", web=False)]) + "])</script>"])
assert [x["sede"] for x in r] == ["Teatro Villa dei Leoni, Mira", "Teatro Comunale, Vicenza", "Teatro Parrocchiale di Scardovari, Porto Tolle"], [x["sede"] for x in r]

# in provincia: solo i suoi comuni; due comuni vicini nel tempo non sono repliche, due sere nello stesso teatro sì
import datetime  # noqa: E402
g = lambda n: datetime.date.today() + datetime.timedelta(days=n)  # noqa: E731
LS._CIRCUITI["cedac"] = [C.serata("Basta poco", g(10), "20:30", "https://f/", "Teatro Centrale", "Carbonia"), C.serata("Basta poco", g(11), "20:30", "https://f/", "Teatro Comunale", "San Gavino Monreale"),
                         C.serata("Basta poco", g(12), "20:30", "https://f/", "Teatro Comunale", "San Gavino Monreale"), C.serata("Basta poco", g(13), "20:30", "https://f/", "Teatro Garau", "Oristano")]
ev, esito = LS.leggi({"nome": "CeDAC", "metodo": "circuito", "circuito": "cedac", "url": "https://www.cedacsardegna.it/", "citta": "su", "luogo_da_evento": True, "comune_obbligatorio": True})
assert esito == "ok" and [(e["comune"], e["data"], e["fino"]) for e in ev] == [("Carbonia", g(10).isoformat(), g(10).isoformat()), ("San Gavino Monreale", g(11).isoformat(), g(12).isoformat())], (esito, ev)

# lo stesso teatro scritto in modi diversi; il «Teatro Comunale» di un comune non è quello di un altro
G = {("Teatro Asioli", "Correggio"): 3, ("Teatro Comunale Città di Vicenza", "Vicenza"): 9, ("Teatro Civico", "Schio"): 2, ("Teatro Toniolo di Mestre", "Venezia"): 1, ("Teatro Toniolo", "Venezia"): 4}
for nome, com, atteso in (("Teatro Bonifazio Asioli", "Correggio", "Teatro Asioli"), ("Teatro Comunale", "Vicenza", "Teatro Comunale Città di Vicenza"), ("Teatro Comunale", "Thiene", "Teatro Comunale di Thiene"),
                          ("Teatro Civico", "Schio", "Teatro Civico"), ("Teatro Toniolo", "Venezia", "Teatro Toniolo"), ("Teatro Garau", "Oristano", "Teatro Garau"), ("Teatro Comunale di Russi", "Russi", "Teatro Comunale di Russi")):
    assert RA.luogo_del_circuito(nome, com, G) == atteso, (nome, com, RA.luogo_del_circuito(nome, com, G))
assert not RA.stesso_teatro("Teatro Civico", "Teatro Civico Oriana Fallaci", "Ozieri") and RA.stesso_teatro("Teatro Oriana Fallaci", "Teatro Civico Oriana Fallaci", "Ozieri")
f = RA.frase_circuito({"titolo": "Uno", "data": "2027-01-08", "fino": "2027-01-08", "ora": "20:45", "chi": "Anna Rossi"}, "Auditorium Comunale", "Assemini", "Coda.")
assert f == "In scena Anna Rossi, all'Auditorium Comunale, ad Assemini, venerdì 8 gennaio alle 20:45. Coda.", f
assert "dal 12 al 14 gennaio" in RA.frase_circuito({"titolo": "U", "data": "2027-01-12", "fino": "2027-01-14", "chi": "regia X"}, "Teatro Comunale di Thiene", "Thiene", "")
e = {"luogo": "Teatro Feronia", "citta": "Macerata"}
assert RA.comune_vero(e, {"luogo": "Teatro Feronia", "citta": "San Severino Marche"}, "Macerata") and e["citta"] == "San Severino Marche"
assert not RA.comune_vero({"luogo": "Teatro Lauro Rossi", "citta": "Macerata"}, {"luogo": "Teatro Vaccaj", "citta": "Tolentino"}, "Macerata")
Q = {("Teatro Vaccaj", "Tolentino"), ("Teatro Comunale", "Carpi"), ("Teatro Verdi", "Pollenza"), ("Teatro Verdi", "Macerata")}
assert RA.comune_dal_luogo("Teatro Vaccaj", "Macerata", "Macerata", Q) == "Tolentino" and RA.comune_dal_luogo("Teatro Comunale", "Modena", "Modena", Q) == "Modena"
assert RA.comune_dal_luogo("Teatro Astra", "Vicenza", "Vicenza", {("Teatro Astra", "Schio")}) == "Vicenza"
assert RA.comune_dal_luogo("Teatro Verdi", "Macerata", "Macerata", Q) == "Macerata"
for a, b in (("VE NE DICO QUATTRO", "Ve ne Dico Quattro"), ("IL RITRATTO DI DORIAN GRAY", "Il Ritratto di Dorian Gray"), ("RICCARDO III", "Riccardo III"), ("L’ATTRICE", "L’Attrice"),
             ("Onora i padri– Una nuova Satira", "Onora i padri – Una nuova Satira"), ("Napoleon- Il fantasma", "Napoleon. Il fantasma"), ("MOLIÈRE. L’arte della beffa", "Molière. L’arte della beffa"), ("DITEGLI SEMPRE DI SÌ", "Ditegli Sempre di Sì"),
             ("Al Cavallino Bianco", "Al Cavallino Bianco"), ("Win for life", "Win for life"), ("ARIANNA E TESEO. UNA STORIA", "Arianna e Teseo. Una Storia"), ("Caravaggio – di chiaro", "Caravaggio. Di chiaro")):
    assert C.titolo(a) == b, (a, C.titolo(a))
print("prova_circuiti: riuscita")
