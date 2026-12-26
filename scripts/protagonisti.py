"""Protagonisti di uno spettacolo o di un incontro (campo «chi», regola del 17/11/2026, Stefano).

chi(e) -> stringa breve, es. «Fabio Nobile Quartet con Fabrizio Bosso», «regia di Massimo Popolizio», «dirige Riccardo Muti»,
oppure "" se nella descrizione non ci sono nomi di persone sicuri. Non tocca un «chi» già scritto a mano.
Uso a mano: python3 scripts/protagonisti.py <eventi.js|incontri.js> [--scrivi]
"""
import re, sys, json, unicodedata

def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()

U, L = "A-ZÀ-ÖØ-ÞŁŠŽČĆÑ", "a-zà-öø-ÿłšžčćńęąñ"
W = rf"[{U}](?:[{L}]+(?:['’][{U}]?[{L}]+)*|['’][{U}][{L}]+)(?:-[{U}][{L}]+)?(?![{L}])"   # 20/11: mai un nome tagliato a metà parola («Acuñ»);: anche D'Agostin, Dall'Oglio, O'Connor
PART = r"(?:de|De|Di|Da|Del|Dalla|Della|La|Lo|van|Van|von|Von|Mc|dos|da)"
NOME = rf"{W}(?:\s+{PART})?\s+{W}(?:\s+{W}(?:\s+{W})?(?!\s+[{U}]))?"   # 20/11: fino a 4 parole, «Juan Carlos Acuña Gaso»
LISTA = rf"{NOME}(?:\s*(?:,|\be\b|\bed\b|&)\s*{NOME}){{0,3}}"
STOP = set("""teatro teatri sala stagione concerto concerti orchestra orchestre quartetto quartet quintetto trio ensemble coro fondazione
associazione compagnia comune biblioteca museo musei festival rassegna banda accademia conservatorio scuola gruppo band istituto
universita centro casa circolo produzioni produzione cooperativa sociale notte una il la lo gli le un del della dei degli delle
premio cinema film libro libri edizioni editore editrice ensemble filarmonica sinfonica orchestra symphony orchestra quartet big
choir chorus opera balletto ballet dance company teatrale project records music live tour show special guest guests dj
natale capodanno ottobre novembre dicembre gennaio febbraio marzo aprile maggio giugno luglio agosto settembre
bologna milano ravenna ferrara modena forlì forli cesena firenze italia italiana italiano europa roma napoli torino firenze venezia emilia romagna
ideato ideazione biglietti biglietto coreografie coreografia scene scenografia costumi luci musiche drammaturgia produzione coproduzione
testo testi traduzione adattamento durata info prenota prenotazioni acquista regia con assistente aiuto disegno suono video foto
librerie libreria coop kollettivo collettivo invisibile
palazzo palazzi villa chiesa basilica oratorio auditorium rocca castello piazza parco arena
into the tour apicoltura acetaia azienda agricola cantina
caffè caffe bar consultorio comitato federazione spazio mostra docente dipartimento psicologa intesa sanpaolo group
they might dancing queen thirty seconds stiamo fresche mamme quart camere""".split())
MAI = set("ingresso ingressi gratuito gratuita sonata sonate due tre quattro on monday tuesday wednesday thursday friday saturday sunday".split())   # mai in un nome, neppure dopo un nome proprio
TITOLI = r"(?:Arcivescovo|Monsignor|Mons\.|Cardinale|Don|Padre|Suor|Fra|Prof\.?|Professor|Professoressa|Dott\.?|Dottor|Dottoressa|Avv\.|Sindaco|Assessore|Assessora|Maestro|Maestra|M°)"
RUOLI = [  # (espressione prima dei nomi, prefisso mostrato)
    (r"special guest|guest star|ospite speciale|feat\.?|featuring|ft\.", "con"),
    (r"di e con|scritto e interpretato da|ideato e interpretato da|con la partecipazione di|con la voce di|voce di", "con"),
    (r"interpretato da|interpretata da|interpreti|in scena|protagonist[ai]", "con"),
    (r"regia(?: e drammaturgia)? di|regia|diretto da|diretta da|diretti da|dirette da|dirige|direttore|maestro concertatore", "@"),
    (r"a cura di|presentato da|presenta|modera|introduce|dialoga con|in dialogo con|conversa con|intervengono|interviene|relatore|relatori|incontro con|guidat[ao] da|racconta|raccontano|ne parlano", "con"),
    (r"pianoforte|piano|violino|violoncello|viola|chitarra|sax|soprano|tenore|baritono|mezzosoprano|contralto|basso|clarinetto|flauto|tromba|voce|batteria|contrabbasso|organo|arpa", "con"),
    # 25/11/2026 (Stefano: «perché Daniele Tinti non esce nel box in elenco»): forme in cui «di» indica chi va in scena,
    # non l'autore: «Stand-up di Daniele Tinti», «Reading di …», «Lectio magistralis di …», «presentazione del libro di …»
    (r"stand[- ]?up(?: comedy)? di|monologo di|one[- ](?:wo)?man[- ]show di|recital(?: pianistico)? di|reading di|"
     r"lectio(?: magistralis)? di|lezione(?:[- ]concerto)? di|letture di|guida all'ascolto di|"
     r"presentazione del (?:suo |nuovo |primo )?(?:libro|romanzo|saggio|volume|memoir)(?:\s+[“\"«][^”\"»]{1,60}[”\"»])? di|"
     r"(?:il )?viaggio live di|la band di|progetto solista di|concerto gospel di|"
     r"(?:l[’']|il suo |il )?ultimo (?:lavoro|libro|romanzo|saggio|album|disco) di", "con"),   # 22/12/2026 (Cobra): «La quarta porta, l’ultimo lavoro di Lorenzo Antonazzo, sarà presentato» (lecce i003): l'autore presenta
    (r"condott[oaie] da|raccontat[oaie] da|narrat[oaie] da|guidat[ie] da", "con"),
    (r"pianista|violinista|violoncellista|chitarrista|cantante|cantautore|cantautrice|comico|comica|attore|attrice|narratore|narratrice", "con"),
    (r"con", "con"),
]
RX = [(re.compile(rf"(?<![{L}{U}])(?i:{k})\s*[:,]?\s+({LISTA})"), p) for k, p in RUOLI]
# «Emanuela Canepa presenta il suo libro», «Marco Paolini racconta»
VERBO = re.compile(rf"(?:^|[.;:|·]\s*|\b(?:e|con)\s+)({NOME})\s+(?:presenta|presentano|racconta|raccontano|dialoga|dialogano|legge|leggono|porta|portano|interpreta|dirige|guida|accompagna|canta|suona|parla|parlano|dà voce|danno voce)\b")   # 25/11: «Franco Berrino parla di…», «Andrea Argentieri dà voce a…»
# 18/11/2026 (Stefano: «perché a Milano non è uscito il nome di Ambra Angiolini?»): la descrizione comincia con il nome,
# «Ambra Angiolini dal testo di Stefano Benni», «Lella Costa in …», «Toni Servillo torna con …». Solo all'inizio della descrizione.
INIZIO = re.compile(rf"^\s*({NOME})\s+(?:dal testo|da un testo|dai testi|in scena|in |nel |nella |nei |negli |tra |torna|torneranno|è |sono |e la sua|e il suo|e i suoi|alle prese|al pianoforte|alla chitarra)")
# 19/11/2026 (Stefano: «non compare Maria Pia Timo»): la descrizione è solo un elenco di nomi, «Maria Pia Timo.»,
# oppure un nome di compagnia seguito dai due punti, «Gli Appiccicaticci: Tiziano Storti e Maria Pia Timo.»
SOLO_NOMI = re.compile(rf"^\s*(?:[^:.\n]{{2,50}}:\s*)?((?:{NOME})(?:\s*,\s*(?:{NOME}))*(?:\s+e\s+(?:{NOME}))?)\s*\.?\s*$")
# «Nome Cognome, pianoforte»
STRUM = re.compile(rf"({NOME})\s*[,(–-]\s*(?:pianoforte|piano|violino|violoncello|viola|chitarra|sax|soprano|tenore|baritono|mezzosoprano|direttore|voce|clarinetto|flauto|arpa)\b")
FILM = re.compile(r"\b(film|pellicola|omonimo|omonima|romanzo|libro di|canzoni di|musiche di|brani di|repertorio di|omaggio a|tributo a|tribute|dedicat[oa] a|ispirat[oa] a|tratto da|da un'idea di|ricordo di|in memoria di|vita di|storia di)\W*$", re.I)

