"""Una pagina per ogni spettacolo di Events, con i dati strutturati «Event» per Google (18/11/2026, prototipo).

Google mostra gli eventi nei suoi risultati «Eventi» solo se ogni evento ha una pagina sua («a unique URL, a leaf
page») con nome, data d'inizio e luogo con indirizzo. La guida è una pagina sola: queste pagine la affiancano, non la
sostituiscono, e portano alla guida.

Uso: python3 scripts/pagine_eventi.py [--prova DIR]   (--prova scrive in un'altra cartella, per le anteprime)
Legge eventi.js delle città accese (dati/citta_attive.json; fino al 3/12/2026 CITTA_ATTIVE nella guida di prima) e dati/indirizzi_luoghi.json (OpenStreetMap).
Scrive evento/<città>-<id>-<nome>/index.html e evento/elenco.json (l'elenco che usa la mappa del sito).
Riscrive una pagina solo se cambia; toglie le pagine degli eventi finiti da più di 3 giorni o spariti dai dati.
Regole: mai dati Google; i link partner si dichiarano (REGOLE 8 ter); testi presi dai dati della guida, nient'altro.
"""
import datetime
import html
import json
import os
import re
import shutil
import sys
import unicodedata
import urllib.parse
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITO = "https://achevents.com"
ROMA = ZoneInfo("Europe/Rome")
CARTELLE = {k: c for k, (n, c) in _CC.TUTTE.items()}   # 28/11/2026: tutte le città (le pagine si fanno solo per quelle accese)
NOMI = {k: n for k, (n, c) in _CC.TUTTE.items()}
# stesse affiliazioni della guida (index.html, AFF): 0 = programma non approvato, link invariato
AWIN, MID = "3146807", {"ticketone.it": 9567, "tiqets.com": 12427}
MARGINE_GIORNI = 3
e = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731


