"""Prova (16/12/2026, Stefano 12:48: «è gravissimo che vada male un aggiornamento di Events… affinché non accada mai più»).

Il 14-15/12 una sola scheda sbagliata fermava l'aggiornamento di tutta una provincia (Milano e Sud Sardegna ferme dal 14/12,
Imperia e Sassari per una categoria scritta in altro modo, Brindisi con una «mostra» chiusa dall'11/12). Si prova che:
1. una scheda con il comune fuori perimetro si scarta da sola e il resto si scrive;
2. «Installazioni», «Arte contemporanea», «Archeologia» diventano le categorie ammesse;
3. se le mostre sono solo chiuse si scrive l'elenco vuoto (niente schede scadute in pubblico);
4. un crollo vero (c'erano mostre o eventi aperti e ora nessuno) continua a fermare la scrittura;
5. tante schede sbagliate (fonte cambiata) continuano a fermare la scrittura."""
import json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGG = os.path.join(R, "scripts", "aggiorna.py")
F = []


def prova(nome, cond):
    print(("ok    " if cond else "FALLITA ") + nome)
    if not cond: F.append(nome)


def ev(n, citta="Milano", data="2099-01-10"):
    return {"id": "", "artista": f"Concerto {n}", "data": data, "ora": "21:00", "luogo": f"Teatro {n}", "citta": citta,
            "genere": "Rock", "tipo": "Concerto", "descrizione": "Un concerto di prova.", "fonte": f"https://x.it/{n}"}


def mo(n, cat="Pittura", fine="2099-01-31", citta="Bologna"):
    return {"id": "", "titolo": f"Mostra {n}", "sede": f"Museo {n}", "citta": citta, "inizio": "2098-12-01", "fine": fine,
            "categoria": cat, "descrizione": "Mostra di prova.", "fonte": f"https://x.it/m{n}"}


def gira(t, lista, args, out, prima=None):
    src = os.path.join(t, "in.json"); json.dump(lista, open(src, "w"))
    o = os.path.join(t, out)
    if prima is not None: open(o, "w").write(prima)
    elif os.path.exists(o): os.remove(o)
    r = subprocess.run([sys.executable, AGG, src, "--out", o, "--oggi", "2098-12-15"] + args, cwd=t, capture_output=True, text=True)
    return r, (open(o).read() if os.path.exists(o) else "")


with tempfile.TemporaryDirectory() as t:
    # 1. Milano: 30 eventi buoni + uno a Trezzo sull'Adda (fuori perimetro)
    r, x = gira(t, [ev(i) for i in range(30)] + [ev("Trezzo", "Trezzo sull'Adda")], ["--citta", "mi"], "mi.js")
    prova("una scheda fuori perimetro non ferma Milano: si scrive", r.returncode == 0 and x.count('"artista":"Concerto ') == 30)
    prova("la scheda fuori perimetro è scritta come scartata", "scartata:" in r.stdout and "Trezzo" in r.stdout and "Concerto Trezzo" not in x)
    # 2. categorie scritte in altro modo
    r, x = gira(t, [mo(1, "Installazioni"), mo(2, "Arte contemporanea"), mo(3, "Archeologia")], ["--mostre"], "m.js")
    prova("«Installazioni» e «Arte contemporanea» → «Arte contemporanea e installazioni»",
          r.returncode == 0 and x.count('"categoria":"Arte contemporanea e installazioni"') == 2)
    prova("«Archeologia» → «Storia e archeologia»", '"categoria":"Storia e archeologia"' in x)
    # una categoria che non c'entra si scarta da sola, le altre restano
    r, x = gira(t, [mo(1), mo(2), mo(3, "Boh")], ["--mostre"], "m.js")
    prova("una categoria sconosciuta scarta solo quella mostra", r.returncode == 0 and x.count('"titolo":"Mostra ') == 2)
    # 3. mostre tutte chiuse: elenco vuoto scritto
    chiusa = 'window.MOSTRE_DATA={"aggiornato":"2098-12-01","mostre":[' + json.dumps(mo(9, fine="2098-12-10")) + ']};'
    r, x = gira(t, [mo(9, fine="2098-12-10")], ["--mostre"], "m.js", prima=chiusa)
    prova("mostre solo chiuse: si scrive l'elenco vuoto", r.returncode == 0 and '"mostre":[]' in x)
    # 4. crollo vero: prima c'erano mostre aperte, ora nessuna
    aperta = 'window.MOSTRE_DATA={"aggiornato":"2098-12-01","mostre":[' + json.dumps(mo(8)) + ']};'
    r, x = gira(t, [], ["--mostre"], "m.js", prima=aperta)
    prova("mostre aperte sparite tutte: non si scrive (fonte rotta)", r.returncode == 1 and "Mostra 8" in x)
    prima_ev = 'window.EVENTI_DATA={"aggiornato":"2098-12-01","eventi":[' + ",".join(json.dumps(dict(ev(i), id=f"e{i:03d}", fino="2099-01-10")) for i in range(60)) + ']};'
    r, x = gira(t, [], [], "bo.js", prima=prima_ev)
    prova("eventi da venire spariti tutti: non si scrive (fonte rotta)", r.returncode == 1 and "Concerto 59" in x)
    # 5. tante schede sbagliate: la fonte è cambiata, si ferma
    r, x = gira(t, [ev(i, "Bologna") for i in range(20)] + [ev(f"x{i}", "Atlantide") for i in range(15)], [], "bo2.js")
    prova("tante schede sbagliate (fonte cambiata): niente si scrive", r.returncode == 1 and not x)

