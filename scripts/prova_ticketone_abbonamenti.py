"""Prova (8/12/2026) di scripts/ticketone_abbina.py: abbonamenti, card e carnet non entrano come spettacoli; gli apostrofi
tolti da TicketOne nei luoghi tornano («Teatro dellOpera di Roma» → «Teatro dell'Opera di Roma»)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ticketone_date as TD   # 27/12/2026: la regola sta qui
ns = {"NON_SPETTACOLO": TD.NON_SPETTACOLO, "apostrofo": getattr(TD, "apostrofo", None) or TD.nome_sala}
D = []
for t in ["Brancaccio Card - Stagione 2026-27", "Sala Umberto - Abbonamenti Stagione 26-27", "Abbonamenti e Card Teatro Ghione", "Carnet 5 spettacoli"]:
    if not ns["NON_SPETTACOLO"].search(t): D.append(f"non escluso: {t}")
for t in ["Le Quattro Stagioni di Vivaldi - solista Andrea Cardinale", "Assassinio sull'Orient Express", "Elodie - Palasport 2027"]:
    if ns["NON_SPETTACOLO"].search(t): D.append(f"escluso per sbaglio: {t}")
for a, b in [("Teatro dellOpera di Roma", "Teatro dell'Opera di Roma"), ("Stadio DallAra", "Stadio Dall'Ara"), ("Teatro Sala Umberto", "Teatro Sala Umberto"), ("DELLERA", "DELLERA")]:
    if ns["apostrofo"](a) != b: D.append(f"apostrofo: {a} → {ns['apostrofo'](a)}")
for x in D: print("FALLITA", x)
print("prova_ticketone_abbonamenti:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
