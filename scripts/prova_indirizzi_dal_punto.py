"""Prova di indirizzi_dal_punto (12/12/2026): l'indirizzo dal punto vale solo con la via e il comune del luogo; un numero
strano si toglie; un comune diverso non dà indirizzo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indirizzi_dal_punto as I
a = {"road": "Via Roma", "house_number": "12", "postcode": "00100", "city": "Roma"}
assert I.da_nominatim(a, "Roma")["civico"] == "12"
assert I.da_nominatim({**a, "house_number": "2an01"}, "Roma")["civico"] == ""
assert I.da_nominatim(a, "Napoli") is None
assert I.da_nominatim({"house_number": "3", "city": "Roma"}, "Roma") is None
assert I.da_nominatim({"road": "Corso Italia", "village": "Pallanza", "town": "Verbania"}, "Verbania")["via"] == "Corso Italia"
# 17/12/2026: nel flusso l'indirizzo dal punto viene per primo ed è salvato subito, anche se un passo dopo si ferma
import yaml
y = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "workflows", "indirizzi_luoghi.yml"), encoding="utf-8"))
passi = y["jobs"]["indirizzi"]["steps"]
testo = [str(p.get("run", "")) for p in passi]
i_punto = next(i for i, t in enumerate(testo) if "indirizzi_dal_punto.py" in t)
i_prov = next(i for i, t in enumerate(testo) if "indirizzi_luoghi.py" in t)
assert i_punto < i_prov, "l'indirizzo dal punto deve venire prima di Overpass"
assert any("spingi.sh" in testo[j] for j in range(i_punto + 1, i_prov)), "si salva subito dopo l'indirizzo dal punto"
assert all(p.get("if") == "always()" for p in passi if "spingi.sh" in str(p.get("run", ""))), "i salvataggi valgono anche se un passo si ferma"
assert passi[i_punto].get("timeout-minutes") and passi[i_prov].get("timeout-minutes"), "ogni passo lungo ha un tempo massimo"
# 18/12/2026: «Salva 2» del 17/12 non ha salvato («cannot pull with rebase: You have unstaged changes»): file di Overpass
# cambiati ma non aggiunti; il pull deve mettere da parte e riprendere le modifiche non salvate
assert "--autostash" in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spingi.sh"), encoding="utf-8").read(), "il pull dei salvataggi usa --autostash"
print("prova_indirizzi_dal_punto: riuscita")