import os as _os
try:
    PROPRI = {r.strip() for r in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "dati", "nomi_propri.txt"), encoding="utf-8")
              if r.strip() and not r.startswith("#")}
except OSError:
    PROPRI = set()
# 20/11/2026 (Stefano: «per l'ennesima volta manca un nome, Marta Ciappina; tutto deve funzionare con i nomi»).
# Regola generale invece di una frase per volta: «Nome Cognome» dove il nome è un nome di persona (dati/nomi_propri.txt) è una persona,
# ovunque sia nella descrizione, tranne quando è l'autore o il soggetto (dopo «di», «da», «su», «omaggio a», …) o un luogo («via», «teatro»…).
PERSONA = re.compile(rf"(?<![{L}{U}'’])(?:{TITOLI}\s+)?({NOME})")
PRIMA_NO = re.compile(r"(?i)(?:\b(?:di|da|dal|dallo|dalla|dei|degli|delle|del|della|su|sul|sulla|a|ad|al|alla|per|via|viale|piazza|piazzale|largo|corso|vicolo|teatro|sala|auditorium|premio|fondazione|istituto|liceo|scuola|cinema|centro|biblioteca|museo|parco|chiesa|basilica|san|santa|santo|dedicat[oa]|omaggio|tributo|memoria|ricordo|tratto|ispirat[oa]|scritt[oa]|libro|romanzo|opera|opere|poesie|lettere|canzoni|musiche|brani|testi|testo|vita|storia|figura|mito|caso|epoca|tempi|anni|secondo|come|contro|oltre)|['’])\s*$")

