"""Prove di scripts/verifica.py: il guardiano prende gli errori veri e non grida per quelli finti?

Uso: python3 scripts/prova_verifica.py   (esce con 1 se una prova fallisce)
Non tocca la rete né i siti (REGOLE §8 quater.3): prova solo le regole con cui la verifica decide.
Gira nel flusso «Verifica delle guide» prima della verifica vera: un guardiano rotto non deve fare il giro.
16/11/2026.
"""
import datetime
import os
import sys

sys.argv = sys.argv[:1]                      # verifica.py legge il livello dagli argomenti: qui non serve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verifica as V  # noqa: E402

FALLITE = []


def prova(nome, cond):
    print(("ok    " if cond else "FALLITA ") + nome)
    if not cond:
        FALLITE.append(nome)


# ---------------------------------------------------------------- link delle biglietterie
# 16/11: un link TicketOne che non risponde (codice 0) era contato come rotto. Lezione 6 del §8 bis:
# «non sono riuscito a guardare» non è «non c'è».
r = V.classifica_link([("a", 200), ("b", 404), ("c", 410), ("d", 403), ("e", 0)])
prova("404 e 410 sono rotti", [u for u, _ in r["rotti"]] == ["b", "c"])
prova("403 è un sito che rifiuta i controlli, non un link rotto", [u for u, _ in r["dubbi"]] == ["d"])
prova("nessuna risposta (0) non è un link rotto", [u for u, _ in r["senza_risposta"]] == ["e"])
prova("la quota dei rotti si calcola solo sui link guardati davvero", r["guardati"] == 4)

campione = [("u%d" % i, 200) for i in range(29)] + [("tk", 0)]
prova("un solo link senza risposta su 30 non fa scattare l'avviso", V.giudizio_link(V.classifica_link(campione)) == "ok")
campione = [("u%d" % i, 200) for i in range(28)] + [("x", 404), ("y", 404)]
prova("due link davvero rotti su 30 fanno scattare l'avviso", V.giudizio_link(V.classifica_link(campione)) == "avviso")
campione = [("u%d" % i, 200) for i in range(20)] + [("x%d" % i, 404) for i in range(10)]
prova("un terzo di link rotti è un errore", V.giudizio_link(V.classifica_link(campione)) == "errore")
campione = [("u%d" % i, 200) for i in range(5)] + [("x%d" % i, 0) for i in range(25)]
prova("se quasi nessun link risponde il controllo non dice «tutto bene»", V.giudizio_link(V.classifica_link(campione)) == "avviso")



# ---------------------------------------------------------------- Events: età dell'aggiornamento ed eventi passati
# 29/11/2026 (proposta, da approvare): i giri sono il lunedì e il giovedì, quindi fra giovedì e lunedì passano 4 giorni.
# Con la soglia a 2 ogni domenica dava un avviso finto. Ora: verde fino a 4 giorni, giallo a 5-6, rosso oltre 6.
prova("aggiornato 4 giorni fa (giovedì → lunedì) è ancora verde", V.eta_aggiornamento(4) == ("ok", False))
prova("la domenica (3 giorni dopo il giovedì) non dà più l'avviso", V.eta_aggiornamento(3)[0] == "ok")
prova("5 giorni senza aggiornamento è un avviso, non grave", V.eta_aggiornamento(5) == ("avviso", False))
prova("6 giorni è ancora solo un avviso", V.eta_aggiornamento(6) == ("avviso", False))
prova("oltre 6 giorni (un giro saltato) è grave", V.eta_aggiornamento(7) == ("avviso", True))
# «Eventi già passati»: contano solo quelli finiti prima dell'ultimo aggiornamento; quelli finiti dopo li toglie il giro successivo.
ev = [{"data": "2026-11-20"}, {"data": "2026-11-22", "fino": "2026-11-28"}, {"data": "2026-11-25"}, {"data": "2026-12-01"}]
prova("passati = solo quelli finiti prima del giorno dell'aggiornamento",
      [e["data"] for e in V.passati_prima(ev, "2026-11-26")] == ["2026-11-20", "2026-11-25"])
prova("un evento con «fino» dopo l'aggiornamento non conta come passato",
      all(e.get("fino") != "2026-11-28" for e in V.passati_prima(ev, "2026-11-26")))
prova("un evento finito il giorno stesso dell'aggiornamento non conta", V.passati_prima([{"data": "2026-11-26"}], "2026-11-26") == [])
prova("evento senza data non conta come passato", V.passati_prima([{}], "2026-11-26") == [])


# ---------------------------------------------------------------- Events: descrizioni generiche (29/11/2026)
# Stefano 29/11 sera: circa 250 schede dicevano solo «X dal vivo: luogo» e nessun controllo le contava.
import descrizioni as DS  # noqa: E402
for t in ["Checco Curci dal vivo: Bravo Caffè.", "Mario Biondi at Gran Teatro Geox at 2026-12-10T21:00:00+0100…", "Concerto dal vivo.", "Concerto rock all'Arci Bellezza.", "",
          "Serata nel club Gate Milano.", "Comicità all'Ostello Bello Milano Duomo.", "Concerto dal vivo al Covo Club."]:
    prova(f"«{t}» è contata come generica", DS.generica(t))
for t in ["Il cantautore pugliese porta dal vivo il nuovo album.", "La band veneziana di rock psichedelico.",
          "Concerto tributo alla K-pop band, con le hit più famose dal vivo: due ore di musica."]:
    prova(f"«{t[:40]}…» non è generica", not DS.generica(t))
ev = [{"descrizione": "Concerto dal vivo."}] + [{"descrizione": "La band inglese di post-punk."}] * 99
prova("1 generica su 100: avviso, non errore", V.giudizio_generiche(ev) == ("avviso", False))
prova("nessuna generica: verde", V.giudizio_generiche(ev[1:]) == ("ok", False))
prova("3 generiche su 100 (oltre il 2%): errore grave", V.giudizio_generiche(ev[:1] * 3 + ev[1:98]) == ("errore", True))

# ---------------------------------------------------------------- eccezioni accettate (§8 quater.6)
def rapporto():
    return [{"nome": "Sicurezza", "cosa": "", "controlli": [
        {"esito": "avviso", "nome": "places: il browser è obbligato a usare la connessione sicura (HSTS)", "dettaglio": ""},
        {"esito": "avviso", "nome": "events: link alle biglietterie", "dettaglio": "2 rotti"},
        {"esito": "errore", "nome": "dinners: il browser è obbligato a usare la connessione sicura (HSTS)", "dettaglio": ""},
    ]}]


