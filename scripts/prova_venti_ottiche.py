"""Prova (25/12/2026, Stefano: «cerca ogni errore possibile… sotto almeno 20 punti di vista») degli errori trovati quel giorno:
date del modello del sito prese per la data dell'evento, schede mai aggiornate né tolte, siti abbinati al luogo sbagliato, voci
che non sono eventi, lettere accentate perse, segni invisibili, link d'acquisto tecnici. Senza rete."""
import ast, datetime, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import locali_sito as LS, regole_auto as RA, visite_partner as VP  # noqa: E402
oggi = datetime.date.today(); MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
g = lambda n: oggi + datetime.timedelta(days=n); it = lambda d: f"{d.day} {MESI[d.month - 1]} {d.year}"

# 1. il riquadro uguale in tutte le pagine non è la data dell'evento; chi non ha una data sua non entra e viene segnalato
# 26/12/2026: il riquadro finto non comincia a San Silvestro o a Capodanno, giorni che date_del_modello lascia stare apposta
B = next(n for n in (5, 7) if g(n).strftime("%m-%d") not in ("12-31", "01-01"))
base = "https://teatro.example/"; riq = f"<div>In evidenza: Gala dal {it(g(B))} al {it(g(9))}</div>"
P = {base: "".join(f'<a href="/spettacolo/s{i}/">s</a>' for i in range(5))}
for i in range(4): P[f"{base}spettacolo/s{i}/"] = f"<h1>Commedia numero {'abcd'[i]*4}</h1>{riq}<p>In scena il {it(g(20 + i))} ore 21:00</p>"
P[base + "spettacolo/s4/"] = f"<h1>Senza giorno scritto</h1>{riq}<p>Date da annunciare</p>"
veri = LS.get, LS.permesso, LS.RICORDO
LS.get, LS.permesso, LS.RICORDO = (lambda u, n=0: (u, P.get(u, ""))), (lambda u: True), ""
try:
    c = {"nome": "Teatro", "url": base, "metodo": "elenco", "link": r"/spettacolo/", "scopri": False}
    ev = LS.m_elenco(c)
    assert [e["data"] for e in ev] == [g(20 + i).isoformat() for i in range(4)] and all(e["ora"] == "21:00" for e in ev), ev
    assert c["_senza_data"] == [(base + "spettacolo/s4/", g(B).isoformat())], c["_senza_data"]
    # la data in fondo all'indirizzo vale più del riquadro (Club Modà: «…-sabato-26-12-26»)
    d = g(12); u = f"{base}spettacolo/festa-{d:%d-%m-%y}/"
    P[base] += f'<a href="{u}">f</a>'; P[u] = f"<h1>Festa grande</h1>{riq}"
    assert [e["data"] for e in LS.m_elenco(c) if e["fonte"] == u] == [d.isoformat()]
    # 28/12/2026: il giorno del riquadro è quello vero di UNO spettacolo (Palladium): la sua pagina lo scrive una volta in più → resta
    uno = f"<div>Prossimo spettacolo: Gala {it(g(B))}</div>"
    P.clear(); P[base] = "".join(f'<a href="/spettacolo/r{i}/">s</a>' for i in range(5))
    for i in range(4): P[f"{base}spettacolo/r{i}/"] = f"<h1>Commedia {'abcd'[i]*4}</h1>{uno}<p>Date da annunciare</p>"
    P[base + "spettacolo/r4/"] = f"<h1>Gala</h1>{uno}<p>Il {it(g(B))} ore 17:00</p>"
    ev = LS.m_elenco(c)
    assert [(e["fonte"], e["data"]) for e in ev] == [(base + "spettacolo/r4/", g(B).isoformat())], ev
    assert len(c["_senza_data"]) == 4 and base + "spettacolo/r4/" not in {u for u, _ in c["_senza_data"]}, c["_senza_data"]