CODA = set("testo testi voce direttore direttrice astrofisico astrofisica evangelista dopo nz sj regista attore attrice autore autrice scrittore scrittrice giornalista".split())
# nella stessa frase prima del nome: allora è il soggetto o l'autore, non chi è in scena
SOGGETTO = re.compile(r"(?i)\b(?:film|pellicola|omaggi\w*|tribut\w*|musiche|diari|personaggio|socio|morte|negoziatore|detto|tour|storia|vita|leggend\w*|mito|ricord\w*|dedicat\w*|ispirat\w*|giovane|vecchio|celebre|conflitto|rivalit\w*|scontro|duello|biografi\w*|personagg\w*)\b")   # 25/11: «Il conflitto tra Antonio Salieri e Mozart»
DOPO_NO = re.compile(r"(?i)^\W{0,3}(?:detto|detta|un giocatore|una giocatrice|il campione|la campionessa|pittore|pittrice|morto|morta|nato|nata|scomparso|scomparsa)\b")

def buono(n, titolo):
    w = n.split()
    if len(w) < 2 or len(w) > 4: return False
    if re.fullmatch(r"(?i)di|da|dal|dalla|de|del|della|d'", w[0]): return False   # «Di Leonardo Manzan», «Da Joseph Conrad»
    if any(norm(x) in MAI for x in w): return False
    # 20/11: dopo un nome di persona il cognome può essere una parola comune («Massimo Chiesa», «Andrea Piazza», «Imma Villa»)
    da_guardare = w if w[0] not in PROPRI else w[:1]
    if any(norm(x) in STOP for x in da_guardare if not re.fullmatch(PART, x)): return False
    if w[-1].isupper() or any(len(x) == 1 for x in w): return False
    if len({norm(x) for x in w}) < len(w): return False
    if norm(w[-1]) and norm(w[-1]) in norm(titolo): return False
    return True

