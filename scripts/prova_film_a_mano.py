import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_a_mano as FM
tab = {"iswear": {"genere": "Drammatico", "regia": "Kirk Jones"}, "hen": {"genere": "Drammatico", "solo_se": "gallina"}}
d = {"sale": [{"film": [{"titolo": "I Swear"}, {"titolo": "Hen - Storia di una Gallina"}, {"titolo": "Henry"}, {"titolo": "I Swear", "genere": "Commedia"}]}]}
FM.applica(d, tab)
f = d["sale"][0]["film"]
ok = f[0]["regia"] == "Kirk Jones" and f[1]["genere"] == "Drammatico" and "genere" not in f[2] and f[3]["genere"] == "Commedia"
print("prova_film_a_mano: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