finally: LS.get, LS.permesso, LS.RICORDO = veri
assert LS.date_del_modello([("2027-05-03", "2027-05-03")] * 2 + [("2027-05-04", "2027-05-04")]) == set(), "due pagine non bastano"
assert LS.date_del_modello([("2027-01-14", "2027-01-14", "10:30")] * 4 + [(f"2027-02-{i:02d}",) * 2 + ("21:00",) for i in range(1, 29)]) == {("2027-01-14", "2027-01-14")}
assert LS.date_del_modello([("2026-12-31", "2026-12-31", "22:00")] * 5) == set(), "a San Silvestro più sale hanno davvero più spettacoli"
assert LS.giorni_scritti("Age Pride • 31 Dic 2026, dal 2 al 5 gennaio e 6/1") >= {(12, 31), (1, 5), (1, 6)}
# Casa del Jazz: il giorno vero di ognuno sta anche nel riquadro delle altre pagine, ma ognuna ha il suo per primo → restano
P2 = {base: "".join(f'<a href="/spettacolo/j{i}/">s</a>' for i in range(5))}
for i in range(5): P2[f"{base}spettacolo/j{i}/"] = f"<h1>Quartetto {'abcde'[i]*4}</h1><p>{it(g(3 + i))}</p>" + "".join(f"<li>{it(g(3 + k))}</li>" for k in range(5))
LS.get, LS.permesso, LS.RICORDO = (lambda u, n=0: (u, P2.get(u, ""))), (lambda u: True), ""
try: assert [e["data"] for e in LS.m_elenco(dict(c))] == [g(3 + i).isoformat() for i in range(5)]
finally: LS.get, LS.permesso, LS.RICORDO = veri
assert LS.data_indirizzo("https://x.it/evento/capodanno-2027/") == "" and LS.data_indirizzo("https://x.it/e/99-99-26") == ""

# 2. codifica vera, segni invisibili, link tecnici
assert LS.decodifica("mercoledì 6, il M° attività".encode("cp1252")) == "mercoledì 6, il M° attività"
assert LS.decodifica("già sabato è così".encode("utf-8")) == "già sabato è così"
assert LS.pulisci_titolo("Un Gioco da Ragaz\u00adzi")[0] == "Un Gioco da Ragazzi" and LS.pulisci_titolo("Amle&shy;ti&shy;no")[0] == "Amletino"
assert LS.link_biglietti('<a href="https://d.it/wp-json/tribe/tickets/v1/">x</a><a href="https://www.vivaticket.com/it/ticket/a/1">y</a>', "www.d.it") == "https://www.vivaticket.com/it/ticket/a/1"

# 2 bis. l'anno si capisce dal giorno della settimana; l'ora scritta nel testo; gli orari della cassa non sono una descrizione
LS.OGGI, _o = "2026-12-25", LS.OGGI
try:
    assert LS.date_testo("Venerdì 09 Maggio ore 21:00")[0] == "2025-05-09", LS.date_testo("Venerdì 09 Maggio")
    assert LS.date_testo("sabato 16 gennaio ore 21:00") == ("2027-01-16", "2027-01-16", "21:00")
    assert LS.date_testo("Giovedì 31 dicembre, ore 22")[0] == "2026-12-31" and LS.date_testo("10 gennaio ore 20.30") == ("2027-01-10", "2027-01-10", "20:30")
finally: LS.OGGI = _o
assert RA.ora_dal_testo("In scena sabato alle ore 21, ingresso libero") == "21:00" and RA.ora_dal_testo("Concerto, ore 20.30.") == "20:30"
assert RA.ora_dal_testo("Apertura porte ore 20, inizio ore 21") == "" and RA.ora_dal_testo("ore 17 e ore 21") == "" and RA.ora_dal_testo("dalle ore 10") == ""
assert RA.pulisci_descrizione("La biglietteria del Teatro Abeliano è in funzione nei seguenti orari: dal martedì") == ""

import descrizioni_gemelle as DG  # noqa: E402
assert not DG.buona({"artista": "Penelope", "descrizione": "La biglietteria del Teatro Abeliano è in funzione nei seguenti orari: dal martedì al venerdì dalle 18."}), "non si ricopia da un'altra pagina"

# 3. voci che non sono eventi (e quelle simili che lo sono)
for t in ("Parcheggio Ufficiale", "Parcheggio AC/DC Imola", "Carnet free", "Abbonamento 6 spettacoli", "Biglietti Stagione 26/27", "Documenti allegati", "Capodanno Chiuso", "Visite Guidate",
          "Orchestra i Pomeriggi Musicali - Abbonamenti 2026/2027", "Alguer Summer Festival - Parcheggio Anfiteatro Ivan Graziani"): assert RA.tipo_non_spettacolo(t) == "altro", t
for t in ("Sinfonica fuori abbonamento", "Cinema chiuso per ferie d'amore", "A porte chiuse", "La Penultima Cena", "Parcheggio a ore"[:0] or "Il parcheggiatore"): assert RA.tipo_non_spettacolo(t) == "", t
for t in ("Concerto di Natale dei giovani", "Workshop di Litografia", "Steve McCurry - Workshop Spirituality"): assert RA.non_mostra(t), t
for t in ("La Natività nel corso dei secoli", "Concerto di Natale - Mostra «Feste di ieri»", "Elisa Montessori. Nel corso del tempo", "Lungo il corso del Serchio"): assert not RA.non_mostra(t), t
m = {"verona": ("Verona", "vr"), "opera": ("Opera", "mi")}
assert VP.dove("verona", "opera-concert-in-verona-palace", m, {"verona": 50}) == ("Verona", "vr")