oggi = datetime.date(2026, 11, 16)
voce = {"contiene": ["HSTS", "connessione sicura"], "motivo": "GitHub Pages non lo permette", "dal": "2026-11-16", "scade": "2027-02-16"}
vi = rapporto()
scadute = V.applica_eccezioni(vi, [voce], oggi)
c = vi[0]["controlli"]
prova("un avviso coperto dall'eccezione diventa noto", c[0]["esito"] == "ok" and c[0]["dettaglio"].startswith("noto"))
prova("l'eccezione non copre un avviso che non contiene tutte le sue parole", c[1]["esito"] == "avviso")
prova("l'eccezione non perdona mai un errore", c[2]["esito"] == "errore")
prova("un'eccezione valida non risulta scaduta", scadute == [])

vi = rapporto()
scadute = V.applica_eccezioni(vi, [dict(voce, scade="2026-11-15")], oggi)
prova("un'eccezione scaduta non perdona più nulla", vi[0]["controlli"][0]["esito"] == "avviso")
prova("un'eccezione scaduta viene segnalata", len(scadute) == 1)

vi = rapporto()
V.applica_eccezioni(vi, [{"contiene": [], "motivo": "larga", "scade": "2027-01-01"}], oggi)
prova("un'eccezione senza parole non perdona nulla (sarebbe larga)", all(x["esito"] != "ok" for x in vi[0]["controlli"]))

vi = rapporto()
V.applica_eccezioni(vi, [{"contiene": ["HSTS"], "motivo": "senza scadenza"}], oggi)
prova("un'eccezione senza scadenza non perdona nulla", vi[0]["controlli"][0]["esito"] == "avviso")

prova("il file delle eccezioni si legge e ogni voce ha parole e scadenza",
      all(v.get("contiene") and v.get("scade") and v.get("motivo") for v in V.leggi_eccezioni()))

# ---------------------------------------------------------------- automazioni
# 16/11: un flusso tolto dal repository non deve tenere rosso il rapporto con il suo ultimo giro fallito
giri = [  # dal più recente, come li dà GitHub
    {"name": "Posta della redazione", "path": ".github/workflows/posta.yml", "status": "completed", "conclusion": "failure"},
    {"name": "Cinema", "path": ".github/workflows/cinema.yml", "status": "completed", "conclusion": "success"},
    {"name": "Cinema", "path": ".github/workflows/cinema.yml", "status": "completed", "conclusion": "failure"},
    {"name": "Sport", "path": ".github/workflows/sport.yml", "status": "completed", "conclusion": "failure"},
    {"name": "Sport", "path": ".github/workflows/sport.yml", "status": "in_progress", "conclusion": None},
]
g = V.riassumi_giri(giri, {"cinema.yml", "sport.yml"})
prova("un flusso tolto dal repository non conta", "Posta della redazione" not in g["rotti"] and "Posta della redazione" not in g["falliti"])
prova("un flusso il cui ultimo giro è fallito resta un errore", g["rotti"] == ["Sport"])
prova("un flusso fallito e poi ripartito è solo un avviso", g["falliti"] == {"Cinema": 1, "Sport": 1} and "Cinema" not in g["rotti"])
g = V.riassumi_giri(giri, None)
prova("se l'elenco dei flussi non si legge non si scarta nulla", "Posta della redazione" in g["rotti"])
# 20/11: un flusso col file illeggibile fallisce con il nome uguale al percorso; corretto, i giri buoni hanno il nome vero
giri = [
    {"name": "Controllo link biglietti", "path": ".github/workflows/controllo_biglietti.yml", "status": "completed", "conclusion": "success"},
    {"name": ".github/workflows/controllo_biglietti.yml", "path": ".github/workflows/controllo_biglietti.yml", "status": "completed", "conclusion": "failure"},
    {"name": ".github/workflows/controllo_biglietti.yml", "path": ".github/workflows/controllo_biglietti.yml", "status": "completed", "conclusion": "failure"},
]
g = V.riassumi_giri(giri, {"controllo_biglietti.yml"})
prova("un flusso corretto dopo giri falliti col nome del file non resta rosso", g["rotti"] == [] and g["falliti"] == {"Controllo link biglietti": 2})


# ---------------------------------------------------------------- parti comuni delle guide (REGOLE §8 sexies.3)
prova("tre copie uguali di installa.js: nessuna differenza", V.copie_diverse({"places": b"x", "dinners": b"x", "events": b"x"}) == [])
prova("una copia diversa si vede e si sa quale", V.copie_diverse({"places": b"x", "dinners": b"y", "events": b"x"}) == ["dinners"])
prova("una copia che non si è potuta scaricare non conta come diversa", V.copie_diverse({"places": b"x", "dinners": None, "events": b"x"}) == [])


# ---------------------------------------------------------------- città di Events (18/11/2026)
# Una città accesa a metà compare nel selettore e resta vuota o ferma. Si prende una copia dei file veri
# e ci si mette un guasto alla volta: il controllo deve accorgersene (lezione 5 del §8 bis).
import re as _re
import json as _json
import shutil as _sh
import tempfile as _tf
import controlla_citta as CC  # noqa: E402

RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.exists(os.path.join(RAD, "dati", "citta_attive.json")) and os.path.isdir(os.path.join(RAD, ".github")):
    # 3/12/2026: la guida di prima è stata eliminata; le città accese stanno in dati/citta_attive.json e le pagine del sito
    # (index.html di Bologna e delle città) le fa scripts/pagine_scorri.py dal modello scorri/index.html
    def copia():
        d = _tf.mkdtemp()
        _sh.copy(os.path.join(RAD, "index.html"), d)
        for sub in ("scripts", os.path.join(".github", "workflows"), "scorri"):
            _sh.copytree(os.path.join(RAD, sub), os.path.join(d, sub))
        os.makedirs(os.path.join(d, "dati"))
        for f in ("sentinella.json", "citta_attive.json"):
            _sh.copy(os.path.join(RAD, "dati", f), os.path.join(d, "dati"))
        # 7/12/2026: tutte le cartelle delle città (anche le province accese dopo), non un elenco scritto a mano
        for c in sorted(x for x in os.listdir(RAD) if os.path.isfile(os.path.join(RAD, x, "eventi.js"))):
            os.makedirs(os.path.join(d, c))
            for f in CC.DATI_PAGINA:
                if os.path.exists(os.path.join(RAD, c, f)):
                    _sh.copy(os.path.join(RAD, c, f), os.path.join(d, c))
        return d

    def cambia(d, f, a, b):
        p = os.path.join(d, f)
        s = open(p, encoding="utf-8").read()
        open(p, "w", encoding="utf-8").write(s.replace(a, b, 1))

    def accendi(d, sigle):
        open(os.path.join(d, "dati", "citta_attive.json"), "w", encoding="utf-8").write(_json.dumps({"attive": sigle}))

    def errori(d):
        return [cosa for liv, _, cosa in CC.controlla(d) if liv == "errore"]

    d = copia()
    prova("città: le città di oggi sono collegate (nessun errore)", errori(d) == [])
    cambia(d, "scripts/versioni.py", 'CARTELLE = [c or "." for n, c in _CC.TUTTE.values()]', 'CARTELLE = [".", "milano", "ravenna"]')
    prova("città: una città tolta da versioni.py si vede", any("versioni.py" in e for e in errori(d)))
    d = copia()
    open(os.path.join(d, "ravenna", "eventi.js"), "w").write('window.EVENTI_DATA={"aggiornato":"","eventi":[]};')
    prova("città: una città accesa ma vuota è un errore", any("vuota" in e for e in errori(d)))
    d = copia()
    os.remove(os.path.join(d, "ferrara", "mostre.js"))
    prova("città: un file dei dati che manca si vede", any("ferrara/mostre.js" in e for e in errori(d)))
    d = copia()
    accendi(d, ["bo", "mi", "ra", "fe", "mo", "fc", "fi", "zz"])   # 6/12: «zz» (Rimini ora è preparata davvero)
    prova("città: una sigla accesa solo in dati/citta_attive.json è un errore (non c'è in citta_cfg.py)",
          any("citta_cfg.py" in x for x in errori(d)))
    d = copia()
    # 7/12/2026: eventi_auto.yml ora vale per tutte le città da solo (lettura in parallelo); si prova su incontri.yml
    for _ in range(3): cambia(d, ".github/workflows/incontri.yml", "ravenna/", "x/")
    prova("città: un flusso che non salva più la città si vede", any("incontri.yml" in x for x in errori(d)))
    d = copia()
    os.remove(os.path.join(d, "modena", "index.html"))
    prova("città: una città accesa senza la sua pagina è un errore", any("modena/index.html" in x for x in errori(d)))
    d = copia()
    cambia(d, "index.html", '["Firenze", "/firenze", "Toscana"]', '')   # 6/12: con la regione
    prova("città: una città che manca nel pulsante delle città si vede", any("pulsante delle città" in x for x in errori(d)))
    # 28/11/2026: Modena, Forlì-Cesena e Firenze preparate ma spente
    d = copia()
    accendi(d, ["bo", "mi", "ra", "fe"])
    avv = [(n, cosa) for liv, n, cosa in CC.controlla(d) if liv == "avviso" and "non accesa" in cosa]
    prova("città: le tre province preparate e spente sono solo avvisi, col nome giusto",
          errori(d) == [] and {n for n, _ in avv} >= {"Modena", "Forlì-Cesena", "Firenze"})
    import subprocess as _sp
    _sp.run([sys.executable, os.path.join(d, "scripts", "pagine_scorri.py")], cwd=d, capture_output=True)
    leggi = lambda c: open(os.path.join(d, c, "index.html"), encoding="utf-8").read()[:6000]  # noqa: E731
    prova("città: una città preparata e spenta ha noindex, una accesa no",
          'name="robots" content="noindex"' in leggi("modena") and "noindex" not in leggi("ferrara"))
    # 3/12/2026 (Stefano: «garantire … l'aggiornamento e l'ampliamento per province»): accendere una provincia preparata
    # (Firenze spenta e poi riaccesa) cambia da solo pagina, pulsante, mappa del sito e pagine dei singoli spettacoli
    _sh.copy(os.path.join(RAD, "scripts", "mappa_sito.py"), os.path.join(d, "scripts"))
    for _f in ("eventi.js",):
        _sh.copy(os.path.join(RAD, _f), d)
    os.makedirs(os.path.join(d, "evento"), exist_ok=True)
    _sp.run([sys.executable, os.path.join(d, "scripts", "mappa_sito.py")], cwd=d, capture_output=True)
    _sm = open(os.path.join(d, "sitemap.xml"), encoding="utf-8").read()
    prova("città: una provincia spenta non è nella mappa del sito, una accesa sì",
          "achevents.com/firenze/" not in _sm and "achevents.com/ferrara/" in _sm)
    accendi(d, ["bo", "mi", "ra", "fe", "fi"])
    _sp.run([sys.executable, os.path.join(d, "scripts", "pagine_scorri.py")], cwd=d, capture_output=True)
    _sp.run([sys.executable, os.path.join(d, "scripts", "mappa_sito.py")], cwd=d, capture_output=True)
    _fi = open(os.path.join(d, "firenze", "index.html"), encoding="utf-8").read()
    prova("città: accesa la provincia, la sua pagina perde il noindex, entra nel pulsante e nella mappa del sito",
          "noindex" not in _fi[:6000] and '["Firenze", "/firenze"' in open(os.path.join(d, "index.html"), encoding="utf-8").read()
          and "achevents.com/firenze/" in open(os.path.join(d, "sitemap.xml"), encoding="utf-8").read()
          and "cinema a Firenze e Città metropolitana" in _fi)
    prova("città: il pulsante delle città mostra solo quelle accese",
          '["Ferrara", "/ferrara"' in leggi("ferrara") + open(os.path.join(d, "ferrara", "index.html"), encoding="utf-8").read()
          and '["Modena", "/modena"' not in open(os.path.join(d, "ferrara", "index.html"), encoding="utf-8").read())
else:
    print("(prove delle città saltate: file del repository non presenti)")

oggi = datetime.date(2026, 12, 20)
righe = [{"giorno": "2026-12-%02d" % g, "sito": s, "visite": 200} for g in range(1, 21) for s in ("a", "b", "c")]
prova("soglia province: si contano le tre guide, oggi escluso", V.visite_ultimi_30(righe, oggi) == (19 * 600, 19))
prova("soglia province: i giorni più vecchi di 30 non contano",
      V.visite_ultimi_30([{"giorno": "2026-11-01", "sito": "a", "visite": 99999}], oggi) == (0, 0))

# ---------------------------------------------------------------- controllo dei link dei biglietti (19/11/2026)
# Il 15/11 il controllo aveva 140 link «non letti»: riletti con un browser, 60 Vivaticket su 71 portavano allo
# spettacolo giusto; i rotti veri erano pochi (404, dominio che non esiste, «evento non disponibile»).
import controlla_biglietti as CB  # noqa: E402
prova("biglietti: 404 e 410 sono rotti", CB.rotto_da("HTTP Error 404: Not Found") and CB.rotto_da(stato=410))
prova("biglietti: un dominio che non esiste è rotto", CB.rotto_da("<urlopen error [Errno -2] Name or service not known>"))
prova("biglietti: «evento non disponibile» sulla pagina è rotto", CB.rotto_da(stato=200, testo="EVENTO NON DISPONIBILE"))
prova("biglietti: 403, 302 in giro, 502 e tempi scaduti non sono rotti",
      not any(CB.rotto_da(e) for e in ("HTTP Error 403: Forbidden", "HTTP Error 302: The HTTP server returned a redirect",
                                        "HTTP Error 502: Bad Gateway", "TimeoutError", "saltato: sito lento o che rifiuta")))
