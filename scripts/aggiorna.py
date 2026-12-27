"""Eventi a Bologna – controllo e pubblicazione dei dati.

Uso:
  python3 aggiorna.py <eventi.json | eventi.js> [--oggi AAAA-MM-GG] [--out eventi.js]
  python3 aggiorna.py <mostre.json | mostre.js> --mostre [--oggi AAAA-MM-GG] [--out mostre.js]
  Aggiungi --citta mi per Milano (lancia lo script dentro la cartella milano/).

Legge l'elenco eventi (JSON puro, oppure il file eventi.js pubblicato),
lo controlla, toglie gli eventi già finiti, unisce i doppioni,
assegna gli id mancanti, ordina e scrive eventi.js (più eventi.json di lavoro).
Se trova errori NON scrive nulla e termina con codice 1: correggi e rilancia.
"""
import json, os, re, sys, datetime, unicodedata, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protagonisti as _P
import testi as _TX   # 8/12/2026: descrizioni chiuse a fine frase e controllo della lingua
import date_sparse as _DSP   # 4/12/2026: eventi con poche date sparse (campo «date»)
import regole_auto as _RA
import verifica_link as _VL   # 22/12/2026: decisioni del controllo dei link (rotti, date, quarantena)
_VERIFICA = _VL.carica()
import controlla_ticketone as _CTK   # 27/12/2026
import locali_sito as _LSe   # 12/12/2026: senza_entita per i nomi dei luoghi   # 11/12/2026: solo link di chi vende (tipo_link_biglietti)

GENERI = {"Rock", "Jazz", "Pop e altra musica", "Classica", "Teatro", "Serate e club"}
DISP = {"disponibile", "pochi posti", "sold out", "non disponibile", "non ancora in vendita", "da verificare"}
BIG = {"Acquista", "Biglietteria", "Info", ""}
ZONE = {
 "Bologna": ["Bologna"],
 "Colli e Valsamoggia": ["Casalecchio di Reno","Zola Predosa","Sasso Marconi","Valsamoggia","Monte San Pietro"],
 "Terre d'Acqua": ["San Giovanni in Persiceto","Anzola dell'Emilia","Calderara di Reno","Crevalcore","Sala Bolognese","Sant'Agata Bolognese"],
 "Reno Galliera": ["Castel Maggiore","Argelato","Bentivoglio","Castello d'Argile","Galliera","Pieve di Cento","San Giorgio di Piano","San Pietro in Casale"],
 "Terre di Pianura": ["Budrio","Baricella","Granarolo dell'Emilia","Malalbergo","Minerbio","Molinella","Castenaso"],
 "Savena e Idice": ["San Lazzaro di Savena","Ozzano dell'Emilia","Pianoro","Loiano","Monghidoro","Monterenzio"],
 "Imolese": ["Imola","Castel San Pietro Terme","Medicina","Dozza","Castel Guelfo di Bologna","Mordano","Borgo Tossignano","Casalfiumanese","Fontanelice","Castel del Rio"],
 "Appennino": ["Alto Reno Terme","Camugnano","Castel d'Aiano","Castel di Casio","Castiglione dei Pepoli","Gaggio Montano","Grizzana Morandi","Lizzano in Belvedere","Marzabotto","Monzuno","San Benedetto Val di Sambro","Vergato"],
}
ZONE_MI = {
 "Milano": ["Milano"],
 "Nord e Ovest": ["Rho","Pero","Arese","Bollate","Sesto San Giovanni","Cinisello Balsamo","Cologno Monzese","Legnano","Paderno Dugnano","Cusano Milanino","Novate Milanese","Cormano","Bresso"],
 "Sud ed Est": ["Assago","Rozzano","San Donato Milanese","San Giuliano Milanese","Segrate","Peschiera Borromeo","Pioltello","Cernusco sul Naviglio","Settala","Corsico","Buccinasco"],
}
# --citta mi: perimetro di Milano (stesse zone di index.html, CITTA_CFG.mi)
_CK = sys.argv[sys.argv.index("--citta") + 1] if "--citta" in sys.argv else "bo"
if _CK == "mi":
    ZONE = ZONE_MI
MINIMO = 50 if ZONE is not ZONE_MI else 20
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC
if _CK in _CC.CITTA:   # Ravenna e Ferrara dal 15/11/2026, ogni città nuova dal 28/11/2026: perimetro in scripts/citta_cfg.py
    ZONE = _CC.CITTA[_CK]["zone"]; MINIMO = _CC.CITTA[_CK]["minimo"]
COMUNE = {c: z for z, cs in ZONE.items() for c in cs}
try:   # 10/12/2026: comune giusto dei luoghi che le agende non dicono, e luoghi di un'altra provincia
    _CDL = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "comune_dei_luoghi.json"), encoding="utf-8")).get(_CK, {})
except (OSError, ValueError):
    _CDL = {}
ALIAS = {"porretta terme": "Alto Reno Terme", "casalecchio": "Casalecchio di Reno", "san lazzaro": "San Lazzaro di Savena",
         "zola": "Zola Predosa", "persiceto": "San Giovanni in Persiceto", "castel san pietro": "Castel San Pietro Terme",
         "bazzano": "Valsamoggia", "crespellano": "Valsamoggia", "funo": "Argelato", "san marino di bentivoglio": "Bentivoglio"}
