#!/usr/bin/env python3
"""Chi ha chiesto di non comparire non rientra da nessuna fonte (nomi inventati)."""
import datetime, json, os, subprocess, sys, tempfile
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
import non_vogliono as N
el = {N.chiave_luogo("teatro dell'Esempio", "Genova"), N.chiave_dominio("https://www.esempio-teatro.org/x")}
ok = True
def prova(nome, vero):
    global ok; ok &= bool(vero); print("OK  " if vero else "NO  ", nome)
prova("stesso luogo scritto in altro modo", N.escluso({"luogo": "Teatro dell’Esempio", "citta": "Genova"}, el))
prova("altra fonte, stesso luogo", N.escluso({"luogo": "Teatro Esempio", "citta": "GENOVA", "fonte": "https://altro.it"}, el))
prova("stesso sito, altro luogo", N.escluso({"luogo": "Sala X", "citta": "Genova", "fonte": "https://esempio-teatro.org/e/1"}, el))
prova("mostra (campo sede)", N.escluso({"sede": "Teatro dell'Esempio", "citta": "Genova"}, el))
prova("stesso nome in un altro comune resta", not N.escluso({"luogo": "Teatro dell'Esempio", "citta": "Vicenza"}, el))
prova("gli altri restano", not N.escluso({"luogo": "Teatro Stabile", "citta": "Genova", "fonte": "https://stabile.it"}, el))
prova("l'elenco vero si legge", len(N.leggi()) >= 2)
testo = open(os.path.join(QUI, "aggiorna.py"), encoding="utf-8").read()
prova("aggiorna.py lo usa per eventi e mostre", testo.count("_NV.escluso(") == 2)
sys.exit(0 if ok else 1)
