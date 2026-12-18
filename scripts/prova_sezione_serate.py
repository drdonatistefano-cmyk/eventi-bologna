#!/usr/bin/env python3
"""Prova della sezione «Serate» (Stefano 18/12/2026 18:56: tornei, karaoke, quiz, degustazioni, cene a tema e con delitto
«al rango di categoria al pari di club, spettacoli, mostre e visite guidate»).
1. serataDi() del modello riconosce i casi veri e lascia stare spettacoli e club;
2. nella pagina di Rimini il tasto «Serate» c'è, ha schede e nessuna scheda compare due volte (Serate + Spettacoli/Club);
3. tutte le pagine generate hanno la sezione."""
import glob, json, os, re, subprocess, sys, time, urllib.request
RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = []
def prova(n, ok):
    print(("ok   " if ok else "NO   ") + n)
    if not ok: F.append(n)
MOD = open(os.path.join(RAD, "scorri/index.html"), encoding="utf-8").read()
def pezzo(nome):
    i = MOD.index("var " + nome + "=") if ("var " + nome + "=") in MOD else MOD.index("function " + nome + "(")
    j = MOD.index("\n", MOD.index("return \"\"}", i)) if nome == "serataDi" else MOD.index(";\n", i)
    return MOD[i:j + 1]
js = "\n".join(pezzo(n) for n in ("SERATA_T", "SERATA_D", "serataDi")) + """
const C=[["Karaoke Night con Kj Nicolas","Bounty Rimini","","Karaoke"],["Pub quiz di Natale","Birreria Bancone","","Quiz"],
["Torneo di burraco","Circolo Arci Pianoro","","Tornei"],["Cena con delitto","Osteria Quattroventi","","Cene con delitto"],
["Degustazione di Lambrusco","Enoteca Italiana","","Degustazioni"],["Tombolata di Natale","Bar Centrale","","Tombole e bingo"],
["Valerio Lundini - Tombolata musicale","Teatro Goldoni","",""],["Match di improvvisazione, torneo","Teatro del Vigentino","",""],
["Peggy Gou","Fabrique","",""],["Amleto","Arena del Sole","",""],["Serata jazz","Cantina Bentivoglio","una serata di musica dal vivo",""],
["Natale al pub","Pub Celtico","serata con torneo di freccette e birra","Tornei"]];
const r=C.map(c=>[c[0],serataDi({artista:c[0],luogo:c[1],descrizione:c[2]}),c[3]]);console.log(JSON.stringify(r));"""
out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
for t, g, atteso in out:
    prova(f"«{t}» → {g or 'resta dov era'}", g == atteso)
pagine = [p for p in glob.glob(os.path.join(RAD, "*/index.html")) + [os.path.join(RAD, "index.html")] if "scorri/" not in p]
senza = [p for p in pagine if '{k:"z",nome:"Serate"' not in open(p, encoding="utf-8").read() and "var SEZ=" in open(p, encoding="utf-8").read()]
prova(f"tutte le pagine generate hanno la sezione Serate ({len(pagine)} pagine)", not senza)
PORTA = 8796
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RAD, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(60):
        try: urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close(); break
        except Exception: time.sleep(0.5)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 390, "height": 844})
        pg.goto(f"http://localhost:{PORTA}/rimini/index.html?provaleggera")
        pg.wait_for_function("window.ACH_PROVA&&ACH_PROVA.completo('Rimini')", timeout=90000)
        r = pg.evaluate("""()=>{const d=ACH_PROVA.dati().Rimini;const ids=k=>(d[k]||[]).map(x=>x.id);
          const z=ids('z'),altri=new Set(ids('s').concat(ids('k')));
          const tab=[...document.querySelectorAll('[role=tab]')].map(b=>b.textContent.replace(/\\d+\\+?/g,'').trim());
          return {z:z.length,doppie:z.filter(i=>altri.has(i)).length,tab,generi:[...new Set((d.z||[]).map(x=>x.genere))]}}""")
        prova(f"Rimini: tasto «Serate» fra le sezioni ({r['tab']})", "Serate" in r["tab"])
        prova(f"Rimini: le Serate hanno schede ({r['z']}, generi {r['generi']})", r["z"] > 0)
        prova("Rimini: nessuna serata compare anche fra spettacoli o club", r["doppie"] == 0)
        err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.evaluate("""()=>{const b=[...document.querySelectorAll('[role=tab]')].find(b=>/Serate/.test(b.textContent));b.click()}""")
        pg.wait_for_timeout(1500)
        prova(f"Rimini: aprendo «Serate» si vedono le schede e i filtri, senza errori ({err[:1]})",
              pg.locator(".voce h4").count() > 0 and not err and "Tipo di serata" in pg.evaluate("()=>document.body.innerHTML"))
        pg.goto(f"http://localhost:{PORTA}/aosta/index.html?provaleggera")
        pg.wait_for_function("window.ACH_PROVA&&ACH_PROVA.completo('Aosta')", timeout=90000)
        nz = pg.evaluate("()=>(ACH_PROVA.dati().Aosta.z||[]).length")
        tab = pg.evaluate("()=>[...document.querySelectorAll('[role=tab]')].some(b=>/Serate/.test(b.textContent))")
        prova(f"Aosta: senza serate ({nz}) il tasto «Serate» non c'è", nz > 0 or not tab)
        pg.goto(f"http://localhost:{PORTA}/modena/?sv=1&n=Bar%20Prova&c=Modena&lat=44.64&lon=10.92"); pg.wait_for_timeout(3500)
        prova("Anteprima della lettera P6 (?sv=1): si apre nelle Serate con la serata del locale in cima",
              pg.locator(".voce h4").count() > 0 and "qui la vostra" in pg.locator(".voce h4").first.inner_text() and not err)
        b.close()
finally:
    srv.terminate()
print("prova_sezione_serate: " + ("riuscita" if not F else f"{len(F)} fallite"))
sys.exit(1 if F else 0)
