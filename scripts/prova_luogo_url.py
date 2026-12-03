"""Prova (29/11/2026): ogni pagina città legge ?luogo= (pulsante «Eventi qui» di Ach's Places) dopo la preparazione
della pagina (setTimeout) e cade sulla ricerca se il luogo non ha eventi. Uso: python3 scripts/prova_luogo_url.py"""
import glob, sys
male = []
for p in ["guida.html"] + sorted(glob.glob("*/guida.html")):
    t = open(p, encoding="utf-8").read()
    if 'get("cerca")' not in t:
        continue  # pagine non guida (chi-siamo, privacy...)
    for pezzo in ('l=q.get("luogo")', 'setMode(m);if(ALL.some(e=>e.luogo===l))openVenue(l)', "setTimeout(()=>{const q=new URLSearchParams"):
        if t.count(pezzo) != 1:
            male.append(f"{p}: «{pezzo}» c'è {t.count(pezzo)} volte")
print("prova luogo url:", "ok" if not male else "\n".join(male))
sys.exit(1 if male else 0)