prova("biglietti: una pagina normale non è rotta", not CB.rotto_da(stato=200, testo="ADDUE Teatro Dehon giovedì 19 novembre"))
ev = [{"data": "2026-11-19", "fino": "2026-11-19"}]
prova("biglietti: la data giusta è ok, una sola", CB.esito_date(ev, ["2026-11-19"]) == "ok")
prova("biglietti: date diverse sono «data diversa»", CB.esito_date(ev, ["2026-12-01"]) == "data diversa")
prova("biglietti: il controllo legge anche Ferrara e Ravenna", {"fe", "ra"} <= set(CB.CARTELLE.values()))


# ---------------------------------------------------------------- protagonisti (19/11/2026)
# Esempi veri segnalati da Stefano: il nome deve uscire; e casi che non devono diventare un nome.
import protagonisti as PR  # noqa: E402
for desc, atteso in [
    ("Gli Appiccicaticci: Tiziano Storti e Maria Pia Timo.", "Tiziano Storti e Maria Pia Timo"),
    ("Maria Pia Timo.", "Maria Pia Timo"),
    ("Ambra Angiolini dal testo di Stefano Benni.", "Ambra Angiolini"),
    ("Debora Caprioglio, Tiziana Foschi, Giancarlo Ratti.", "Debora Caprioglio, Tiziana Foschi e Giancarlo Ratti"),
    ("Di Leonardo Manzan.", ""), ("Da Joseph Conrad, Sala Fassbinder.", ""), ("Into The Beginning.", ""),
    ("Teatro Comico al Teatro Alighieri.", ""), ("Palazzo Pepoli in festa.", ""),
    # 20/11/2026 (Stefano: «manca Marta Ciappina; tutto deve funzionare con i nomi»): regola generale sui nomi di persona
    ("Marta Ciappina diretta da Marco D'Agostin.", "Marta Ciappina, regia di Marco D'Agostin"),
    ("Marco Paolini, teatro civile sull'acqua.", "Marco Paolini"),
    ("Il comico Francesco Baruto porta in scena il suo personaggio Nonna Marisa.", "Francesco Baruto"),
    ("Con Vorticerosa, Fabiano Ambu, Francesco Matteuzzi e Juan Carlos Acuña Gaso.", "Fabiano Ambu, Francesco Matteuzzi e Juan Carlos Acuña Gaso"),
    ("Conferenza-spettacolo della criminologa Roberta Bruzzone.", "Roberta Bruzzone"),
    ("Omaggio gospel a Whitney Houston e Tina Turner.", ""), ("Al Teatro Gian Carlo Menotti.", ""),
    ("Michael Jordan, un giocatore iconico.", ""), ("Testo di Luigi Pirandello.", ""),
    ("Cosa vede il giovane Michelangelo Merisi, detto il Caravaggio?", ""),
    # 25/11/2026 (Stefano: «perché Daniele Tinti non esce nel box in elenco»): «di» che indica chi va in scena
    ("Stand-up di Daniele Tinti.", "Daniele Tinti"), ("Reading di Beatrice Zerbini · Poesia", "Beatrice Zerbini"),
    ("Lectio magistralis di Aldo Cazzullo · Lectio, Storia", "Aldo Cazzullo"), ("Guida all'ascolto di Luca Rebeggiani.", "Luca Rebeggiani"),
    ("Presentazione del libro “MONDOMANIA” di Alessandro La Fauci a eXtraBO", "Alessandro La Fauci"),
    ("Orchestra e Coro della Scala diretti da Myung-Whun Chung.", "dirige Myung-Whun Chung"),
    ("Lezione-concerto su Hindemith con il pianista Andrea Carcano.", "Andrea Carcano"),
    ("Il medico ed epidemiologo Franco Berrino parla di alimentazione.", "Franco Berrino"),
    ("La band di Manuel Agnelli rilegge l'album.", "Manuel Agnelli"),
    # 11/12/2026: il titolo è un nome d'arte → in scena c'è la persona del nome vero
    ("LENS , nome d’arte di Francesco Pelliccioni, è un cantautore indipendente classe 2000.", "Francesco Pelliccioni"),
    ("Il Museo ospita la live performance di Ursula Winterauer, conosciuta anche come Gischt.", "Ursula Winterauer"),
    # … e «di» che indica l'autore o il soggetto: il nome resta fuori
    ("La commedia di Oscar Wilde con la Compagnia La Ragnatela.", ""), ("Dal film di Fausto Brizzi.", ""),
    ("Sulle canzoni di Umberto Tozzi.", ""), ("Il balletto di Pierre Lacotte.", ""),
    ("Il conflitto tra Antonio Salieri, musicista stimato, e il giovane Mozart.", ""),
    # 22/12/2026 (Cobra): l'autore che presenta il suo ultimo lavoro è in scena
    ("La quarta porta, l’ultimo lavoro di Lorenzo Antonazzo, sarà presentato per la prima volta a Lecce.", "Lorenzo Antonazzo"),
    # 26/12/2026 (Cobra): «di X» senza sapere il ruolo → le parole della fonte, mai un dubbio lasciato alla mattina dopo
    ("In scena di Stefano Massini, al Cinema Teatro Boiardo, a Scandiano, martedì 2 febbraio alle 21:00.", "di Stefano Massini"),
    ("Una delle fiabe più belle di Hans Christian Andersen, che ci accompagna in un mondo di ghiaccio.", "di Hans Christian Andersen"),
]:
    prova(f"protagonisti: «{desc[:40]}» → «{atteso}»", PR.chi({"artista": "Titolo qualsiasi", "descrizione": desc}) == atteso)
