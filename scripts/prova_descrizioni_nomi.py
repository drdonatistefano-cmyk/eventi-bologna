"""Prova (8/12/2026): dalle agende (DICE, Xceed, Tacco) la scheda dice chi è in cartellone invece della frase generica;
i nomi già nel titolo o vuoti («TBA») non bastano; i performer del JSON-LD arrivano fino alla lettura."""
import os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import locali_sito as LS, descrizioni as DE
src = open(os.path.join(QUI, "eventi_auto.py"), encoding="utf-8").read()
ns = {"re": re}; exec(src[src.index("def descr_nomi"):src.index("def aggiungi")], ns)
D = []
d = ns["descr_nomi"](["Chris Liebing", "Future.666", "TBA"], "TECHNOMAS XL", "Serate e club")
if d != "Serata con Chris Liebing e Future.666 in consolle." or DE.generica(d): D.append(f"serata: {d}")
if ns["descr_nomi"](["Fabio Concato"], "Fabio Concato", "Pop e altra musica"): D.append("nome già nel titolo")
if ns["descr_nomi"]([], "X", "Jazz"): D.append("senza nomi")
if ns["nomi_dice"]({"summary_lineup": {"top_artists": [{"name": "Ben UFO"}]}, "lineup": [{"details": "Mariiin"}]}) != ["Ben UFO", "Mariiin"]: D.append("nomi DICE")
h = '<script type="application/ld+json">{"@type":"MusicEvent","name":"BASIC","startDate":"2027-01-09T23:00","performer":[{"@type":"Person","name":"Jane Fitz"}],"location":{"name":"Basic Club","address":"Napoli"}}</script>'
if LS.jsonld(h)[0].get("artisti") != ["Jane Fitz"]: D.append("performer dal JSON-LD")
sl = open(os.path.join(QUI, "locali_sito.py"), encoding="utf-8").read()
if sl.count('"artisti": e.get("artisti"') < 3: D.append("i nomi non arrivano fino a leggi()")
if "def dettagli_dice" not in src or "DICE_PAGINE[0] >= 40" not in src or "dettagli_dice(url" not in src: D.append("DICE: pagina dell'evento non letta per le schede generiche")
if LS.nomi_xceed("Acquista biglietti. Una serata tech house con i migliori artisti: Frank Storm, Alexia, Emy Buono.") != ("tech house", ["Frank Storm", "Alexia", "Emy Buono"]): D.append("nomi Xceed")
if ns["descr_nomi"](["Marco Tropeano"], "NO EGO W/Marco Tropeano all night long", "Serate e club", "house") != "Serata house con Marco Tropeano in consolle.": D.append("serata con stile")
import os as _o, sys as _s; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import testi as _TX; ns2 = {"italiano": _TX.italiano}   # 8/12/2026: italiano() sta in testi.py
for frase, att in [("Yayo, Yanghi and Seeb taking over for another night dancing together.", False), ("El Mercado vuelve a encenderse.", False),
                   ("Concerto della band bolognese con gli amici di sempre.", True)]:
    if ns2["italiano"](frase) != att: D.append(f"lingua: {frase}")
if "nomi_xceed((e.get(\"meta\")" not in open(os.path.join(QUI, "locali_sito.py"), encoding="utf-8").read(): D.append("descrizione della pagina (og) non usata per Xceed")
for x in D: print("FALLITA", x)
print("prova_descrizioni_nomi:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