# 25/11/2026: protagonisti che nessuna regola generale può riconoscere («Il Faust visionario di Romeo Castellucci»,
# «gli Spain di Josh Haden»). dati/protagonisti_a_mano.txt: «Nome Cognome<TAB>testo da mostrare». Vale per ogni evento
# la cui descrizione nomina quella persona e per cui le regole non trovano nessuno.
try:
    A_MANO = [tuple(x.strip() for x in r.split("#")[0].split("\t")[:2]) for r in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "dati", "protagonisti_a_mano.txt"), encoding="utf-8") if "\t" in r.split("#")[0]]
except OSError:
    A_MANO = []

# 8/12/2026 (Stefano: «guarda che ci siano gli autori e gli interpreti»): regia e interpreti letti dalla pagina dello
# spettacolo da scripts/crediti_pagine.py, quando la descrizione (spesso tagliata dalla fonte) non dà nomi.
# Valgono solo per lo stesso titolo: una pagina riusata per un altro spettacolo non porta nomi.
try:
    CREDITI = json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "dati", "crediti_pagine.json"), encoding="utf-8"))
except (OSError, ValueError):
    CREDITI = {}

# 11/12/2026 (chat Cobra; Stefano: «fai in modo che non si verifichino più»): quando il titolo è un nome d'arte, la persona
# in scena è quella del nome vero («LENS, nome d'arte di Francesco Pelliccioni», «Ursula Winterauer, conosciuta anche come
# Gischt»). Prima la prova delle regole dei nomi cadeva e servivano righe a mano in dati/protagonisti_a_mano.txt.
NOME_ARTE = [re.compile(rf"nome d['’]arte di ({NOME})"), re.compile(rf"({NOME}),?\s+(?:conosciut[oa]|not[oa]|in arte)\s+(?:anche\s+)?(?:come\s+)?")]


def _nome_arte(d):
    for r in NOME_ARTE:
        m = r.search(d)
        if m and m.group(1).split()[0] in PROPRI:
            return m.group(1).strip()
    return ""


def in_strada(n, d):
    """14/12/2026 (Cobra): vero se il nome compare nella descrizione SOLO dentro un indirizzo («Via Gabriele D'Annunzio, 19»,
    «corso Vittorio Emanuele II 52»): è una strada, non chi va in scena. Il 14/12 tre serate (Genova e207, Milano e2090,
    Bologna e2034) avevano nel riquadro il nome della via del locale."""
    pos = [m.start() for m in re.finditer(re.escape(n), d)]
    return bool(pos) and all(STRADA.search(d[max(0, i - 25):i]) for i in pos)


def in_strada(n, d):
    """14/12/2026 (Cobra): vero se il nome compare nella descrizione SOLO dentro un indirizzo («Via Gabriele D'Annunzio, 19»,
    «corso Vittorio Emanuele II 52»): è una strada, non chi va in scena. Il 14/12 tre serate (Genova e207, Milano e2090,
    Bologna e2034) avevano nel riquadro il nome della via del locale."""
    pos = [m.start() for m in re.finditer(re.escape(n), d)]
    return bool(pos) and all(STRADA.search(d[max(0, i - 25):i]) for i in pos)


def chi(e):
    d0 = unicodedata.normalize("NFC", e.get("descrizione") or "")
    if (e.get("chi") or "").strip() and not in_strada(e["chi"].strip(), d0): return e["chi"].strip()
    c = _chi_regole(e)
    if c: return c
    d = unicodedata.normalize("NFC", e.get("descrizione") or "")
    c = _nome_arte(d)
    if c: return c
    for nome, testo in A_MANO:
        if nome and nome in d: return testo
    k = CREDITI.get(e.get("fonte") or "")
    if k and k.get("chi") and (k.get("verificato") or k.get("a_mano")) and norm(k.get("titolo")) == norm(e.get("artista")): return k["chi"]   # solo dopo il controllo a mano
    return di_autore(e)