# REGOLA 25/11/2026 (Stefano: «fai in modo che non si verifichi più»): sui dati veri di tutte le città nessuna persona
# nominata nella descrizione resta senza nome nel riquadro, a meno che sia chiaramente autore o soggetto o stia in
# dati/nomi_non_protagonisti.txt. Se questa prova fallisce: correggere la regola in protagonisti.py, oppure aggiungere
# il nome a dati/protagonisti_a_mano.txt (è in scena) o a dati/nomi_non_protagonisti.txt (non lo è). Mai saltarla.
_sosp = PR.tutti_i_sospetti(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
_testo_nomi = (f"REGOLA dei nomi: nessuna persona in scena senza nome nel riquadro ({len(_sosp)} da sistemare: "
               + ", ".join(f"{x[0]} {x[1]} {x[3]}" for x in _sosp[:5]) + ")")
# 4/12/2026 19:33 (Stefano, chat Cobra: «È quello che è necessario»): nel flusso della Verifica (VER_GUARDIANO=1) questa
# regola sui DATI non ferma più tutto il guardiano: dal 3/12 sera un solo nome («Otello di Giuseppe Verdi», milano i005)
# bloccava la Verifica e i «Da guardare» restavano quelli del giorno prima. Il caso resta segnalato in rosso nella riga
# «Events: protagonisti con il nome nel riquadro» (verifica.py, vista Dati). Nelle chat resta bloccante: mai saltarla.
if os.environ.get("VER_GUARDIANO") == "1" and _sosp:
    print("AVVISO " + _testo_nomi + " — non ferma la Verifica: esce in rosso nella vista Dati")
else:
    prova(_testo_nomi, not _sosp)
_vtxt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verifica.py"), encoding="utf-8").read()
prova("REGOLA dei nomi: nella Verifica non ferma il giro SOLO perché ha la sua riga rossa nella vista Dati",
      "protagonisti con il nome nel riquadro" in _vtxt and "nomi_sospetti.txt" in _vtxt)
prova("protagonisti: elenco a mano usato quando le regole non trovano nessuno",
      PR.chi({"artista": "Faust", "descrizione": "Il Faust visionario di Romeo Castellucci."}) == "regia di Romeo Castellucci")
prova("protagonisti: in un incontro «diretti da» è «a cura di», non «regia di»",
      PR.chi({"id": "i196", "artista": "Seminario", "genere": "Incontri e conferenze", "descrizione": "Seminari di filosofia diretti da Fabio Minazzi."}) == "a cura di Fabio Minazzi")


# ---------------------------------------------------------------- clic «Biglietti» con il sito di arrivo (20/11/2026)
# I clic portano anche il dominio del partner: le statistiche devono continuare a contarli come «clic biglietti».
import statistiche as ST  # noqa: E402
prova("clic Biglietti col dominio contato come clic biglietti",
      ST.tipo_evento("spettacoli/clic-biglietti/ticketone.it/Vasco") == "clic biglietti")
prova("clic Biglietti di Milano col dominio contato come clic biglietti",
      ST.tipo_evento("milano/spettacoli/clic-biglietti/vivaticket.com/Carmen") == "clic biglietti")
prova("clic Biglietti di Ferrara e Ravenna contati (prima finivano in «altro»)",
      ST.tipo_evento("ferrara/spettacoli/clic-biglietti/ticketone.it/X") == "clic biglietti"
      and ST.tipo_evento("ravenna/spettacoli/clic-biglietti/vivaticket.com/Y") == "clic biglietti")
prova("clic Info resta clic info", ST.tipo_evento("spettacoli/clic-info/Carmen") == "clic info spettacoli")
_ix = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "index.html")
if os.path.exists(_ix):
    _t = open(_ix, encoding="utf-8").read()
    # 3/12/2026: la pagina del sito è quella nuova (pagine_scorri.py), stesso conteggio
    prova("index.html registra il sito di arrivo nei clic Biglietti", '"/clic-biglietti/"+domBigl(a)' in _t and "function domBigl" in _t)

# ---------------------------------------------------------------- giro automatico: arte.it e siti con più sale (23/11/2026)
# Stefano: «sistema tutto e fai in modo che non accada più». Riquadro vero di arte.it (23/11/2026): l'occhiello ha
# dentro <span class="citta">; la vecchia lettura trovava solo «Milano» e scartava tutte le mostre.
import regole_auto as RAU  # noqa: E402
_arte = '''<a href="/calendario-arte/milano/mostra-62-wildlife-photographer-of-the-year-104514" class="link_mostre_list">
 <span class="thumb"><img src="x.jpg" alt="62° Wildlife" /></span><span class="cont_txt">
 <span class="data">Dal 20 Novembre 2026 al 7 Febbraio 2027</span> <span class="occhiello">
 <span class="citta">Milano</span> | Museo della Permanente </span> <span class="title"> <h2>62° Wildlife Photographer of The Year</h2>
 </span> <span class="sommario">Le fotografie naturalistiche pi&ugrave; rinomate...</span> <span class="l_tutto">&nbsp;</span></span></a>'''
_b, _m = RAU.arte_blocchi(_arte)
prova("arte.it: la mostra con l'occhiello annidato si legge (sede, città, date)",
      len(_b) == 1 and _b[0]["sede"] == "Museo della Permanente" and _b[0]["citta"] == "Milano"
      and _b[0]["inizio"] == "2026-11-20" and _b[0]["fine"] == "2027-02-07" and _b[0]["titolo"].startswith("62°"))
_vecchio = _arte.replace('<span class="citta">Milano</span>', 'Milano')
prova("arte.it: anche l'occhiello senza span interno si legge", RAU.arte_blocchi(_vecchio)[0][0]["sede"] == "Museo della Permanente")
prova("arte.it: riquadro senza date contato come scartato, non ignorato in silenzio",
      RAU.arte_blocchi(_arte.replace("Dal 20 Novembre 2026 al 7 Febbraio 2027", ""))[1] == {"senza date": 1})
prova("doppioni: stessa pagina di teatro con più sale = stesso organizzatore",
      RAU.stesso_organizzatore("https://www.tcbo.it/evento/opera/carmen-2027/", "https://www.tcbo.it/"))
prova("doppioni: due biglietterie generali non bastano a dire «stesso spettacolo»",
      not RAU.stesso_organizzatore("https://www.ticketone.it/event/a/", "https://www.ticketone.it/event/b/"))
prova("doppioni: Schiaccianoci alla Scala e al Lirico restano due spettacoli",
      not RAU.stesso_organizzatore("https://www.teatroallascala.org/", "https://www.ticketone.it/artist/balletto-milano/"))
prova("doppioni: fonte su un sottodominio dello stesso teatro (stagione2027.tcbo.it ↔ tcbo.it)",
      RAU.stesso_organizzatore("https://stagione2027.tcbo.it/", "https://www.tcbo.it/evento/danza/tao-dancetheatre-2027/"))
prova("doppioni: due articoli di giornale non dicono «stesso spettacolo»",
      not RAU.stesso_organizzatore("https://www.connessiallopera.it/a/", "https://www.connessiallopera.it/b/"))
prova("doppioni: stessa pagina d'acquisto dell'evento = stesso spettacolo (Ulisse al Comunale, 23/11)",
      RAU.stesso_biglietto("https://tcbo.vivaticket.it/it/event/il-ritorno-di-ulisse-in-patria/316600",
                           "https://tcbo.vivaticket.it/it/event/il-ritorno-di-ulisse-in-patria/316600?x=1"))
