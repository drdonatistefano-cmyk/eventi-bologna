#!/usr/bin/env python3
"""Prova della misura di velocità quando una pagina non si apre (4/12/2026, Cobra).

Il 4/12 i giri di velocita.yml sono stati annullati a 40 minuti: per ogni pagina che non si apriva si facevano 6
tentativi da 90 secondi e il registro non diceva che cosa arrivava al browser. Ora: un solo tentativo, il registro dice
titolo e inizio del testo ricevuto, le altre prove della pagina si saltano. Non serve il browser: oggetti finti.
Uso: python3 scripts/prova_velocita_salti.py"""
import io
import os
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import velocita as V
except ImportError as e:   # playwright manca: la prova si salta e lo dice
    print("prova_velocita_salti: saltata (" + str(e) + ")")
    sys.exit(0)

ok = True


def guarda(cond, testo):
    global ok
    print(("ok  " if cond else "NO  ") + testo)
    ok = ok and bool(cond)


class Pagina:
    def __init__(self):
        self.aperture = 0

    def add_init_script(self, *_):
        pass

    def title(self):
        return "Just a moment..."

    def evaluate(self, _):
        return "Verifying you are human. This may take a few seconds."


class Contesto:
    def __init__(self, conta):
        self.conta = conta

    def new_page(self):
        self.conta["pagine"] += 1
        return Pagina()

    def close(self):
        pass


conta = {"pagine": 0}
vecchi = (V.contesto, V.prepara, V.apri)
try:
    V.contesto = lambda b, telefono=True: Contesto(conta)
    V.prepara = lambda c, pg, rete, cpu: None
    def apri_rotta(pg, s, url, p):
        raise TimeoutError("Page.wait_for_function: Timeout 90000ms exceeded.")
    V.apri = apri_rotta
    buf = io.StringIO()
    with redirect_stdout(buf):
        r = V.apertura(None, {"nome": "Events", "base": "https://achevents.com/"}, "guida", {"url": ""}, "4G", 4, giri=3)
    testo = buf.getvalue()
finally:
    V.contesto, V.prepara, V.apri = vecchi

guarda(r == {"errore": "la pagina non si e' aperta"}, "pagina che non si apre: errore come prima")
guarda(conta["pagine"] == 1, f"un solo tentativo invece di uno per giro (tentativi: {conta['pagine']})")
guarda("Just a moment" in testo and "Verifying you are human" in testo, "il registro dice che cosa ha ricevuto il browser")
guarda(V.giudizio({"prima visita 4G": r})["insieme"] == "grigio", "giudizio grigio con le altre prove saltate")

print("prova_velocita_salti:", "TUTTO OK" if ok else "FALLITA")
sys.exit(0 if ok else 1)