# 7. Sud Sardegna (16/12): comune scritto come «Sud Sardegna»; il comune giusto si legge nel nome del luogo
with tempfile.TemporaryDirectory() as t:
    e1 = dict(ev("Pupo", "Sud Sardegna"), luogo="Teatro Comunale di S. Gavino Monreale")
    e2 = dict(ev("Bandiera", "Sud Sardegna"), luogo="Auditorium Senza Comune")
    r, x = gira(t, [e1, e2] + [ev(i, "Carbonia") for i in range(5)], ["--citta", "su"], "su.js")
    prova("«Teatro Comunale di S. Gavino Monreale» → comune San Gavino Monreale", r.returncode == 0 and '"citta":"San Gavino Monreale"' in x)
    prova("un luogo senza comune riconoscibile si scarta da solo", "Concerto Bandiera" not in x and "Concerto 4" in x)

# 6. il controllo delle città vede un file che l'ultimo giro automatico non ha riscritto
sys.path.insert(0, os.path.join(R, "scripts"))
import controlla_citta as CC
with tempfile.TemporaryDirectory() as t:
    os.makedirs(os.path.join(t, "dati")); os.makedirs(os.path.join(t, "milano"))
    json.dump({"data": "2026-12-15T16:15"}, open(os.path.join(t, "dati", "auto_mi.json"), "w"))
    open(os.path.join(t, "milano", "eventi.js"), "w").write('window.EVENTI_DATA={"aggiornato":"2026-12-14","eventi":[]};')
    open(os.path.join(t, "milano", "mostre.js"), "w").write('window.MOSTRE_DATA={"aggiornato":"2026-12-15","mostre":[]};')
    prova("Milano ferma al 14/12 dopo il giro del 15/12: errore", "fermo al 2026-12-14" in CC.rimasto_indietro(t, "mi", "milano", "eventi.js"))
    prova("mostre riscritte nello stesso giorno del giro: nessun errore", CC.rimasto_indietro(t, "mi", "milano", "mostre.js") == "")
    open(os.path.join(t, "milano", "mostre.js"), "w").write('window.MOSTRE_DATA={"aggiornato":"","mostre":[]};')
    prova("un file mai scritto dal giro automatico: errore", "fermo al mai" in CC.rimasto_indietro(t, "mi", "milano", "mostre.js"))
    # 16/12/2026: i flussi che salvano pagine e dati (controlla_citta.py da riga di comando) non si fermano per un file fermo
    r = subprocess.run([sys.executable, os.path.join(R, "scripts", "controlla_citta.py"), R], capture_output=True, text=True)
    prova("controlla_citta.py nei flussi: un file fermo è solo AVVISO", "non riscritto" not in "".join(l for l in r.stdout.splitlines() if l.startswith("ERRORE")))
    prova("nessun giro automatico ancora: nessun errore", CC.rimasto_indietro(t, "zz", "zeta", "eventi.js") == "")

if F:
    print(f"\n{len(F)} prove fallite"); sys.exit(1)
print("prova_aggiornamento_mai_fermo: riuscita")