# 26/12/2026 (Cobra; Stefano: «non riusciamo a trovare una soluzione definitiva?»): dal 4/12 la prova dei nomi è caduta 13 volte,
# sempre per un «di Nome Cognome» mai visto prima, corretto ogni volta con una frase in più. Ora decide il programma quando
# il dato entra: se la descrizione dice «di X» e non si sa se X è autore, regista o interprete, il riquadro dice «di X»,
# le stesse parole della fonte. Nessun nome si perde e nessun ruolo si inventa.
def di_autore(e):
    d = unicodedata.normalize("NFC", e.get("descrizione") or "")
    nomi = [n for n in _dubbi(e) if re.search(rf"(?i)\bdi\s+{re.escape(n)}", d)]
    nomi = list(dict.fromkeys(nomi))[:2]
    return "di " + " e ".join(nomi) if nomi else ""

def _chi_regole(e):
    d, tit = unicodedata.normalize("NFC", e.get("descrizione") or ""), e.get("artista") or ""   # 20/11: «Acuña» scritto con la tilde staccata
    if not d or d.isupper(): return ""
    nomi, pre, ruolo = [], None, {}
    for rx, p in RX:
        for m in rx.finditer(d):
            if FILM.search(d[max(0, m.start() - 30):m.start()]): continue
            for n in re.split(r"\s*(?:,|\be\b|\bed\b|&)\s*", m.group(1)):
                n = n.strip()
                if buono(n, tit) and n not in nomi:
                    nomi.append(n); ruolo[n] = p
                    if p == "@":
                        k = m.group(0).lower()
                        musica = e.get("genere") in ("Classica", "Jazz", "Concerti", "Musica") or re.search(r"(?i)orchestra|sinfoni|filarmonic|coro|ensemble|banda|concerto", d)
                        ruolo[n] = "dirige" if musica and re.search(r"dirig|diretto|diretta|diretti|dirette|direttore|concertatore", k) and "regia" not in k else "regia di"   # 20/11: a teatro e nella danza «diretta da» è la regia
                        if str(e.get("id", "")).startswith("i") or e.get("genere") in ("Libri", "Incontri e conferenze", "Incontro"): ruolo[n] = "a cura di"   # 25/11: un seminario «diretto da» non ha una regia
    for m in VERBO.finditer(d):
        n = m.group(1).strip()
        if buono(n, tit) and n not in nomi: nomi.append(n); ruolo[n] = "con"
    m = SOLO_NOMI.match(d)
    if m:
        for n in re.split(r"\s*,\s*|\s+e\s+", m.group(1)):
            n = n.strip()
            if n and buono(n, tit) and n not in nomi: nomi.append(n); ruolo[n] = "con"
    m = INIZIO.match(d)
    if m and buono(m.group(1).strip(), tit) and m.group(1).strip() not in nomi:
        nomi.insert(0, m.group(1).strip()); ruolo[m.group(1).strip()] = "con"
    for m in PERSONA.finditer(d):
        n = m.group(1).strip()
        w = n.split()
        while len(w) > 2 and norm(w[-1]) in CODA: w = w[:-1]   # «Luca Perri Astrofisico», «Marlene Kuntz Dopo»
        while len(w) > 2 and w[0] not in PROPRI and w[1] in PROPRI and norm(w[0]) not in STOP and not re.fullmatch(r"(?i)di|da|dal|dalla|de|del|della|dei|degli|delle|d'|e|ed|a|al|alla|per|su|con", w[0]) and not re.search(r"[\w,]\s*$", d[:m.start()]): w = w[1:]   # «Se Federico Basso», «Conduce Luca Mastranto»
        n = " ".join(w)
        if w[0] not in PROPRI or n in nomi or not buono(n, tit): continue
        prima = d[max(0, m.start() - 40):m.start()]
        frase = re.split(r"[.;!?|·(]", d[:m.start()])[-1]
        if SOGGETTO.search(frase): continue   # «Omaggio a Whitney Houston e Tina Turner», «musiche di Fanny e Felix Mendelssohn»
        if DOPO_NO.search(d[m.end():m.end() + 30]): continue   # «Michael Jordan, un giocatore…», «Michelangelo Merisi, detto il Caravaggio»
        if PRIMA_NO.search(prima) or FILM.search(prima) or re.search(rf"[{U}][{L}'’]*\s+$", prima): continue   # «Teatro Gian Carlo Menotti»
        if any(n in x or x in n for x in nomi): continue
        nomi.append(n); ruolo[n] = "con"
    for m in STRUM.finditer(d):
        n = m.group(1).strip()
        if buono(n, tit) and n not in nomi: nomi.append(n); ruolo[n] = "con"
    nomi = [n for n in nomi if not in_strada(n, d)]   # 14/12/2026: un nome solo dentro un indirizzo è una via, da ogni regola
    nomi = [n for n in nomi if not any(n != x and n in x for x in nomi)][:3]
    if not nomi: return ""
    con = [n for n in nomi if ruolo[n] == "con"]; altri = [n for n in nomi if ruolo[n] != "con"]
    parti = []
    if con: parti.append(" e ".join(con[:2]) if len(con) <= 2 else ", ".join(con[:2]) + " e " + con[2])
    for n in altri[:1]: parti.append(f"{ruolo[n]} {n}")
    t = ", ".join(parti)
    return t if len(t) <= 80 else t[:80].rsplit(",", 1)[0]

