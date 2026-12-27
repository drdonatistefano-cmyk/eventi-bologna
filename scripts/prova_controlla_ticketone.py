"""Prova (27/12/2026) di scripts/controlla_ticketone.py: i link TicketOne giudicati sull'elenco pubblico, senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controlla_ticketone as T
def P(i, d, nome="Mario Rossi - Tour", luogo="Teatro Esempio", stato="Available", citta="Bologna"): return {"id": i, "gruppo": "9", "data": d, "nome": nome, "gruppo_nome": nome, "luogo": luogo, "citta": citta, "stato": stato, "url": f"https://www.ticketone.it/event/x-{i}/"}
def S(link, d="2098-03-10", titolo="Mario Rossi - Tour", fonte="https://www.ticketone.it/x", fino=""): return {"sigla": "bo", "id": "e1", "data": d, "fino": fino or d, "titolo": titolo, "luogo": "Teatro Esempio", "citta": "Bologna", "link": link, "disp": "", "fonte": fonte, "chi": "", "descrizione": ""}
def fai(e, *pp):
    per = {p["id"]: p for p in pp}; es, p = T.giudica(e, per); d = T.decide(e, es, p, list(per.values())) if es != "giusto" else None; return es, (d or {}).get("fai"), d
EV = "https://www.ticketone.it/event/mario-rossi-tour-teatro-esempio-11111111/"
AR = "https://www.ticketone.it/artist/mario-rossi/#calendar-start=2098-03"
assert fai(S(EV), P("11111111", "2098-03-10"))[:2] == ("giusto", None)
assert fai(S(EV + "?affiliate=UR2"), P("11111111", "2098-03-10"))[0] == "giusto"
assert fai(S(EV), P("11111111", "2098-03-10", stato="SoldOut"))[1] == "esaurito"
assert fai(S(EV), P("11111111", "2098-03-10", stato="Cancelled"))[1] == "annullato"
assert fai(S(EV, fonte="https://www.teatroesempio.it/p"), P("11111111", "2098-03-10", stato="Cancelled"))[1] == "non disponibile", "lo dà ancora il teatro: resta, senza link"
assert fai(S(EV), P("11111111", "2098-04-02"))[2] == {"fai": "data", "data": "2098-04-02"}
assert fai(S(EV), P("11111111", "2098-04-02"), P("22222222", "2098-05-02"))[1] == "togli link", "due date: non si sceglie a caso"
assert fai(S(EV), P("33333333", "2098-03-10"))[2] == {"fai": "link", "link": "https://www.ticketone.it/event/x-33333333/"}, "stesso spettacolo con un numero nuovo"
assert fai(S(EV))[1] == "togli link", "con l'elenco intero, ciò che non c'è non si vende"
assert fai(S(AR), P("11111111", "2098-03-10"))[2] == {"fai": "link", "link": "https://www.ticketone.it/event/x-11111111/"}
assert fai(S(AR), P("11111111", "2098-03-10"), P("22222222", "2098-03-10"))[0] == "pagina dell'artista", "due spettacoli lo stesso giorno: resta la pagina"
assert fai(S(AR), P("11111111", "2098-03-10", luogo="Palasport Altrove", citta="Bari"))[1] == "togli link", "altro teatro, altra provincia"
assert fai(S("https://www.ticketone.it/artist/marco-mengoni/", titolo="Allo Sbagliato"))[1] == "togli link"
assert fai(S("https://www.ticketone.it/artist/beatrice-arnera/", titolo="Intanto ti Calmi"), P("5555555", "2098-03-12", "Beatrice Arnera - Intanto ti calmi"))[2] == {"fai": "data", "data": "2098-03-12", "link": "https://www.ticketone.it/event/x-5555555/"}, "la data è di chi vende"
assert fai(S(AR, titolo="Capodanno da Oscar"), P("5555555", "2098-03-12", "Omaggio a Morricone - Musiche da Oscar"))[1] == "togli link", "una parola in comune non basta per cambiare una data"
assert fai(S(AR), P("5555555", "2098-03-10", stato="SoldOut"))[2] == {"fai": "esaurito", "link": "https://www.ticketone.it/event/x-5555555/"}
assert fai(S(AR), P("5555555", "2098-03-10", luogo="Palamostre"))[2]["sala"] == "Palamostre", "stesso giorno e città, altra sala"
assert fai(S(AR, titolo="ORT – Orchestra"), P("5555555", "2098-03-10", "ORT - BLACHER"))[1] == "link"
x = {"biglietti": AR, "data": "2098-03-10", "fino": "2098-03-10", "luogo": "Teatro Verdi", "citta": "Firenze", "indirizzo": "x", "disp": "disponibile"}
T.sale_note = lambda s: {"Teatro di Fiesole": ("Teatro di Fiesole", "Fiesole", "Largo Piero Farulli 1")}
T.applica(x, {T.chiave(AR, "2098-03-10", "Firenze"): {"fai": "sala", "sala": "Teatro di Fiesole", "link": "u"}}, "fi"); assert (x["luogo"], x["citta"], x["biglietti"]) == ("Teatro di Fiesole", "Fiesole", "u")
_o = dict(P("5555555", "2098-03-12", "Il lago dei cigni"), url="https://www.ticketone.it/event/il-lago-compagnia-teatro-esempio-5555555/")
assert fai(S(AR, titolo="Compagnia Teatro Esempio"), _o)[1] == "togli link", "il nome del teatro nell'indirizzo non è il titolo"
assert fai(S(AR, titolo="Fs: In Viaggio"), P("5555555", "2098-03-12", "Monica Calcagni - Il mio viaggio al fianco delle donne"))[1] == "togli link"
assert fai(S(AR, titolo="Paolo Ruffini e Compagnia Mayor Von Frinzius"), P("5555555", "2098-03-10", "Paolo Ruffini - Din Don Down"))[1] == "link"
assert fai(S(AR, titolo="Carlo Rossi in L’esorcismo di Tonino"), P("5555555", "2098-03-10", "Carlo Rossi - L'esorcismo di Tonino"))[1] == "link"
assert fai(S(AR, titolo="Ultimo", fino="2098-03-11"), P("5555555", "2098-03-11", "Ultimo", luogo="Stadio Scoglio"))[1] == "link"
assert fai(S(EV), P("11111111", "2098-03-10", "Mario Rossi - VIP PACKAGE", stato="SoldOut"), P("22222222", "2098-03-10"))[2] == {"fai": "link", "link": "https://www.ticketone.it/event/x-22222222/"}, "esaurito il pacchetto, non il concerto"
e = {"biglietti": EV, "data": "2098-03-10", "fino": "2098-03-10", "citta": "Bologna", "disp": "disponibile"}
k = T.chiave(EV, "2098-03-10", "Bologna")
assert T.applica(dict(e), {k: {"fai": "annullato"}}) == "annullato" and T.applica(dict(e), {}) == ""
x = dict(e); T.applica(x, {k: {"fai": "esaurito"}}); assert x["disp"] == "sold out" and x["biglietti"] == EV
assert T.applica(dict(e, biglietti=EV + "?affiliate=UR2"), {k: {"fai": "annullato"}}) == "annullato", "stesso biglietto col codice affiliato"
assert T.applica(dict(e, biglietti="https://www.rimborsi-ticketone.it/"), {}) == "annullato"
# 27/12/2026, «sistema tutti i link»
assert fai(S(EV), P("11111111", "2098-03-10", "Mario Rossi - Vip Package"), P("22222222", "2098-03-10"))[2] == {"fai": "link", "link": "https://www.ticketone.it/event/x-22222222/"}, "il link vendeva il pacchetto"
assert fai(S(EV), P("11111111", "2098-03-10", "PARCHEGGIO Teatro Esempio - Mario Rossi"))[:2] == ("pacchetto", None)
assert fai(S(AR), P("11111111", "2098-03-10", "PARCHEGGIO Teatro Esempio - Mario Rossi Tour"))[1] == "togli link", "mai il parcheggio al posto del biglietto"
c = dict(S(AR), citta="Casalecchio di Reno")
assert T.diretto(c, [dict(P("11111111", "2098-03-10"), provincia="BO")]) and not T.diretto(c, [dict(P("11111111", "2098-03-10"), provincia="MI")]), "stessa sala, comune scritto in un altro modo"
assert "v1/products" in T.API, "v2/productGroups mostra 5 date per artista: le altre risultavano «non trovate»"
print("prova_controlla_ticketone: riuscita")
assert fai(S(EV, titolo="Mario Rossi (terza data)"), P("11111111", "2098-03-10", "Mario Rossi - Vip Package"), P("22222222", "2098-03-10", "Mario Rossi", stato="SoldOut"))[2] == {"fai": "esaurito", "link": "https://www.ticketone.it/event/x-22222222/"}, "esaurito il biglietto normale: si dice"
x = dict(e); T.applica(x, {k: {"fai": "esaurito", "link": "https://www.ticketone.it/event/x-22222222/"}}); assert x["disp"] == "sold out" and "22222222" in x["biglietti"]
assert T.PACCHETTO.search("UPGRADE - Bianca Del Rio") and T.PACCHETTO.search("Moda' - Early Entry Package")
print("link del pacchetto: riuscita")
import re
_a = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "aggiorna.py"), encoding="utf-8").read()
exec(_a[_a.index("def titolo_finto"):_a.index("def stesso_spettacolo")])
assert titolo_finto({"artista": "Teatro Dal Verme", "luogo": "Teatro Dal Verme"}) and titolo_finto({"artista": "Dal 1854 nel cuore di Firenze", "luogo": "x"})
assert not titolo_finto({"artista": "Mitiko", "luogo": "Mitiko"}) and not titolo_finto({"artista": "Al Cavallino Bianco", "luogo": "Teatro Cavallino Bianco"})
print("titoli finti: riuscita")
