"""Prova (31/12/2026) delle agende nazionali di serate (scripts/agende_serate.py), senza rete: ogni lettore dà solo eventi col
locale e il comune certi; una serata che finisce all'alba resta di un giorno; il comune di un locale si cerca una volta sola;
un'agenda che apre centinaia di schede non si rilegge da ogni provincia."""
import datetime, json, os, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import agende_serate as A, fonti_standard as FS, locali_sito as LS  # noqa: E402

g = datetime.date.today() + datetime.timedelta(days=9); iso = g.isoformat(); it = g.strftime("%d/%m/%Y")
M3 = "Gen Feb Mar Apr Mag Giu Lug Ago Set Ott Nov Dic".split()[g.month - 1]
A.LUOGHI = "/non/esiste.json"; os.environ.pop("ACH_RICORDO", None)
PAG, aperte = {}, []
LS.permesso = lambda u: True
LS.get = lambda u, n=0: (u, PAG.get(u, ""))
def una(u, adesso=None): aperte.append(u); return u, PAG.get(u, "")
LS.pagina_evento = una

# 1. Riviera Disco
def rd(nome, locale, scheda, desc="Serata dance con dj set."):
    return '<script type="application/ld+json">' + json.dumps({"@type": "Event", "name": f"{nome} | {locale}", "startDate": f"{iso} 22:00:00", "endDate": f"{(g + datetime.timedelta(days=1)).isoformat()} 04:00:00",
        "location": {"@type": "Place", "name": f" {locale}", "address": {"addressRegion": "ER"}}, "description": desc, "offers": {"url": scheda}}) + "</script>"
PAG["rd"] = rd("Notte Revival", "Arya Club", "s1") + rd("Altra notte", "ARYA CLUB", "s1b") + rd("Ignota", "Locale Senza Città", "s2") + rd("Coma Cose Tour", "Arya Club", "s3", "Coma Cose live in concerto.")
PAG["s1"] = '<a href="/x">Discoteche Rimini</a> <a href="y" rel="tag">Dance</a>, <a href="z" rel="tag">Discoteche Udine</a>'
PAG["s2"] = '<a href="/x">Discoteche Rimini</a> <a rel="tag">Commerciale</a>'
ev = A.rivieradisco({"url": "rd"})
assert [(e["titolo"], e["sede"]) for e in ev] == [("Notte Revival", "Arya Club, Udine"), ("Altra notte", "Arya Club, Udine"), ("Coma Cose Tour", "Arya Club, Udine")], ev
assert aperte == ["s1", "s2"], f"una scheda per locale nuovo: {aperte}"
assert all(e["data"] == e["fino"] == iso and e["ora"] == "22:00" for e in ev), "la serata resta di un giorno"
assert ev[0]["genere"] == "Serate e club" and ("genere" not in ev[2] or ev[2]["genere"] != "Serate e club"), "un concerto in un club non è una serata"

# 2. FAItango: solo milonghe e feste, col locale e il comune (non la provincia)
def riga(i, tipo, tit): return f'<a name="evento-{i}"></a><span class="icon-event {tipo}"></span> Treviso, Villorba <a href="https://www.faitango.it/scheda-evento-{i}/x?ndx=1"> {tit}</a>'
def scheda(loc, locale): return f"<b>Data evento : </b>Sabato {it} <br> <b>Ora evento: </b>21:30<br> <b>Localita: </b>{loc}<br> <b>Locale: </b>{locale}<br><p>Testo libero</p>"
PAG["fai"] = riga(1, "milonga", "La Tarde") + riga(2, "corso", "Corso base") + riga(3, "milonga", "Senza locale")
PAG["https://www.faitango.it/scheda-evento-1/x"] = scheda("Via Roma 5, Villorba , Treviso", "Circolo Alma")
PAG["https://www.faitango.it/scheda-evento-3/x"] = scheda("Via Roma 5, Villorba , Treviso", "")
ev = A.faitango({"url": "fai", "pagine": 3})
assert len(ev) == 1 and ev[0]["sede"] == "Circolo Alma, Via Roma 5, Villorba" and ev[0]["data"] == iso and ev[0]["ora"] == "21:30", ev
assert A.comune_faitango("Novoli", "Firenze") == "Firenze" and A.comune_faitango("Mestre", "Venezia") == "Venezia" and A.comune_faitango("Dosson", "Treviso") == ""
assert A.genere_serata("un incontro a cura di Ilaria Chia", "Palazzo Pallavicini") is None and A.comune_vero("TORINO") == "Torino"
assert A.titolo_faitango("Mercoledì 6 Gennaio 2027", "Buena Onda") == "Milonga – Buena Onda" and A.titolo_faitango("Venerdì 1° gennaio 2027 · Primo Abrazo", "X") == "Primo Abrazo – serata di tango"
assert A.GENERICO.fullmatch("Associazione Sportiva Dilettantistica") and A.GENERICO.fullmatch("Sala Da Ballo") and not A.GENERICO.fullmatch("Asd La Balera") and not A.GENERICO.fullmatch("Universo Club")
assert "tango" in ev[0]["titolo"].lower() and ev[0]["genere"] == "Serate e club"

