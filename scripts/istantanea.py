#!/usr/bin/env python3
"""Istantanea della prima schermata (10/12/2026, Stefano: «Velocizza tutti i siti in particolare dinners places events»).

Le guide Scorri (Places, Dinners) mostrano le schede solo quando sono arrivati i dati (848 KB per Places, 1,2 MB per
Dinners): sul telefono con il 4G sono quasi 2 secondi di pagina vuota, col 3G quasi 4. Questo programma gira nella
pubblicazione, DOPO la costruzione del sito: apre la pagina nel browser come un telefono alla prima visita, copia ciò che
compare nella prima schermata (le prime schede, le categorie, i filtri) e lo scrive dentro la pagina stessa. Chi apre il
sito vede subito la prima schermata; appena arrivano i dati il programma della pagina la ridisegna uguale e viva.

Regole perché non sbagli mai:
  - la copia si mostra solo a chi apre la pagina senza parametri né #, e senza una zona ricordata dal telefono
    (--memoria: la chiave localStorage della guida): chi torna o arriva da un link vede direttamente la sua pagina;
  - la copia è «inerte» (attributo inert): non si tocca finché la pagina vera non la sostituisce (ogni contenitore copiato
    si riscrive per intero con innerHTML al primo disegno);
  - se qualcosa non va (pagina che non si apre, schede che non compaiono) la pagina resta com'era: nessun danno.

Uso:  python3 scripts/istantanea.py CARTELLA_DEL_SITO [--pagina index.html] [--parti vista,sezioni,filtri]
                                    [--attendi "#vista .voce"] [--voci 12] [--memoria ach-places-scorri-2]
                                    [--nascondi carica]   (il velo di caricamento da togliere)
Prova: scripts/prova_istantanea.py
"""
import functools
import http.server
import json
import re
import socketserver
import sys
import threading
from pathlib import Path

SEGNO = "<!--istantanea-->"


def opzione(argv, nome, base):
    return argv[argv.index(nome) + 1] if nome in argv else base


class _Muto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def servi(cartella):
    gestore = functools.partial(_Muto, directory=str(cartella))
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), gestore)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


JS_COPIA = """([parti, voci]) => {
  const out = {};
  for (const id of parti) {
    const el = document.getElementById(id);
    if (!el) continue;
    const c = el.cloneNode(true);
    if (id === "vista") {                       // solo le prime schede: il resto arriva coi dati
      const tutte = c.querySelectorAll(".voce");
      tutte.forEach((v, i) => { if (i >= voci) v.remove(); });
      c.querySelectorAll(".avviso, script, #carta").forEach(x => x.remove());
    }
    c.querySelectorAll("[id]").forEach(x => { if (x.id !== id) x.removeAttribute("id"); });   // niente id doppi
    c.querySelectorAll("input,textarea,select").forEach(x => x.setAttribute("tabindex", "-1"));
    c.querySelectorAll("img[loading=lazy]").forEach((x, i) => { if (i < 4) x.removeAttribute("loading"); });
    out[id] = c.innerHTML;
  }
  return out;
}"""


def copia(cartella, pagina="index.html", parti=("vista",), attendi="#vista .voce", minimo=6, voci=12, attesa_ms=60000):
    """Apre la pagina come un telefono alla prima visita e restituisce {id: html} della prima schermata, o None."""
    from playwright.sync_api import sync_playwright
    srv, porta = servi(cartella)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                                has_touch=True, locale="it-IT")
            # niente rete esterna (contatori, mappe, caratteri remoti): la copia dipende solo dal sito
            ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1)"), lambda r: r.abort())
            pg = ctx.new_page()
            pg.goto(f"http://127.0.0.1:{porta}/{pagina}", wait_until="domcontentloaded", timeout=attesa_ms)
            pg.wait_for_function(f"document.querySelectorAll({json.dumps(attendi)}).length >= {int(minimo)}",
                                 timeout=attesa_ms)
            pg.wait_for_timeout(400)
            out = pg.evaluate(JS_COPIA, [list(parti), int(voci)])
            b.close()
            return out or None
    except Exception as e:
        print(f"istantanea: la pagina non si è aperta o le schede non sono comparse ({type(e).__name__}): pagina invariata")
        return None
    finally:
        srv.shutdown()


