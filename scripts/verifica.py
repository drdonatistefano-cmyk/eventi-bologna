"""Verifica delle tre guide di Ach, da più punti di vista, in tre livelli di approfondimento.

Uso: python3 scripts/verifica.py LIVELLO USCITA.json [ID_RICHIESTA]
  1 = rapida (circa 1 minuto, senza browser): pagine, dati, servizi, posta, automazioni
  2 = completa (circa 8 minuti): in più le guide provate in un browser come su un telefono, link a campione, sicurezza
  3 = approfondita (circa 30 minuti): tre larghezze di schermo, campioni grandi, codice pubblico passato al setaccio
Non modifica nulla: legge soltanto. Il rapporto è pubblico (ramo «statistiche»): niente dati riservati qui dentro.
Regola (REGOLE.md §8 quater): ogni funzione nuova delle guide aggiunge qui il suo controllo.
Le prove di questo guardiano sono in scripts/prova_verifica.py; gli avvisi accettati in scripts/verifica_eccezioni.json.
15/11/2026 (eccezioni e link senza risposta: 16/11/2026).
"""
import concurrent.futures as cf
import datetime
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)
# città accese (dati/citta_attive.json; fino al 3/12/2026 CITTA_ATTIVE nella guida di prima) con (cartella con la barra, nome): ogni città nuova entra da sola nei controlli
EV_CITTA = [((_CC.TUTTE[k][1] + "/") if _CC.TUTTE[k][1] else "", _CC.TUTTE[k][0]) for k in _CC.attive() if k in _CC.TUTTE]
import urllib.parse

import requests

LIV = int(sys.argv[1]) if len(sys.argv) > 1 else 1
OUT = sys.argv[2] if len(sys.argv) > 2 else "verifica.json"
RICHIESTA = sys.argv[3] if len(sys.argv) > 3 else ""
B = {"places": os.environ.get("VER_PLACES", "https://achplaces.com/"),
     "dinners": os.environ.get("VER_DINNERS", "https://achdinners.com/"),
     "events": os.environ.get("VER_EVENTS", "https://achevents.com/")}
SERVIZI = os.environ.get("VER_SERVIZI", "https://servizi.achplaces.com")
LOCALE = any("localhost" in v for v in B.values())
# 9/12/2026 (coordinamento, Stefano: «correggi alla radice»): Bot Fight Mode di Cloudflare (acceso sui quattro domini, Stefano 5/12
# «Io non lo spegnerei») ferma il browser di GitHub con «Just a moment… Performing security verification»: le prove nel browser
# andavano tutte in tempo scaduto dal 3/12. Il browser ora apre le COPIE dei siti (stesso contenuto che GitHub Pages pubblica,
# ramo main dei repository pubblici) servite qui dentro: VER_COPIE = cartella con achplaces, achdinners.com, eventi-bologna
# (le scarica il flusso, passo «Copie dei siti per il browser»). Senza VER_COPIE il browser apre i siti veri, come prima.
COPIE = os.environ.get("VER_COPIE", "")
CARTELLE_COPIE = {"places": "achplaces/_site", "dinners": "achdinners.com/_site", "events": "eventi-bologna"}   # _site: come pubblica.yml
BROWSER = dict(B)


def voci_modulo(html):
    """Quante voci ha l'elenco dei luoghi (select id="sl") nella pagina del modulo delle correzioni."""
    m = re.search(r'<select[^>]*id="sl"[^>]*>(.*?)</select>', html or "", re.S)
    return len(re.findall(r"<option\b", m.group(1))) if m else 0


def servi_copie():
    """Serve le copie dei siti su indirizzi locali e mette i loro indirizzi in BROWSER (solo se VER_COPIE c'è)."""
    if not COPIE or LOCALE:
        return {}
    from verifica_locale import servi
    serviti = {}
    for g, cart in CARTELLE_COPIE.items():
        d = os.path.join(COPIE, cart)
        if os.path.isfile(os.path.join(d, "index.html")):
            serviti[g] = servi(d)
            BROWSER[g] = serviti[g][1]
    return serviti
