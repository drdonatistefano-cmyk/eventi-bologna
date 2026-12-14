"""Prova (14/12/2026) del metodo «righe» di locali_sito.py: stagione scritta a righe (Teramo), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS  # noqa: E402
U = "https://www.primoriccitelli.it/spettacoli.asp"
H = ('<div><h3>Quando scende la notte</h3><p>Stefania Rocca, Franco Castellano</p><p>martedì 19 gennaio 2027 ore 20:30</p>'
     '<p>Aula Magna Università degli Studi di Teramo</p></div><div><h3>Rotto</h3><p>x</p><p>martedì 31 febbraio 2027 ore 20:30</p></div>')
r = LS.m_righe({"url": U}, pagine={U: H})
assert [(x["titolo"], x["data"], x["ora"], x["sede"]) for x in r] == [("Quando scende la notte – Stefania Rocca, Franco Castellano", "2027-01-19", "20:30",
                                                                      "Aula Magna Università degli Studi di Teramo")], r
print("prova_righe: riuscita")
