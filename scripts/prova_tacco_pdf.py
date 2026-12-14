"""Prova (14/12/2026) del lettore «tacco_pdf» (pagina «Stampa gli eventi» del Tacco di Bacco per città), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS
U = "https://iltaccodibacco.it/vercelli/pdf/"
H = """<div>Vercelli, Giovedì 22 ottobre 2026</div>
<p>Venerdì 13 novembre 2026 / 21:00</p><p>Casale Monferrato, Teatro Municipale</p><p>Osvaldo Poli - L&apos;adolescenza non è una malattia</p><p>Teatro</p><p>Info: 0142 444314</p>
<p>Sabato 21 novembre 2026 / 21:00</p><p>Vercelli, Teatro Civico di Vercelli</p><p>Lo Schiaccianoci</p><p>Danza</p><p>Info: 0161 255544</p>
<p>Sabato 12 dicembre 2026 / 21:00</p><p>Vercelli, Teatro Civico di Vercelli</p><p>Federico Colli – Crossing borders</p><p>Classica, lirica, sinfonica</p><p>Info: 0161 255544</p>
<p>dal 26 novembre al 5 dicembre 2026</p><p>Vercelli, Arca</p><p>Una mostra</p><p>Arte e fotografia</p>
<p>Domenica 6 dicembre 2026</p><p>Vercelli, Piazza Cavour</p><p>Mercatino di Natale</p><p>Enogastronomia, Folklore e tradizioni</p>
<p>Saturday, November 21st 2026 / 09:00 PM</p><p>Location: Vercelli, Teatro Civico</p><p>Lo Schiaccianoci</p>"""
ev = LS.m_tacco_pdf({"url": U, "citta": "vc"}, pagine={U: H})
ok = True
def atteso(nome, a, b):
    global ok
    if a != b: ok = False; print("SBAGLIATO:", nome, a, "invece di", b)
atteso("eventi tenuti (solo Vercelli, solo spettacoli)", [e["titolo"] for e in ev], ["Lo Schiaccianoci", "Federico Colli – Crossing borders"])
atteso("data e ora", (ev[0]["data"], ev[0]["ora"]), ("2026-11-21", "21:00"))
atteso("luogo e comune", (ev[0]["luogo"], ev[0]["comune"], ev[0]["sede"]), ("Teatro Civico di Vercelli", "Vercelli", "Teatro Civico di Vercelli, Vercelli"))
atteso("genere dalla categoria", [(e["genere"], e["tipo_genere"]) for e in ev], [("Teatro", "Danza"), ("Classica", "")])
atteso("metodo registrato", LS.METODI.get("tacco_pdf") is LS.m_tacco_pdf, True)
print("tutto giusto" if ok else "ci sono errori"); sys.exit(0 if ok else 1)