def pulisci(t, titolo=""):
    """ricontrolla un «chi» già fatto (es. ricavato da una pagina): toglie i nomi non buoni"""
    out = []
    for parte in re.split(r",\s*", t or ""):
        m = re.match(r"^(regia di |dirige |con )?(.*)$", parte.strip()); pre, resto = m.group(1) or "", m.group(2)
        nomi = [n for n in (re.sub(r"\s+(?:Ingresso|Ingressi)\b.*$", "", n.strip()) for n in re.split(r"\s+(?:e|ed)\s+", resto)) if buono(n, titolo)]
        if nomi: out.append(pre + " e ".join(nomi))
    return ", ".join(out)


def _leggi(p):
    s = open(p, encoding="utf-8").read(); i, j = s.index("{"), s.rindex("}") + 1
    return s[:i], json.loads(s[i:j]), s[j:]

def mancati(e):
    """20/11/2026: coppie «Nome Cognome» rimaste fuori perché il nome non è in dati/nomi_propri.txt (da guardare il lunedì)"""
    if e.get("chi"): return []
    d = unicodedata.normalize("NFC", e.get("descrizione") or ""); out = []
    for m in PERSONA.finditer(d):
        n = m.group(1).strip(); w = n.split()
        if w[0] in PROPRI or not buono(n, e.get("artista") or ""): continue
        if PRIMA_NO.search(d[max(0, m.start() - 40):m.start()]) or re.search(rf"[{U}][{L}'’]*\s+$", d[max(0, m.start() - 40):m.start()]): continue
        out.append(n)
    return out

# 25/11/2026 — REGOLA (Stefano: «fai in modo che non si verifichi più, regola ad hoc»): ogni persona nominata nella
# descrizione o è nel «chi» o è chiaramente l'autore o il soggetto. sospetti(e) restituisce i nomi di persona che il
# programma ha scartato senza una di queste ragioni: la prova di eventi-bologna fallisce se ce n'è anche uno non
# messo in dati/nomi_non_protagonisti.txt. Così un nome perso blocca il lavoro invece di passare in silenzio.
AUTORE = re.compile(r"(?i)\b(?:commedi\w*|tragedi\w*|dramm\w*|classic\w*|capolavor\w*|opera|opere|film|pellicola|romanz\w*|raccont[oi]|"
                    r"fiab\w*|favol\w*|novell\w*|poem\w*|leggend\w*|testo|testi|canzon\w*|musiche|music\w*|brani|repertori\w*|omaggi\w*|tribut\w*|dedicat\w*|ispirat\w*|tratt[oa]|adattament\w*|"
                    r"riscritt\w*|balletto|coreografi\w*|firma|vita|storia|figura|personagg\w*|socio|morte|conflitto|diari|poesi\w*|versi|libro|libri|"
                    r"saggio|album|programma|compositor\w*|scrittor\w*|autor\w*|regist[ai]|fondat\w*|idea|visione|celebre|onore|racconta|raccontano|parla|parlerà|parleremo|dal|dalla|dai|da|su|sul|sulla|a|ad|al|alla)\b")