def slug(s, n=60):
    s = unicodedata.normalize("NFD", str(s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].strip("-") or "evento"


def leggi_js(p):
    t = open(p, encoding="utf-8").read()
    return json.loads(t[t.index("{"):t.rindex("}") + 1])


def citta_attive():
    return _CC.attive(RADICE)   # 3/12/2026: dati/citta_attive.json


def aff(u):
    try:
        h = urllib.parse.urlparse(u).hostname or ""
    except ValueError:
        return u, False
    h = h[4:] if h.startswith("www.") else h
    for d, mid in MID.items():
        if mid and (h == d or h.endswith("." + d)):
            return f"https://www.awin1.com/cread.php?awinmid={mid}&awinaffid={AWIN}&ued={urllib.parse.quote(u, safe='')}", True
    return u, False


ORA = re.compile(r"^\s*(\d{1,2})[:.](\d{2})\s*$")


def inizio(ev):
    """ISO-8601 con fuso orario se c'è un solo orario certo; solo la data se gli orari sono più d'uno o mancano
    (Google: «Don't indicate the time if you don't know the time»)."""
    m = ORA.match(ev.get("ora") or "")
    if not m:
        return ev["data"]
    d = datetime.datetime.fromisoformat(f"{ev['data']}T{int(m[1]):02d}:{m[2]}:00").replace(tzinfo=ROMA)
    return d.isoformat()


def prezzo(ev):
    m = re.search(r"da\s+(\d+(?:[.,]\d+)?)\s*€", ev.get("disp_nota") or "")
    return float(m[1].replace(",", ".")) if m else None


def data_it(s):
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    giorni = "lunedì martedì mercoledì giovedì venerdì sabato domenica".split()
    d = datetime.date.fromisoformat(s)
    return f"{giorni[d.weekday()]} {d.day} {mesi[d.month - 1]} {d.year}"


CSS = (   # 3/12/2026: aspetto della guida nuova (colori, sigillo, schede); Stefano: «più moderna, icone di mappa, più carina»
       ":root{--bg:#f6efe4;--paper:#fffdf9;--ink:#231d18;--mute:#6b6156;--line:#e8ddcc;--acc:#3d5f7d;--acc-ink:#2f4d68;--serif:'Iowan Old Style',Palatino,Georgia,serif}"
       "*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,'Segoe UI',sans-serif}"
       ".w{max-width:760px;margin:0 auto;padding:0 16px}a{color:var(--acc-ink)}"
       "header.top{position:sticky;top:0;z-index:5;background:rgba(246,239,228,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:10px 0;margin-bottom:14px}"
       "header.top .w{display:flex;align-items:center;gap:10px}"
       ".marchio{display:inline-flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink);font:700 19px var(--serif)}.marchio i{color:var(--acc)}.marchio .sig{width:34px;height:34px}"
       ".guide{margin-left:auto;display:flex;gap:8px}.tondo{display:flex;flex-direction:column;align-items:center;font-size:9.5px;font-weight:700;color:var(--mute);text-decoration:none}"
       ".tondo svg{width:30px;height:30px;display:block}"
       ".briciole{font-size:13px;color:var(--mute);margin:4px 0 10px}.briciole a{color:var(--mute)}"
       ".cop{border-radius:22px;padding:22px 20px 20px;color:#fff;background:linear-gradient(150deg,var(--c),color-mix(in srgb,var(--c) 55%,#111));box-shadow:0 10px 30px rgba(40,30,20,.18)}"
       ".gen{display:inline-block;font-size:12.5px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;background:rgba(255,255,255,.2);padding:4px 10px;border-radius:999px}"
       ".cop h1{font:700 clamp(28px,7vw,40px)/1.12 var(--serif);margin:12px 0 8px}.chi,.rass{margin:0;font-size:15.5px;opacity:.92}"
       ".info{background:var(--paper);border:1px solid var(--line);border-radius:20px;margin-top:14px;overflow:hidden}"
       ".data{display:flex;gap:14px;align-items:center;padding:16px}"
       ".cal{flex:none;width:70px;border-radius:14px;background:var(--acc);color:#fff;display:flex;flex-direction:column;align-items:center;padding:6px 0}"
       ".cal span{font-size:11.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;opacity:.9}.cal b{font:700 32px/1 var(--serif)}"
       ".dd p{margin:0}.dd .q{font-weight:800;font-size:17px}.ore{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px!important}"
       ".ore span{font-weight:800;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:3px 10px}.dd .n{color:var(--mute);font-size:14px}"
       ".luogo{border-top:1px solid var(--line)}.lt{display:flex;gap:10px;align-items:flex-start;padding:14px 16px}.pin{color:var(--acc);margin-top:2px}"
       ".lt b{display:block;font-size:17px}.lt span{color:var(--mute);font-size:14.5px}"
       ".mappa{height:190px;background:#e9e2d6}.lbtn{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px;margin:0}"
       ".lbtn a{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-weight:700;font-size:14.5px;color:var(--acc-ink);background:#e4ecf3;border-radius:999px;padding:8px 13px}"
       ".azioni{margin-top:14px}.azioni p{margin:0 0 6px;display:flex;flex-wrap:wrap;gap:8px}"
       ".btn{display:inline-flex;align-items:center;gap:8px;background:var(--acc);color:#fff;text-decoration:none;border:0;border-radius:14px;padding:12px 18px;font:700 16px system-ui,sans-serif;cursor:pointer}"
       ".btn.sec{background:var(--paper);color:var(--acc-ink);border:1px solid var(--line)}.nota{font-size:13px;color:var(--mute)}"
       ".descr{font:17px/1.6 var(--serif);margin-top:8px}"
       "h2{font:700 21px var(--serif);margin:26px 0 10px}"
       ".vicini p{display:flex;flex-wrap:wrap;gap:8px}.vicini a{text-decoration:none;font-weight:700;font-size:14.5px;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:999px;padding:8px 13px}"
       ".vicini small{color:#fff;font-size:10.5px;border-radius:999px;padding:1px 6px;margin-left:5px}.vicini .pl small{background:#2f7a5c}.vicini .di small{background:#8a6d1f}"
       "ul.altri{list-style:none;padding:0;margin:0;display:grid;gap:8px}ul.altri a{display:flex;gap:12px;align-items:center;text-decoration:none;color:var(--ink);background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:8px}"
       ".mini{flex:none;width:52px;height:52px;border-radius:12px;background:var(--c);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:11px;font-weight:800;text-transform:uppercase}"
       ".mini b{font:700 20px/1 var(--serif)}.tt b{display:block;font-size:15.5px}.tt small{color:var(--mute)}"
       "footer{border-top:1px solid var(--line);margin-top:34px;padding:16px 0 30px;font-size:13.5px;color:var(--mute)}footer a{color:var(--mute)}"
       "@media(min-width:700px){.w{padding:0 24px}.cop{padding:30px 28px 26px}.data{padding:18px 22px}.lt,.lbtn{padding-left:22px;padding-right:22px}.mappa{height:240px}}"
       # 2/1/2027 (Stefano, restyling «A1»): lo stesso vestito della guida: bianco, Space Grotesk e Inter, niente ombre. Solo questo foglio, le pagine non cambiano
       "@font-face{font-family:Titoli;font-weight:700;font-display:swap;src:url(/font/space-grotesk-700.woff2) format('woff2')}"
       "@font-face{font-family:Testo;font-weight:400 500;font-display:swap;src:url(/font/inter-400.woff2) format('woff2')}"
       "@font-face{font-family:Testo;font-weight:600 900;font-display:swap;src:url(/font/inter-600.woff2) format('woff2')}"
       ":root{--bg:#fff;--paper:#fff;--ink:#15202b;--mute:#566370;--line:#e2e7ec;--acc:#2d5f8a;--acc-ink:#1f4767;--serif:Titoli,'Avenir Next',sans-serif}"
       "body{font-family:Testo,system-ui,-apple-system,'Segoe UI',sans-serif;-webkit-font-smoothing:antialiased}.btn{font:600 16px Testo,system-ui,sans-serif}"
       "header.top{background:#fff;backdrop-filter:none}.marchio,.cop h1,h2{letter-spacing:-.02em}.tondo{font-weight:400}"
       ".cop{background:var(--c);box-shadow:none}.gen{text-transform:none;letter-spacing:0;font-weight:600}.cal span,.mini{text-transform:none;letter-spacing:0;font-weight:600}"
       ".dd .q,.ore span,.lbtn a,.vicini a{font-weight:600}.ore span{background:#eaf1f7;border-color:transparent}.mappa{background:#dfeaf2}.lbtn a{background:#eaf1f7}"
       ".descr{font-family:Testo,system-ui,sans-serif}.btn.sec{border-color:#c5ced7}")


COLORI = {"Teatro": "#3f7a4c", "Rock": "#4f5fb0", "Jazz": "#2a7f7a", "Pop e altra musica": "#7d4f9a", "Classica": "#8a7356",
          "Serate e club": "#a8466e", "Danza": "#b0602a", "Comicità": "#c8602a"}   # i colori dei generi della guida
_SV = 'viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
ICONE = {"pin": f'<svg {_SV}><path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.6"/></svg>',
         "mappa": f'<svg {_SV}><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/></svg>',
         "strada": f'<svg {_SV}><path d="M12 2 2 12l10 10 10-10L12 2z"/><path d="M9 13v-2a2 2 0 0 1 2-2h4"/><path d="m13 7 2 2-2 2"/></svg>',
         "guida": f'<svg {_SV}><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18M8 2v4M16 2v4"/></svg>',
         "biglietti": f'<svg {_SV}><path d="M3 8a2 2 0 0 0 2-2h14a2 2 0 0 0 2 2v2a2 2 0 0 0 0 4v2a2 2 0 0 0-2 2H5a2 2 0 0 0-2-2v-2a2 2 0 0 0 0-4z"/><path d="M14 6v12" stroke-dasharray="2 2"/></svg>',
         "agenda": f'<svg {_SV}><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4M12 14v4M10 16h4"/></svg>',
         "invia": f'<svg {_SV}><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M12 3v12M7 8l5-5 5 5"/></svg>'}
def _dal_modello():
    """sigillo di Events e tondini delle altre guide, presi dal modello della guida nuova (scorri/index.html)"""
    try:
        m = open(os.path.join(RADICE, "scorri", "index.html"), encoding="utf-8").read()
        nav = re.search(r'<nav class="guide".*?</nav>', m, re.S).group(0)
        sig = re.search(r'<svg class="sig".*?</svg>', m, re.S).group(0)
        return sig, nav
    except (OSError, AttributeError):
        return "", ""


SIGILLO, _NAV = _dal_modello()


def tondini(comune):
    """i tondini di Places e Dinners portano alla pagina del comune, se esiste"""
    v = VICINE.get(comune) or {}
    n = _NAV
    if v.get("p"):
        n = n.replace('data-g="p" href="https://achplaces.com/"', f'data-g="p" href="{v["p"]}"')
    if v.get("d"):
        n = n.replace('data-g="d" href="https://achdinners.com/"', f'data-g="d" href="{v["d"]}"')
    return n


try:   # 3/12/2026: pagine vere di Places e Dinners per comune (scripts/guide_vicine.py)
    VICINE = json.load(open(os.path.join(RADICE, "scorri", "guide_vicine.json"), encoding="utf-8")).get("comuni") or {}
except (OSError, ValueError):
    VICINE = {}


def via_civico(ind):
    """27/11/2026: «Via Cartoleria 42»; per i luoghi che non hanno numero civico (Largo Gustav Mahler dell'Auditorium di
    Milano) solo la via, senza lo spazio vuoto prima della virgola."""
    return " ".join(x for x in (ind.get("via", "").strip(), str(ind.get("civico") or "").strip()) if x)


def pagina(k, ev, ind, altri, url):
    # 4/12/2026: evento con poche date sparse (campo «date», scripts/date_sparse.py): la pagina mostra la prossima data con la
    # sua ora e sotto le altre date, non un periodo «dal… al…» che faceva credere a una replica ogni giorno
    if isinstance(ev.get("date"), dict) and ev["date"]:
        gg = sorted(ev["date"]); pross = [g for g in gg if g >= datetime.date.today().isoformat()] or gg[-1:]
        ev = dict(ev, data=pross[0], fino=pross[0], ora=ev["date"][pross[0]] or ev.get("ora", ""), _altre=pross[1:])
    citta = ev.get("citta") or NOMI[k]
    titolo = f"{ev['artista']} a {citta}, {data_it(ev['data'])}"
    if len(titolo) > 62:
        titolo = f"{ev['artista']} a {citta}"
    descr = (ev.get("descrizione") or f"{ev['artista']} al {ev.get('luogo', '')}, {citta}.").strip()
    descr = descr if len(descr) <= 160 else descr[:157].rsplit(" ", 1)[0] + "…"
    guida = f"{SITO}/{CARTELLE[k] + '/' if CARTELLE[k] else ''}?cerca={urllib.parse.quote(ev['artista'][:60])}"
    quando = data_it(ev["data"]) + (f" – {data_it(ev['fino'])}" if ev.get("fino") and ev["fino"] != ev["data"] else "")
    indirizzo = f"{via_civico(ind)}, {ind.get('cap', '')} {ind['comune']}".replace("  ", " ") if ind else ""
    # 24/11/2026: a Bologna il nome della città non è un link (porterebbe alla stessa pagina di «Ach's Events Guide», WebAbility 3.2.4)
    citta_bric = '<a href="/%s/">%s</a>' % (CARTELLE[k], e(NOMI[k])) if CARTELLE[k] else e(NOMI[k])
    # 3/12/2026 07:31 (Stefano: «questa scheda va resa più moderna, metti le icone di mappa, rendila più carina»): la pagina
    # ha l'aspetto della guida nuova: copertina nel colore del genere, calendarietto con giorno e ore, riquadro del luogo con la
    # mappa (Leaflet della guida, tessere OpenStreetMap) e i bottoni Mappa e Indicazioni, azioni con le icone, «Anche in questo
    # luogo» a schede, «Nei dintorni» su Places e Dinners (solo pagine che esistono, scorri/guide_vicine.json).
    d0 = datetime.date.fromisoformat(ev["data"])
    gsett = "lun mar mer gio ven sab dom".split()[d0.weekday()]
    mese = "gen feb mar apr mag giu lug ago set ott nov dic".split()[d0.month - 1]
    ore = re.findall(r"\b([01]?\d|2[0-3])[:.]([0-5]\d)\b", ev.get("ora") or "")
    colore = COLORI.get(ev.get("genere") or "", "#3d5f7d")
    chi = ev.get("chi") or ""
    corpo = [f'<p class="briciole"><a href="/">Ach\'s Events</a> › {citta_bric} › {e(ev.get("genere") or "Spettacoli")}</p>',
             f'<section class="cop" style="--c:{colore}"><span class="gen">{e(ev.get("genere") or "Spettacoli")}'
             + (f' · {e(ev["tipo"])}' if ev.get("tipo") and ev.get("tipo") != ev.get("genere") else "") + "</span>"
             + f"<h1>{e(ev['artista'])}</h1>" + (f'<p class="chi">Con {e(chi)}</p>' if chi else "")
             + (f'<p class="rass">{e(ev["rassegna"])}</p>' if ev.get("rassegna") else "") + "</section>",
             '<section class="info">'
             f'<div class="data"><div class="cal"><span>{gsett}</span><b>{d0.day}</b><span>{mese}</span></div><div class="dd">'
             f'<p class="q">{e(data_it(ev["data"]))}</p>'
             + ('<p class="ore">' + "".join(f"<span>{int(h)}:{m}</span>" for h, m in ore[:5]) + "</p>" if ore else '<p class="n">orario da confermare</p>')
             + (f'<p class="n">repliche fino a {e(data_it(ev["fino"]))}</p>' if ev.get("fino") and ev["fino"] != ev["data"] else "")
             + (f'<p class="n">altre date: {e(", ".join(data_it(g) for g in ev["_altre"]))}</p>' if ev.get("_altre") else "")
             + "</div></div>"
             f'<div class="luogo"><div class="lt"><span class="pin" aria-hidden="true">{ICONE["pin"]}</span><div><b>{e(ev.get("luogo"))}</b>'
             f'<span>{e(indirizzo or citta)}</span></div></div>']
    if ind and ind.get("lat"):
        la, lo = ind["lat"], ind["lon"]
        corpo.append(f'<div id="mappa" class="mappa" data-lat="{la}" data-lon="{lo}" role="img" aria-label="Mappa: {e(ev.get("luogo"))}"></div>'
                     '<p class="lbtn">'
                     f'<a href="https://www.openstreetmap.org/?mlat={la}&amp;mlon={lo}#map=17/{la}/{lo}" rel="noopener" target="_blank">{ICONE["mappa"]}Mappa</a>'
                     f'<a href="https://www.openstreetmap.org/directions?to={la}%2C{lo}" rel="noopener" target="_blank">{ICONE["strada"]}Indicazioni</a>'
                     f'<a href="{e(guida)}">{ICONE["guida"]}Nella guida</a></p>')
    else:
        corpo.append(f'<p class="lbtn"><a href="{e(guida)}">{ICONE["guida"]}Nella guida</a></p>')
    corpo.append("</div></section>")
    # azioni: biglietti, agenda, condividi
    bt, partner = (aff(ev["biglietti"]) if ev.get("biglietti") else ("", False))
    az = []
    if bt and ev.get("disp") != "esaurito":
        dom = (urllib.parse.urlparse(ev["biglietti"]).hostname or "").replace("www.", "")
        az.append(f'<a class="btn" href="{e(bt)}" rel="{"sponsored noopener" if partner else "noopener"}" target="_blank">{ICONE["biglietti"]}{"Biglietteria" if ev.get("biglietti_tipo") == "Biglietteria" else "Biglietti"}</a>')   # 11/12/2026
        nota = f'{"Biglietteria" if ev.get("biglietti_tipo") == "Biglietteria" else "Biglietti"} su {e(dom)}' + (" · partner: la guida riceve una piccola commissione, il prezzo per te non cambia" if partner else "") + (f" · {e(ev['disp_nota'])}" if ev.get("disp_nota") else "")
    else:
        nota = "<b>Esaurito.</b>" if ev.get("disp") == "esaurito" else ""
    az.append(f'<button type="button" class="btn sec" id="agenda">{ICONE["agenda"]}Agenda</button>'
              f'<button type="button" class="btn sec" id="invia">{ICONE["invia"]}Invia</button>')
    corpo.append('<section class="azioni"><p>' + "".join(az) + "</p>" + (f'<p class="nota">{nota}</p>' if nota else "") + "</section>")
    if ev.get("descrizione"):
        corpo.append(f'<section class="descr"><p>{e(ev["descrizione"])}</p></section>')
    gv = VICINE.get(ind["comune"] if ind else "") or VICINE.get(citta) or {}
    if gv:
        corpo.append('<section class="vicini"><h2>Nei dintorni</h2><p>'
                     + (f'<a class="pl" href="{e(gv["p"])}">🧭 Cosa vedere a {e(ind["comune"] if ind and VICINE.get(ind["comune"]) else citta)}<small>Places</small></a>' if gv.get("p") else "")
                     + (f'<a class="di" href="{e(gv["d"])}">🍽️ Dove mangiare a {e(ind["comune"] if ind and VICINE.get(ind["comune"]) else citta)}<small>Dinners</small></a>' if gv.get("d") else "")
                     + "</p></section>")
    if altri:
        # 2/12/2026 (Stefano: «correggi gli errori trovati»): la pagina resta uguale finché i dati non cambiano, quindi
        # l'elenco mostrava anche spettacoli già passati («martedì 1 dicembre» letto il 2). Ora ogni voce porta la sua data
        # di fine (data-fino) e, se dura più giorni, «fino al…»; un piccolo script nasconde quelle già finite e ne mostra 8.
        def scheda(a, a_url):
            da = datetime.date.fromisoformat(a["data"])
            return (f'<li data-fino="{e(a.get("fino") or a["data"])}"><a href="/evento/{e(a_url)}/"><span class="mini" style="--c:{COLORI.get(a.get("genere") or "", "#3d5f7d")}">'
                    f'<b>{da.day}</b>{"gen feb mar apr mag giu lug ago set ott nov dic".split()[da.month - 1]}</span><span class="tt"><b>{e(a["artista"])}</b>'
                    f'<small>{e(data_it(a["data"]))}' + (f' – {e(data_it(a["fino"]))}' if a.get("fino") and a["fino"] != a["data"] else "") + "</small></span></a></li>")
        corpo.append("<h2 id=\"dopo\">Anche in questo luogo</h2><ul class=\"altri\" id=\"altri\">" + "".join(scheda(a, u) for a, u in altri[:16]) + "</ul>"
            + "<script>(function(){var d=new Date(),o=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2),n=0;"
              "document.querySelectorAll('#altri li').forEach(function(l){if(l.getAttribute('data-fino')<o||n>=8)l.hidden=true;else n++});"
              "if(!n){document.getElementById('dopo').hidden=true;document.getElementById('altri').hidden=true}})()</script>")
    # agenda (.ics) e invia: nella pagina, niente server
    hs = (f"{int(ore[0][0]):02d}{ore[0][1]}00" if ore else "")
    corpo.append("<script>(function(){var T=" + json.dumps(ev["artista"]) + ",LOC=" + json.dumps(f'{ev.get("luogo", "")}, {indirizzo or citta}')
                 + ",D=" + json.dumps(ev["data"].replace("-", "")) + ",H=" + json.dumps(hs) + ",U=location.href.split('#')[0];"
                 "document.getElementById('agenda').onclick=function(){var s=H?'DTSTART;TZID=Europe/Rome:'+D+'T'+H:'DTSTART;VALUE=DATE:'+D;"
                 "var t=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Ach Events//IT','BEGIN:VEVENT','UID:'+D+'-'+encodeURIComponent(T).slice(0,40)+'@achevents.com',s,'SUMMARY:'+T,'LOCATION:'+LOC,'URL:'+U,'END:VEVENT','END:VCALENDAR'].join('\\r\\n');"
                 "var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/calendar'}));a.download='evento.ics';document.body.appendChild(a);a.click();a.remove()};"
                 "var b=document.getElementById('invia');b.onclick=function(){if(navigator.share){navigator.share({title:T,url:U}).catch(function(){});return}"
                 "try{navigator.clipboard.writeText(U).then(function(){b.lastChild.textContent='Copiato'},function(){prompt('Copia il link',U)})}catch(e){prompt('Copia il link',U)}};"
                 "addEventListener('DOMContentLoaded',function(){var m=document.getElementById('mappa');if(m&&window.L){var L=window.L,p=[+m.dataset.lat,+m.dataset.lon],c=L.map(m,{zoomControl:false,scrollWheelZoom:false,dragging:!('ontouchstart' in window)}).setView(p,16);"
                 "L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(c);L.circleMarker(p,{radius:10,color:'#fff',weight:3,fillColor:"
                 + json.dumps(colore) + ",fillOpacity:1}).addTo(c)}})})()</script>")
    ld = None
    if ind:
        ld = {"@context": "https://schema.org", "@type": "Event", "name": ev["artista"], "startDate": inizio(ev),
              "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
              "location": {"@type": "Place", "name": ev.get("luogo"),
                           "address": {"@type": "PostalAddress", "streetAddress": via_civico(ind),
                                       "addressLocality": ind["comune"], "postalCode": ind.get("cap") or None, "addressCountry": "IT"}},
              "description": ev.get("descrizione") or None, "url": url}
        if ev.get("fino") and ev["fino"] != ev["data"]:
            ld["endDate"] = ev["fino"]
        if ev.get("chi"):
            ld["performer"] = {"@type": "PerformingGroup", "name": ev["chi"]}
        if ev.get("biglietti"):
            of = {"@type": "Offer", "url": ev["biglietti"],
                  "availability": "https://schema.org/SoldOut" if ev.get("disp") == "esaurito" else "https://schema.org/InStock"}
            p = prezzo(ev)
            if p is not None:
                of.update(price=p, priceCurrency="EUR")
            ld["offers"] = of
        ld = {a: b for a, b in ld.items() if b is not None}
        ld["location"]["address"] = {a: b for a, b in ld["location"]["address"].items() if b}
    piede = ('<footer><div class="w"><p>Le informazioni vengono dai programmi ufficiali dei luoghi e degli organizzatori: '
             'prima di andare conviene controllare sul sito del luogo.'
             + (" Indirizzo © <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap contributors</a>." if ind and str(ind.get("fonte", "")).startswith("OpenStreetMap") else "")
             + '</p><p><a href="/">Tutti gli eventi nella guida</a> · <a href="/chi-siamo/">Chi siamo</a> · <a href="/privacy/">Privacy</a></p></div></footer>')
    script_ld = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>' if ld else ""
    return ("<!doctype html><html lang=\"it\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{e(titolo)}</title><meta name=\"description\" content=\"{e(descr)}\"><link rel=\"canonical\" href=\"{e(url)}\">"
            f"<meta property=\"og:title\" content=\"{e(titolo)}\"><meta property=\"og:description\" content=\"{e(descr)}\">"
            f"<meta property=\"og:url\" content=\"{e(url)}\"><meta property=\"og:type\" content=\"website\"><meta property=\"og:site_name\" content=\"Ach's Events Guide\">"
            f"<meta property=\"og:image\" content=\"{SITO}/anteprima.png\"><meta name=\"theme-color\" content=\"#f6efe4\"><link rel=\"stylesheet\" href=\"/evento/pagine.css\">"
            + ('<link rel="stylesheet" href="/lib/mappa/leaflet.css"><script src="/lib/mappa/leaflet.js" defer></script>' if ind and ind.get("lat") else "") + f"{script_ld}"
            '<script data-goatcounter="https://eventibologna.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script></head>'
            f'<body><header class="top"><div class="w"><a class="marchio" href="/">{SIGILLO}<span>Ach\'s <i>Events</i></span></a>{tondini(ind["comune"] if ind else citta)}</div></header>'
            '<main class="w">' + "".join(corpo) + "</main>" + piede + "</body></html>\n")


def main():
    base = sys.argv[sys.argv.index("--prova") + 1] if "--prova" in sys.argv else RADICE
    oggi = datetime.datetime.now(ROMA).date()
    limite = (oggi - datetime.timedelta(days=MARGINE_GIORNI)).isoformat()
    ip = os.path.join(RADICE, "dati", "indirizzi_luoghi.json")
    indirizzi = json.load(open(ip, encoding="utf-8")) if os.path.exists(ip) else {}
    voci, scritte, con_dati = [], 0, 0
    for k in citta_attive():
        if k not in CARTELLE:
            continue
        p = os.path.join(RADICE, CARTELLE[k], "eventi.js")
        if not os.path.exists(p):
            continue
        evs = [x for x in leggi_js(p).get("eventi", []) if x.get("id") and x.get("artista") and re.match(r"\d{4}-\d\d-\d\d$", x.get("data") or "")
               and (x.get("fino") or x["data"]) >= limite]
        evs.sort(key=lambda x: (x["data"], x.get("ora") or ""))
        nomi = {id(x): f"{k}-{slug(x['id'], 12)}-{slug(x['artista'])}" for x in evs}
        per_luogo = {}
        for x in evs:
            per_luogo.setdefault(x.get("luogo"), []).append(x)
        for x in evs:
            nome = nomi[id(x)]
            url = f"{SITO}/evento/{nome}/"
            ind = indirizzi.get(f"{x.get('luogo')}|{x.get('citta') or ''}")
            # gli spettacoli che vengono DOPO questo, nello stesso luogo: l'elenco non cambia col passare dei giorni,
            # così una pagina si riscrive solo quando cambiano i dati (la storia del repository non cresce ogni notte)
            altri = [(a, nomi[id(a)]) for a in per_luogo.get(x.get("luogo"), []) if a is not x and (a["data"], a.get("ora") or "") > (x["data"], x.get("ora") or "")]
            testo = pagina(k, x, ind, altri, url)
            dest = os.path.join(base, "evento", nome, "index.html")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.exists(dest) or open(dest, encoding="utf-8").read() != testo:
                open(dest, "w", encoding="utf-8").write(testo)
                scritte += 1
            con_dati += bool(ind)
            voci.append({"nome": nome, "citta": k, "fino": x.get("fino") or x["data"], "dati_event": bool(ind)})
    validi = {v["nome"] for v in voci}
    tolte = 0
    cart = os.path.join(base, "evento")
    for d in (os.listdir(cart) if os.path.isdir(cart) else []):
        if os.path.isdir(os.path.join(cart, d)) and d not in validi and re.match(r"^[a-z]{2}-", d):
            shutil.rmtree(os.path.join(cart, d))
            tolte += 1
    css = os.path.join(cart, "pagine.css")
    if not os.path.exists(css) or open(css, encoding="utf-8").read() != CSS + "\n":
        open(css, "w", encoding="utf-8").write(CSS + "\n")
    elenco = json.dumps(sorted(voci, key=lambda v: v["nome"]), ensure_ascii=False, indent=0)
    ep = os.path.join(cart, "elenco.json")
    if not os.path.exists(ep) or open(ep, encoding="utf-8").read() != elenco:
        open(ep, "w", encoding="utf-8").write(elenco)
    print(f"pagine per evento: {len(voci)} ({con_dati} con indirizzo e dati «Event»), {scritte} riscritte, {tolte} tolte")


if __name__ == "__main__":
    main()