prova("doppioni: la pagina di un luogo su una biglietteria non basta",
      not RAU.stesso_biglietto("https://www.ticketone.it/city/bologna-218/venue/teatro-duse-16236/", "https://www.ticketone.it/city/bologna-218/venue/teatro-duse-16236/"))
prova("mostre: allestimenti di anni scartati, mostre vere tenute",
      RAU.permanente("2013-12-03", "2030-12-31", "2026-11-23") and RAU.permanente("2023-06-20", "2028-06-20", "2026-11-23")
      and not RAU.permanente("2026-11-20", "2027-02-07", "2026-11-23") and not RAU.permanente("2026-12-11", "2027-05-02", "2026-11-23"))
_sedi = {"Foyer Rossini": "Teatro Comunale – Foyer Rossini", "Persiceto": ["Teatro Comunale di San Giovanni in Persiceto", "San Giovanni in Persiceto"],
         "Auditorium Manzoni": "Auditorium Manzoni", "Teatro Comunale(?! di)": "Teatro Comunale"}
prova("sala: «Nabucco … Teatro Comunale» va al Comunale, non all'Auditorium Manzoni",
      RAU.sala_da_testo("Nabucco 3, 4, 5 novembre 2027 Teatro Comunale. Biglietti", _sedi, "Auditorium Manzoni") == ("Teatro Comunale", None))
prova("sala: Persiceto porta anche il comune",
      RAU.sala_da_testo("Concerto di Gala 26 novembre Teatro Comunale di San Giovanni in Persiceto", _sedi, "x") == ("Teatro Comunale di San Giovanni in Persiceto", "San Giovanni in Persiceto"))
prova("sala: senza riscontro resta la sala di base", RAU.sala_da_testo("Concerto da camera", _sedi, "Auditorium Manzoni") == ("Auditorium Manzoni", None))
import aggiorna as AGG  # noqa: E402
prova("doppioni: «P.F.M.» e «PFM – Premiata Forneria Marconi» sono lo stesso titolo", AGG.stesso_titolo("P.F.M.", "PFM – Premiata Forneria Marconi"))
prova("doppioni: «Sottotono» e «Sotto Tono», «Jax» e «J-Ax» uniti", AGG.stesso_titolo("Sottotono", "Sotto Tono") and AGG.stesso_titolo("Jax", "J-Ax"))
prova("doppioni: titoli diversi restano diversi", not AGG.stesso_titolo("Bonetti", "Bolero") and not AGG.stesso_titolo("Io", "Iosonouncane"))
_ea = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eventi_auto.py"), encoding="utf-8").read()
prova("eventi_auto usa la lettura nuova di arte.it e la regola dello stesso organizzatore",
      "RA.arte_blocchi(" in _ea and "RA.stesso_organizzatore(" in _ea and 'e.get("luogo") or luogo' in _ea)

# ---------------------------------------------------------------- descrizioni lette dai siti (23/11/2026)
# Stefano: «usa cobra per cercare descrizioni, link sbagliati da correggere ed ogni azione necessaria per migliorare il
# sito». Casi veri trovati in guida il 23/11: menu dell'Ecoteatro, intestazioni dei Magazzini Generali, contatti del Bravo.
prova("descrizioni: il menu del sito non è una descrizione",
      RAU.pulisci_descrizione("ECOTEATRO THE GALLERY THE FRAME LO STAFF STAGIONE 2026/27 BIGLIETTI E ABBONAMENTI PER LE SCUOLE CORSI DI TEATRO AFFITTA IL TEATRO CONTATTI HOME") == "")
prova("descrizioni: via l'intestazione «TITOLO | LOCALE | DATA | ORE»",
      RAU.pulisci_descrizione("SANTI FRANCESI | MAGAZZINI GEENRALI | 01 APRILE 2027 | ORE 20.00 | MAGAZZINI GENERALI Un viaggio sonoro intimo e potente sta per arrivare.")
      == "Un viaggio sonoro intimo e potente sta per arrivare.")
prova("descrizioni: mai telefoni ed email in guida",
      RAU.pulisci_descrizione("Dettagli a breve… ___ INFO & PRENOTAZIONI: 051 266112 / 333 5973089 info@bravocaffe.it PRENOTA QUI IL TUO TAVOLO PER LA CENA") == "")
prova("descrizioni: la frase tagliata a metà finisce con i puntini, non con «e»",
      RAU.pulisci_descrizione("Diva è un monologo comico che mescola stand-up comedy, autobiografia e") == "Diva è un monologo comico che mescola stand-up comedy, autobiografia…")
prova("descrizioni: data, ora e sala in mezzo al testo vanno via",
      "Sala Puccini" not in RAU.pulisci_descrizione("VOICE TIME I concerti della domenica mattina Domenica 29 novembre ore 11:00 Sala Puccini VOICE TIME Concerti a cura delle classi di canto"))
prova("descrizioni: quelle buone e quelle generiche restano come sono",
      all(RAU.pulisci_descrizione(t) == t for t in ("Con Luca Bizzarri.", "I Double Soul propongono un viaggio nella musica soul.",
                                                   "Serata nel club APOLLO CLUB MILANO.", "Comicità all'ARCA.", "Spettacolo di prosa.")))
prova("eventi_auto ripulisce le descrizioni lette dai siti", _ea.count("RA.pulisci_descrizione(") >= 2)

# ---------------------------------------------------------------- indirizzi senza numero civico (27/11/2026)
import pagine_eventi as PE  # noqa: E402
prova("indirizzi: via e numero insieme", PE.via_civico({"via": "Via Cartoleria", "civico": "42"}) == "Via Cartoleria 42")
prova("indirizzi: senza numero civico solo la via, senza spazio in più",
      PE.via_civico({"via": "Largo Gustav Mahler", "civico": ""}) == "Largo Gustav Mahler")

# ---------------------------------------------------------------- mostre: minimo a mano (28/11/2026)
import json, subprocess as _sp2, tempfile as _tf2
_d = _tf2.mkdtemp()
_m = [dict(titolo=f"Mostra {i}", sede="Museo Civico San Domenico", citta="Forlì", inizio="2026-11-01", fine="2027-01-10",
           categoria="Pittura", descrizione="Mostra di pittura", ingresso="da verificare", orari="", fonte="https://example.org/" + str(i),
           sito="", biglietti="", biglietti_tipo="") for i in range(3)]
