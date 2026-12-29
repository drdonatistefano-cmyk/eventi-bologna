"""Prova delle affiliazioni dei biglietti (9/12/2026, Stefano: «verifica molto accurata che tutti i luoghi di Events che
hanno biglietti siano linkati con … le affiliazioni che abbiamo fatto»). Senza rete:
1. il codice editore Awin e i programmi attivi sono gli stessi nella pagina (scorri/index.html, AFF) e nelle pagine dei
   singoli spettacoli (pagine_eventi.py, AWIN/MID): TicketOne 9567 e Tiqets 12427 attivi; Vivaticket a 0 finché Awin non
   approva (un link Awin verso un programma non approvato non paga e può portare alla home);
2. ogni pagina delle città generata ha AFF e il convertitore dei clic (affUrl + ascolto dei clic su tutti i link https);
3. mostre, visite e incontri con un link ai biglietti mostrano «Biglietti», non «Info» (REGOLE 9.1);
4. nei dati non ci sono link http:// verso le biglietterie partner (il convertitore guarda solo gli https).
"""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import pagine_eventi as PE
male = []
t = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
m = re.search(r'var AFF=\{awin:"(\d+)",mid:(\{[^}]*\})\};', t)
if not m: male.append("scorri/index.html: manca AFF")
else:
    aw, mid = m.group(1), json.loads(re.sub(r'(\w[\w.]*)(?=":)', r"\1", m.group(2)))
    attivi = {d: v for d, v in mid.items() if v}
    if aw != PE.AWIN: male.append(f"codice editore diverso: pagina {aw}, pagine singole {PE.AWIN}")
    if attivi != PE.MID: male.append(f"programmi attivi diversi: pagina {attivi}, pagine singole {PE.MID}")
    if attivi.get("ticketone.it") != 9567 or attivi.get("tiqets.com") != 12427: male.append(f"TicketOne o Tiqets non attivi: {attivi}")
for p in ["scorri/index.html", "index.html"] + sorted(glob.glob(os.path.join(R, "*", "index.html"))):
    p = os.path.join(R, p) if not os.path.isabs(p) else p
    s = open(p, encoding="utf-8").read()
    if "window.ACH_PAGINA" not in s and "ACH_CITTA" not in s: continue
    if "function affUrl(" not in s or "a[href^='https://']" not in s or "var AFF=" not in s:
        male.append(f"{os.path.relpath(p, R)}: senza AFF o senza il convertitore dei clic")
    # 11/12/2026 (Stefano 19:48): «Info» solo se si sa che il link non vende biglietti; se no «Biglietti» (o «Biglietteria»)
    if "haBigl" not in s or 'x.haBigl===false?"Informazioni":' not in s:
        male.append(f"{os.path.relpath(p, R)}: mostre e visite con biglietti mostrerebbero «Info»")
n = 0
for f in glob.glob(os.path.join(R, "**", "*.js"), recursive=True):
    if "/node_modules/" in f or os.path.getsize(f) > 30_000_000: continue
    n += len(re.findall(r'"(?:biglietti|link)":"http://[^"]*(?:ticketone|tiqets|vivaticket)', open(f, encoding="utf-8", errors="ignore").read()))
if n: male.append(f"{n} link http:// verso biglietterie partner (il convertitore non li vede)")
for x in male: print("MALE", x)
print("prova_affiliazioni: " + ("riuscita" if not male else "FALLITA"))
sys.exit(1 if male else 0)
