"""Prova di luoghi_dove.py e della ricerca tollerante della pagina (11/12/2026)."""
import json, os, sys, tempfile, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import luoghi_dove as L  # noqa: E402
E_ = []
def prova(n, ok):
    print(("ok " if ok else "FALLITA ") + n)
    if not ok: E_.append(n)
with tempfile.TemporaryDirectory() as t:
    os.makedirs(os.path.join(t, "dati"))
    json.dump({"Teatro Socjale|Ravenna": {"via": "Via Piangipane", "civico": "153", "fonte": "sito (frazione Piangipane)"}}, open(os.path.join(t, "dati", "indirizzi_luoghi.json"), "w"))
    json.dump({"Sala X|Lugo": {"via": "Via Roma"}, "Nota": "solo testo"}, open(os.path.join(t, "dati", "indirizzi_manuali.json"), "w"))
    d = L.costruisci(t)
    prova("la frazione entra nelle parole del luogo", d.get("Teatro Socjale|Ravenna") == "Via Piangipane Piangipane")
    prova("la via da sola", d.get("Sala X|Lugo") == "Via Roma")
    prova("le voci di solo testo si saltano", "Nota" not in d)
# la ricerca della pagina (stesso codice di scorri/index.html, eseguito con node)
h = open(os.path.join(L.R, "scorri", "index.html"), encoding="utf-8").read()
a = h.index("function distanza1("); b = h.index("/* 10/12/2026 21:58")
js = "function pianoT(s){return String(s).toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'')}\n" + h[a:b] + """
var casi=[["Sociale","Teatro Socjale",true],["sociale piangipane","Teatro Socjale Ravenna Via Piangipane",true],["verdì","Teatro Verdi",true],
["socjale","Teatro Socjale",true],["mina","Omaggio a Mina",true],["zzz","Teatro Socjale",false],["piangipane","Teatro Socjale Ravenna",false]];
casi.forEach(function(c){console.log((corrispondeQ(c[0],c[1])===c[2]?"ok ":"FALLITA ")+c[0]+" ~ "+c[1])})"""
r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
for riga in (r.stdout + r.stderr).strip().splitlines():
    prova("ricerca: " + riga.split(" ", 1)[1] if riga.startswith(("ok", "FALLITA")) else riga, riga.startswith("ok"))
# 11/12/2026 10:35 (Stefano: «i teatri stanno negli spettacoli»): isClub dice «no» per ogni luogo che è un teatro
i = h.index("function isClub(e){")
prova("i teatri stanno negli spettacoli (isClub)", 'if(/\\bteatr/i.test(e.luogo||""))return false' in h[i:i+200])
prova("doppioni spettacoli/serate con nomi più lunghi (doppio)", "function doppio(e)" in h)
print("prova_luoghi_dove:", "riuscita" if not E_ else f"{len(E_)} prove fallite")
sys.exit(1 if E_ else 0)