try:
    ACCETTATI = {r.split("#")[0].strip() for r in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "dati", "nomi_non_protagonisti.txt"), encoding="utf-8") if r.split("#")[0].strip()}
except OSError:
    ACCETTATI = set()

STRADA = re.compile(r"\b(?:via|viale|corso|piazza|piazzale|piazzetta|largo|vicolo|vico|borgo|strada|contrada|lungomare|lungarno|lungotevere|riviera|salita|calle|fondamenta|campo|rotonda)\s+(?:[A-Z]\.\s*)*$", re.I)

def sospetti(e):
    if (e.get("chi") or "").strip() or chi(e): return []
    return _dubbi(e)

def _dubbi(e):
    """I nomi di persona della descrizione che nessuna regola sa collocare (né in scena né autore o soggetto)."""
    d = unicodedata.normalize("NFC", e.get("descrizione") or ""); out = []
    for m in PERSONA.finditer(d):
        n = m.group(1).strip(); w = n.split()
        if w[0] not in PROPRI or not buono(n, e.get("artista") or "") or n in ACCETTATI: continue
        frase = re.split(r"[.;!?|·(]", d[:m.start()])[-1]
        if AUTORE.search(frase) or SOGGETTO.search(frase) or DOPO_NO.search(d[m.end():m.end() + 30]): continue
        # 23/12/2026 (Cobra): «di Autore» a inizio descrizione (commedie di Trento), «versione di», «sonata/sinfonia di» e
        # «spettacolo di» nominano l'autore del testo o della musica, non chi va in scena
        if re.search(r"(?i)(?:^\s*|[–—-]\s*|\bversione\s+|\b(?:sonat\w*|sinfoni\w*|spettacol\w*)\b[^.;!?]*\s)di\s+$", d[:m.start()]): continue
        # 24/12/2026 (Cobra): «“High Fidelity” di Stephen Frears» (titolo fra virgolette + «di» = regista o autore) e «il rock di
        # Vasco Rossi», «i successi di», «le canzoni di», «il repertorio di» (omaggio: chi è nominato non va in scena)
        if re.search(r"(?i)(?:[”\"»]\s+|\b(?:rock|pop|blues|jazz|musica|musiche|canzoni|successi|brani|hit|repertorio|sonorit\w+(?:\s+\w+)?)\s+)di\s+$", d[:m.start()]): continue
        if re.search(rf"[{U}][{L}'’]*\s+$", d[max(0, m.start() - 40):m.start()]): continue   # dentro un nome di luogo
        # 14/12/2026 (Cobra): un nome dentro un indirizzo è una strada, non una persona («corso Vittorio Emanuele II 52»,
        # «via Edoardo De Magistris 12»: 8 dei 19 sospetti del 14/12, perché via e corso sono scritti in minuscolo)
        if STRADA.search(d[max(0, m.start() - 25):m.start()]): continue
        # 17/12/2026 (Cobra): il nome è nel nome del luogo («Teatro Diego Fabbri» = il teatro, non chi va in scena) o è un santo
        # di calendario o di paese («nel giorno di Santo Stefano»): né l'uno né l'altro è una persona in scena
        if n in unicodedata.normalize("NFC", e.get("luogo") or ""): continue
        if w[0] in ("Santo", "Santa", "San") and re.search(r"\bdi\s+$", d[max(0, m.start() - 6):m.start()]): continue
        out.append(n)
    return out

