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
assert I.da_nominatim({"road": "Via Sant'Alenixedda", "city": "Casteddu/Cagliari"}, "Cagliari")["via"]
assert I.da_nominatim({"road": "Piazza Walther", "city": "Bozen - Bolzano"}, "Bolzano")["via"]
print("prova_indirizzi_dal_punto: riuscita")
