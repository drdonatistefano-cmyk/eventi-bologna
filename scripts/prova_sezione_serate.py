#!/usr/bin/env python3
"""Prova della sezione «Serate» (Stefano 18/12/2026 18:56: tornei, karaoke, quiz, degustazioni, cene a tema e con delitto
«al rango di categoria al pari di club, spettacoli, mostre e visite guidate»).
19:31: per ora SOLO le serate concordate coi locali (genere «Serate» o elenco SERATE_CONCORDATE); karaoke e tombole dei
siti dei club restano nei Club; il tasto compare solo dove ci sono serate.
1. serataDi() prende solo le concordate;
2. Taranto ha il tasto «Serate» con la cena con delitto, senza doppioni; Rimini e Aosta non hanno il tasto;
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
    j = (MOD.index("\n", MOD.index("return \"Serate\"}", i)) if nome == "serataDi"
         else MOD.index("\n", i) if nome in ("norm", "SERATE_CONCORDATE") else MOD.index(";\n", i))
    return MOD[i:j + 1]
js = "\n".join(pezzo(n) for n in ("norm", "SERATA_T", "SERATA_D", "SERATE_CONCORDATE", "serataDi")) + """
const C=[["Cena con delitto","Osteria Quattroventi","","Cene con delitto"],["Karaoke Night con Kj Nicolas","Bounty Rimini","",""],
["Stomboliamo - 26 Dicembre","Podere Bianchi","",""],["Pub quiz di Natale","Birreria Bancone","",""],
["Degustazione di Lambrusco","Enoteca Italiana","Serate","Degustazioni"],["Torneo di burraco","Circolo Arci","Serate","Tornei"],
["Serata a sorpresa","Bar Centrale","Serate","Serate"],["Peggy Gou","Fabrique","",""]];
const r=C.map(c=>[c[0],serataDi({artista:c[0],luogo:c[1],genere:c[2]}),c[3]]);console.log(JSON.stringify(r));"""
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
        def apri(cart, nome):
            pg.goto(f"http://localhost:{PORTA}/{cart}/index.html?provaleggera")
            pg.wait_for_function(f"window.ACH_PROVA&&ACH_PROVA.completo('{nome}')", timeout=90000)
            return pg.evaluate("""(c)=>{const d=ACH_PROVA.dati()[c];const ids=k=>(d[k]||[]).map(x=>x.id);
              const z=ids('z'),altri=new Set(ids('s').concat(ids('k')));
              return {z:z.length,doppie:z.filter(i=>altri.has(i)).length,titoli:(d.z||[]).map(x=>x.titolo+' @ '+x.luogo),
                tab:[...document.querySelectorAll('[role=tab]')].some(b=>/Serate/.test(b.textContent))}}""", nome)
        r = apri("taranto", "Taranto")
        viva = r["z"] > 0   # 28/12/2026: la cena con delitto è passata: senza serate future il tasto non deve esserci
        if not viva: prova("Taranto: senza serate future il tasto «Serate» non c'è", not r["tab"])
        else: prova(f"Taranto: tasto «Serate» con la cena con delitto ({r['titoli']})", r["tab"] and any("Quattroventi" in t for t in r["titoli"]))
        prova("Taranto: la serata non compare anche fra spettacoli o club", r["doppie"] == 0)
        err = []; pg.on("pageerror", lambda e: err.append(str(e)))
        pg.evaluate("""()=>{const b=[...document.querySelectorAll('[role=tab]')].find(b=>/Serate/.test(b.textContent));if(b)b.click()}""")
        pg.wait_for_timeout(1500)
        if viva: prova(f"Taranto: aprendo «Serate» si vedono la scheda e i filtri, senza errori ({err[:1]})",
              pg.locator(".voce h4").count() > 0 and not err and "Tipo di serata" in pg.evaluate("()=>document.body.innerHTML"))
        r = apri("rimini", "Rimini")
        prova(f"Rimini: il karaoke dei club resta nei Club, niente tasto «Serate» ({r['z']} serate)", r["z"] == 0 and not r["tab"])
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