# 4. le schede già in guida seguono la loro pagina: data spostata, ora trovata, annullato e data non sua
src = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "riconcilia")
D = lambda n: g(n).isoformat(); F = base + "spettacolo/"
s = lambda k, d, **x: {"data": D(d), "fino": D(x.get("f", d)), "ora": x.get("ora", "n.d."), "artista": k, "luogo": "Teatro", "fonte": F + k}
ev = [s("spostato", 10), s("senzaora", 11), s("annullato", 12), s("nonsua", 13), s("altrafonte", 14), s("periodo", 15, f=30), {**s("elenco", 16), "fonte": base}, s("replica", 17), s("replica", 18), s("sparito", 19), s("ancora", 21), s("giastato", 22)]
ns = {"re": re, "ev": ev, "R": {}, "OGGI": oggi.isoformat()}; exec(compile(ast.Module([fn], []), "r", "exec"), ns)
c = {"nome": "Teatro", "url": base, "metodo": "elenco", "_passati": [(F + "giastato", D(-3))], "_annullati": [(F + "annullato", D(12))], "_senza_data": [(F + "nonsua", D(13)), (F + "sparito", D(1))]}
e = lambda k, d, ora="", f=None: {"titolo": k, "data": D(d), "fino": D(f or d), "ora": ora, "fonte": F + k + "/"}
letti = [e("spostato", 40, "20:30"), e("senzaora", 11, "21:00"), e("periodo", 15), e("replica", 25), {**e("ancora", 26), "certa": False, "giorni": [[g(21).month, g(21).day]]}]
ns["riconcilia"](c, letti, "errore: x"); assert len(ev) == 12 and ev[0]["data"] == D(10), "se la fonte non risponde non si tocca niente"
ns["riconcilia"](c, letti, "ok"); per = {x["artista"]: x for x in ev}
assert (per["spostato"]["data"], per["spostato"]["fino"], per["spostato"]["ora"]) == (D(40), D(40), "20:30") and per["senzaora"]["ora"] == "21:00"
assert per["ancora"]["data"] == D(21), "se la pagina scrive ancora il giorno in guida non si cambia"
assert "giastato" not in per
assert "annullato" not in per and "nonsua" not in per and "altrafonte" in per and "elenco" in per and "sparito" in per
assert per["periodo"]["fino"] == D(30), "un periodo già noto non si accorcia se la pagina dà un giorno solo"
assert [x["data"] for x in ev if x["artista"] == "replica"] == [D(17), D(18)], "più repliche della stessa pagina non si toccano"

# 4 bis. il comune di un luogo dalle altre schede (Pesaro e Urbino: tre schede senza comune fermavano tutta la provincia)
_ev = [{"luogo": "Teatro Rossini", "citta": "Pesaro"}, {"luogo": "Teatro Comunale", "citta": "Cagli"}, {"luogo": "Teatro della Fortuna", "citta": "Fano"}, {"luogo": "Sala della Fortuna", "citta": "Pesaro"}]
_co = {"Pesaro", "Cagli", "Fano", "Urbino"}
assert RA.comune_di_un_luogo_noto("Teatro G. Rossini", _ev, _co) == "Pesaro" and RA.comune_di_un_luogo_noto("Teatro Comunale", _ev, _co) == ""
assert RA.comune_di_un_luogo_noto("Teatro Fortuna", _ev, _co) == "" and RA.comune_di_un_luogo_noto("Teatro Ignoto", _ev, _co) == ""

# 5. il sito di un teatro non è la fonte di un museo, di uno studio o di un anfiteatro (Casa-Museo Rossini ← teatrorossini.it)
L = json.load(open(os.path.join(R, "dati", "locali_sito.json"), encoding="utf-8")); storti = []
for sg, v in L.items():
    for x in v:
        if x.get("ferma") or x.get("standard") or x.get("luogo_da_evento"): continue
        u = x["url"] if isinstance(x["url"], str) else x["url"][0]; dom = re.sub(r"https?://(www\.)?([^/]+).*", r"\2", u)
        if re.match(r"teatro|cineteatro", dom) and re.search(r"(?i)^(casa|museo|anfiteatro|galleria|biblioteca)\b|\bstudio\b", x["nome"]): storti.append(f"{sg} {x['nome']} ← {dom}")
assert not storti, storti
f = next(x for x in L["pi"] if x.get("ferma")); assert f["nome"] not in [x["nome"] for x in LS.config("pi", tutte=True)], "una fonte ferma non si legge mai"
print("prova_venti_ottiche: riuscita")
