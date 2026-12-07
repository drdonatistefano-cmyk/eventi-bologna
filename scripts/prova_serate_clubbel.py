"""Prova (7/12/2026) del lettore di Clubbel in scripts/serate.py, senza rete: link delle serate dalla pagina elenco, serata
dai dati schema.org (Le Cupole, Castel Bolognese → Clubs), concerto riconosciuto (resta col genere musicale), fuori provincia
scartato, doppione della stessa sera nello stesso locale tolto da scrivi()."""
import os, sys, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serate as S
D = []
el = '<a href="/events/sabato-3-ottobre-2026-programma-multisala">x</a><a href="https://www.clubbel.com/events/joe-live">y</a><a href="/eventi/ravenna">z</a>'
if S.clubbel_eventi(el) != ["/events/sabato-3-ottobre-2026-programma-multisala", "https://www.clubbel.com/events/joe-live"]:
    D.append(f"link: {S.clubbel_eventi(el)}")
def pag(nome, com, desc="Serata multisala con 5 piste e 5 generi musicali."):
    return '<script type="application/ld+json">' + json.dumps({"@type": "Event", "name": nome, "startDate": "2030-10-03T21:00:00+02:00",
        "description": desc, "location": {"name": "Le Cupole | Discoteca Multisala", "address": {"addressLocality": com}}}) + "</script>"
r = S.clubbel_scheda(pag("SABATO CUPOLE", "Castel Bolognese"), "u1", "ra")
if not r or r["luogo"] != "Le Cupole" or r["genere"] != "Serate e club" or r["data"] != "2030-10-03" or r["ora"] != "21:00":
    D.append(f"serata: {r}")
c = S.clubbel_scheda(pag("Joe Dibrutto in concerto", "Castel Bolognese", "Live band."), "u2", "ra")
if not c or c["genere"] == "Serate e club": D.append(f"concerto finito fra le serate: {c}")
if S.COMUNI_OK.get("ra") and S.clubbel_scheda(pag("Fuori", "Pesaro"), "u3", "ra") is not None: D.append("fuori provincia non scartato")
d = tempfile.mkdtemp(); vec = S.CITTA["ra"]; S.CITTA["ra"] = (vec[0], vec[1], os.path.join(d, "s.js"))
try:
    a = dict(r); b = dict(r, fonte="altra-fonte")
    if len(S.scrivi("ra", [a, b])) != 1: D.append("doppione della stessa sera non tolto")
finally:
    S.CITTA["ra"] = vec
if S.titolo_cb("BALLO LISCIO CON LUCA BERGAMINI\u2063\u200b") != "Ballo Liscio con Luca Bergamini": D.append(f"titolo: {S.titolo_cb('BALLO LISCIO CON LUCA BERGAMINI')!r}")
if S.clubbel_scheda(pag("APERITIVO IMMACOLATO", "Ravenna"), "u4", "ra") is not None: D.append("un aperitivo è finito fra le serate")
x = S.clubbel_scheda(pag("SABATO \u200bCUPOLE", "Castel Bolognese", "Testo\u2063 di Clubbel."), "u5", "ra")
if not x or "Clubbel" in x["descrizione"] or "\u2063" in x["descrizione"] + x["artista"]: D.append(f"testo copiato o caratteri invisibili: {x}")
if S.descrizione_cb("Ballo Liscio con Luca Bergamini", "Le Cupole", "Castel Bolognese") != "Le Cupole, Castel Bolognese: serata di ballo liscio con l'orchestra dal vivo.":
    D.append(f"descrizione: {S.descrizione_cb('Ballo Liscio con Luca Bergamini', 'Le Cupole', 'Castel Bolognese')!r}")
if "tango" not in S.descrizione_cb("Milonga con Tdj", "Il Grillo Bianco", "Rimini"): D.append("milonga non riconosciuta")
for x in D: print("FALLITA", x)
print("prova_serate_clubbel:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
