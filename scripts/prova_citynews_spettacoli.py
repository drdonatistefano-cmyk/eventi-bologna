"""Prova del lettore degli SPETTACOLI dai giornali Citynews (14/12/2026, metodo «citynews» di locali_sito.py; mostre e incontri
 li legge scripts/citynews.py dell'altra chat, con la sua prova_citynews.py): indirizzi dell'elenco per date e delle pagine successive, link
dei singoli eventi, registrazione fra i metodi. Non va in rete (m_elenco è sostituito da una finta)."""
import datetime, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import locali_sito as LS

DIFETTI = []
visto = {}
LS.m_elenco = lambda c: visto.update(c) or []
LS.m_citynews({"url": "https://www.pisatoday.it/eventi/", "pagine_max": 3, "giorni": 10})
oggi = datetime.date.today(); fine = oggi + datetime.timedelta(days=10)
atteso = f"https://www.pisatoday.it/eventi/dal/{oggi}/al/{fine}/"
if visto.get("url") != [atteso, atteso + "pag/2/", atteso + "pag/3/"]: DIFETTI.append(f"indirizzi: {visto.get('url')}")
rx = re.compile(visto.get("link", "x"))
for buono in ("/eventi/concerto-di-natale-17-12-2026-chiesa-di-san-nicola-15661109.html",):
    if not rx.search(buono): DIFETTI.append("link evento non riconosciuto: " + buono)
for cattivo in ("/eventi/tipo/concerti/", "/eventi/location/teatro-verdi/", "/eventi/dal/2026-12-14/al/2026-12-14/"):
    if rx.search(cattivo): DIFETTI.append("link non evento preso: " + cattivo)
if visto.get("scopri") is not False or visto.get("max") != 150: DIFETTI.append("opzioni")
visto.clear(); LS.m_citynews({"url": "https://www.triesteprima.it/eventi"})
if not visto.get("url", [""])[0].startswith("https://www.triesteprima.it/eventi/dal/"): DIFETTI.append("url senza barra finale")
if "citynews" not in LS.METODI: DIFETTI.append("metodo non registrato")
print("\n".join(DIFETTI) if DIFETTI else "prova_citynews: tutto giusto")
sys.exit(1 if DIFETTI else 0)
