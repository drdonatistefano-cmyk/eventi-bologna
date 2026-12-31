#!/usr/bin/env python3
"""La foto mandata dalla sede nella scheda dell'evento (31/12/2026, Stefano, foto di Rerum: «se la cosa non appesantisce il sito»).
- la foto non si scarica con la pagina, solo quando la scheda è davanti agli occhi; se manca, resta il disegno;
- ha il credito e il testo per chi non vede, non copre i tasti, è leggera (sotto 80 KB); le schede senza foto non cambiano;
- ogni foto scritta in dati/dalla_posta.json esiste.
Uso: python3 scripts/prova_foto_schede.py   FOTO=cartella per le immagini della prova   MOTORE=webkit"""
import functools, http.server, json, os, sys, threading
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTORE, FOTO = os.environ.get("MOTORE", "chromium"), os.environ.get("FOTO", "")
CARTA = "[...document.querySelectorAll('#flusso .carta')].find(c=>c._v&&c._v.titolo==='Prova con foto')"
FINTE = [{"id": "p1", "titolo": "Prova con foto", "sede": "Sede di prova", "foto": {"file": "foto-schede/%s", "credito": "Sede di prova", "testo": "La sede"}},
         {"id": "p2", "titolo": "Prova senza foto", "sede": "Altra sede"}]


def main():
    from playwright.sync_api import sync_playwright
    guai = []

    def bene(v, che):
        if not v: guai.append(che)
    posta = json.load(open(os.path.join(RADICE, "dati", "dalla_posta.json"), encoding="utf-8"))
    foto = [a["mostra"]["foto"] for a in posta["mostre"] if (a.get("mostra") or {}).get("foto")]
    for f in foto:
        p = os.path.join(RADICE, f["file"])
        bene(os.path.isfile(p) and os.path.getsize(p) < 80000, f"{f['file']}: manca o pesa più di 80 KB")
        bene(f.get("credito") and f.get("testo"), f"{f['file']}: senza credito o testo")
    if not foto: print("prova_foto_schede: nessuna foto da provare"); return 0

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RADICE))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{s.server_address[1]}/"
    with sync_playwright() as p:
        kw = {"channel": "chrome"} if MOTORE == "chromium" and os.path.exists("/usr/bin/google-chrome") else {}
        b = getattr(p, MOTORE).launch(**kw)
        for w, h in ((390, 664), (820, 1106), (1470, 800), (740, 360)):
            for manca in (False, True):
                g = b.new_context(viewport={"width": w, "height": h}, has_touch=w < 1100, service_workers="block").new_page()
                chieste, err = [], []
                g.on("pageerror", lambda e: err.append(str(e)[:200]))
                g.on("request", lambda r: chieste.append(r.url) if "/foto-schede/" in r.url else None)
                nome = "non-esiste.webp" if manca else os.path.basename(foto[0]["file"])
                mostre = json.loads(json.dumps(FINTE).replace("%s", nome))
                for m in mostre: m.update(citta="Livorno", inizio="2020-01-01", fine="2099-12-31", categoria="Pittura", descrizione="Testo della prova.", sito="https://achevents.com/", indirizzo="Via di prova 1")
                corpo = "window.MOSTRE_DATA=" + json.dumps({"mostre": mostre}) + ";"
                g.route("**/mostre.js*", lambda r: r.fulfill(content_type="text/javascript", body=corpo))
                g.add_init_script("window.ACH_CITTA=[['Bologna','..','Emilia-Romagna'],['Livorno','../livorno','Toscana']];localStorage.setItem('ach-scorri',JSON.stringify({citta:'Livorno',sez:'m'}))")
                g.goto(base + "scorri/", wait_until="load")
                g.locator(".voce h4", has_text="Prova con foto").first.wait_for(state="attached", timeout=30000); g.wait_for_timeout(800)
                qui = f"{w}x{h}" + (" senza file" if manca else "")
                bene(not chieste, f"{qui}: la foto si scarica prima di aprire la scheda")
                g.evaluate("[...document.querySelectorAll('.voce h4')].find(e=>e.textContent.includes('Prova con foto')).click()")
                g.wait_for_function("()=>{const c=" + CARTA + ";return c&&c.querySelector('.s2dis svg')}", timeout=15000); g.wait_for_timeout(900)
                o = g.evaluate("()=>{const c=" + CARTA + """,q=c.querySelector('.s2foto'),i=q&&q.querySelector('img'),z=q&&q.querySelector('figcaption'),R=e=>e.getBoundingClientRect(),
                  su=(a,b)=>{a=R(a);b=R(b);return a.width&&b.width&&a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom};
                  return {foto:!!q,vera:!!i&&i.naturalWidth>0,alt:i?i.alt:'',cred:z?z.textContent:'',sopra:z?['.genere','.timbro','.s2piu'].filter(s=>c.querySelector(s)&&su(z,c.querySelector(s))).concat(su(z,document.querySelector('#chiudi'))?['chiudi']:[]):[],
                  altre:[...document.querySelectorAll('#flusso .s2foto')].length}}""")
                if manca: bene(not o["foto"], f"{qui}: riquadro della foto anche se il file non c'è")
                else:
                    bene(o["vera"] and o["alt"] and o["cred"] == "Foto: Sede di prova", f"{qui}: {o}")
                    bene(not o["sopra"], f"{qui}: il credito copre {o['sopra']}")
                    bene(o["altre"] == 1 and len(chieste) == 1, f"{qui}: foto {o['altre']}, richieste {len(chieste)}")
                bene(not err, f"{qui}: errori {err[:3]}"); g.context.close()
        b.close()
    for x in guai: print("  -", x)
    print(f"prova_foto_schede ({MOTORE}): {len(foto)} foto, {len(guai)} difetti"); return 1 if guai else 0


if __name__ == "__main__":
    sys.exit(main())
