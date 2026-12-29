"""Prova: solo link di chi vende davvero (11/12/2026, verifica di Stefano 19:48 su tutti i 5.182 link dei biglietti)."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regole_auto as RA, ticketone_ponte as TP, locali_sito as LS
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori = []
def ok(c, t):
    print(("ok   " if c else "NO   ") + t)
    if not c: errori.append(t)

T = RA.tipo_link_biglietti
for u in ["https://tiktok.com/@xceed.me", "https://www.songkick.com/concerts/43406550-x", "https://calendar.google.com/calendar/render?action=TEMPLATE",
          "https://www.comune.medicina.bo.it/notizia/x", "https://appenninobolognese.cittametropolitana.bo.it/it/eventi/x",
          "https://www.culturabologna.it/objects/x", "https://www.instagram.com/x"]:
    ok(T(u) == "no", f"non vende: {u[:60]}")
for u in ["https://www.teatroallascala.org/", "https://www.piccoloteatro.org/it", "https://tcbo.vivaticket.it/",
          "https://ravenna.tm.vivaticket.com/biglietteria/listaEventiPub.do?codice=opera27",
          "https://www.ticketone.it/city/bologna-218/venue/teatro-duse-16236/"]:
    ok(T(u) == "generico", f"biglietteria generica: {u[:60]}")
for u in ["https://www.ticketone.it/event/cesare-cremonini-amatour-unipol-arena-22087467/", "https://dice.fm/event/6b0181325d97cf00015b16b6",
          "https://www.vivaticket.com/it/ticket/la-stanza-della-musica/321453", "https://xceed.me/it/bologna/event/robot-night/249532",
          "https://www.boxofficelive.it/index.cfm/it/eventi/teatro/DANIELE-NOVARA/"]:
    ok(T(u) == "vende", f"vende: {u[:60]}")
ok(T("") == "", "nessun link")

# i lettori non prendono più il profilo TikTok di Xceed né il calendario Google
h = '<a href="https://tiktok.com/@xceed.me">x</a><a href="https://xceed.me/it/milano/event/serata/123">Biglietti</a>'
ok(LS.link_biglietti(h, "esempio.it") == "https://xceed.me/it/milano/event/serata/123", "Xceed: prende la serata, non il TikTok")
h = '<a href="https://calendar.google.com/calendar/render?details=biglietteria">cal</a>'
ok(LS.link_biglietti(h, "esempio.it") == "", "Verona: il calendario Google non è un link dei biglietti")

# TicketOne a un'altra data
def prod(pid, d, nome, luogo):
    return {"productId": pid, "name": nome, "url": {"domain": "https://www.ticketone.it", "path": f"/event/x-{pid}/"},
            "typeAttributes": {"liveEntertainment": {"startDate": d + "T20:00:00+01:00", "location": {"name": luogo, "city": "Roma"}}}}
G = [{"productGroupId": "g1", "products": [prod("100", "2099-06-04", "DON CHISCIOTTE A Teatro dellOpera di Roma", "Teatro dellOpera di Roma")]},
     {"productGroupId": "g2", "products": [prod("200", "2099-03-24", "Vincenzo Schettini - viaggio al centro della fisica", "Teatro Brancaccio"),
                                          ]},
     {"productGroupId": "g3", "products": [prod("300", "2099-01-10", "Renga", "Teatro Brancaccio"), prod("301", "2099-02-10", "Renga", "Teatro Brancaccio")]}]
ev = [{"id": "a", "artista": "Don Chisciotte", "luogo": "Teatro dell'Opera di Roma", "data": "2098-12-17", "fino": "2098-12-31",
       "biglietti": "https://www.ticketone.it/en/event/don-chisciotte-teatro-dellopera-di-roma-100/?affiliate=FND"},
      {"id": "b", "artista": "Viaggio al Centro della Fisica", "chi": "Graziano Cutrona e Paolo Ruffini", "luogo": "Teatro Brancaccio",
       "data": "2099-01-22", "fino": "2099-01-22", "biglietti": "https://www.ticketone.it/event/x-200/"},
      {"id": "c", "artista": "Live Teatri", "luogo": "Teatro Brancaccio", "data": "2099-02-10", "fino": "2099-02-10",
       "biglietti": "https://www.ticketone.it/event/x-300/"},
      {"id": "d", "artista": "Altro", "luogo": "X", "data": "2099-05-05", "fino": "2099-05-05", "biglietti": "https://www.ticketone.it/event/y-999/"}]
cam, tol = TP.controlla_date(ev, G)
ok(ev[0]["data"] == "2099-06-04" and ev[0]["biglietti"], "Opera: stesso spettacolo e teatro, data presa da chi vende")
ok(ev[1]["biglietti"] == "", "Brancaccio: stesso titolo ma altri interpreti → link tolto")
ok(ev[2]["biglietti"].endswith("x-301/"), "stesso gruppo: passa alla data giusta")
ok(ev[3]["biglietti"].endswith("y-999/"), "prodotto che l'elenco non ha: non si tocca")

# aggiorna.py applica la regola a ogni giro; la pagina dice «Biglietti» solo con un link di vendita
a = open(os.path.join(RADICE, "scripts/aggiorna.py"), encoding="utf-8").read()
ok("_RA.tipo_link_biglietti" in a, "aggiorna.py applica la regola")
s = open(os.path.join(RADICE, "scorri/index.html"), encoding="utf-8").read()
ok(__import__("re").search(r'x\.haBigl===false\?"Informazioni":x\.bigliettiTipo==="Biglietteria"\?.{0,30}Biglietteria.{0,8}:"Biglietti"', s), "pagina: Info senza link di vendita, Biglietteria per i link generici")
# 27/12/2026: --fonti prova la pagina «Informazioni» solo di chi non ha i biglietti
import controlla_biglietti as _CB
ok(_CB.indirizzo({"biglietti": "https://b.it/1", "fonte": "https://f.it/1"}) == "https://b.it/1" and _CB.indirizzo({"biglietti": "https://b.it/1", "fonte": "https://f.it/1"}, True) == ""
   and _CB.indirizzo({"biglietti": "", "fonte": "http://f.it/1"}, True) == "http://f.it/1", "controllo delle fonti: un link per scheda, senza doppioni")
print("prova_link_biglietti: " + ("riuscita" if not errori else f"{len(errori)} errori"))
sys.exit(1 if errori else 0)