if _CK in _CC.CITTA: ALIAS = dict(_CC.CITTA[_CK]["alias"])
# Stesso locale scritto in due modi → un solo nome (14/11/2026: i nomi doppi dividevano il programma di un locale in due)
STESSO_LUOGO = {
    "Teatro Arena del Sole": "Arena del Sole", "Teatro Auditorium Manzoni": "Auditorium Manzoni", "Estragon": "Estragon Club",
    "Teatro San Leonardo (Centro di Ricerca Musicale)": "Teatro San Leonardo",
    "Gate": "Gate Milano", "Teatro dal Verme": "Teatro Dal Verme", "EcoTeatro": "Ecoteatro",
    "Teatro di S. Teodoro (ex)": "Teatro Comunale San Teodoro",   # 26/12/2026: Cantù, il nome che il teatro si dà
    "Teatro Sociale di Como Como": "Teatro Sociale", "Teatro Sociale di Como": "Teatro Sociale",   # 16/12/2026: un luogo solo a Como
}
if _CK == "mi": STESSO_LUOGO["Teatro Nazionale"] = "Teatro Nazionale Italiana Assicurazioni"   # 26/12/2026: solo a Milano, quello di Roma è del Teatro dell'Opera
def _uniti(file=None):
    """27/12/2026: dati/luoghi_uniti.json, {comune: {nome scritto da una fonte: nome da tenere}}. 190 nomi dividevano in due o
    tre il programma dello stesso teatro (Teatro Cilea, Teatro Francesco Cilea, Teatro Cilea Francesco)."""
    try: return json.load(open(file or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dati", "luoghi_uniti.json"), encoding="utf-8")).get("comuni") or {}
    except (OSError, ValueError): return {}   # muto: senza la tabella i nomi restano come li scrive la fonte


LUOGHI_UNITI = _uniti()


def luogo_unico(e, tab=None):
    """Un nome solo per luogo; i nomi vecchi restano in «luogo_anche» (li leggono ?luogo= e la ricerca della pagina)."""
    tab = LUOGHI_UNITI if tab is None else tab
    v = (tab.get(e.get("citta")) or {}).get(e.get("luogo"))
    if v:
        nuovo, _, comune = v.partition("|")
        e["descrizione"] = (e.get("descrizione") or "").replace(e["luogo"], nuovo)
        if comune: e["descrizione"] = e["descrizione"].replace(f", a {e['citta']},", f", a {comune},"); e["citta"] = comune
        e["luogo"] = nuovo
    anche = sorted({k for c, t in tab.items() for k, x in t.items() if x in (e.get("luogo"), f"{e.get('luogo')}|{e.get('citta')}") and (c == e.get("citta") or "|" in x)})
    if anche: e["luogo_anche"] = "; ".join(anche)
    else: e.pop("luogo_anche", None)


def unici_ok_nuova_provincia(ora, prima):
    """Un calo piccolo da pochi eventi (prima meno del doppio del minimo) non è una fonte rotta."""
    return prima < 2 * MINIMO and ora >= prima // 2


CAMPI = ["id","data","fino","ora","artista","chi","luogo","citta","genere","tipo","rassegna","descrizione","fonte","biglietti",
         "biglietti_tipo","disp","disp_nota","disp_verificata","sito_luogo","date","sezione","luogo_anche"]   # «sezione» (19/12/2026): "v" = visita guidata, solo se c'è
DATA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()

def stesso_titolo(a, b):
    """23/11/2026: «P.F.M.», «PFM – On the road again» e «PFM – Premiata Forneria Marconi» lo stesso giorno nello stesso
    luogo sono lo stesso concerto (prima restavano tre schede). Titoli senza spazi né punti: uno comincia con l'altro."""
    x, y = re.sub(r"[^a-z0-9]", "", norm(a)), re.sub(r"[^a-z0-9]", "", norm(b))
    if not x or not y: return False
    corto, lungo = sorted((x, y), key=len)
    return len(corto) >= 3 and lungo.startswith(corto)

GENERICHE_TITOLO = set("""teatro teatri teatrale della dello delle degli stagione concerto concerti spettacolo spettacoli capodanno serata gran grande
tour live show anno nuovo natale orchestra gospel danza musica musical festa compagnia nella nell sono come dalla prosa opera balletto domenica sabato
venerdi gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre ragazzi famiglie bambini festival rassegna appuntamento
scena regia notte sera cinema film incontro laboratorio auditorium premium packages world ospiti ospite special jazz classica sinfonica lirica rock comico
comica cabaret stand comedy arte storia omaggio tributo fuori abbonamento""".split())


def _parole_titolo(t, via=()):
    return {w for w in norm(t).split() if len(w) >= 4 and w not in GENERICHE_TITOLO and w not in via and not w.isdigit()}


def titolo_finto(e):
    """Vero se al posto del titolo c'è il nome del teatro o il suo motto."""
    t = (e.get("artista") or "").strip().lower()
    return bool(re.match(r"dal 1\d{3} nel cuore di", t)) or (t == (e.get("luogo") or "").strip().lower() and bool(re.match(r"(?:teatro|auditorium)\b", t)))


def stesso_spettacolo(a, b):
    """27/12/2026: due fonti chiamano lo stesso spettacolo una col titolo e l'altra col protagonista («Rocco Papaleo - Perdere
    tempo mi viene facile» e «Capodanno al Teatro D'Annunzio con Rocco Papaleo»). Vale solo nello stesso luogo, giorno e ora
    (o se una non dà l'ora): tutte le parole proprie di un titolo devono stare nel titolo o nella descrizione dell'altra."""
    if a.get("ora") != b.get("ora") and "n.d." not in (a.get("ora"), b.get("ora")): return False
    if (a.get("fino") or a["data"]) != (b.get("fino") or b["data"]): return False
    via = set(norm(a.get("luogo", "") + " " + a.get("citta", "")).split())
    for x, y in ((a, b), (b, a)):
        p = _parole_titolo(x["artista"], via)
        if not p or not (len(p) >= 2 or max(map(len, p)) >= 6): continue
        if p <= _parole_titolo(y["artista"], via) or p <= _parole_titolo(" ".join((y["artista"], y.get("chi") or "", y.get("descrizione") or "")), via): return True
    return False


TITOLO_POVERO = re.compile(r"(?i)^(regia di|dal romanzo|liberamente|tratto da|spettacolo|compagnia|concerto|rassegna|teatro|capodanno (al|con|a)|i (mercoled|gioved|venerd|sabat)|(luned|marted|mercoled|gioved|venerd|sabato|domenica).*\d)|premium packages")


def titolo_unito(a, b):
    """Il titolo della scheda che resta quando due fonti danno lo stesso spettacolo: «protagonista - titolo» se uno dei due è il
    protagonista, altrimenti il più preciso."""
    A, B = a["artista"], b["artista"]
    if stesso_titolo(A, B): return A
    pa, pb = bool(TITOLO_POVERO.search(A)), bool(TITOLO_POVERO.search(B))
    if pa != pb: return B if pa else A
    via = set(norm(a.get("luogo", "") + " " + a.get("citta", "")).split())
    x, y = _parole_titolo(A, via), _parole_titolo(B, via)
    if x and x <= y: return B
    if y and y <= x: return A
    testo = lambda e: " ".join((e.get("chi") or "", e.get("descrizione") or ""))
    for chi, cosa, altro in ((A, B, b), (B, A, a)):
        if len(chi) + len(cosa) <= 90 and " - " not in chi + cosa and (norm(chi) in norm(altro.get("chi")) or re.search(r"(?i)\b(?:con|di|da|e|scena) " + re.escape(chi) + r"\b", testo(a) + " " + testo(b))) \
           and len(chi.split()) <= 6 and all(w[:1].isupper() for w in chi.split() if len(w) > 2): return f"{chi} - {cosa}"
    return A if x and x <= _parole_titolo(testo(b), via) else B


AFFILIATI = r"ticketone\.it|vivaticket\.|feverup\.com|tiqets\.com|ticketmaster\.it"

def leggi(path):
    txt = open(path, encoding="utf-8").read().strip()
    if path.endswith(".js") or txt.startswith("window."):
        txt = txt[txt.index("{"): txt.rindex("}") + 1]
        obj = json.loads(txt.replace("<\\/", "</"))
        return obj.get("eventi", [])
    obj = json.loads(txt)
    return obj["eventi"] if isinstance(obj, dict) else obj

def valida_data(s):
    if not DATA_RE.match(s or ""): return False
    try: datetime.date.fromisoformat(s); return True
    except ValueError: return False

def pulisci_url(u):
    u = str(u or "").strip()
    u = re.sub(r"[?&]utm_[^#]*", "", u)
    return u if re.match(r"^https://", u) else ""

# 16/12/2026 (Stefano 12:48: «è gravissimo che vada male un aggiornamento di Events… affinché non accada mai più»): una
# scheda sbagliata (comune fuori perimetro, categoria scritta in altro modo) fermava TUTTA la provincia: Milano e Sud Sardegna
# ferme dal 14/12 per una scheda ciascuna, Imperia e Sassari per una categoria. Ora la scheda sbagliata si scarta e si scrive
# («scartata: …»), il resto si pubblica. Si ferma tutto solo se le scartate sono tante (la fonte è cambiata davvero).
def comune_dal_luogo(luogo, comuni):
    """16/12/2026 (Sud Sardegna ferma: Mentelocale scrive come comune il nome della provincia, «Sud Sardegna», che non è un
    comune): se il nome del luogo contiene il nome di un comune della provincia («Teatro Comunale di S. Gavino Monreale»),
    vale quello. «S.» e «S.ta» si leggono «San» e «Santa»; vince il nome più lungo. Altrimenti stringa vuota."""
    t = " " + norm(re.sub(r"\bS\.\s*ta\b", "Santa", re.sub(r"\bS\.\s*(?=[A-Z])", "San ", luogo or ""))) + " "
    trovati = [c for c in comuni if len(norm(c)) >= 4 and f" {norm(c)} " in t]
    return max(trovati, key=len) if trovati else ""
_ROMANI = re.compile(r"(?<=\w )(Ii|Iii|Iv|Vii|Viii|Ix|Xii|Xiii|Xiv|Xv|Xvi|Xvii|Xviii|Xix|Xx|Xxi|Xxii|Xxiii)\b")
def numeri_romani(t):
    """16/12/2026 (Teatro Sanzio: «Riccardo Iii»): numeri romani scritti con la sola iniziale maiuscola → «Riccardo III»."""
    return _ROMANI.sub(lambda m: m.group(1).upper(), t or "")

def troppe_scartate(n_scartate, n_totale):
    """Vero se le schede scartate fanno pensare a una fonte rotta: più di 10 e più di un quarto del totale."""
    return n_scartate > 10 and n_scartate * 4 > max(1, n_totale)

CAT_ALIAS = {"installazioni": "Arte contemporanea e installazioni", "installazione": "Arte contemporanea e installazioni",
             "arte contemporanea": "Arte contemporanea e installazioni", "contemporanea": "Arte contemporanea e installazioni",
             "archeologia": "Storia e archeologia", "storia": "Storia e archeologia", "storia e archeologia": "Storia e archeologia",
             "design": "Design e moda", "moda": "Design e moda", "disegno": "Disegno, grafica e illustrazione",
             "grafica": "Disegno, grafica e illustrazione", "illustrazione": "Disegno, grafica e illustrazione",
             "fumetto": "Disegno, grafica e illustrazione", "scienza": "Scienza e tecnica", "tecnica": "Scienza e tecnica",
             "cinema": "Cinema e spettacolo", "foto": "Fotografia", "fotografia": "Fotografia", "pittura": "Pittura",
             "scultura": "Scultura", "immersiva": "Esperienze immersive", "esperienze immersive": "Esperienze immersive"}

def categoria_giusta(c):
    """La categoria ammessa che corrisponde a quella scritta dalla fonte («Installazioni» → «Arte contemporanea e
    installazioni»); se non corrisponde a nessuna resta com'è (e la scheda si scarta)."""
    c = (c or "").strip()
    if c in CATEGORIE: return c
    return CAT_ALIAS.get(c.lower(), c)

def aperte_prima(out, campo):
    """Quante schede ancora aperte oggi c'erano nel file pubblicato (per riconoscere un crollo della fonte)."""
    try:
        t = open(out, encoding="utf-8").read().strip()
        t = t[t.index("{"): t.rindex("}") + 1].replace("<\\/", "</")
        lst = json.loads(t).get("eventi" if campo == "fino" else "mostre", [])
    except Exception:   # muto: file assente o illeggibile = nessuna scheda di prima
        return 0
    oggi = datetime.date.today().isoformat()
    if "--oggi" in sys.argv: oggi = sys.argv[sys.argv.index("--oggi") + 1]
    return sum(1 for x in lst if isinstance(x, dict) and ((x.get(campo) or x.get("data") or "") >= oggi))

CATEGORIE = {"Pittura", "Scultura", "Fotografia", "Arte contemporanea e installazioni", "Disegno, grafica e illustrazione", "Design e moda", "Cinema e spettacolo", "Storia e archeologia", "Scienza e tecnica", "Esperienze immersive"}
CAMPI_M = ["id","titolo","sede","citta","inizio","fine","categoria","descrizione","ingresso","orari","fonte","sito","biglietti","biglietti_tipo"]

def leggi_mostre(path):
    txt = open(path, encoding="utf-8").read().strip()
    if path.endswith(".js") or txt.startswith("window."):
        txt = txt[txt.index("{"): txt.rindex("}") + 1]
        return json.loads(txt.replace("<\\/", "</")).get("mostre", [])
    obj = json.loads(txt)
    return obj["mostre"] if isinstance(obj, dict) else obj

def mostre(src, oggi, out):
    ev = leggi_mostre(src); errori, avvisi, ok, finite = [], [], [], 0
    try:   # 11/12/2026: mostre arrivate per posta (dati/dalla_posta.json, «mostre»)
        import dalla_posta as _POSTA
        ev = _POSTA.applica_mostre(ev, out)
    except Exception as _e:
        print(f"  avviso: mostre dalla posta non applicate ({type(_e).__name__})")
    import non_vogliono as _NV   # 27/12/2026: come per gli eventi (sotto)
    _nv = _NV.leggi(); ev = [m for m in ev if not (isinstance(m, dict) and _NV.escluso(m, _nv))]
    scarti, n_scartate = [], 0
    for i, m in enumerate(ev):
        if errori:   # 16/12/2026: la scheda di prima aveva errori: si scarta lei sola
            scarti += errori; errori.clear(); n_scartate += 1
        m = {k: (v.strip() if isinstance(v, str) else v) for k, v in m.items() if k in CAMPI_M}
        rif = f"{m.get('id') or '#'+str(i)} «{m.get('titolo','?')}»"
        if not m.get("titolo"): errori.append(f"{rif}: manca il titolo")
        if not m.get("sede"): errori.append(f"{rif}: manca la sede")
        if not (valida_data(m.get("inizio")) and valida_data(m.get("fine"))): errori.append(f"{rif}: date non valide"); continue
        if m["fine"] < m["inizio"]: errori.append(f"{rif}: la fine precede l'inizio")
        if m["fine"] < oggi: finite += 1; continue
        # 8/12/2026 21:23 (controllo di tutte le schede: a Bari «Presentazione libro…» stava fra le mostre): una presentazione
        # di libro, un concerto o uno spettacolo non sono mostre
        if re.search(r"(?i)^\s*presentazione (?:del )?(?:libro|volume|romanzo)|\bin concerto\b|\bspettacolo teatrale\b", m.get("titolo") or ""):
            avvisi.append(f"{rif}: non è una mostra, tolta"); continue
        c = ALIAS.get((m.get("citta") or "Bologna").lower(), m.get("citta") or "Bologna")
        if c not in COMUNE: errori.append(f"{rif}: comune sconosciuto '{c}'")
        m["citta"] = c
        m["titolo"] = numeri_romani(m.get("titolo"))   # 16/12/2026
        m["categoria"] = categoria_giusta(m.get("categoria"))
        # 20/12/2026 (Stefano: «Il mare d'inverno», foto, era «Pittura»): la categoria si riguarda sui fatti scritti a ogni giro
        m["categoria"] = _RA.categoria_mostra(m.get("titolo"), m.get("descrizione"), m.get("categoria"), m.get("sede"))
        if not _RA.indizi_categoria(m.get("titolo"), m.get("descrizione"), m.get("sede")):   # niente nella scheda: la fonte o Wikidata
            m["categoria"] = _RA.categoria_da_fonti(m) or m["categoria"]
        if m.get("categoria") not in CATEGORIE: errori.append(f"{rif}: categoria '{m.get('categoria')}' non ammessa {sorted(CATEGORIE)}")
        m["ingresso"] = (m.get("ingresso") or "da verificare").lower()
        if m["ingresso"] not in ("gratuito", "a pagamento", "da verificare"): avvisi.append(f"{rif}: ingresso '{m['ingresso']}' → da verificare"); m["ingresso"] = "da verificare"
        for k in ("fonte", "sito", "biglietti"):
            v = pulisci_url(m.get(k))
            if m.get(k) and not v: avvisi.append(f"{rif}: link {k} scartato (non https)")
            m[k] = v
        if _RA.tipo_link_biglietti(m.get("biglietti")) == "no": m["biglietti"] = ""   # 11/12/2026: solo chi vende
        if m.get("biglietti"): m["biglietti_tipo"] = m.get("biglietti_tipo") if m.get("biglietti_tipo") in ("Acquista", "Biglietteria") else "Acquista"
        else: m["biglietti_tipo"] = ""
        m["descrizione"] = _TX.chiudi(m.get("descrizione"))   # 8/12/2026: mai a metà frase (scripts/testi.py)
        if not m.get("descrizione"): avvisi.append(f"{rif}: senza descrizione")
        for k in CAMPI_M: m.setdefault(k, "")
        if errori: continue   # 16/12/2026: scartata al giro dopo (sopra), non entra
        ok.append({k: m[k] for k in CAMPI_M})
    if errori: scarti += errori; errori.clear(); n_scartate += 1
    if troppe_scartate(n_scartate, len(ev)): errori = scarti
    visti, unici = set(), []
    for m in ok:
        k = (norm(m["titolo"]), norm(m["sede"]))
        if k in visti: continue
        visti.add(k); unici.append(m)
    mx = max([int(x["id"][1:]) for x in unici if re.match(r"^m\d+$", x["id"] or "")] or [0]); usati = set()
    for m in unici:
        if not re.match(r"^m\d+$", m["id"] or "") or m["id"] in usati: mx += 1; m["id"] = f"m{mx:03d}"
        usati.add(m["id"])
    unici.sort(key=lambda m: (m["inizio"] > oggi, m["fine"] if m["inizio"] <= oggi else m["inizio"]))
    print(f"Mostre valide: {len(unici)} · tolte perché chiuse: {finite} · doppioni tolti: {len(ok)-len(unici)}")
    for x in avvisi[:40]: print("  avviso:", x)
    if errori:
        print(f"\n{len(errori)} ERRORI – niente è stato scritto:"); [print("  errore:", x) for x in errori]; sys.exit(1)
    for x in scarti: print("  scartata:", x)
    if scarti: print(f"Mostre scartate: {n_scartate} (le altre si scrivono)")
    # 28/11/2026: --minimo N per le province nuove con poche mostre vere (Forlì-Cesena ne ha 3): si scrive solo a mano, mai nei flussi
    # 9/12/2026 (Stefano 19:06: «nessun numero minimo, cerca quelli che ci sono»): basta una mostra valida per scrivere
    min_m = int(sys.argv[sys.argv.index("--minimo") + 1]) if "--minimo" in sys.argv else 1
    # 16/12/2026: Brindisi mostrava dall'11/12 una «mostra» già chiusa perché, chiuse tutte, il file non si riscriveva più. Il
    # minimo ferma solo un crollo (c'erano mostre aperte e ora nessuna); se sono solo chiuse si scrive l'elenco vuoto.
    if len(unici) < min_m and ("--minimo" in sys.argv or aperte_prima(out, "fine") >= 1): print(f"\nERRORE: meno di {min_m} mostre, elenco probabilmente incompleto – niente è stato scritto."); sys.exit(1)
    import descrizioni_gemelle as _GMm   # 8/12/2026: descrizioni scritte a mano (dati/spettacoli_a_mano.json) anche per le mostre
    print(f"Mostre completate a mano: {_GMm.applica_sezione(unici, 'Mostre', 'titolo')}")
    blob = json.dumps({"aggiornato": oggi, "mostre": unici}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(out, "w", encoding="utf-8").write("window.MOSTRE_DATA=" + blob + ";\n")
    json.dump(unici, open("mostre.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Scritto {out} ({len(blob)//1024} KB) e mostre.json")

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(2)
    if "--mostre" in a:
        oggi = a[a.index("--oggi") + 1] if "--oggi" in a else datetime.date.today().isoformat()
        out = a[a.index("--out") + 1] if "--out" in a else "mostre.js"
        return mostre(a[0], oggi, out)
    src = a[0]
    oggi = a[a.index("--oggi") + 1] if "--oggi" in a else datetime.date.today().isoformat()
    out = a[a.index("--out") + 1] if "--out" in a else "eventi.js"
    ev = leggi(src)
    try:   # 10/12/2026 (Stefano: aggiornamenti dei locali arrivati per posta, in automatico): dati/dalla_posta.json
        import dalla_posta as _POSTA
        ev = _POSTA.applica(ev, out)
    except Exception as _e:
        print(f"  avviso: aggiornamenti dalla posta non applicati ({type(_e).__name__})")
    import non_vogliono as _NV   # 27/12/2026: chi ha chiesto di non comparire non entra, da nessuna fonte
    _nv = _NV.leggi(); ev = [e for e in ev if not (isinstance(e, dict) and _NV.escluso(e, _nv))]
    errori, avvisi = [], []
    puliti, passati, privati = [], 0, 0
    scarti, n_scartate = [], 0
    quarantena = 0
    for i, e in enumerate(ev):
        if errori:   # 16/12/2026: la scheda di prima aveva errori: si scarta lei sola, non la provincia
            scarti += errori; errori.clear(); n_scartate += 1
        if not isinstance(e, dict): errori.append(f"riga {i}: non è un oggetto"); continue
        e = {k: (v.strip() if isinstance(v, str) else v) for k, v in e.items() if k in CAMPI or k == "giorno"}
        e.pop("giorno", None)
        rif = f"{e.get('id') or '#'+str(i)} «{e.get('artista','?')}»"
        if not e.get("artista"): errori.append(f"{rif}: manca il titolo (artista)")
        if not valida_data(e.get("data")): errori.append(f"{rif}: data non valida '{e.get('data')}'"); continue
        e["fino"] = e.get("fino") or e["data"]
        if not valida_data(e["fino"]): errori.append(f"{rif}: data fine non valida '{e['fino']}'"); continue
        if e["fino"] < e["data"]: errori.append(f"{rif}: la data fine precede l'inizio")
        errori += [f"{rif}: {x}" for x in _DSP.sistema(e)]   # 4/12/2026: date sparse → «date», data/fino = prima e ultima
        # 22/12/2026 (Stefano 11:22: «verificare i link, le info»): le decisioni del controllo dei link dei biglietti
        # (scripts/verifica_link.py): link rotti o che non portano alla data tolti, data corretta con quella di chi vende,
        # fonti smentite troppe volte fuori dalla guida finché non sono sistemate
        _fatto = _VL.applica(e, _CK, _VERIFICA)
        if _fatto == "quarantena": quarantena += 1; continue
        _tk = _CTK.applica(e, sigla=_CK) if "ticketone.it" in (e.get("biglietti") or "") else ""   # 27/12/2026: elenco pubblico di TicketOne
        if _tk == "annullato": avvisi.append(f"{rif}: annullato su TicketOne, tolto"); continue
        if _tk: avvisi.append(f"{rif}: {_tk}")
        if _fatto: avvisi.append(f"{rif}: {_fatto}")
        if e["fino"] < oggi: passati += 1; continue
        # 5/12/2026: le «Serata Privata» del Bravo Caffè (e simili) non sono aperte al pubblico: fuori dalla guida
        if re.match(r"^\s*(serata|evento|festa|cena)\s+privat[ao]\s*$", e.get("artista") or "", re.I): privati += 1; continue
        # 27/12/2026: il lettore ha preso il nome del teatro o il suo motto al posto del titolo («Teatro Dal Verme» al Teatro Dal Verme:
        # erano le prove per le scuole; «Dal 1854 nel cuore di Firenze»: era Antonio Albanese, già in guida)
        if titolo_finto(e): avvisi.append(f"{rif}: il titolo è il nome del teatro, tolto"); privati += 1; continue
        # 8/12/2026 21:23 (controllo di tutte le schede: «I mercatini di Curiosando a Castell'Arquato» fra gli Spettacoli):
        # un mercatino o una sagra non sono spettacoli
        if re.match(r"^\s*(?:i |il |la |le )?(?:mercatin[oi]|sagra|fiera)\b", e.get("artista") or "", re.I): privati += 1; continue
        if not re.match(r"^\d{1,2}[:.]\d{2}", e.get("ora") or ""): e["ora"] = "n.d."
        c = e.get("citta") or "Bologna"
        c = ALIAS.get(c.lower(), c)
        # 10/12/2026: TicketOne scrive i comuni bilingui «Bozen/bolzano», «Sterzing/vipiteno»: vale la parte che si riconosce
        if "/" in c and c not in COMUNE:
            for _p in c.split("/"):
                _p = ALIAS.get(_p.strip().lower(), _p.strip())
                _m = [x for x in COMUNE if norm(x) == norm(_p)]
                if _m: c = _m[0]; break
        # 10/12/2026: luoghi col comune giusto o fuori provincia (dati/comune_dei_luoghi.json)
        _lu = (e.get("luogo") or "").strip()
        if _lu in _CDL.get("fuori", ()): avvisi.append(f"{rif}: luogo fuori provincia ({_lu}), tolto"); continue
        c = _CDL.get("comune", {}).get(_lu, c)
        if c not in COMUNE:
            m = [x for x in COMUNE if norm(x) == norm(c)] or [x for x in [comune_dal_luogo(_lu, COMUNE)] if x]   # 16/12/2026
            if m: c = m[0]
            else: errori.append(f"{rif}: comune sconosciuto '{c}' (fuori dal perimetro: {', '.join(COMUNE)})" if ZONE is ZONE_MI else f"{rif}: comune sconosciuto '{c}' (deve essere uno dei 55 della Città metropolitana)")
        e["citta"] = c
        if e.get("genere") not in GENERI: errori.append(f"{rif}: genere '{e.get('genere')}' non ammesso {sorted(GENERI)}")
        if not e.get("luogo"): errori.append(f"{rif}: manca il luogo")
        for _k in ("luogo", "artista", "descrizione", "chi"):   # 12/12/2026: «Teatro&amp;#x20;Pirandello» (Balarm, Mentelocale)
            if e.get(_k): e[_k] = _LSe.senza_entita(e[_k])
        if e.get("artista"): e["artista"] = numeri_romani(e["artista"])   # 16/12/2026
        if e.get("luogo"): e["luogo"] = _LSe.senza_maiuscolo(e["luogo"])   # 12/12/2026: «TEATRO ZANCANARO» → «Teatro Zancanaro»
        e["luogo"] = STESSO_LUOGO.get((e.get("luogo") or "").strip(), (e.get("luogo") or "").strip())
        luogo_unico(e)
        e["artista"] = _LSe.senza_rassegna(e.get("artista") or "")
        e["disp"] = (e.get("disp") or "da verificare").lower()
        if e["disp"] not in DISP: avvisi.append(f"{rif}: disponibilità '{e['disp']}' → da verificare"); e["disp"] = "da verificare"
        for k in ("fonte", "biglietti", "sito_luogo"):
            v = pulisci_url(e.get(k))
            if e.get(k) and not v: avvisi.append(f"{rif}: link {k} scartato (non https)")
            e[k] = re.sub(r"[&?]?utm_content=claude", "", v)
        # link biglietti che non portano alla data (controllo dell'11/11/2026): pagine di elenco o di altri affiliati
        if re.search(r"developer\.songkick\.com|songkick\.com/metro-areas|dice\.fm/venue/|awin1\.com/|/calendario/?$", e.get("biglietti", "")):
            avvisi.append(f"{rif}: link biglietti di elenco tolto ({e['biglietti'][:60]})"); e["biglietti"] = ""
        # 11/12/2026: solo link di chi vende davvero (regole_auto.tipo_link_biglietti, verifica di Stefano 19:48)
        _tl = _RA.tipo_link_biglietti(e.get("biglietti", ""))
        if _tl == "no":
            avvisi.append(f"{rif}: link biglietti che non vende tolto ({e['biglietti'][:60]})"); e["biglietti"] = ""
        elif _tl == "generico": e["biglietti_tipo"] = "Biglietteria"
        if e.get("fonte", "").startswith("https://developer.songkick.com/"): e["fonte"] = e["fonte"].replace("https://developer.songkick.com/", "https://www.songkick.com/")
        # pagina artista/serie di TicketOne (più date): si apre sul mese giusto
        if re.match(r"https://www\.ticketone\.it/(artist|eventseries)/[^#]+$", e.get("biglietti", "")) and re.match(r"\d{4}-\d{2}", e.get("data", "")):
            e["biglietti"] += "#calendar-start=" + e["data"][:7]
        if e.get("biglietti_tipo") not in BIG: e["biglietti_tipo"] = "Info" if e.get("biglietti") else ""
        if not e.get("biglietti"): e["biglietti_tipo"] = ""
        e["descrizione"] = _TX.chiudi(e.get("descrizione"))   # 8/12/2026: mai a metà frase, niente dati grezzi (scripts/testi.py)
        try:   # 9/12/2026: il testo di un altro teatro (Ale e Franz a Cagliari, Mantova, Trento col Teatro Cavour di Imperia)
            import locali_sito as _LS
            if e.get("descrizione") and _LS.testo_di_altro_posto(e["descrizione"], _CK):
                avvisi.append(f"{rif}: descrizione di un altro posto tolta"); e["descrizione"] = ""
        except ImportError:
            pass
        if not e.get("descrizione"): avvisi.append(f"{rif}: senza descrizione")
        e["chi"] = _P.chi(e)   # protagonisti (17/11/2026): scritti a mano o ricavati dalla descrizione
        for k in CAMPI: e.setdefault(k, "")
        if errori: continue   # 16/12/2026: scartata al giro dopo (sopra)
        puliti.append({k: e[k] for k in CAMPI if k not in ("chi", "date", "sezione", "luogo_anche") or e[k]})   # «date» (4/12/2026): solo se c'è   # «chi» (protagonisti, 17/11/2026): solo se c'è
    if errori: scarti += errori; errori.clear(); n_scartate += 1
    if troppe_scartate(n_scartate, len(ev)): errori = scarti
    # 27/12/2026: «Teatro la Fenice» e «Teatro La Fenice», «Teatro "Alice Zeppilli"» e «Teatro Alice Zeppilli»: stesso comune e
    # stesse lettere → la grafia più usata
    _gr = collections.defaultdict(collections.Counter)
    for e in puliti: _gr[(e["citta"], norm(e["luogo"]))][e["luogo"]] += 1
    for e in puliti:
        c = _gr[(e["citta"], norm(e["luogo"]))]
        if len(c) > 1: e["luogo"] = max(c, key=lambda l: (c[l], l == e["luogo"], l))
    # doppioni: stesso inizio + stesso titolo + stesso luogo
    visti, unici, doppi = {}, [], 0
    stessi = {}   # (data, luogo) → schede già tenute, per i titoli scritti in modo diverso
    for e in puliti:
        k = (e["data"], norm(e["artista"]), norm(e["luogo"]))
        if k not in visti:
            for t in stessi.get((e["data"], norm(e["luogo"])), []):
                if stesso_titolo(t["artista"], e["artista"]) and (t["ora"] == e["ora"] or "n.d." in (t["ora"], e["ora"])) or stesso_spettacolo(t, e):
                    k = (t["data"], norm(t["artista"]), norm(t["luogo"])); break
        if k in visti:
            t = visti[k]
            if re.search(AFFILIATI, e.get("biglietti", "")) and not re.search(AFFILIATI, t.get("biglietti", "")):
                t["biglietti"], t["biglietti_tipo"] = e["biglietti"], e["biglietti_tipo"]
            if t.get("ora") == "n.d." and e.get("ora") not in ("", "n.d."): t["ora"] = e["ora"]
            doppi += 1
            t = visti[k]
            if not stesso_titolo(t["artista"], e["artista"]):   # 27/12/2026: titolo e protagonista erano due schede
                t["artista"] = titolo_unito(t, e)
                if len(e.get("descrizione") or "") > len(t.get("descrizione") or ""): t["descrizione"] = e["descrizione"]
            for f in CAMPI:
                if not t.get(f) and e.get(f): t[f] = e[f]
            continue
        visti[k] = e; unici.append(e); stessi.setdefault((e["data"], norm(e["luogo"])), []).append(e)
    # id unici
    usati, mx = set(), 0
    for e in unici:
        m = re.match(r"^e(\d+)$", e["id"] or "")
        if m: mx = max(mx, int(m.group(1)))
    for e in unici:
        if not e["id"] or e["id"] in usati:
            mx += 1; e["id"] = f"e{mx:03d}"
        usati.add(e["id"])
    unici.sort(key=lambda e: (e["data"], e["ora"], norm(e["artista"])))
    print(f"Eventi validi: {len(unici)} · tolti perché finiti: {passati} · privati: {privati} · doppioni uniti: {doppi}"
          + (f" · di fonti in quarantena: {quarantena}" if quarantena else ""))
    pz = collections.Counter(COMUNE.get(e["citta"], "?") for e in unici)
    _dc = [e for e in unici if _DSP.da_controllare(e)]   # 4/12/2026: Fever/Candlelight lunghi senza «date» (date sparse?)
    print(f"Eventi Fever/Candlelight lunghi senza elenco di date: {len(_dc)}" + (" — DA CONTROLLARE prima del «pubblica»: se le serate non sono tutti i giorni, scrivi «date» (PROCEDURA)" if _dc else ""))
    for e in _dc[:30]: print(f"  date da controllare: {e.get('id', 'nuovo')} {e.get('data')} → {e.get('fino')} {e.get('artista')} | {e.get('luogo')}")
    import descrizioni_gemelle as _GM   # 8/12/2026: stesso spettacolo, descrizione buona in un'altra città → si copia
    print(f"Descrizioni copiate dallo stesso spettacolo in altre città: {_GM.applica(unici)}")
    try:   # 9/12/2026: anche una descrizione copiata da un'altra città non deve parlare di un teatro di un altro comune
        import locali_sito as _LS
        for e in unici:
            if e.get("descrizione") and _LS.testo_di_altro_posto(e["descrizione"], _CK):
                e["descrizione"] = ""
    except ImportError:
        pass
    import descrizioni as _DS   # 29/11/2026: le schede con descrizione generica si vedono a ogni giro
    _gen = _DS.generiche(unici)
    print(f"Descrizioni generiche: {len(_gen)} su {len(unici)}" + (" — DA SCRIVERE prima del «pubblica» (python3 scripts/descrizioni.py)" if _gen else ""))
    for e in _gen[:30]: print(f"  generica: {e.get('id', 'nuovo')} {e.get('data')} {e.get('artista')} | {e.get('luogo')}")
    if len(_gen) > 30: print(f"  …altre {len(_gen)-30}")
    import schede_vuote as _SV   # 5/12/2026: tutte le sezioni e tutte le città, film compresi
    _c = _SV.conta()
    print(f"Schede senza descrizione (tutte le sezioni): {_SV.totale(_c)}" + (" — DA COMPLETARE prima del «pubblica» (python3 scripts/schede_vuote.py)" if _SV.totale(_c) else ""))
    print("Per zona: " + ", ".join(f"{z} {pz[z]}" for z in ZONE if pz[z]))
    print(f"Comuni con eventi: {len(set(e['citta'] for e in unici))}/{len(COMUNE)}")
    for x in avvisi[:40]: print("  avviso:", x)
    if len(avvisi) > 40: print(f"  …altri {len(avvisi)-40} avvisi")
    if errori:
        print(f"\n{len(errori)} ERRORI – niente è stato scritto:")
        for x in errori: print("  errore:", x)
        sys.exit(1)
    for x in scarti: print("  scartata:", x)
    if scarti: print(f"Eventi scartati: {n_scartate} (gli altri si scrivono)")
    # 9/12/2026 (Stefano 19:06: nessun numero minimo): il minimo protegge solo da una fonte rotta, cioè da un crollo rispetto
    # a quello che c'era (Bologna da 400 a 12). Una provincia nuova con pochi spettacoli veri (Siena: 4) si scrive.
    try:
        _prima = len(re.findall(r'"id":"e\d+"', open(out, encoding="utf-8").read())) if os.path.exists(out) else 0
    except Exception:
        _prima = 0
    if len(unici) < MINIMO and _prima >= MINIMO and not unici_ok_nuova_provincia(len(unici), _prima):
        print(f"\nERRORE: meno di {MINIMO} eventi (prima {_prima}), probabilmente l'elenco è incompleto – niente è stato scritto."); sys.exit(1)
    if not unici and aperte_prima(out, "fino"):   # 16/12/2026: solo se c'erano eventi ancora da venire
        print("\nERRORE: nessun evento (prima ce n'erano): fonte probabilmente rotta – niente è stato scritto."); sys.exit(1)
    blob = json.dumps({"aggiornato": oggi, "eventi": unici}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(out, "w", encoding="utf-8").write("window.EVENTI_DATA=" + blob + ";\n")
    json.dump(unici, open("eventi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Scritto {out} ({len(blob)//1024} KB) ed eventi.json")

if __name__ == "__main__":
    main()