json.dump(_m, open(os.path.join(_d, "mostre.json"), "w"))
_ag = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aggiorna.py")
_r1 = _sp2.run([sys.executable, _ag, "mostre.json", "--mostre", "--citta", "fc", "--oggi", "2026-11-28"], cwd=_d, capture_output=True)
_r2 = _sp2.run([sys.executable, _ag, "mostre.json", "--mostre", "--citta", "fc", "--oggi", "2026-11-28", "--minimo", "3"], cwd=_d, capture_output=True)
# 9/12/2026 (Stefano 19:06: nessun numero minimo): 3 mostre vere si scrivono anche senza --minimo
prova("mostre: 3 mostre si scrivono (nessun minimo di 5), anche con --minimo 3", _r1.returncode == 0 and _r2.returncode == 0)

# 9/12/2026 (Stefano 19:06: nessun minimo): 3 spettacoli veri in una provincia nuova si scrivono; da 400 a 3 no (fonte rotta)
_e = [dict(id="", data="2099-01-0%d" % (i + 1), fino="", ora="21:00", artista=f"Spettacolo {i}", luogo="Teatro dei Rinnovati",
           citta="Siena", genere="Teatro", tipo="Prosa", rassegna="", descrizione="Uno spettacolo di prosa al teatro.",
           fonte="https://example.org/" + str(i), biglietti="", biglietti_tipo="") for i in range(3)]
_d2 = _tf2.mkdtemp(); json.dump(_e, open(os.path.join(_d2, "ev.json"), "w"))
_r3 = _sp2.run([sys.executable, _ag, "ev.json", "--citta", "si", "--out", os.path.join(_d2, "nuovo.js"), "--oggi", "2026-12-09"], cwd=_d2, capture_output=True)
open(os.path.join(_d2, "pieno.js"), "w").write("window.EVENTI_DATA=" + json.dumps({"eventi": [{"id": "e%03d" % i} for i in range(400)]}, separators=(",", ":")) + ";")
_r4 = _sp2.run([sys.executable, _ag, "ev.json", "--citta", "si", "--out", os.path.join(_d2, "pieno.js"), "--oggi", "2026-12-09"], cwd=_d2, capture_output=True)
prova("eventi: 3 spettacoli di una provincia nuova si scrivono, un crollo da 400 a 3 no", _r3.returncode == 0 and _r4.returncode == 1)

# sport tolto il 14/12/2026 (Stefano: «cancella tutto»): la sua prova è nell'archivio di ristoranti-archivio

# ---------------------------------------------------------------- mappa delle fonti (28/11/2026)
import fonti as _FO  # noqa: E402
prova("fonti: la mappa vera è in ordine", _FO.controlla() == [])
prova("fonti: dati/sentinella.json è quello generato dalla mappa",
      json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "sentinella.json"), encoding="utf-8"))
      == _FO.sentinella_da_mappa(_FO.carica()))
prova("fonti: i segnaposti si riempiono per città e mese",
      _FO.riempi("https://www.arte.it/calendario-arte/{arte}/{aaaa}/{mm}/", "fc", datetime.date(2027, 1, 5)) == "https://www.arte.it/calendario-arte/forli-cesena/2027/01/"
      and _FO.riempi("https://x.it/{mese_nome}-{aaaa}", "mo", datetime.date(2026, 12, 1)) == "https://x.it/dicembre-2026")
if os.path.exists(os.path.join(RAD, "index.html")) and os.path.isdir(os.path.join(RAD, ".github")):
    _d3 = copia()
    os.makedirs(os.path.join(_d3, "dati"), exist_ok=True)
    _m3 = _FO.carica()
    _m3["pagine"] = [x for x in _m3["pagine"] if x["citta"] != "fc"] + [dict(citta="xx", nome="prova", url="http://a", tipo="boh", copre=["x"], sorveglia=True)]
    json.dump(_m3, open(os.path.join(_d3, "dati", "fonti.json"), "w"))
    _e3 = _FO.controlla(_d3)
    prova("fonti: il controllo prende città accesa senza pagine, città sconosciuta, tipo sbagliato e indirizzo non https",
          any("Forlì-Cesena" in x for x in _e3) and any("sconosciuta" in x for x in _e3) and any("tipo" in x for x in _e3) and any("https" in x for x in _e3))

# ---------------------------------------------------------------- Dinners: quale file dell'indice usa la pagina
# 29/11/2026: dal 24/11 la pagina di Dinners carica prima «ix1.<impronta>.json» (elenco leggero, scritto anche in
# manifest.json) e non più «idx.…»: il controllo cercava solo «idx» e dava un rosso finto per cinque giorni.
_pag_nuova = 'let IDXF="ix1.a21a6d32e3.json";var f="ix1.a21a6d32e3.json"'
_man = {"idx": "ix1.a21a6d32e3.json", "full": "idx.e8ca98b7cc.json"}
prova("Dinners: dal manifest si prende il file che la pagina scarica davvero (ix1)",
      V.file_indice_dinners(_pag_nuova, _man) == ("ix1.a21a6d32e3.json", "idx.e8ca98b7cc.json"))
prova("Dinners: senza manifest la pagina nuova (ix1) basta",
      V.file_indice_dinners(_pag_nuova, None) == ("ix1.a21a6d32e3.json", None))
prova("Dinners: la pagina di prima (idx) continua a valere",
      V.file_indice_dinners('IDXF="idx.0123456789.json"', None) == ("idx.0123456789.json", None))
prova("Dinners: una pagina senza nessun indice si vede",
      V.file_indice_dinners("<html>niente</html>", None) == (None, None))
prova("Dinners: un manifest rotto non nasconde il file scritto nella pagina",
      V.file_indice_dinners(_pag_nuova, {"altro": 1}) == ("ix1.a21a6d32e3.json", None))

# ---------------------------------------------------------------- verifica_locale.py: la prova prima del «pubblica»
# 29/11/2026: una copia generata si prova in locale prima di pubblicarla; una copia rotta deve fermare la pubblicazione.
import tempfile as _tf  # noqa: E402
import verifica_locale as _VL  # noqa: E402
_vuota = _tf.mkdtemp()
prova("verifica locale: una cartella senza index.html si ferma",
      any(e[0] == "errore" for e in _VL.controlla("dinners", _vuota)))
open(os.path.join(_vuota, "index.html"), "w").write("<html>nessun indice</html>")
_es = _VL.controlla("dinners", _vuota)
prova("verifica locale: una pagina di Dinners senza indice si ferma (il guasto del 24/11)",
      any(e[0] == "errore" and "indice" in e[1] for e in _es))
prova("verifica locale: guarda solo la guida chiesta", all(e[1].startswith("Dinners") for e in _es))
_din = os.path.join(os.path.dirname(RAD), "achdinners.com")
if os.path.isfile(os.path.join(_din, "manifest.json")):
    prova("verifica locale: la copia di achdinners.com qui accanto passa",
          not [e for e in _VL.controlla("dinners", _din) if e[0] == "errore"])

