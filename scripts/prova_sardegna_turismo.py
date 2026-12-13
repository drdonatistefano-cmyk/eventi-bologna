"""Prova (13/12/2026): lettore dedicato di sardegnaturismo.it (scripts/locali_sito.py, metodo «sardegna_turismo»), senza rete:
date senza anno (anche a cavallo d'anno), luogo, «Diverse località» senza sede, pagina successiva, niente doppioni."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as L
DIFETTI = []
B = "https://www.sardegnaturismo.it/it/eventi"
def blocco(slug, date, luogo, tit):
    return (f'<div><a href="/it/eventi/{slug}"><img src="/sites/default/files/2026-11/x.jpg"></a>'
            f'<div>{date}</div><div>{luogo}</div><h2><a href="/it/eventi/{slug}">{tit}</a></h2></div>')
P = {B: blocco("legarti", "17 Ottobre - 10 Gennaio", "Ulassai", "Legarti") + blocco("autunno-barbagia-2026", "05 Settembre - 13 Dicembre", "Diverse località", "Autunno in Barbagia 2026"),
     B + "?page=1": blocco("carnevale", "14 Febbraio", "Mamoiada", "Carnevale di Mamoiada") + blocco("legarti", "17 Ottobre - 10 Gennaio", "Ulassai", "Legarti"),
     B + "?page=2": ""}
ev = L.m_sardegna_turismo({"url": B, "_oggi": "2026-12-13"}, pagine=P)
per = {e["titolo"]: e for e in ev}
if len(ev) != 3: DIFETTI.append(f"eventi letti {len(ev)} invece di 3 (doppioni o pagina 2 persa)")
if per.get("Legarti", {}).get("fino") != "2027-01-10" or per.get("Legarti", {}).get("data") != "2026-10-17": DIFETTI.append(f"date a cavallo d'anno: {per.get('Legarti')}")
if per.get("Legarti", {}).get("sede") != "Ulassai": DIFETTI.append(f"luogo: {per.get('Legarti', {}).get('sede')!r}")
if per.get("Autunno in Barbagia 2026", {}).get("sede") != "": DIFETTI.append("«Diverse località» non deve diventare una sede")
if per.get("Carnevale di Mamoiada", {}).get("data") != "2027-02-14": DIFETTI.append(f"febbraio scritto a dicembre: {per.get('Carnevale di Mamoiada', {}).get('data')}")
if not per.get("Legarti", {}).get("fonte", "").endswith("/it/eventi/legarti"): DIFETTI.append("fonte della scheda")
print("prova_sardegna_turismo: " + ("riuscita" if not DIFETTI else "FALLITA: " + "; ".join(DIFETTI)))
sys.exit(1 if DIFETTI else 0)
