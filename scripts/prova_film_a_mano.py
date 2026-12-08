import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_a_mano as FM
tab = {"iswear": {"genere": "Drammatico", "regia": "Kirk Jones"}, "hen": {"genere": "Drammatico", "solo_se": "gallina"}}
d = {"sale": [{"film": [{"titolo": "I Swear"}, {"titolo": "Hen - Storia di una Gallina"}, {"titolo": "Henry"}, {"titolo": "I Swear", "genere": "Commedia"}]}]}
FM.applica(d, tab)
f = d["sale"][0]["film"]
ok = f[0]["regia"] == "Kirk Jones" and f[1]["genere"] == "Drammatico" and "genere" not in f[2] and f[3]["genere"] == "Commedia"
# 8/12/2026: «Dom» vale solo per «Dom», non per «Domus Aurea»; i film gemelli delle altre città riempiono i campi vuoti
_t = {"dom": {"genere": "Documentario", "esatto": True}}
assert FM.cerca("Dom", _t) and not FM.cerca("Domus Aurea", _t), "titolo esatto"
_a = {"sale": [{"film": [{"titolo": "Il film X", "genere": "Drammatico", "regia": "Tizio"}]}]}
_b = {"sale": [{"film": [{"titolo": "IL FILM X!", "genere": "", "regia": ""}]}]}
assert FM.gemelli([_a, _b]) == 2 and _b["sale"][0]["film"][0]["regia"] == "Tizio", "gemelli"
print("prova_film_a_mano: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