# 3. TicketNation: comune dall'indirizzo, calcio e abbonamenti fuori
def tn(citta, tit, loc): return f'<div class="item item-autoload"><a href="/{citta}/x-{len(tit)}.{len(tit)}"></a><div class="item-location"> <span>{loc}</span></div><div class="item-data"><span>Sab {g.day:02d} {M3} {g.year}</span></div><h3 class="item-buy-name"> {tit} | {loc} </h3></div>'
PAG["https://t.it/discoteche"] = tn("san-benedetto-del-tronto", "Capodanno", "Kontiki") + tn("rimini", "Rimini - Sammaurese calcio", "Stadio") + tn("citta-inventata", "Notte", "X")
ev = A.ticketnation({"url": "https://t.it"})
assert [e["sede"] for e in ev] == ["Kontiki, San Benedetto del Tronto"] and ev[0]["data"] == iso and ev[0]["genere"] == "Serate e club", ev

# 4. Mailticket: comune e ora dall'elenco, locale dalla scheda; senza locale fuori
def mt(i, tipo, tit): return f'<li data-type="spettacolo_{tipo}" data-type-label="{tipo}" data-place="Ranica (BG)" data-resource="x"><p>{tit}<span><a>Ranica (BG)</a></span><span>sabato {it} - 21:30</span></p><a href="/evento/{i}/x">Acquista</a></li>'
PAG["m"] = mt(1, "Nightlife", "WE LOVE 2000") + mt(2, "Concerti", "SO PURE") + mt(3, "Fiere", "Fiera")
PAG["https://www.mailticket.it/evento/1/x"] = f'<meta name="description" content="Solo su Mailticket, le prevendite per WE LOVE 2000 - Druso - sabato {it} - 21:30" />'
ev = A.mailticket({"url": ["m"]})
assert [(e["sede"], e["ora"], e["genere"]) for e in ev] == [("Druso Circus, Ranica", "21:30", "Serate e club")], ev

# 5. Ciaotickets: elenco con locale e comune, titolo intero e tutte le date dalla scheda; i-Ticket: la scheda dell'evento
def ci(slug, tit, luogo): return f'<div class="views-row views-row-1"><h3 class="field-content"><a href="/it/biglietti/{slug}">{tit}</a></h3><span content="{iso}T21:00:00+02:00">x</span><div class="views-field-field-luogo"> <div class="field-content">{luogo}</div></div></div>'
g2 = (g + datetime.timedelta(days=1)).isoformat()
PAG["https://c.it/it/categoria/teatro"] = ci("a", "La cicala, la formica e...", "Teatro Prova - Atri") + ci("b", "Senza comune", "Tour italiano")
PAG["https://c.it/it/biglietti/a"] = '"ct_calendar":{"nome_evento":"La cicala, la formica e \\"il grillo\\"","num_date":2,"eventi":[{"data":"%s","info":[{"orario":"17:30","id":"1"}]},{"data":"%s","info":[{"orario":"21:00","id":"2"}]}],"prima_data_disponibile":"%s"}' % (iso, g2, iso)
ev = A.ciaotickets({"url": "https://c.it"})
assert [(e["titolo"], e["data"], e["ora"], e["sede"]) for e in ev] == [('La cicala, la formica e "il grillo"', iso, "17:30", "Teatro Prova, Atri"), ('La cicala, la formica e "il grillo"', g2, "21:00", "Teatro Prova, Atri")], ev
gg = f"{g.day} {'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split()[g.month - 1]} {g.year}"
s = A.scheda_iticket(f'<div class="event-date pb-3"> <strong>Giovedì {gg}</strong> / 20:30 </div><div class="event-title"><h1>CASADILEGO</h1></div><div class="event-location"><i></i> CASTELLO ORSINI - AVEZZANO (AQ) || </div>')
assert s == ("CASADILEGO", iso, "20:30", "CASTELLO ORSINI", "Avezzano"), s
assert A.evento("2027 | VISION CLUB", iso, "VISION CLUB, L'Aquila", "x")["titolo"] == "2027"

assert A.evento("Vision", iso, "Fabrique Milano, Milano", "x")["sede"] == "Fabrique, Milano", "un locale, un nome solo"

# un club, una sera, una scheda: lo stesso locale scritto in due modi (regole_auto.stesso_club)
import regole_auto as RA  # noqa: E402
L = lambda l, c="Milano": {"luogo": l, "citta": c}
assert RA.stesso_club(L("Rock Planet", "Cervia"), L("Rock Planet Club", "Cervia")) and RA.stesso_club(L("AMNESIA Milano"), L("Amnesia Milano")) and RA.stesso_club(L("The Hoxton Rome", "Roma"), L("The Hoxton Hotel Roma", "Roma"))
assert not RA.stesso_club(L("Play Club"), L("The Club")) and not RA.stesso_club(L("Main Club"), L("Gate Milano")) and not RA.stesso_club(L("Hall", "Padova"), L("Hall", "Milano"))

# 6. una lettura sola per giro: senza il file del giro la provincia non rilegge l'agenda
v = [x for x in FS.voci("cr", json.load(open(FS.STD, encoding="utf-8"))) if x["metodo"] == "nazionale" and x.get("leggi_come") in A.METODI]
assert v and all(x.get("solo_nel_giro") and x["comune_obbligatorio"] for x in v)
aperte.clear(); assert LS.m_nazionale(dict(v[0], citta="cr"), os.path.join(tempfile.gettempdir(), "manca-serate.json")) == [] and not aperte
print("prova_agende_serate: riuscita")
