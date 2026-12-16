"""Prova (16/12/2026, Stefano 12:48: «riverifica tutto, vedi bene la classificazione tra spettacoli mostre club ed incontri,
fai un supplemento di verifiche»): regole_auto.genere_evento e regole_auto.non_spettacolo sui titoli veri trovati nei
calendari del percorso inverso; aggiorna.numeri_romani; i calendari accesi in dati/locali_sito.json e dati/musei_sito.json
hanno i campi giusti."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
sys.argv = sys.argv[:1]
import regole_auto as RA
import aggiorna as A
F = []
TIPO_G = {"Rock": "Concerto rock", "Jazz": "Concerto jazz", "Pop e altra musica": "Concerto", "Classica": "Concerto",
          "Teatro": "Spettacolo", "Serate e club": "Serata"}
mb = lambda t: ""   # nessuna domanda a MusicBrainz nella prova


def prova(nome, cond):
    print(("ok    " if cond else "FALLITA ") + nome)
    if not cond: F.append(nome)


def g(titolo, c, descr=""):
    return RA.genere_evento(c, {"titolo": titolo, "descrizione": descr, "ora": "21:00"}, TIPO_G, mb)


teatro = {"nome": "Teatro", "genere": "Teatro"}
misto = {"nome": "Agenda", "misto": True}
# non sono spettacoli (titoli veri dei calendari del 15/12)
for t in ["Montecassino si illumina: torna “Natale di luce”", "Campi natalizi 2026", "Gita scolastica Agenzia VIC",
          "ACQUISTA BIGLIETTO SAB 19/12/2026", "25 dicembre: il Museo è chiuso", "Ötzi Glacier Tour im Vorwinter",
          "Prenotazione ingresso Museo Villa Bernasconi - ore 10", "Aspettando il Natale 2026 – Mostra mercato dell'artigianato",
          "42° Corso di Alpinismo 2027", "Capodanno al Casinò, cena di gala"]:
    prova(f"non è uno spettacolo: «{t}»", isinstance(g(t, misto), str) and isinstance(g(t, teatro), str))
# restano spettacoli
prova("«Concerto di Natale» resta uno spettacolo", g("Concerto di Natale", teatro) == ("Classica", "Concerto"))
prova("«Christmas Gospel Concert» in un teatro è musica, non Teatro", g("Christmas Gospel Concert 2026 - Tyree Miller", teatro)[0] == "Pop e altra musica")
prova("«Soul Legacy» in un teatro è jazz/soul, non Teatro", g("Soul Legacy", teatro)[0] == "Jazz")
prova("una commedia in un teatro resta Teatro", g("Sei vivo, cretino!", teatro)[0] == "Teatro")
prova("«Pink Floyd 50°» al planetario è rock", g("Pink Floyd 50° The Dark Side of the Moon", {"nome": "P", "misto": True})[0] == "Rock")
prova("agenda mista: un titolo senza segni di spettacolo non entra", g("Dialoghi d'anima", misto) == "genere non riconoscibile")
prova("agenda mista: «concerto dal vivo» nella descrizione entra", not isinstance(g("Silvana Arata", misto, "Concerto dal vivo per voce e pianoforte."), str))
prova("agenda mista: una commedia entra come Teatro", g("La locandiera", misto, "Commedia in due atti.")[0] == "Teatro")
prova("«Indovina Chi Viene a Cena» (ATCL) resta uno spettacolo", not RA.non_spettacolo("Indovina Chi Viene a Cena"))
prova("«Cena con Sorpresa» (ATCL) resta uno spettacolo", not RA.non_spettacolo("Cena con Sorpresa"))
prova("una sfilata di carnevale non è uno spettacolo", RA.non_spettacolo("3° corso mascherato del Carnevale di Viareggio"))
# numeri romani
prova("«Riccardo Iii» → «Riccardo III»", A.numeri_romani("Riccardo Iii") == "Riccardo III")
prova("«Vi aspettiamo» resta com'è", A.numeri_romani("Vi aspettiamo") == "Vi aspettiamo")
# calendari accesi il 16/12
ls = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8"))
ms = json.load(open(os.path.join(R, "dati", "musei_sito.json"), encoding="utf-8"))
for s, nome in (("co", "Teatro Sociale di Como"), ("an", "Fondazione Pergolesi Spontini (Jesi)"), ("lu", "Villa Bertelli"), ("cn", "Filatoio di Caraglio")):
    x = [c for c in ls.get(s, []) if c.get("nome") == nome]
    prova(f"{s}: {nome} acceso con metodo e comune", len(x) == 1 and bool(x[0].get("metodo")) and bool(x[0].get("comune")))
    prova(f"{s}: {nome} ha il genere o è un'agenda mista", len(x) == 1 and (x[0].get("genere") or x[0].get("misto")))
prova("si: Museo Crociani acceso fra i musei", any(c.get("nome") == "Museo Civico e Pinacoteca Crociani" for c in ms.get("si", [])))
if F:
    print(f"\n{len(F)} prove fallite"); sys.exit(1)
print("prova_classificazione_luoghi: riuscita")
