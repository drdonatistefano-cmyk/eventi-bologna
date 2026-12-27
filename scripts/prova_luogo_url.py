"""Prova (29/11/2026, rifatta il 3/12 per la pagina nuova): ogni pagina città legge ?luogo= (pulsante «Eventi qui» di Ach's
Places, con &modo=m mostre, s spettacoli, k club) e cade sulla ricerca se il luogo non ha eventi; legge anche ?cerca= (pagine
dei singoli spettacoli, lettere ai locali). Il funzionamento vero nel browser lo prova scripts/prova_pagine_scorri.py.
9/12/2026: dal 1f79f758 la pagina accetta tutte le sezioni (s k i m v c p), come prova anche prova_luogo_modo.py.
Uso: python3 scripts/prova_luogo_url.py"""
import glob, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
male = []
pagine = [p for p in [os.path.join(R, "index.html")] + sorted(glob.glob(os.path.join(R, "*", "index.html"))) if "window.ACH_PAGINA" in open(p, encoding="utf-8").read()]
if len(pagine) < 7:
    male.append(f"pagine del sito trovate: {len(pagine)} (attese 7)")
for p in pagine:
    t = open(p, encoding="utf-8").read()
    for pezzo in ('lq=(Q.get("luogo")||"").trim()', 'if(/^[skimvcp]$/.test(mq||""))stato.sez=mq', 'cq=(Q.get("cerca")||"").trim()',
                  'stato.vista="cerca";stato.q=cq', "completo(stato.citta).then(function(){if(ceLuogo())",
                  "stato.luogoAperto===nome)vistaLuogo(true)"):   # 27/12: il programma del luogo si completa oltre i 14 giorni;   # 3/12: se il luogo ha eventi solo più avanti, aspetta il resto dei dati (6/12: c'è anche ?apri= che aspetta allo stesso modo)
        if t.count(pezzo) != 1:
            male.append(f"{os.path.relpath(p, R)}: «{pezzo}» c'è {t.count(pezzo)} volte")
print("prova luogo url:", "ok" if not male else "\n".join(male))
sys.exit(1 if male else 0)