def tutti_i_sospetti(base):
    import glob as _g
    out = []
    for p in [_os.path.join(base, x) for x in ("eventi.js", "incontri.js")] + sorted(_g.glob(_os.path.join(base, "*", "eventi.js"))) + sorted(_g.glob(_os.path.join(base, "*", "incontri.js"))):
        if not _os.path.exists(p): continue
        a, d, z = _leggi(p); k = "eventi" if "eventi" in d else "incontri"
        for e in d[k]:
            for n in sospetti(e): out.append((_os.path.relpath(p, base), e["id"], e.get("artista", ""), n, (e.get("descrizione") or "")[:100]))
    return out

if __name__ == "__main__" and "--sospetti" in sys.argv:
    base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
    s = tutti_i_sospetti(base)
    for r in s: print("\t".join(r))
    print(f"nomi di persona scartati senza motivo: {len(s)}", file=sys.stderr)
    if "--file" in sys.argv:   # dati/nomi_sospetti.txt, pubblico: la verifica notturna vuole «scartati senza motivo: 0»
        open(_os.path.join(base, "dati", "nomi_sospetti.txt"), "w", encoding="utf-8").write(
            f"nomi di persona scartati senza motivo: {len(s)}\n" + "".join("\t".join(r) + "\n" for r in s))
    if s and "--avvisa" in sys.argv:
        print(f"::warning::{len(s)} nomi di persona scartati senza motivo (python3 scripts/protagonisti.py --sospetti): " + ", ".join(f"{r[1]} {r[3]}" for r in s[:10]))
    sys.exit(1 if s and "--avvisa" not in sys.argv else 0)

if __name__ == "__main__" and "--mancati" in sys.argv:
    # python3 scripts/protagonisti.py --mancati eventi.js milano/eventi.js …  → nomi possibili da aggiungere a dati/nomi_propri.txt
    for p in [x for x in sys.argv[1:] if not x.startswith("--")]:
        a, d, z = _leggi(p); k = "eventi" if "eventi" in d else "incontri"
        for e in d[k]:
            for n in mancati(e): print(f"{p}\t{e['id']}\t{n}\t{(e.get('descrizione') or '')[:80]}")
    sys.exit(0)

if __name__ == "__main__" and "--tutti" in sys.argv:
    # 25/11/2026 (Stefano: «Daniele Tinti non esce… occupatene seriamente per tutto il progetto»): gli eventi arrivano
    # anche da eventi_auto.py e serate.py, che non riempivano «chi». Il flusso «Versioni dei dati» lancia questo passo
    # su tutti gli eventi e incontri di tutte le città; un file si riscrive solo se un nome è stato aggiunto.
    base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..")
    import glob as _g
    for p in [_os.path.join(base, x) for x in ("eventi.js", "incontri.js")] + sorted(_g.glob(_os.path.join(base, "*", "eventi.js"))) + sorted(_g.glob(_os.path.join(base, "*", "incontri.js"))):
        if not _os.path.exists(p) or _os.sep + "evento" + _os.sep in p: continue
        a, d, z = _leggi(p); k = "eventi" if "eventi" in d else "incontri"; n = 0
        for e in d[k]:
            if not (e.get("chi") or "").strip():
                c = chi(e)
                if c: e["chi"] = c; n += 1
        if n: open(p, "w", encoding="utf-8").write(a + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + z)
        print(f"{_os.path.relpath(p, base)}: {n} nomi aggiunti")
    sys.exit(0)

if __name__ == "__main__":
    p = sys.argv[1]; a, d, z = _leggi(p); k = "eventi" if "eventi" in d else "incontri"
    n = 0
    for e in d[k]:
        if not e.get("chi"):
            c = chi(e)
            if c:
                n += 1
                if "--scrivi" in sys.argv: e["chi"] = c
                elif "--mostra" in sys.argv: print(f"{e['artista'][:40]:40} | {c}")
    print(f"{p}: {n} su {len(d[k])} con protagonisti", file=sys.stderr)
    if "--scrivi" in sys.argv:
        open(p, "w", encoding="utf-8").write(a + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + z)
