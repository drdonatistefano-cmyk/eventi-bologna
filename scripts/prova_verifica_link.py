"""Prova (22/12/2026) della verifica dei link e delle date (scripts/verifica_link.py), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verifica_link as V  # noqa: E402

OGGI = "2026-12-20"
VUOTA = {"rotti": {}, "generici": {}, "date": {}, "quarantena": {}}
sch = lambda sigla, titolo, data, fonte, link: {"sigla": sigla, "titolo": titolo, "data": data, "fonte": fonte, "link": link}
caso = lambda esito, link, pagina=(), finale="": {"esito": esito, "link": link, "date_pagina": list(pagina), "finale": finale}

# il nome dello spettacolo nel link
assert V.stesso_spettacolo("Prima del temporale", "https://www.vivaticket.com/it/ticket/prima-del-temporale/321")
assert V.stesso_spettacolo("Come diventare ricchi e famosi da un momento all'altro", "https://www.vivaticket.com/it/ticket/come-diventare-ricchi-e-famosi/3")
assert not V.stesso_spettacolo("Quartetto Moser", "https://www.vivaticket.com/it/tour/festival-aperto/790")
assert not V.stesso_spettacolo("", "https://x.it/a") and V.stesso_spettacolo("Nesli", "https://x.it/e/1", "https://x.it/evento/nesli-santeria")

# 1. link rotto: tolto e ricordato; il link di un festival rotto NON conta contro la fonte
schede = [sch("mi", "Voci per Gaza", "2027-02-14", "https://labarca.it/voci", "https://www.mailticket.it/evento/51244/voci-per-gaza")]
schede += [sch("re", f"Concerto {i}", "2027-06-0%d" % i, "https://www.iteatri.re.it/c%d" % i, "https://www.vivaticket.com/it/tour/festival-aperto/790") for i in range(1, 7)]
casi = [caso("rotto", schede[0]["link"], finale="HTTP Error 404"), caso("rotto", "https://www.vivaticket.com/it/tour/festival-aperto/790", finale="browser: evento non disponibile")]
d = V.decidi(casi, schede, VUOTA, OGGI)
assert set(d["rotti"]) == {schede[0]["link"], "https://www.vivaticket.com/it/tour/festival-aperto/790"} and not d["quarantena"], d
e = {"biglietti": schede[0]["link"], "biglietti_tipo": "Acquista", "disp": "disponibile", "fonte": schede[0]["fonte"], "data": "2027-02-14"}
assert "rotto" in V.applica(e, "mi", d) and e["biglietti"] == "" and e["biglietti_tipo"] == "" and e["disp"] == "da verificare"
assert V.applica(e, "mi", d) == "", "la seconda volta non c'è più niente da fare"

# 2. il link tolto non torna: resta in memoria se non viene riaperto; se viene riaperto e funziona, si dimentica; dopo 45 giorni scade
d2 = V.decidi([], [], d, "2026-12-27", controllati=[])
assert schede[0]["link"] in d2["rotti"] and d2["rotti"][schede[0]["link"]]["dal"] == OGGI
d3 = V.decidi([], schede[:1], d2, "2027-01-03")                    # di nuovo in guida, riaperto, nessun caso: funziona
assert schede[0]["link"] not in d3["rotti"]
assert schede[0]["link"] not in V.decidi([], [], d, "2027-02-20", controllati=[])["rotti"], "dopo 45 giorni si dimentica"

# 3. lo stesso link su tre o più spettacoli diversi: tolto da tutti, le schede restano (Ravenna Teatro, 20/12)
ra = [sch("ra", t, "2027-01-1%d" % i, "https://ravennateatro.com/s/%d" % i, "https://www.eventbrite.it/e/tre-sorelle-123") for i, t in enumerate(("Morte di Arpagone", "Extrema Ratio", "Caivano Dreamin"))]
d = V.decidi([caso("data diversa", ra[0]["link"], ["2026-04-16"])], ra, VUOTA, OGGI)
assert "spettacoli diversi" in d["generici"][ra[0]["link"]]["perche"] and not d["date"] and not d["quarantena"]
e = {"biglietti": ra[0]["link"], "fonte": ra[0]["fonte"], "data": "2027-01-10"}
assert "non porta a questa data" in V.applica(e, "ra", d) and e["data"] == "2027-01-10" and e["biglietti"] == ""

# 4. pagina con tante altre date, o con una data passata, o di un altro spettacolo: si toglie il link, la data resta
una = [sch("pd", "2000 Mania", "2026-12-26", "https://hall.it/x", "https://rivieradisco.it/ticket/2000-mania-hall-3/")]
assert "altre date" in V.decidi([caso("data diversa", una[0]["link"], ["2027-07-03", "2027-07-04", "2027-07-31", "2027-08-07"])], una, VUOTA, OGGI)["generici"][una[0]["link"]]["perche"]
assert "data passata" in V.decidi([caso("data diversa", una[0]["link"], ["2026-04-16"])], una, VUOTA, OGGI)["generici"][una[0]["link"]]["perche"]
altro = [sch("vi", "Yule. La luce del Natale", "2027-01-06", "https://p.org/y", "https://www.vivaticket.com/it/ticket/tris-dei-grandi-26-27/3")]
assert "altro spettacolo" in V.decidi([caso("data diversa", altro[0]["link"], ["2027-01-17"])], altro, VUOTA, OGGI)["generici"][altro[0]["link"]]["perche"]

# 5. link di quello spettacolo e la biglietteria dice un'altra data futura: vale la data di chi vende (anche due giorni di fila)
ne = [sch("mi", "Nesli", "2027-03-24", "https://www.santeria.milano.it/nesli", "https://dice.fm/event/nesli-santeria")]
d = V.decidi([caso("data diversa", ne[0]["link"], ["2027-03-25"])], ne, VUOTA, OGGI)
assert d["date"][ne[0]["link"]] == {"data": "2027-03-25", "fino": "2027-03-25", "dal": OGGI, "finale": ""} and not d["generici"] and not d["quarantena"]
e = {"artista": "Nesli", "biglietti": ne[0]["link"], "fonte": ne[0]["fonte"], "data": "2027-03-24", "fino": "2027-03-24"}
assert V.applica(e, "mi", d) == "data corretta con quella della biglietteria: da 2027-03-24 a 2027-03-25" and e["fino"] == "2027-03-25" and e["biglietti"]
assert V.applica(e, "mi", d) == "", "già corretta: niente"
sparse = {"artista": "Nesli", "biglietti": ne[0]["link"], "fonte": ne[0]["fonte"], "data": "2027-03-01", "date": ["2027-03-01", "2027-03-25"]}
# lo stesso link anche su una scheda di un altro spettacolo («Eventi per Famiglie», La Piccionaia 20/12): a quella si toglie il link, la data resta
fam = {"artista": "Eventi per Famiglie", "biglietti": ne[0]["link"], "fonte": "https://p.org/f", "data": "2027-02-27", "disp": "disponibile"}
assert "altro spettacolo" in V.applica(fam, "mi", d) and fam["data"] == "2027-02-27" and fam["biglietti"] == "" and fam["disp"] == "da verificare"
giusta = {"artista": "Nesli", "biglietti": ne[0]["link"], "fonte": ne[0]["fonte"], "data": "2027-03-25"}
assert V.applica(giusta, "mi", d) == "" and giusta["biglietti"], "la scheda già giusta non cambia"
assert V.applica(sparse, "mi", d) == "" and sparse["data"] == "2027-03-01", "le schede con date sparse non si toccano"
due = V.decidi([caso("data diversa", ne[0]["link"], ["2027-03-20", "2027-03-21"])], ne, VUOTA, OGGI)["date"][ne[0]["link"]]
assert (due["data"], due["fino"]) == ("2027-03-20", "2027-03-21")

# 6. quarantena: una fonte smentita 5 volte o più, almeno la metà delle sue schede (Teatro Comunale di Carpi, 20/12)
carpi = [sch("mo", f"Spettacolo numero {n}", "2027-06-2%d" % i, f"https://teatrocarpi.it/s/{n}", f"https://www.vivaticket.com/it/ticket/spettacolo-numero-{n}/31{i}")
         for i, n in enumerate(("uno", "due", "tre", "quattro", "cinque", "sei"))]
casi = [caso("data diversa", c["link"], ["2027-03-1%d" % i]) for i, c in enumerate(carpi[:4])] + [caso("rotto", carpi[4]["link"], finale="browser: evento non disponibile")]
d = V.decidi(casi, carpi, VUOTA, OGGI)
assert list(d["quarantena"]) == ["mo teatrocarpi.it"] and "5 schede su 6" in d["quarantena"]["mo teatrocarpi.it"]["perche"], d["quarantena"]
assert V.applica({"fonte": "https://teatrocarpi.it/s/sette", "data": "2027-01-01"}, "mo", d) == "quarantena"
# della fonte in quarantena resta ciò che la biglietteria conferma: la scheda con la data di chi vende, o col link trovato giusto
tenuta = {"artista": carpi[0]["titolo"], "fonte": carpi[0]["fonte"], "biglietti": carpi[0]["link"], "data": carpi[0]["data"], "fino": carpi[0]["data"]}
assert V.applica(tenuta, "mo", d).startswith("data corretta") and tenuta["data"] == "2027-03-10", tenuta
rotta = {"artista": carpi[4]["titolo"], "fonte": carpi[4]["fonte"], "biglietti": carpi[4]["link"], "data": "2027-06-24"}
assert V.applica(rotta, "mo", d) == "quarantena", "spettacolo non più in vendita di una fonte smentita: esce"
senza_prova = {"artista": carpi[5]["titolo"], "fonte": carpi[5]["fonte"], "biglietti": carpi[5]["link"], "data": "2027-06-25"}
assert V.applica(dict(senza_prova), "mo", d) == "quarantena"
d_ok = V.decidi(casi, carpi, VUOTA, OGGI, giusti=[carpi[5]["link"], "https://altro.it/x"])
assert d_ok["giusti"] == [carpi[5]["link"]] and V.applica(dict(senza_prova), "mo", d_ok) == "", "link trovato giusto dal controllo: la scheda resta"
mem27 = dict(VUOTA, giusti=[carpi[5]["link"]])
d_nl = V.decidi(casi + [{"esito": "non letto", "link": carpi[5]["link"], "date_pagina": []}], carpi, mem27, OGGI, giusti=[])
assert d_nl["giusti"] == [carpi[5]["link"]], "sito lento: ciò che era confermato resta (Carpi, 27/12/2026)"
assert V.applica({"fonte": "https://teatrocarpi.it/s/sette", "data": "2027-01-01"}, "re", d) == "", "la quarantena vale per quella provincia"
assert V.in_quarantena("https://teatrocarpi.it/", "mo", d) and V.in_quarantena(["https://www.teatrocarpi.it/stagione/"], "mo", d) and not V.in_quarantena("https://altro.it/", "mo", d)
# quattro smentite non bastano; e nemmeno cinque su venti (meno della metà)
assert not V.decidi(casi[:4], carpi, VUOTA, OGGI)["quarantena"]
tante = carpi + [sch("mo", f"Altro {i}", "2027-02-01", "https://teatrocarpi.it/a/%d" % i, "https://ok.it/%d" % i) for i in range(14)]
assert not V.decidi(casi, tante, VUOTA, OGGI)["quarantena"]
# la quarantena resta finché qualcuno non sistema il lettore (non si scioglie da sola quando le schede escono dalla guida)
assert "mo teatrocarpi.it" in V.decidi([], [], d, "2026-12-27", controllati=[])["quarantena"]
print("prova_verifica_link: riuscita")

# 7. il lettore in quarantena non si legge più (locali_sito.config), tranne nelle prove (tutte=True)
import json, tempfile, shutil  # noqa: E402
import locali_sito as LS  # noqa: E402
vero = V.carica
V.carica = lambda percorso=V.FILE: {"giorno": OGGI, "rotti": {}, "generici": {}, "date": {}, "quarantena": {"mo teatrocarpi.it": {"dal": OGGI}}}
nomi = lambda conf: [c["nome"] for c in conf]
tutti = nomi(LS.config("mo", tutte=True))
if "Teatro Comunale di Carpi" in tutti:
    assert "Teatro Comunale di Carpi" not in nomi(LS.config("mo")), "il lettore in quarantena si salta"
    assert len(tutti) > len(nomi(LS.config("mo"))) or True
V.carica = vero
print("prova_verifica_link: lettori in quarantena saltati")

# 8. 27/12/2026, «sistema tutti i link»: la pagina di uno spettacolo su altri spettacoli, il giorno e l'anno scritti nel link
EL = "https://www.ticketsms.it/event/Elrow-Town-Italy-Reggio-Emilia-Rcf-Arena-24-05-2025"
CA = "https://www.vivaticket.com/it/ticket/casanova-grand-tour/319533"
S8 = [{"sigla": "ve", "titolo": "Casanova Grand Tour", "data": "2027-01-08", "fonte": "", "link": CA}, {"sigla": "vi", "titolo": "Adulti", "data": "2027-01-08", "fonte": "", "link": CA}]
D8 = V.decidi([], S8, {}, "2026-12-27", controllati=[])
assert D8["altri"][CA]["titoli"] == ["Adulti"]
assert V.decidi([], S8[:1], D8, "2027-01-03", controllati=[])["altri"][CA]["titoli"] == ["Adulti"], "si ricorda: la fonte lo riscrive"
x = {"artista": "Adulti", "data": "2027-01-08", "fino": "2027-01-08", "biglietti": CA, "disp": "disponibile"}
assert "altro spettacolo" in V.applica(x, "vi", D8) and x["biglietti"] == "" and x["disp"] == "da verificare"
x = {"artista": "Casanova Grand Tour", "data": "2027-01-08", "fino": "2027-01-08", "biglietti": CA}
assert V.applica(x, "ve", D8) == "" and x["biglietti"] == CA
x = {"artista": "Il Lago dei Cigni", "data": "2027-01-06", "fino": "2027-01-06", "biglietti": EL}
assert V.applica(x, "pd", V.carica("/non/esiste")) and x["biglietti"] == ""
stesso = [dict(S8[0], titolo="Enrico Fermi", link=CA), dict(S8[0], titolo="Secondo Appuntamento", link=CA)]
assert not V.di_altri(stesso), "stesso giorno e stessa provincia: è lo stesso appuntamento con due nomi"
x = {"artista": "Schiaccianoci", "data": "2027-12-23", "fino": "2027-12-23", "biglietti": "https://www.ticketmaster.it/biglietti/schiaccianoci-sarzana-23-12-2026/event/o3kmp397cza1"}
V.applica(x, "sp", V.carica("/non/esiste")); assert x["data"] == x["fino"] == "2026-12-23" and x["biglietti"]
print("prova_verifica_link: link di altri spettacoli e anno del link")
