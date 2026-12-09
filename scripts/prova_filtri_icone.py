"""Prova (8/12/2026) del prototipo dei filtri con le icone (?filtri=airbnb | compatto) in scorri/index.html: ogni genere e
categoria delle pagine (spettacoli, mostre, incontri, visite, sport, club) ha un'icona sua e non quella di riserva; senza il
parametro i filtri restano quelli di prima (conIcona dà null)."""
import glob, json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
a = s.index("var GI=["); b = s.index("function disegnaFiltri(){", a)
codice = s[a:b]
valori = set()
for f in glob.glob(os.path.join(R, "*.js")) + glob.glob(os.path.join(R, "*", "*.js")):
    if not re.search(r"(eventi|mostre|incontri|visite|sport|serate)(-presto|-resto)?\.js$", f): continue
    t = open(f, encoding="utf-8").read()
    for k in ("genere", "categoria"):
        valori.update(re.findall(r'"%s":"([^"]+)"' % k, t))
for f in glob.glob(os.path.join(R, "cinema.js")) + glob.glob(os.path.join(R, "*", "cinema.js")):   # 8/12/2026: anche i generi dei film
    for g in re.findall(r'"genere":"([^"]+)"', open(f, encoding="utf-8").read()):
        valori.update(x.strip() for x in g.split(",") if x.strip())
js = ("var MODO_FILTRI='airbnb';function esc(x){return x}" + codice.replace("var FILTRI_PAR=", "var _M=") +
      "var V=" + json.dumps(sorted(valori)) + ";var R='M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z';"
      "console.log(JSON.stringify({senza:V.filter(function(v){return iconaFiltro(v)===R}),html:conIcona('Rock',3)}));"
      "MODO_FILTRI='no';console.log(JSON.stringify(conIcona('Rock',3)));")
out = subprocess.run(["node", "-e", js], capture_output=True, text=True)
D = []
if out.returncode: D.append("errore JavaScript: " + out.stderr[:300])
else:
    r1, r2 = out.stdout.strip().split("\n")
    r1 = json.loads(r1)
    if r1["senza"]: D.append("generi senza icona: " + ", ".join(r1["senza"]))
    if 'class="gi"' not in r1["html"] or "<small>3</small>" not in r1["html"] or 'class="gw"' not in r1["html"]: D.append("chip con icona: " + r1["html"])
    if json.loads(r2) is not None: D.append("con ?filtri=no i filtri non tornano quelli di prima")
if s.count('PROTO_FILTRI()&&k.indexOf("mese:")===0') != 1: D.append("striscia Quando: i mesi non escono nel prototipo")
if 'F.classList.toggle("fx2",PROTO_FILTRI())' not in s or ".filtrif.fx2>div{" not in s or "function disegnaX2" not in s: D.append("foglio dei filtri in chiave futuristica mancante")
if 'MODO_FILTRI=FILTRI_PAR||"airbnb"' not in s: D.append("il modello Airbnb non è quello normale")
if 'i<6||sel.indexOf(g)>=0' not in s: D.append("generi dei film non ridotti")
if 'incorso:"In corso",oggi:"Oggi"' not in s or 'if(q==="incorso")return statoOra(x,new Date())==="ora"' not in s: D.append("manca «In corso» prima di «Oggi»")
if '"Altri mesi ▾"' not in s: D.append("manca «Altri mesi» nella striscia")
for x in D: print("FALLITA", x)
print("prova_filtri_icone:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