# ---------------------------------------------------------------- Dinners: la guida alla radice, la classica non si pubblica più
# 3/12/2026 (Stefano, chat Dinners): guida nuova alla radice. 9/12/2026 («togli la classica»): /classica/ rimanda alla guida,
# WhatsApp e schede nel browser si provano nella guida (vista Cerca), inglese con /en.json e lingua.js nelle altre pagine.
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verifica.py"), encoding="utf-8").read()
prova("Dinners: il tasto WhatsApp si cerca nella guida", '("Dinners, tasto WhatsApp", B["dinners"], "wa.me/")' in _src)
prova("Dinners: /classica/ deve rimandare alla guida", '("Dinners, la vecchia /classica/ rimanda alla guida", B["dinners"] + "classica/", \'location.replace("/"\')' in _src)
prova("Dinners: si controllano i file dell'inglese", '"en.json", "en.guida."' in _src and '"/lingua.js")' in _src)
# 9/12/2026 (coordinamento): il browser apre BROWSER (copie dei siti servite, perché Bot Fight Mode lo ferma sui siti veri)
prova("Dinners: le schede nel browser si provano nella vista Cerca della guida", ('"dinners": {"url": BROWSER["dinners"] + "#cerca=osteria"' in _src or '"dinners": {"url": B["dinners"] + "#cerca=osteria"' in _src) and 'g.get("riempi", "")' in _src)
prova("Dinners: nessun controllo guarda ancora la guida classica", 'B["dinners"] + "classica/", "function waDin(' not in _src and "button.card" not in _src.split('"dinners": {')[1].split("}")[0])
prova("Dinners: si controlla che la pagina principale sia lo Scorri", '"ACH-RADICE-SCORRI"' in _src)

# ---------------------------------------------------------------- nomi dentro un indirizzo
# 14/12/2026 (Cobra): 8 dei 19 «sospetti» del 14/12 erano vie scritte in minuscolo («corso Vittorio Emanuele II 52»)
prova("regola dei nomi: un nome dentro un indirizzo è una strada, non un sospetto",
      PR.sospetti({"artista": "X", "descrizione": "Il Teatro Ponchielli (corso Vittorio Emanuele II 52) ospita lo spettacolo."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "Al Teatro Massimo (via Edoardo De Magistris 12) va in scena."}) == [])
prova("riquadro: il nome della via del locale non diventa chi va in scena (Genova e207, 14/12)",
      PR.chi({"artista": "UnigeParty", "chi": "Gabriele D'Annunzio",
              "descrizione": "Giovedì 31 Dicembre Tao Disco Club — Via Gabriele D'Annunzio, 19, Genova. La notte di Capodanno a ritmo reggaeton!"}) == "")
# 17/12/2026 (Cobra): «Teatro Diego Fabbri» (il luogo) e «nel giorno di Santo Stefano» (la festa) non sono chi va in scena
prova("regola dei nomi: il nome dentro il nome del luogo, o un santo di calendario, non è un sospetto",
      PR.sospetti({"artista": "X", "luogo": "Teatro Diego Fabbri", "descrizione": "Venerdì il teatro Diego Fabbri di Forlì ospita il concerto."}) == []
      and PR.sospetti({"artista": "X", "luogo": "Castello", "descrizione": "Nel giorno di Santo Stefano Carovigno riscopre le sue radici."}) == [])
# 23/12/2026 (Cobra): le commedie del festival di Trento iniziano con «di Autore», e «sonata di Ravel», «versione di Praz»,
# «spettacolo di X» nominano l'autore del testo o della musica: non sono chi va in scena (44 sospetti nel giro del 22/12)
prova("regola dei nomi: «di Autore» a inizio descrizione, «sonata di», «versione di» e «spettacolo di» sono autori",
      PR.sospetti({"artista": "X", "descrizione": "di Ernesto Paternoster Il tema è dei più attuali."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "di Ben Jonson – versione di Mario Praz Molla dell’azione è l’ORO."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "Apre la serata la Sonata per violino e violoncello di Maurice Ravel , pagina scarna."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "Il 9 gennaio lo spettacolo di Barbara Bricca intreccia le storie."}) == [])
# 24/12/2026 (Cobra): il regista dopo un titolo fra virgolette e l'omaggio («il rock di Vasco Rossi») non sono chi va in scena
prova("regola dei nomi: «“Titolo” di Regista» e «il rock / i successi / le canzoni di X» nominano l'autore, non chi va in scena",
      PR.sospetti({"artista": "X", "descrizione": "due film: \"Pulp Fiction” di Quentin Tarantino (ore 21:15) e “High Fidelity” di Stephen Frears (ore 23)."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "Il rock di Vasco Rossi, le sonorità blues di Zucchero e i successi di Luciano Ligabue accompagneranno la serata."}) == [])
# 27/12/2026 (Cobra): «Versioni dei dati» salva i dati di TUTTE le province con un modello, non con un elenco scritto a mano
_vy = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".github", "workflows", "versioni.yml"), encoding="utf-8").read()
prova("Versioni dei dati: eventi.js e incontri.js di ogni provincia si salvano (modello */eventi.js)",
      ":(glob)*/eventi.js" in _vy and ":(glob)*/incontri.js" in _vy)
# 27/12/2026 (Cobra): «una delle fiabe più belle di Andersen» (La Regina delle Nevi, La Spezia): fiaba, favola, novella, poema nominano l'autore
prova("regola dei nomi: «fiabe / favole / novelle di X» nominano l'autore, non chi va in scena",
      PR.sospetti({"artista": "X", "descrizione": "Una delle fiabe più belle di Hans Christian Andersen, che ci accompagna in un mondo di ghiaccio."}) == []
      and PR.sospetti({"artista": "X", "descrizione": "Una novella di Luigi Pirandello portata in scena."}) == [])
prova("regola dei nomi: fuori da un indirizzo un nome resta un nome",
      PR.chi({"artista": "X", "descrizione": "Stand-up di Daniele Tinti."}) == "Daniele Tinti")

# ---------------------------------------------------------------- velocità del controllo delle città
# 14/12/2026 (Cobra): cartella_di ricompilava scripts/citta_cfg.py a ogni chiamata (5.670 volte per controllo, 78 s):
# questa prova arrivava a 12 minuti e la notte delle prove del 14/12 non ha finito. Ora il file si legge una volta per versione.
CC._TUTTE.clear()
for _k in ("bo", "mi", "to", "rm", "xx"):
    CC.cartella_di(RAD, _k)
prova("controllo delle città: citta_cfg.py si legge una volta sola, non una per città", len(CC._TUTTE) <= 1)

print(f"\n{len(FALLITE)} prove fallite" if FALLITE else "\nTutte le prove passano")
sys.exit(1 if FALLITE else 0)