# 29/11/2026: VER_SOLO=dinners (o events, places, separati da virgola) fa solo i controlli dei dati di quelle guide:
# serve a scripts/verifica_locale.py, che prova una copia appena generata prima del «pubblica» (REGOLE 10).
SOLO = {g.strip() for g in os.environ.get("VER_SOLO", "").split(",") if g.strip()}
UA = {"User-Agent": "Mozilla/5.0 (compatible; ach-verifica/1.0)"}
PROPRIETARIO = os.environ.get("GITHUB_REPOSITORY_OWNER", "")
random.seed(int(time.time()) // 86400)   # stesso campione per tutto il giorno: un errore si può ricontrollare

VISTE = []


class Vista:
    def __init__(self, nome, cosa):
        self.d = {"nome": nome, "cosa": cosa, "controlli": []}
        VISTE.append(self.d)

    def _c(self, esito, nome, dettaglio=""):
        self.d["controlli"].append({"esito": esito, "nome": nome, "dettaglio": str(dettaglio)[:400]})

    def ok(self, nome, dettaglio=""): self._c("ok", nome, dettaglio)
    def avviso(self, nome, dettaglio=""): self._c("avviso", nome, dettaglio)
    def errore(self, nome, dettaglio=""): self._c("errore", nome, dettaglio)

    def se(self, cond, nome, dettaglio="", grave=True):
        (self.ok if cond else (self.errore if grave else self.avviso))(nome, dettaglio)
        return cond


# 3/12/2026 (Stefano: limite di velocità «Rastrellamenti» su Cloudflare, 50 richieste in 10 secondi per indirizzo; poi
# anche su Events, Dinners e Dishes): sui nostri siti la Verifica va a passo, al massimo una richiesta ogni PASSO secondi
# per sito anche con più fili (30 in 10 secondi), e un 429 si riprova dopo 11 secondi invece di contare come pagina rotta.
import threading  # noqa: E402
NOSTRI = ("achplaces.com", "achevents.com", "achdinners.com", "achdishes.com")
PASSO = 0.34
_RITMO, _CHIAVE = {}, threading.Lock()


def a_passo(url):
    """Aspetta il proprio turno se l'indirizzo è di uno dei nostri siti; restituisce True se lo è."""
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    h = h[4:] if h.startswith("www.") else h
    if h not in NOSTRI:
        return False
    with _CHIAVE:
        t = max(time.time(), _RITMO.get(h, 0.0))
        _RITMO[h] = t + PASSO
    d = t - time.time()
    if d > 0:
        time.sleep(d)
    return True


def prendi(url, **k):
    t = time.time()
    nostro = a_passo(url)
    to = k.pop("timeout", 25)
    try:
        r = requests.get(url, headers=UA, timeout=to, **k)
        if r.status_code == 429 and nostro:
            time.sleep(11)
            a_passo(url)
            r = requests.get(url, headers=UA, timeout=to, **k)
        return r, time.time() - t
    except Exception as e:
        return None, str(e)[:120]


def stato(url, metodo="GET", **k):
    nostro = a_passo(url)
    try:
        for volta in (1, 2):
            r = requests.request(metodo, url, headers=UA, timeout=20, allow_redirects=True, stream=True, **k)
            s = r.status_code
            r.close()
            if s == 429 and nostro and volta == 1:
                time.sleep(11)
                a_passo(url)
                continue
            return s
    except Exception:
        return 0


def protetto(v, nome, fn):
    """Un controllo che si rompe non deve fermare gli altri: diventa un errore nel rapporto."""
    try:
        fn()
    except Exception as e:
        v.errore(nome, f"il controllo si è interrotto: {type(e).__name__}: {e}")


def js_dati(testo):
    return json.loads(testo[testo.index("=") + 1:].rstrip().rstrip(";"))


def file_indice_dinners(pagina, manifest):
    """29/11/2026: (file che la pagina di Dinners scarica per primo, indice intero o None).
    Prima il manifest.json (lo stesso che usa la pagina: «idx» e «full»), poi il nome scritto nella pagina:
    «ix1.<impronta>.json» dal 24/11, «idx.<impronta>.json» prima. (None, None) se non c'è nessun indice."""
    nome = re.compile(r"^(?:idx|ix1)\.[0-9a-f]+\.json$")
    if isinstance(manifest, dict) and nome.match(str(manifest.get("idx", ""))):
        full = manifest.get("full")
        return manifest["idx"], (full if full and nome.match(str(full)) else None)
    m = re.search(r"(?:idx|ix1)\.[0-9a-f]+\.json", pagina or "")
    return (m.group(0) if m else None), None


def copie_diverse(copie):
    """Dato {guida: contenuto o None}, le guide la cui copia è diversa da quella più comune.
    Una copia che non si è potuta scaricare (None) non conta: «non sono riuscito a guardare» non è «diversa»."""
    import collections
    lette = {g: c for g, c in copie.items() if c is not None}
    if not lette:
        return []
    comune = collections.Counter(lette.values()).most_common(1)[0][0]
    return [g for g, c in lette.items() if c != comune]


# 29/11/2026 (proposta da approvare): i giri di Events sono il lunedì e il giovedì → fino a 4 giorni è normale.
EV_VERDE, EV_GRAVE = 4, 6


def eta_aggiornamento(eta):
    """(esito, grave) per l'età in giorni dell'ultimo aggiornamento di una città di Events."""
    if eta <= EV_VERDE:
        return "ok", False
    return "avviso", eta > EV_GRAVE


def passati_prima(ev, aggiornato):
    """Eventi finiti prima del giorno dell'ultimo aggiornamento: quelli che il giro avrebbe dovuto togliere."""
    return [e for e in ev if (e.get("fino") or e.get("data") or "9") < aggiornato]


import descrizioni as _DS  # noqa: E402  (29/11/2026: descrizioni generiche)


def giudizio_generiche(ev):
    """(esito, grave): verde se nessuna scheda ha la descrizione generica, avviso se qualcuna, errore oltre il 2%."""
    n = len(_DS.generiche(ev))
    if n == 0:
        return "ok", False
    if n > len(ev) * _DS.SOGLIA_ERRORE:
        return "errore", True
    return "avviso", False


def classifica_link(esiti):
    """Divide (indirizzo, codice) in rotti (404, 410), dubbi (altri 4xx/5xx: il sito rifiuta i controlli)
    e senza risposta (0: non siamo riusciti a guardare, non vuol dire che il link è rotto)."""
    rotti = [(u, s) for u, s in esiti if s in (404, 410)]
    dubbi = [(u, s) for u, s in esiti if s >= 400 and s not in (404, 410)]
    zitti = [(u, s) for u, s in esiti if s == 0]
    return {"rotti": rotti, "dubbi": dubbi, "senza_risposta": zitti, "provati": len(esiti), "guardati": len(esiti) - len(zitti)}


def giudizio_link(r):
    """ok fino al 3% di rotti fra i link guardati davvero, avviso fino al 10%, poi errore.
    Se meno di metà dei link ha risposto il controllo non ha visto abbastanza: avviso, mai «tutto bene»."""
    if r["guardati"] < r["provati"] / 2:
        return "avviso"
    q = len(r["rotti"]) / max(1, r["guardati"])
    return "ok" if q <= 0.03 else "avviso" if q <= 0.10 else "errore"


def riassumi_giri(giri, presenti):
    """Dai giri di GitHub (dal più recente): l'esito dell'ultimo giro di ogni programma, quante volte è fallito,
    e quali programmi hanno l'ultimo giro fallito. «presenti» sono i file dei flussi che esistono ancora:
    i giri di un flusso tolto non contano. Se l'elenco non si è potuto leggere (None) non si scarta nulla."""
    # 20/11/2026: i giri si raggruppano per FILE del flusso, non per nome. Un flusso con il file illeggibile fallisce con il
    # nome uguale al percorso (".github/workflows/x.yml"); i giri buoni dopo la correzione hanno il nome vero, e il rapporto
    # restava rosso per tre giorni per un flusso già sistemato (controllo_biglietti.yml, 19-20/11).
    ultimo, falliti, tot, nome = {}, {}, 0, {}
    for r in giri:
        if r.get("status") != "completed":
            continue
        if presenti is not None and os.path.basename(r.get("path") or "") not in presenti:
            continue
        tot += 1
        f = os.path.basename(r.get("path") or "") or r["name"]
        if f not in nome or nome[f].startswith(".github/"):
            nome[f] = r["name"]
        ultimo.setdefault(f, r["conclusion"])
        if r["conclusion"] in ("failure", "timed_out", "startup_failure"):
            falliti[f] = falliti.get(f, 0) + 1
    ultimo = {nome[f]: c for f, c in ultimo.items()}
    falliti = {nome[f]: n for f, n in falliti.items()}
    rotti = [n for n, c in ultimo.items() if c in ("failure", "timed_out", "startup_failure")]
    return {"ultimo": ultimo, "falliti": falliti, "tot": tot, "rotti": rotti}


# ---------------------------------------------------------------- eccezioni accettate (REGOLE §8 quater.6)
ECCEZIONI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verifica_eccezioni.json")


def leggi_eccezioni(percorso=ECCEZIONI):
    try:
        return json.load(open(percorso, encoding="utf-8")).get("accettati", [])
    except FileNotFoundError:
        return []


def applica_eccezioni(viste, voci, oggi):
    """Un avviso coperto da una voce valida diventa «ok» con dettaglio «noto, ...».
    Una voce copre solo se il controllo contiene TUTTE le sue parole; senza parole o senza scadenza non copre nulla.
    Gli errori non si perdonano mai. Restituisce le voci scadute, che vanno segnalate."""
    scadute, valide = [], []
    for e in voci:
        try:
            scade = datetime.date.fromisoformat(e.get("scade", ""))
        except ValueError:
            continue
        if not e.get("contiene"):
            continue
        (valide if scade >= oggi else scadute).append(e)
    for vi in viste:
        for c in vi["controlli"]:
            if c["esito"] != "avviso":
                continue
            testo = (c["nome"] + " " + c["dettaglio"]).lower()
            for e in valide:
                if all(p.lower() in testo for p in e["contiene"]):
                    c["esito"] = "ok"
                    c["dettaglio"] = (f"noto, accettato fino al {e['scade']}: {e.get('motivo', '')}" + (" · " + c["dettaglio"] if c["dettaglio"] else ""))[:400]
                    break
    return scadute


# ---------------------------------------------------------------- 1. pagine
def vista_pagine():
    v = Vista("Pagine e disponibilità", "Le pagine principali rispondono, in fretta e con il contenuto giusto")
    # 4/12/2026 (Cobra): dal 3/12 08:00 achevents.com è lo Scorri (Stefano 3/12 07:28 «togli la vecchia»): i segni della
    # guida di prima (ach-guide__coll, mopen, mcom, F.id="nAf") davano 5 avvisi falsi; ora i segni dello Scorri. Il tasto
    # WhatsApp (function waEv) resta: nello Scorri manca davvero. Places: dal 9/12 il segno di Scorri (ACH-RADICE-SCORRI),
    # non più il riquadro nAm della guida classica.
    pagine = [("Places", B["places"], "Ach"),
              # 9/12/2026 (Stefano, chat Places): la vecchia pagina Mappa della guida classica (filtri.html) sparisce e rimanda
              # alla Mappa di Scorri; qui basta che risponda con la pagina di Places (prima il canvas, dopo il rimando)
              ("Places, pagina Mappa (filtri.html) rimanda alla Mappa della guida", B["places"] + "filtri.html", "#mappa"),
              # 9/12/2026 18:22 (Stefano «pubblica»): guida classica cancellata dal sito; Metodo e Fonti sono pagine; inglese in Scorri
              ("Places, la vecchia /classica/ rimanda alla guida", B["places"] + "classica/", 'location.replace("/"'),
              ("Places, Metodo e regole", B["places"] + "metodo/", "Metodo e regole"), ("Places, Archivio delle fonti", B["places"] + "fonti/", 'id="srcq"'),
              ("Places, inglese nella guida", B["places"], "ACH_EN_PIU"), ("Places, Sostenitori nella guida", B["places"], '/sostenitori/'),
              ("Places, Chi siamo", B["places"] + "chi-siamo/", "Chi siamo"), ("Places, Privacy", B["places"] + "privacy/", "privacy"),
              ("Places, mappa del sito", B["places"] + "sitemap.xml", "<sitemap"), ("Places, robots", B["places"] + "robots.txt", "Sitemap"),
              # 15/11/2026: la guida come un'app (icona sulla schermata Home)
              ("Places, app: manifesto", B["places"] + "app.webmanifest", "standalone"), ("Places, app: pagina per gli ospiti", B["places"] + "app/", "achInstalla"),
              ("Dinners, app: manifesto", B["dinners"] + "app.webmanifest", "standalone"), ("Dinners, app: pagina per gli ospiti", B["dinners"] + "app/", "achInstalla"),
              ("Events, app: manifesto", B["events"] + "app.webmanifest", "standalone"), ("Events, app: pagina per gli ospiti", B["events"] + "app/", "achInstalla"),
              # 16/11/2026: tasto WhatsApp nella scheda (REGOLE 8 sexies); Places quando la chat Places lo pubblica
              ("Dinners, tasto WhatsApp", B["dinners"], "wa.me/"),   # 9/12/2026: la guida classica non si pubblica più, WhatsApp è nella guida
              # 3/12/2026 (Stefano, chat Dinners): Scorri è la pagina principale di achdinners.com, la guida di prima in /classica/
              # (achdinners.com/scripts/radice.py, pubblicato da .github/workflows/pubblica.yml come Places)
              ("Dinners, Scorri pagina principale", B["dinners"], "ACH-RADICE-SCORRI"), ("Dinners, la vecchia /classica/ rimanda alla guida", B["dinners"] + "classica/", 'location.replace("/"'),
              ("Dinners, inglese: file della lingua", B["dinners"] + "en.json", "en.guida."), ("Dinners, inglese nelle altre pagine", B["dinners"] + "chi-siamo/", "/lingua.js"), ("Events, tasto WhatsApp", B["events"], "function waEv("),
              ("Events Milano, tasto WhatsApp", B["events"] + "milano/", "function waEv("),
              ("Events, pagina Collaborano con noi", B["events"] + "collaborano/", "Teatro Dal Verme"),
              ("Events, pulsante Collaborano con noi", B["events"], 'href="/collaborano/"'),
              # 16/11/2026: filtri nuovi (chip in alto e foglio a gruppi)
              # 18/11/2026: la scheda piccola non è un pulsante con dentro altri link (WebAbility); Ravenna e Ferrara
              ("Events, schede piccole accessibili", B["events"], 'aria-label="Scheda dell'), ("Events, comune nelle schede", B["events"], "x.citta"), ("Events, clic Biglietti con il sito di arrivo", B["events"], "clic-biglietti/"), ("Events Ravenna", B["events"] + "ravenna/", "Events"),
              ("Events Ferrara", B["events"] + "ferrara/", "Events"),
              # 24/11/2026: quarta guida Ach's Dishes (ex AchRecipes) e il suo bottone fra le guide di Events
              ("Dishes", "https://achdishes.com/", "Ach's Dishes"), ("Events, bottone Dishes fra le guide", B["events"], "guide/vai-dishes"),
              ("Events Milano, bottone Dishes fra le guide", B["events"] + "milano/", "guide/vai-dishes"),
              ("Events, filtri nuovi", B["events"], 'id="filtri"'), ("Places, Scorri pagina principale", B["places"], "ACH-RADICE-SCORRI"), ("Places, tasto WhatsApp", B["places"], "function waPl("), ("Events Milano, filtri nuovi", B["events"] + "milano/", 'id="filtri"'),
              ("Dinners", B["dinners"], "Dinners"), ("Dinners, Chi siamo", B["dinners"] + "chi-siamo/", "Chi siamo"),
              ("Dinners, Privacy", B["dinners"] + "privacy/", "privacy"),
              ("Events Bologna", B["events"], "Events"), ("Events Milano", B["events"] + "milano/", "Events"),
              ("Events, Chi siamo", B["events"] + "chi-siamo/", "Chi siamo"), ("Events, Privacy", B["events"] + "privacy/", "privacy"),
              # 18/11/2026 (lavoro SEO approvato da Stefano): mappe del sito, robots e indirizzo canonico delle città
              ("Events, robots", B["events"] + "robots.txt", "Sitemap"), ("Events, mappa del sito", B["events"] + "sitemap.xml", "<urlset"),
              ("Dinners, robots", B["dinners"] + "robots.txt", "Sitemap"), ("Dinners, mappa del sito", B["dinners"] + "sitemap.xml", "<sitemap"),
              ("Events Bologna, indirizzo canonico", B["events"], '<link rel="canonical" href="https://achevents.com/">'),
              ("Events Milano, indirizzo canonico", B["events"] + "milano/", '<link rel="canonical" href="https://achevents.com/milano/">'),
              ("Events Ravenna, indirizzo canonico", B["events"] + "ravenna/", '<link rel="canonical" href="https://achevents.com/ravenna/">'),
              ("Events Ferrara, indirizzo canonico", B["events"] + "ferrara/", '<link rel="canonical" href="https://achevents.com/ferrara/">'),
              ("Statistiche Places", B["places"] + "statistiche.html", "<html"), ("Statistiche Dinners", B["dinners"] + "statistiche.html", "<html"),
              ("Statistiche Events", B["events"] + "statistiche.html", "<html"), ("Velocità", B["events"] + "velocita.html", "<html")]
    # 28/11/2026: le città accese dopo Ferrara (Modena, Forlì-Cesena, Firenze, ...) entrano da sole
    for cart, nome in EV_CITTA:
        if nome not in ("Bologna", "Milano", "Ravenna", "Ferrara"):
            pagine += [(f"Events {nome}", B["events"] + cart, "Events"),
                       (f"Events {nome}, indirizzo canonico", B["events"] + cart, f'<link rel="canonical" href="https://achevents.com/{cart}">')]
    with cf.ThreadPoolExecutor(8) as ex:
        ris = list(ex.map(lambda p: prendi(p[1]), pagine))
    for (nome, url, segno), (r, t) in zip(pagine, ris):
        if r is None:
            v.errore(nome, f"non raggiungibile: {t}")
        elif r.status_code != 200:
            v.errore(nome, f"risposta {r.status_code} ({url})")
        elif segno.lower() not in r.text.lower():
            v.errore(nome, f"la pagina risponde ma manca «{segno}»: contenuto inatteso")
        elif t > 3:
            v.avviso(nome, f"lenta a rispondere: {t:.1f} s")
        else:
            v.ok(nome, f"{t:.2f} s")
    if not LOCALE:
        for g, u in B.items():
            s = stato(u.replace("https://", "http://"))
            v.se(s == 200, f"{g}: l'indirizzo senza https porta al sito", f"risposta {s}", grave=False)
    # le parti comuni delle guide restano uguali (REGOLE §8 sexies.3, 16/11/2026): oggi installa.js
    copie = {}
    for g, u in B.items():
        r, _ = prendi(u + "installa.js")
        copie[g] = r.content if r is not None and r.status_code == 200 else None
    diverse = copie_diverse(copie)
    lette = [g for g, c in copie.items() if c is not None]
    if len(lette) < 2:
        v.avviso("installa.js uguale nelle tre guide", f"lette solo {len(lette)} copie su {len(copie)}")
    else:
        v.se(not diverse, "installa.js uguale nelle tre guide", (f"diversa in: {', '.join(diverse)}" if diverse else f"{len(lette)} copie identiche"), grave=False)


# ---------------------------------------------------------------- 2. dati
def solo_accese(conta, ev_citta=None):
    """13/12/2026 (Cobra): le schede vuote contano solo nelle province ACCESE. schede_vuote.conta() guarda ogni cartella con
    eventi.js, anche le province preparate e spente (Asti, Biella, Savona…): 8 dei 36 errori del 12/12 erano schede che
    nessuno vede. Le spente si guardano prima di accenderle (completezza, controlla_citta). -> conta senza le spente."""
    ev = EV_CITTA if ev_citta is None else ev_citta
    accese = {(cart.rstrip("/") or "bologna") for cart, _n in ev}
    return {c: r for c, r in conta.items() if c in accese}


def problema_in_deroga(problema, motivo):
    """13/12/2026 (Cobra): una provincia accesa in deroga da Stefano (dati/citta_attive.json, «deroghe», 10 e 11/12) ha già
    il suo motivo: il problema della stessa sezione (club, mostre, spettacoli, cinema; «mappa» se il motivo parla di punti)
    resta un avviso, non un errore. Un problema di un'altra sezione resta errore."""
    sez = problema.split(":", 1)[0].strip().lower()
    m = (motivo or "").lower()
    return bool(sez) and (sez in m or (sez == "mappa" and "punti" in m))


def _nomi_in_deroga():
    """Nomi delle province accese in deroga (dati/citta_attive.json, «deroghe»): per loro niente numero minimo di eventi."""
    try:
        import completezza as _K
        return {_K.C.TUTTE[s][0] for s in _K.deroghe() if s in _K.C.TUTTE}
    except Exception:
        return set()


def vista_dati():
    v = Vista("Dati", "I file dei dati esistono, si leggono, sono completi e aggiornati")
    oggi = datetime.date.today()

    def events():
        for citta, base, minimo in (("Bologna", B["events"], 150), ("Milano", B["events"] + "milano/", 200),
                                    ("Ravenna", B["events"] + "ravenna/", 40), ("Ferrara", B["events"] + "ferrara/", 40),   # RA e FE dal 18/11/2026
                                    *[(n, B["events"] + c, 40) for c, n in EV_CITTA if n not in ("Bologna", "Milano", "Ravenna", "Ferrara")]):
            r, _ = prendi(base + "eventi.js")
            if not v.se(r is not None and r.status_code == 200, f"Events {citta}: file degli eventi"):
                continue
            d = js_dati(r.text)
            ev = d.get("eventi", [])
            if citta in _nomi_in_deroga(): minimo = 1   # 10/12/2026 19:40, Stefano: «pubblica tutte e 8» (province in deroga: niente soglia)
            v.se(len(ev) >= minimo, f"Events {citta}: numero di eventi", f"{len(ev)} (attesi almeno {minimo})")
            eta = (oggi - datetime.date.fromisoformat(d["aggiornato"])).days
            es, gr = eta_aggiornamento(eta)
            v.se(es == "ok", f"Events {citta}: aggiornato di recente", f"ultimo aggiornamento {d['aggiornato']} ({eta} giorni fa)", grave=gr)
            es, gr = giudizio_generiche(ev)
            gen = _DS.generiche(ev)
            v.se(es == "ok", f"Events {citta}: niente descrizioni generiche",
                 f"{len(gen)} su {len(ev)} dicono solo «dal vivo»/«Concerto…» (es. {', '.join(e.get('id', '?') for e in gen[:5])}); elenco: python3 scripts/descrizioni.py",
                 grave=gr)
            senza = [e.get("id") for e in ev if not (e.get("luogo") and e.get("data") and e.get("artista"))]
            v.se(len(senza) <= len(ev) * 0.01, f"Events {citta}: eventi con titolo, luogo e data", f"{len(senza)} incompleti", grave=False)
            passati = passati_prima(ev, d["aggiornato"])
            v.se(len(passati) <= len(ev) * 0.05, f"Events {citta}: niente eventi già passati", f"{len(passati)} finiti prima dell'aggiornamento del {d['aggiornato']}", grave=False)
            chiavi = [(e.get("data"), e.get("ora"), (e.get("artista") or "").lower(), e.get("luogo")) for e in ev]
            doppi = len(chiavi) - len(set(chiavi))
            v.se(doppi <= len(ev) * 0.01, f"Events {citta}: niente doppioni", f"{doppi} doppioni", grave=False)
        # 25/11/2026 — REGOLA dei nomi (Stefano: «fai in modo che non si verifichi più»): ogni persona in scena ha il suo
        # nome nel riquadro dell'elenco. Il guardiano (scripts/protagonisti.py --sospetti) scrive dati/nomi_sospetti.txt.
        r, _ = prendi(B["events"] + "dati/nomi_sospetti.txt")
        if r is not None and r.status_code == 200:
            prima = (r.text.splitlines() or [""])[0]
            v.se(prima.endswith(": 0"), "Events: protagonisti con il nome nel riquadro (tutte le città)",
                 prima + ("" if prima.endswith(": 0") else " — " + "; ".join(x.split("\t")[1] + " " + x.split("\t")[3] for x in r.text.splitlines()[1:6] if x.count("\t") >= 3)))
        else:
            v.errore("Events: protagonisti con il nome nel riquadro (tutte le città)", "manca dati/nomi_sospetti.txt")
        for f, chiave in (("mostre.js", "mostre"), ("serate.js", "serate"), ("incontri.js", "incontri"), ("visite.js", "visite"), ("sport.js", "eventi"), ("cinema.js", "sale")):
            r, _ = prendi(B["events"] + f)
            if r is None or r.status_code != 200:
                v.errore(f"Events: {f}", "manca")
                continue
            d = js_dati(r.text)
            n = d.get(chiave)
            n = len(n) if isinstance(n, (list, dict)) else (n or 0)
            eta = (oggi - datetime.date.fromisoformat(d.get("aggiornato", "2000-01-01"))).days
            v.se(n > 0 and eta <= 7, f"Events: {f}", f"{n} voci, aggiornato {eta} giorni fa", grave=n == 0 or eta > 14)
        r, _ = prendi(B["events"] + "versioni.js")
        v.se(r is not None and r.status_code == 200 and len(js_dati(r.text)) >= 5, "Events: impronte dei file (versioni.js)")

    def dinners():
        r, _ = prendi(B["dinners"])
        rm, _ = prendi(B["dinners"] + "manifest.json")
        try:
            man = rm.json() if rm is not None and rm.status_code == 200 else None
        except ValueError:
            man = None
        primo, intero = file_indice_dinners(r.text if r is not None else "", man)
        if not v.se(bool(primo), "Dinners: la pagina indica il file dell'indice", primo or ""):
            return
        ri, t = prendi(B["dinners"] + primo, timeout=60)
        if not v.se(ri is not None and ri.status_code == 200, "Dinners: indice dei locali"):
            return
        if intero and intero != primo:   # 29/11/2026: l'indice intero resta sul sito per i programmi
            s = stato(B["dinners"] + intero)
            v.se(s == 200, "Dinners: indice intero (per i programmi)", f"{intero}: risposta {s}")
        d = ri.json()
        n = len(d["col"]["n"])
        v.se(n >= 40000, "Dinners: numero di locali nell'indice", f"{n:,}".replace(",", "."))
        v.se(all(len(c) == n for c in d["col"].values() if isinstance(c, list)), "Dinners: colonne dell'indice tutte della stessa lunghezza")
        scelti = sum(1 for x in d["col"].get("pos", []) if x)
        v.se(scelti >= 2500, "Dinners: locali in classifica", f"{scelti}", grave=False)
        nomi = set(re.findall(r"d/([A-Z]{2})\.[0-9a-f]+\.json", ri.text[:200000] + (r.text if r is not None else "")))
        mm = re.search(r"\"BO\":\"([0-9a-f]+)\"|BO\.([0-9a-f]+)\.json", ri.text[:400000] + r.text)
        if mm:
            h = mm.group(1) or mm.group(2)
            s = stato(B["dinners"] + f"d/BO.{h}.json")
            v.se(s == 200, "Dinners: dettagli di una provincia (Bologna)", f"risposta {s}")
        del nomi

    def places():
        r, _ = prendi(B["places"])
        nomi = sorted(set(re.findall(r"[a-z]+(?:\.[a-z]+)*\.[0-9a-f]{10}\.(?:json|js)", r.text if r is not None else "")))
        if not v.se(len(nomi) >= 3, "Places: la pagina indica i file dei dati", f"{len(nomi)} file"):
            return
        camp = nomi if LIV >= 2 else nomi[:6]
        with cf.ThreadPoolExecutor(8) as ex:
            st = list(ex.map(lambda n: stato(B["places"] + n), camp))
        rotti = [n for n, s in zip(camp, st) if s != 200]
        if rotti:   # 17/11/2026: una risposta mancata (0) si riprova una volta prima di dare errore
            rotti = [n for n in rotti if stato(B["places"] + n) != 200]
        v.se(not rotti, "Places: i file dei dati citati dalla pagina esistono", f"{len(camp)} controllati" + (f", mancano: {rotti[:5]}" if rotti else ""))
        m = re.search(r"dati\.[0-9a-f]+\.json", r.text)
        if m:
            rd, _ = prendi(B["places"] + m.group(0), timeout=60)
            ok = rd is not None and rd.status_code == 200
            v.se(ok and len(rd.content) > 100000 and isinstance(rd.json(), dict), "Places: file principale dei luoghi leggibile",
                 f"{len(rd.content) // 1024} KB" if ok else "")
        rs, _ = prendi(B["places"] + "sitemap-1.xml", timeout=60)
        if v.se(rs is not None and rs.status_code == 200, "Places: mappa del sito (elenco delle pagine)"):
            url = re.findall(r"<loc>([^<]+)</loc>", rs.text)
            com = [u for u in url if "/comune/" in u]
            luo = [u for u in url if "/luogo/" in u]
            v.se(len(com) >= 2500 and len(luo) >= 8000, "Places: pagine per Google", f"{len(com)} comuni, {len(luo)} luoghi")
            n = {1: 6, 2: 30, 3: 250}[LIV]
            camp = random.sample(com, min(n // 2, len(com))) + random.sample(luo, min(n // 2, len(luo)))
            if LOCALE:
                camp = [u.replace("https://achplaces.com/", B["places"]) for u in camp]
            with cf.ThreadPoolExecutor(10) as ex:
                st = list(ex.map(stato, camp))
            rotti = [u for u, s in zip(camp, st) if s != 200]
            v.se(not rotti, "Places: pagine a campione dalla mappa del sito", f"{len(camp)} aperte" + (f", non rispondono: {rotti[:4]}" if rotti else ""))

    for g, nome, fn in (("events", "Events", events), ("dinners", "Dinners", dinners), ("places", "Places", places)):
        if not SOLO or g in SOLO:
            protetto(v, nome, fn)


# ---------------------------------------------------------------- 3. servizi e posta
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOGLIA_PROVINCE = 10000   # business plan (bp_dinamico.py, SOGLIA_APERTURA): visite medie mensili delle tre guide
# 22/11/2026: account non scritto (progetto trasferibile): dal repository in cui si gira o dall'indirizzo git
REPO_GH = os.environ.get("GITHUB_REPOSITORY") or re.sub(r"^.*github\.com[:/]+|\.git$", "", subprocess.run(["git", "remote", "get-url", "origin"], cwd=os.path.dirname(os.path.abspath(__file__)), capture_output=True, text=True).stdout.strip())
STAT_VISITE = f"https://raw.githubusercontent.com/{REPO_GH}/statistiche/dati/visite_guide.json"


def visite_ultimi_30(righe, oggi):
    """Visite delle tre guide negli ultimi 30 giorni completi (oggi escluso) e quanti di quei giorni hanno dati."""
    da = (oggi - datetime.timedelta(days=30)).isoformat()
    giorni = {}
    for r in righe:
        g = r.get("giorno") or ""   # 23/11/2026: una guida senza dati scrive giorno null
        if da <= g < oggi.isoformat():
            giorni[g] = giorni.get(g, 0) + int(r.get("visite") or 0)
    return sum(giorni.values()), len(giorni)


def vista_citta():
    """18/11/2026 (Stefano): le città accese sono collegate dappertutto, e quando le visite superano la soglia
    del business plan la decisione di aprire nuove province arriva a Stefano (il flusso apre una segnalazione)."""
    v = Vista("Città di Events", "Ogni città accesa è collegata in tutti i file; soglia per aprire nuove province")

    def collegamenti():
        import controlla_citta as CC
        if not os.path.exists(os.path.join(RADICE, "dati", "citta_attive.json")):
            v.avviso("Città collegate dappertutto", "file del repository non presenti: controllo saltato")
            return
        r = CC.controlla(RADICE)
        for liv, c, cosa in r:
            (v.errore if liv == "errore" else v.avviso)(f"Città {c}", cosa)
        if not any(liv == "errore" for liv, _, _ in r):
            v.ok("Città collegate dappertutto", ", ".join(CC.citta_attive(RADICE)))

    def soglia():
        r, t = prendi(STAT_VISITE)
        if r is None or r.status_code != 200:
            v.avviso("Nuove province: soglia del business plan", f"visite non lette: {t}")
            return
        tot, giorni = visite_ultimi_30(r.json(), datetime.date.today())
        det = f"{tot} visite delle tre guide negli ultimi 30 giorni ({giorni} giorni con dati), soglia {SOGLIA_PROVINCE}"
        if tot >= SOGLIA_PROVINCE:
            v.avviso("Nuove province: decisione per Stefano", det + ". Il business plan prevede di aprire la prima ondata (Rimini, Modena…): la decide Stefano")
        else:
            v.ok("Nuove province: soglia del business plan", det)

    def due_parti():
        """18/11/2026: eventi-presto.js (prossimi 14 giorni, all'apertura) + eventi-resto.js (dopo) = eventi.js, in ogni città.
        Se non tornano, chi apre la pagina vede spettacoli in meno o doppi."""
        for cart, nome in EV_CITTA:   # 28/11/2026: tutte le città accese
            pezzi = {}
            for f in ("eventi", "eventi-presto", "eventi-resto"):
                r, _ = prendi(B["events"] + cart + f + ".js")
                pezzi[f] = js_dati(r.text) if r is not None and r.status_code == 200 else None
            if pezzi["eventi"] is None:
                continue
            if pezzi["eventi-presto"] is None or pezzi["eventi-resto"] is None:
                v.errore(f"Events {nome}: spettacoli in due parti", "manca eventi-presto.js o eventi-resto.js (la pagina carica eventi.js intero, più lenta)")
                continue
            tutti = [e.get("id") for e in pezzi["eventi"].get("eventi", [])]
            p1 = [e.get("id") for e in pezzi["eventi-presto"].get("eventi", [])]
            p2 = [e.get("id") for e in pezzi["eventi-resto"].get("eventi", [])]
            uguali = sorted(map(str, p1 + p2)) == sorted(map(str, tutti))
            v.se(uguali, f"Events {nome}: spettacoli in due parti",
                 f"{len(p1)} subito + {len(p2)} dopo = {len(tutti)}" if uguali else
                 f"non tornano: {len(p1)} + {len(p2)} contro {len(tutti)} in eventi.js (lanciare «Versioni dei dati»)")
            fino = pezzi["eventi-presto"].get("fino_a", "")
            v.se(fino >= datetime.date.today().isoformat(), f"Events {nome}: prossimi giorni aggiornati",
                 f"eventi-presto.js arriva fino al {fino}", grave=False)

    def pagine_evento():
        """18/11/2026: le pagine dei singoli spettacoli (scripts/pagine_eventi.py) esistono, dichiarano il proprio
        indirizzo e, dove c'è l'indirizzo del luogo, hanno i dati «Event» che chiede Google (nome, inizio, luogo con via)."""
        r, t0 = prendi(B["events"] + "evento/elenco.json")
        if r is None or r.status_code != 200:
            v.errore("Events: pagine dei singoli spettacoli", f"elenco non raggiungibile: {t0 if r is None else r.status_code}")
            return
        voci = r.json()
        if not voci:
            v.avviso("Events: pagine dei singoli spettacoli", "elenco vuoto")
            return
        con = [x for x in voci if x.get("dati_event")]
        camp = random.sample(con, min(3, len(con))) + random.sample(voci, min(2, len(voci)))
        rotte = []
        for x in camp:
            u = B["events"] + "evento/" + x["nome"] + "/"
            rr, _ = prendi(u)
            if rr is None or rr.status_code != 200:
                rotte.append(f"{x['nome']}: non risponde"); continue
            if f'<link rel="canonical" href="https://achevents.com/evento/{x["nome"]}/">' not in rr.text:
                rotte.append(f"{x['nome']}: canonico sbagliato")
            if x.get("dati_event"):
                import re as _re
                m = _re.search(r'<script type="application/ld\+json">(.*?)</script>', rr.text, _re.S)
                try:
                    ld = json.loads(m.group(1)) if m else {}
                except ValueError:
                    ld = {}
                if not (ld.get("@type") == "Event" and ld.get("name") and ld.get("startDate")
                        and ((ld.get("location") or {}).get("address") or {}).get("streetAddress")):
                    rotte.append(f"{x['nome']}: dati «Event» incompleti")
        v.se(not rotte, "Events: pagine dei singoli spettacoli",
             f"{len(voci)} pagine, {len(con)} con i dati «Event»; {len(camp)} aperte a campione" + (f"; {'; '.join(rotte[:3])}" if rotte else ""))
        quota = len(con) / max(1, len(voci))
        v.se(quota >= 0.5, "Events: spettacoli con indirizzo del luogo", f"{quota:.0%} delle pagine (sotto il 50% Google ne vede pochi: "
             "guardare dati/indirizzi_da_vedere.json)" if quota < 0.5 else f"{quota:.0%} delle pagine", grave=False)

    def descrizioni():
        """23/11/2026 (Stefano: «cerca descrizioni… ogni azione necessaria per migliorare il sito»): nessuna scheda con un
        pezzo di pagina al posto della descrizione (menu del sito, telefoni ed email, intestazioni in maiuscolo)."""
        import regole_auto as RA
        sporche = []
        for cart, nome in EV_CITTA:   # 28/11/2026: tutte le città accese
            p = os.path.join(RADICE, cart, "eventi.js")
            if not os.path.exists(p):
                continue
            for e in (js_dati(open(p, encoding="utf-8").read()) or {}).get("eventi", []):
                if RA.sporca(e.get("descrizione") or ""):
                    sporche.append(f"{nome} {e.get('id')}")
        if sporche:
            v.avviso("Events: descrizioni pulite", f"{len(sporche)} schede con testo preso dalla pagina (python3 scripts/pulisci_descrizioni.py): " + ", ".join(sporche[:8]))
        else:
            v.ok("Events: descrizioni pulite", "nessun menu, contatto o intestazione al posto della descrizione")

    protetto(v, "Città collegate dappertutto", collegamenti)
    def schede_vuote():
        """5/12/2026 (Stefano: «"È andata così" a Ravenna non ha nessun tipo di descrizione… fai una verifica complessiva su
        tutto e scrivi le regole affinché non avvenga più»): in ogni città e in ogni sezione, film compresi, nessuna scheda
        che dice solo titolo e luogo. Avviso se ce n'è una; errore se una sezione ne ha più del 10% (e almeno 5).
        Elenco: python3 scripts/schede_vuote.py"""
        import schede_vuote as SV
        c = solo_accese(SV.conta())
        for citta, sez in c.items():
            for nome, r in sez.items():
                es, grave = SV.giudizio(r)
                es_ = ", ".join(f"{t}" for t, _l, _m, _i in r["vuote"][:4])
                v.se(es == "ok", f"Events {citta}: {nome} con descrizione",
                     f"{len(r['vuote'])} su {r['tot']} senza descrizione (es. {es_}); elenco: python3 scripts/schede_vuote.py", grave=grave)

    protetto(v, "Events: descrizioni pulite", descrizioni)
    def qualita_dati():
        """8/12/2026 (Stefano: «fai un ultimo controllo… fai in modo che non accada più»): in ogni città nessuna descrizione
        a metà frase, niente dati grezzi o HTML nei testi, date sane, nessun doppione, nessun riquadro con crediti letti
        da una pagina e non verificati a mano. Elenco: python3 scripts/qualita_dati.py"""
        import qualita_dati as QD
        for citta, r in QD.tutte().items():
            gravi = [x for x in r if x[1]]
            es_ = "; ".join(f"{i} {t}" for t, _g, i, _x in gravi[:3])
            v.se(not gravi, f"Events {citta}: qualità dei testi", f"{len(gravi)} errori (es. {es_}); elenco: python3 scripts/qualita_dati.py")

    protetto(v, "Events: schede con descrizione (tutte le sezioni)", schede_vuote)
    protetto(v, "Events: qualità dei testi (tutte le città)", qualita_dati)
    def completezza():
        """8/12/2026 (Stefano: «non deve accadere che una provincia esca incompleta»): ogni provincia accesa ha spettacoli
        in numero adeguato, mostre, cinema con film, club e una fonte per ogni sala principale. Elenco: python3 scripts/completezza.py"""
        import completezza as K
        acc = K.attive(); sp = K.sale_principali(); fo = K.fonti_sorvegliate()
        der = K.deroghe() if hasattr(K, "deroghe") else {}
        for s, (nome, cart) in K.C.TUTTE.items():
            if s not in acc: continue
            p = K.controlla(s, cart, sp, fo)
            gravi = [x for x in p if not problema_in_deroga(x, der.get(s, ""))]   # 13/12/2026: deroghe di Stefano = avviso
            lievi = [x for x in p if x not in gravi]
            if gravi:
                v.se(False, f"Events {nome}: provincia completa", "; ".join(gravi) + "; elenco: python3 scripts/completezza.py")
            elif lievi:
                v.avviso(f"Events {nome}: provincia completa", "in deroga (" + der.get(s, "") + "): " + "; ".join(lievi))
            else:
                v.ok(f"Events {nome}: provincia completa", "tutte le sezioni")
    protetto(v, "Events: province complete", completezza)
    protetto(v, "Spettacoli in due parti", due_parti)
    protetto(v, "Pagine dei singoli spettacoli", pagine_evento)
    protetto(v, "Nuove province: soglia del business plan", soglia)


def vista_servizi():
    v = Vista("Servizi e posta", "Disiscrizione, modulo delle correzioni e impostazioni dei domini per la posta")
    if LOCALE:
        v.avviso("Saltata", "in prova locale i servizi non si controllano")
        return
    r, _ = prendi(SERVIZI + "/disiscrivi")
    v.se(r is not None and r.status_code in (200, 400), "Pagina di disiscrizione raggiungibile", f"risposta {getattr(r, 'status_code', r)}")
    r, _ = prendi(SERVIZI + "/correggi/")
    v.se(r is not None and r.status_code == 200 and "<form" in r.text.lower(), "Modulo «Segnala una correzione»")
    if r is not None:
        v.se("privacy" in r.text.lower(), "Il modulo rimanda all'informativa privacy", grave=False)
    r, _ = prendi(SERVIZI + "/correggi/?comune=modena-mo")
    v.se(r is not None and r.status_code == 200, "Modulo aperto su un comune")
    # 9/12/2026 (coordinamento): l'elenco dei luoghi del comune è già nella pagina (select id="sl", scritto dal servizio)
    voci = voci_modulo(r.text) if r is not None and r.status_code == 200 else 0
    v.se(voci > 5, "Modulo delle correzioni: elenca i luoghi del comune", f"{voci} voci nell'elenco (Modena)")
    s = stato(SERVIZI + "/posta")
    v.se(s in (401, 403, 404), "La pagina riservata dei numeri non si apre senza chiave", f"risposta {s}")
    s = stato(SERVIZI + "/verifica")
    v.se(s in (401, 403, 404), "La pagina delle verifiche non si apre senza chiave", f"risposta {s}")
    s = stato(SERVIZI + "/raccolta")
    v.se(s in (401, 403, 404, 405), "Le correzioni raccolte non si leggono senza autorizzazione", f"risposta {s}")
    try:
        s = requests.post(SERVIZI + "/correzione", json={}, headers=UA, timeout=20).status_code
    except Exception:
        s = 0
    v.se(400 <= s < 500, "Il modulo rifiuta una correzione vuota", f"risposta {s}")
    try:
        s = requests.post(SERVIZI + "/conteggi", json={"x": 1}, headers=UA, timeout=20).status_code
    except Exception:
        s = 0
    v.se(s in (401, 403), "I numeri della Dashboard non si possono cambiare da fuori", f"risposta {s}")

    # 17/11/2026: i link delle lettere portano ?ref=<codice>; devono aprire la guida e il conteggio visite deve esserci
    for g, coda in (("places", "?lang=it&ref=P3-10#bologna-bo"), ("dinners", "?ref=P2#cerca=Bologna"), ("events", "?cerca=Teatro&ref=P1-E")):
        r, _ = prendi(B[g] + coda)
        aperta = r is not None and r.status_code == 200
        v.se(aperta, f"{g}: si apre dal link tracciato di una lettera", f"risposta {getattr(r, 'status_code', r)}")
        if aperta:
            v.se("goatcounter" in r.text, f"{g}: conteggio visite presente (vede da quale lettera arrivano)", grave=False)

    def dns(nome, tipo):
        try:
            j = requests.get("https://cloudflare-dns.com/dns-query", params={"name": nome, "type": tipo},
                             headers={"accept": "application/dns-json"}, timeout=15).json()
            return [a.get("data", "").strip('"').replace('" "', "") for a in j.get("Answer", [])]
        except Exception:
            return None

    for dom in ("achplaces.com", "achdinners.com", "achevents.com"):
        mx, txt, dm = dns(dom, "MX"), dns(dom, "TXT"), dns("_dmarc." + dom, "TXT")
        if mx is None or txt is None:
            v.avviso(f"{dom}: impostazioni di posta", "non lette (servizio DNS non raggiungibile)")
            continue
        v.se(any("infomaniak" in x for x in mx), f"{dom}: la posta arriva alla casella giusta (MX)", ", ".join(mx)[:80])
        spf = [x for x in txt if x.startswith("v=spf1")]
        v.se(len(spf) == 1 and "infomaniak" in spf[0], f"{dom}: autorizzazione all'invio (SPF)", (spf or ["manca"])[0][:80] + (" · più di un record SPF" if len(spf) > 1 else ""))
        v.se(bool(dm) and dm[0].startswith("v=DMARC1"), f"{dom}: regola antifalsificazione (DMARC)", (dm or ["manca"])[0][:60])
        dk = dns("20261113._domainkey." + dom, "TXT")
        v.se(bool(dk), f"{dom}: firma delle email (DKIM)", "presente" if dk else "manca")


# ---------------------------------------------------------------- 4. velocità
def vista_velocita():
    v = Vista("Velocità", "L'ultima misura fatta come da telefono (4G, 3G, ritorno, tocchi)")
    if LOCALE:
        v.avviso("Saltata", "in prova locale la velocità non si legge")
        return
    r, _ = prendi(f"https://raw.githubusercontent.com/{PROPRIETARIO}/eventi-bologna/statistiche/velocita.json")
    if not v.se(r is not None and r.status_code == 200, "Misure della velocità disponibili"):
        return
    d = r.json()
    for g, gd in d.get("guide", {}).items():
        for p, pd in gd.get("pagine", {}).items():
            giu = pd.get("giudizio") or {}
            ins = giu.get("insieme") if isinstance(giu, dict) else giu
            quando = (pd.get("quando") or gd.get("quando") or d.get("quando") or "")[:10]
            det = "; ".join(f"{k}: {x}" for k, x in giu.items() if k != "insieme")[:300] if isinstance(giu, dict) else ""
            nome = f"{gd.get('nome', g)}, {p}"
            if ins == "verde":
                v.ok(nome, f"verde ({quando})")
            elif ins == "giallo":
                v.avviso(nome, f"giallo ({quando}) {det}")
            else:
                v.errore(nome, f"{ins} ({quando}) {det}")
    q = d.get("quando") or d.get("aggiornato") or ""
    if q:
        try:
            eta = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(q.replace("Z", "+00:00"))).days
            v.se(eta <= 2, "La misura è recente", f"{q[:10]}", grave=False)
        except Exception:
            pass


# ---------------------------------------------------------------- 5. automazioni
def vista_automazioni():
    v = Vista("Automazioni", "I programmi automatici su GitHub (parte pubblica) stanno funzionando")
    # cartelloni letti da GitHub per il giro del lunedì (15/11/2026, REGOLE §8 quater)
    if not LOCALE and PROPRIETARIO:
        for c in ("bo", "mi"):
            r, _ = prendi(f"https://raw.githubusercontent.com/{PROPRIETARIO}/eventi-bologna/cartelloni/{c}/candidati.json")
            if r is None or r.status_code != 200:
                v.avviso(f"Cartelloni {c}: letti da GitHub", "il ramo «cartelloni» non c'è ancora")
                continue
            try:
                d = r.json()
                quando = datetime.datetime.strptime(d["quando"][:16], "%Y-%m-%d %H:%M")
                eta = (datetime.datetime.utcnow() - quando).days
                lette = sum(1 for p in d["pagine"] if p.get("esito") == "ok")
                v.se(eta <= 8, f"Cartelloni {c}: letti da GitHub questa settimana", f"{d['quando']}, {eta} giorni fa", grave=False)
                v.se(lette >= max(1, len(d["pagine"]) * 0.6), f"Cartelloni {c}: pagine lette", f"{lette} su {len(d['pagine'])}", grave=False)
                v.se((d.get("ticketone") or {}).get("gruppi", 0) > 0, f"Cartelloni {c}: TicketOne letto", str(d.get("ticketone"))[:200], grave=False)
            except Exception as e:
                v.avviso(f"Cartelloni {c}: rapporto leggibile", f"{type(e).__name__}: {e}")
    tok = os.environ.get("GITHUB_TOKEN", "")
    if not (tok and PROPRIETARIO):
        v.avviso("Saltata", "senza accesso a GitHub")
        return
    h = {"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json"}
    da = (datetime.datetime.utcnow() - datetime.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for repo in ("achplaces", "achdinners.com", "eventi-bologna"):
        giri = []
        for pag in (1, 2, 3):
            try:
                rs = requests.get(f"https://api.github.com/repos/{PROPRIETARIO}/{repo}/actions/runs",
                                  params={"per_page": 100, "page": pag, "created": ">=" + da}, headers=h, timeout=30).json().get("workflow_runs", [])
            except Exception:
                rs = []
            if not rs:
                break
            giri += rs
        try:   # i flussi che esistono ancora: i giri di un flusso tolto non contano (16/11/2026)
            el = requests.get(f"https://api.github.com/repos/{PROPRIETARIO}/{repo}/contents/.github/workflows", headers=h, timeout=30)
            presenti = {f["name"] for f in el.json()} if el.status_code == 200 else None
        except Exception:
            presenti = None
        g = riassumi_giri(giri, presenti)
        ultimo, falliti, tot, rotti = g["ultimo"], g["falliti"], g["tot"], g["rotti"]
        if rotti:
            v.errore(f"{repo}: programmi il cui ultimo giro è fallito", ", ".join(rotti)[:300])
        elif falliti:
            v.avviso(f"{repo}: qualche giro fallito negli ultimi 3 giorni, poi ripartito", ", ".join(f"{k} ({n})" for k, n in falliti.items())[:300])
        else:
            v.ok(f"{repo}: nessun giro fallito negli ultimi 3 giorni", f"{tot} giri, {len(ultimo)} programmi")
        if "pages build and deployment" in ultimo:
            v.se(ultimo["pages build and deployment"] == "success", f"{repo}: ultima pubblicazione del sito riuscita")


# ---------------------------------------------------------------- 6. funzioni (browser)
def prove_browser():
    """Le prove nel browser, con gli indirizzi di BROWSER (copie servite o siti veri)."""
    return {
        # 9/12/2026 (chat Places): dal 3/12 la pagina principale è Scorri, che non ha #grid né il riquadro nAm della guida
        # classica (le prove si fermavano a 60 s). In Scorri si cerca nella vista Cerca (pulsante in basso, campo #q,
        # risultati .risultato); «pronto» vale per tutte le sue viste (e per la classica finché resta online).
        "places": {"url": BROWSER["places"], "pronto": "!!document.querySelector('#vista .voce, #vista .risultato, #vista .ctile, #q, #grid > *')",
                   "prima": "document.querySelector('nav.basso button[data-v=\"cerca\"]').click()",
                   "schede": ".risultato", "cerca": "duomo", "riempi": "duomo"},
        # 9/12/2026: la guida classica non c'è più; la guida nuova cerca nella vista Cerca (#cerca=…), i risultati sono .risultato
        "dinners": {"url": BROWSER["dinners"] + "#cerca=osteria", "pronto": "document.querySelectorAll('#ris .risultato').length>1", "schede": "#ris .risultato", "cerca": "osteria", "riempi": "osteria"},
        # 9/12/2026 (coordinamento): anche Events è Scorri (pagine_scorri.py), senza #list article.card: con la condizione vecchia
        # la prova aspettava 60 s e cadeva anche col sito sano. Elenco #vista .voce; si cerca nella vista Cerca (#q, .risultato).
        "events": {"url": BROWSER["events"], "pronto": "!!document.querySelector('#vista .voce, #vista .risultato, #q')",
                   "prima": "document.querySelector('nav.basso button[data-v=\"cerca\"]').click()",
                   "schede": ".risultato", "cerca": "teatro", "riempi": "teatro"},
        "events-milano": {"url": BROWSER["events"] + "milano/", "pronto": "!!document.querySelector('#vista .voce, #vista .risultato, #q')",
                          "prima": "document.querySelector('nav.basso button[data-v=\"cerca\"]').click()",
                          "schede": ".risultato", "cerca": "teatro", "riempi": "teatro"},
    }


def cosa_vede(pg):
    """9/12/2026 (chat Places): quando una prova nel browser va in tempo scaduto, che cosa mostrava la pagina (indirizzo,
    titolo, inizio del testo): distingue una guida rotta da una pagina di controllo di Cloudflare o da una pagina vuota."""
    try:
        t = pg.evaluate("(document.title||'')+' ¦ '+((document.body&&document.body.innerText)||'').replace(/\\s+/g,' ').slice(0,160)")
        return f" · pagina: {pg.url[:80]} «{t}»"
    except Exception as e:
        return f" · pagina non leggibile ({type(e).__name__})"


def vista_funzioni():
    v = Vista("Funzioni delle guide", "Le guide aperte in un browser come su telefono, tablet e computer: si caricano, si cerca, si apre una scheda")
    from playwright.sync_api import sync_playwright
    larghezze = [(390, 844)] if LIV == 2 else [(390, 844), (820, 1180), (1440, 900)]
    serviti = servi_copie()
    if serviti:
        v.ok("Il browser apre le copie dei siti (Cloudflare Bot Fight Mode ferma il browser di GitHub sui siti veri)",
             ", ".join(f"{g}: {COPIE}/{CARTELLE_COPIE[g]}" for g in serviti))
    elif not LOCALE:
        v.avviso("Il browser apre i siti veri", "senza VER_COPIE: Cloudflare Bot Fight Mode ferma il browser di GitHub («Just a moment…»)")
    PROVE = prove_browser()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, g in PROVE.items():
            for w, h in larghezze:
                et = f"{nome} a {w} px"
                c = b.new_context(viewport={"width": w, "height": h}, is_mobile=w < 600, has_touch=w < 900)
                pg = c.new_page()
                err, cons = [], []
                pg.on("pageerror", lambda e: err.append(str(e)[:150]))
                pg.on("console", lambda m: cons.append(m.text[:150]) if m.type == "error" else None)
                try:
                    pg.goto(g["url"], timeout=60000)
                    pg.wait_for_function(g["pronto"], timeout=60000)
                    pg.wait_for_timeout(1500)
                    if g.get("prima"):   # 9/12/2026: Places apre la vista Cerca prima di cercare
                        pg.evaluate(g["prima"])
                        pg.wait_for_function("!!document.querySelector('#q')", timeout=30000)
                    v.ok(f"{et}: la guida si carica")
                    sw = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
                    v.se(sw[0] <= sw[1] + 2, f"{et}: niente esce dallo schermo in larghezza", f"contenuto {sw[0]} px su {sw[1]}", grave=False)
                    v.se(pg.locator('a[href*="chi-siamo"]').count() > 0 and pg.locator('a[href*="privacy"]').count() > 0,
                         f"{et}: link a Chi siamo e Privacy presenti", grave=False)
                    prima = pg.locator(g["schede"]).count()
                    pg.fill("#q", g["cerca"])
                    pg.wait_for_timeout(1800)
                    dopo = pg.locator(g["schede"]).count()
                    testo = pg.locator(g["schede"]).first.inner_text() if dopo else ""
                    v.se(dopo > 0, f"{et}: la ricerca «{g['cerca']}» trova risultati", f"{dopo} schede mostrate (prima {prima})")
                    del testo
                    pg.fill("#q", "zzqqxx")
                    pg.wait_for_timeout(1500)
                    v.se(pg.locator(g["schede"]).count() <= 1, f"{et}: una ricerca senza senso non trova nulla", grave=False)
                    pg.fill("#q", g.get("riempi", ""))   # 9/12/2026: Dinners mostra le schede solo con una ricerca
                    pg.wait_for_timeout(1500)
                    lung = pg.evaluate("document.body.innerText.length")
                    pg.locator(g["schede"]).nth(1).click(timeout=8000)
                    pg.wait_for_timeout(1500)
                    lung2 = pg.evaluate("document.body.innerText.length")
                    v.se(lung2 != lung or pg.url != g["url"], f"{et}: toccando una scheda si apre il dettaglio", grave=False)
                    v.se(not err, f"{et}: nessun errore del programma della pagina", "; ".join(err[:3]))
                    gravi = [x for x in cons if not re.search(r"favicon|gc\.zgo\.at|goatcounter|ERR_BLOCKED|net::ERR|Failed to load resource", x)]
                    v.se(not gravi, f"{et}: nessun errore in console", "; ".join(gravi[:3]), grave=False)
                except Exception as e:
                    v.errore(f"{et}: prova interrotta", f"{type(e).__name__}: {str(e)[:120]}" + cosa_vede(pg) + (" · errori: " + "; ".join(err[:2]) if err else ""))
                c.close()
        # funzioni particolari
        c = b.new_context(viewport={"width": 390, "height": 844})
        pg = c.new_page()

        def prova(nome, fn):
            try:
                fn()
            except Exception as e:
                v.errore(nome, f"{type(e).__name__}: {str(e)[:120]}" + cosa_vede(pg))

        def cerca_link():
            pg.goto(BROWSER["events"] + "?cerca=Teatro", timeout=60000)
            pg.wait_for_function(PROVE["events"]["pronto"], timeout=60000)
            v.se(pg.input_value("#q") == "Teatro", "Events: il link «?cerca=» apre la guida già filtrata (usato nelle lettere ai locali)")

        def inglese():
            pg.goto(BROWSER["places"] + "?lang=en", timeout=60000)
            pg.wait_for_function(PROVE["places"]["pronto"], timeout=60000)
            pg.wait_for_timeout(1500)
            t = pg.evaluate("document.body.innerText.slice(0,3000)").lower()
            v.se(any(x in t for x in ("places", "search", "museum", "churches", "near")), "Places: la versione inglese si apre", grave=False)

        def comune():
            pg.goto(BROWSER["places"] + "?lang=it#bologna-bo", timeout=60000)
            pg.wait_for_function(PROVE["places"]["pronto"], timeout=60000)
            pg.wait_for_timeout(1500)
            v.se("bologna" in pg.evaluate("document.body.innerText.slice(0,6000)").lower(), "Places: il link a un comune apre quel comune (usato nelle lettere)", grave=False)

        def mappa():
            # 9/12/2026 (chat Places): la mappa è la vista Mappa di Scorri (la pagina filtri.html della classica sparisce)
            pg.goto(BROWSER["places"], timeout=60000)
            pg.wait_for_function(PROVE["places"]["pronto"], timeout=60000)
            pg.click('nav.basso button[data-v="mappa"]', timeout=15000)
            pg.wait_for_function("!!document.querySelector('#carta') && window.SCORRI && SCORRI.stato.vista==='mappa'", timeout=60000)
            v.ok("Places: la mappa si apre")

        prova("Events: link «?cerca=»", cerca_link)
        prova("Places: inglese", inglese)
        prova("Places: link a un comune", comune)
        prova("Places: mappa", mappa)
        # 9/12/2026: il modulo delle correzioni si controlla in «Servizi e posta» (l'elenco è nella pagina che arriva dal servizio):
        # nel browser di GitHub lo fermava Bot Fight Mode e contava 0 voci.
        b.close()


# ---------------------------------------------------------------- 7. link
def vista_link():
    v = Vista("Link", "Link verso biglietterie e pagine interne, a campione")
    n = {2: 30, 3: 200}[LIV]

    def events():
        tutti = []
        for base in (B["events"], B["events"] + "milano/"):
            r, _ = prendi(base + "eventi.js")
            if r is not None and r.status_code == 200:
                tutti += [e["biglietti"] for e in js_dati(r.text).get("eventi", []) if str(e.get("biglietti", "")).startswith("http")]
        per_dom = {}
        for u in set(tutti):
            per_dom.setdefault(urllib.parse.urlparse(u).netloc, []).append(u)
        camp = []
        while len(camp) < n and any(per_dom.values()):   # pochi per sito, per non disturbare nessuno
            for d in list(per_dom):
                if per_dom[d] and len(camp) < n:
                    camp.append(per_dom[d].pop(random.randrange(len(per_dom[d]))))
        with cf.ThreadPoolExecutor(6) as ex:
            st = list(ex.map(stato, camp))
        # chi non ha risposto si riprova una volta, con calma (lezione 6 del §8 bis)
        zitti = [i for i, s in enumerate(st) if s == 0]
        for i in zitti:
            time.sleep(3)
            st[i] = stato(camp[i])
        r = classifica_link(list(zip(camp, st)))
        det = (f"{len(camp)} provati, {len(r['rotti'])} rotti, {len(r['dubbi'])} che rifiutano i controlli automatici, "
               f"{len(r['senza_risposta'])} senza risposta (non verificati)")
        if r["rotti"]:
            det += " · " + "; ".join(f"{u} ({s})" for u, s in r["rotti"][:4])
        getattr(v, giudizio_link(r))("Events: link alle biglietterie", det)

    def places():
        rs, _ = prendi(B["places"] + "sitemap-1.xml", timeout=60)
        com = [u for u in re.findall(r"<loc>([^<]+)</loc>", rs.text) if "/comune/" in u]
        if LOCALE:
            com = [u.replace("https://achplaces.com/", B["places"]) for u in com]
        interni = set()
        for u in random.sample(com, 3 if LIV == 2 else 12):
            r, _ = prendi(u)
            if r is None:
                continue
            for hrf in re.findall(r'href="([^"#]+)"', r.text):
                a = urllib.parse.urljoin(u, hrf)
                if urllib.parse.urlparse(a).netloc == urllib.parse.urlparse(B["places"]).netloc:
                    interni.add(a)
        camp = random.sample(sorted(interni), min(len(interni), 40 if LIV == 2 else 200))
        with cf.ThreadPoolExecutor(10) as ex:
            st = list(ex.map(stato, camp))
        rotti = [u for u, s in zip(camp, st) if s != 200]
        v.se(not rotti, "Places: link interni delle pagine dei comuni", f"{len(camp)} provati" + (f", rotti: {rotti[:4]}" if rotti else ""))

    protetto(v, "Events: link alle biglietterie", events)
    protetto(v, "Places: link interni", places)


# ---------------------------------------------------------------- 8. sicurezza e riservatezza
# parole che non devono comparire nelle pagine pubbliche: qui solo l'impronta, non la parola
VIETATE = {"05b9115df05a", "0b3ef42fc746", "5f6fc0fcf25a", "cf439fc4887d", "e4d6dc0f6e28"}
CHIAVI = re.compile(r"AIza[0-9A-Za-z_\-]{35}|gh[pousr]_[0-9A-Za-z]{36}|github_pat_[0-9A-Za-z_]{40,}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[baprs]-[0-9A-Za-z-]{20,}|sk-ant-[0-9A-Za-z_-]{20,}")


def vista_sicurezza():
    v = Vista("Sicurezza e riservatezza", "Niente chiavi né dati personali in pubblico, pagine di servizio fuori da Google")
    vietate = set(filter(None, os.environ.get("VER_VIETATE", "").split(","))) or VIETATE
    pagine = [B[g] + p for g in B for p in ("", "chi-siamo/", "privacy/")] + [B["events"] + "milano/"]
    for u in pagine:
        r, _ = prendi(u)
        if r is None or r.status_code != 200:
            continue
        testo = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", r.text)
        parole = set(re.findall(r"[a-zà-ù]{4,}", testo.lower()))
        trovate = [w for w in parole if hashlib.sha256(w.encode()).hexdigest()[:12] in vietate]
        v.se(not trovate, f"Nessun nome o indirizzo riservato in {u.replace('https://', '')}", f"{len(trovate)} parole riservate trovate")
        ch = CHIAVI.findall(r.text)
        v.se(not ch, f"Nessuna chiave nel codice di {u.replace('https://', '')}", f"{len(ch)} stringhe che sembrano chiavi")
    for g in B:
        r, _ = prendi(B[g] + "statistiche.html")
        if r is not None and r.status_code == 200:
            v.se("noindex" in r.text.lower(), f"{g}: la pagina delle statistiche è esclusa da Google", grave=False)
    if not LOCALE:
        for g in B:
            r, _ = prendi(B[g])
            hsts = (r.headers.get("strict-transport-security") if r is not None else None)
            v.se(bool(hsts), f"{g}: il browser è obbligato a usare la connessione sicura (HSTS)", grave=False)
    # il codice pubblico, se il flusso lo ha scaricato (livello 3)
    radice = os.environ.get("VER_CODICE", "")
    if radice and os.path.isdir(radice):
        n = trovati = 0
        dove = []
        for cart, _, files in os.walk(radice):
            if "/.git" in cart:
                continue
            for f in files:
                if not f.endswith((".py", ".js", ".yml", ".yaml", ".json", ".html", ".md", ".txt", ".toml", ".sh", ".csv")):
                    continue
                pth = os.path.join(cart, f)
                try:
                    if os.path.getsize(pth) > 3_000_000:
                        continue
                    t = open(pth, errors="ignore").read()
                except Exception:
                    continue
                n += 1
                if CHIAVI.search(t):
                    trovati += 1
                    dove.append(pth.replace(radice, "")[:80])
        v.se(trovati == 0, "Nessuna chiave nel codice dei repository pubblici", f"{n} file letti" + (f"; da guardare: {dove[:5]}" if dove else ""))


# ---------------------------------------------------------------- 9. struttura (livello 3)
def vista_struttura():
    v = Vista("Struttura del codice", "Misure semplici sul codice pubblico: dimensioni, prove automatiche, programmi pianificati")
    radice = os.environ.get("VER_CODICE", "")
    if not (radice and os.path.isdir(radice)):
        v.avviso("Saltata", "codice non scaricato")
        return
    for repo in sorted(os.listdir(radice)):
        base = os.path.join(radice, repo)
        if not os.path.isdir(base):
            continue
        wf = os.path.join(base, ".github", "workflows")
        flussi = [f for f in os.listdir(wf)] if os.path.isdir(wf) else []
        cron = senza_tempo = 0
        for f in flussi:
            t = open(os.path.join(wf, f), errors="ignore").read()
            cron += len(re.findall(r"cron:", t))
            if "timeout-minutes" not in t:
                senza_tempo += 1
        v.ok(f"{repo}: programmi automatici", f"{len(flussi)} programmi, {cron} orari pianificati")
        v.se(senza_tempo == 0, f"{repo}: ogni programma ha un tempo massimo", f"{senza_tempo} senza limite di tempo", grave=False)
        ix = os.path.join(base, "index.html")
        if os.path.exists(ix):
            kb = os.path.getsize(ix) // 1024
            v.se(kb <= 400, f"{repo}: peso della pagina principale", f"{kb} KB", grave=False)
        prove = sum(1 for c, _, fs in os.walk(base) if "/.git" not in c for f in fs if re.match(r"(test_|prove_).*\.py$|.*_test\.py$", f))
        v.se(prove > 0, f"{repo}: prove automatiche del codice", f"{prove} file di prove", grave=False)


def main():
    t0 = time.time()
    passi = [vista_pagine, vista_dati, vista_citta, vista_servizi, vista_velocita, vista_automazioni]
    if LIV >= 2:
        passi += [vista_funzioni, vista_link, vista_sicurezza]
    if LIV >= 3:
        passi += [vista_struttura]
    for fn in passi:
        try:
            fn()
        except Exception as e:
            Vista(fn.__name__, "").errore("La verifica si è interrotta", f"{type(e).__name__}: {e}")
    scadute = applica_eccezioni(VISTE, leggi_eccezioni(), datetime.date.today())
    if scadute:
        v = Vista("Eccezioni accettate", "Le voci di scripts/verifica_eccezioni.json: ognuna ha una scadenza")
        for e in scadute:
            v.avviso("Eccezione scaduta: va chiusa o rinnovata con il sì di Stefano", f"{', '.join(e['contiene'])} (scaduta il {e['scade']})")
    tutti = [c for vi in VISTE for c in vi["controlli"]]
    noti = sum(c["esito"] == "ok" and c["dettaglio"].startswith("noto,") for c in tutti)
    err = sum(c["esito"] == "errore" for c in tutti)
    avv = sum(c["esito"] == "avviso" for c in tutti)
    rapporto = {"quando": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "livello": LIV,
                "richiesta": RICHIESTA, "durata_secondi": round(time.time() - t0),
                "esito": "rosso" if err else "giallo" if avv else "verde",
                "controlli": len(tutti), "errori": err, "avvisi": avv, "noti": noti, "viste": VISTE}
    json.dump(rapporto, open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"livello {LIV}: {len(tutti)} controlli, {err} errori, {avv} avvisi, {rapporto['durata_secondi']} s")
    for vi in VISTE:
        for c in vi["controlli"]:
            if c["esito"] != "ok":
                print(f"  [{c['esito']}] {vi['nome']} · {c['nome']} · {c['dettaglio']}")


if __name__ == "__main__":
    main()