def inserisci(html, copie, memoria="", nascondi=()):
    """Scrive nella pagina lo script che riempie i contenitori con la copia, subito dopo l'ultimo contenitore copiato.
    Si ferma se la pagina ha già un'istantanea o se un contenitore non c'è."""
    if not copie or SEGNO in html:
        return html
    fine = 0
    for id_ in list(copie) + [n for n in nascondi if n not in copie]:
        m = re.search(r'<(\w+)[^>]*\bid="' + re.escape(id_) + r'"[^>]*>', html)
        if not m:
            return html
        # la fine del contenitore: per «vista» la riga intera (è vuota o quasi nel modello)
        chiusa = html.find("</" + m.group(1) + ">", m.end())
        if chiusa < 0:
            return html
        prof, i = 1, m.end()
        apre = re.compile(r"<" + m.group(1) + r"\b|</" + m.group(1) + r">")
        while prof and (x := apre.search(html, i)):
            prof += -1 if x.group(0).startswith("</") else 1
            i = x.end()
        fine = max(fine, i)
    dati = json.dumps(copie, ensure_ascii=False).replace("</", "<\\/")
    script = (SEGNO + "<script>(function(){try{if(location.search||location.hash)return;"
              + (f"var m=localStorage.getItem({json.dumps(memoria)});if(m&&m!=='{{}}')return;" if memoria else "")
              + "}catch(e){}var C=" + dati + ";for(var k in C){var e=document.getElementById(k);"
              "if(!e||e.childElementCount>1)continue;e.innerHTML=C[k];"
              "for(var i=0;i<e.children.length;i++)e.children[i].setAttribute('inert','')}"
              # il velo «Carico i luoghi…» copre tutto: con la prima schermata già pronta non serve. Si nasconde con una
              # classe (il CSS delle guide gli dà display:flex, che vince su «hidden») e la classe si toglie appena la
              # pagina vera ridisegna la vista, così il velo torna a funzionare per i caricamenti successivi
              + ("var V=[];" + "".join(f"var h=document.getElementById({json.dumps(n)});if(h){{h.classList.add('ist-via');V.push(h)}}"
                                         for n in nascondi)
                 + "var s=document.createElement('style');s.textContent='.ist-via{display:none!important}';"
                   "document.head.appendChild(s);var o=document.getElementById(" + json.dumps(next(iter(copie))) + ");"
                   "if(o&&window.MutationObserver){var mo=new MutationObserver(function(){if(!o.querySelector('[inert]')){"
                   "V.forEach(function(h){h.classList.remove('ist-via')});mo.disconnect()}});"
                   "mo.observe(o,{childList:true})}" if nascondi else "")
              + "})()</script>")
    return html[:fine] + script + html[fine:]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cartella = Path(argv[1])
    pagina = opzione(argv, "--pagina", "index.html")
    parti = tuple(x for x in opzione(argv, "--parti", "vista").split(",") if x)
    attendi = opzione(argv, "--attendi", "#vista .voce")
    voci = int(opzione(argv, "--voci", "12"))
    memoria = opzione(argv, "--memoria", "")
    nascondi = tuple(x for x in opzione(argv, "--nascondi", "").split(",") if x)
    f = cartella / pagina
    html = f.read_text(encoding="utf-8")
    if SEGNO in html:
        print("istantanea: già presente")
        return 0
    copie = copia(cartella, pagina, parti, attendi, voci=voci)
    if not copie:
        return 0
    nuovo = inserisci(html, copie, memoria, nascondi)
    if nuovo == html:
        print("istantanea: contenitori non trovati nella pagina: invariata")
        return 0
    f.write_text(nuovo, encoding="utf-8")
    print(f"istantanea: {pagina} con la prima schermata ({', '.join(f'{k} {len(v)//1024} KB' for k, v in copie.items())})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
