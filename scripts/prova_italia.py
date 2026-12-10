"""Prova di italia.py (10/12/2026): due province finte, gli id con la cartella davanti, Bologna come «bologna», le province
spente fuori, i file riscritti solo se cambiano."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import italia as I  # noqa: E402

ERR = []


def prova(nome, ok):
    print(("ok " if ok else "FALLITA ") + nome)
    if not ok:
        ERR.append(nome)


with tempfile.TemporaryDirectory() as t:
    os.makedirs(os.path.join(t, "milano"))
    open(os.path.join(t, "eventi.js"), "w").write('window.EVENTI_DATA={"aggiornato":"2026-12-09","eventi":[{"id":"e001","titolo":"A"}]};\n')
    open(os.path.join(t, "milano", "eventi.js"), "w").write('window.EVENTI_DATA={"aggiornato":"2026-12-10","eventi":[{"id":"e001","titolo":"B"}]};\n')
    open(os.path.join(t, "milano", "mostre.js"), "w").write('window.MOSTRE_DATA={"mostre":[{"id":"m1"}]};\n')
    u = I.unisci(t, ["bo", "mi"])
    ev = u["eventi.js"][1]
    prova("gli eventi delle due province ci sono tutti", [x["titolo"] for x in ev["eventi"]] == ["A", "B"])
    prova("gli id hanno la cartella davanti (Bologna = bologna)", [x["id"] for x in ev["eventi"]] == ["bologna-e001", "milano-e001"])
    prova("la data di aggiornamento è la più recente", ev["aggiornato"] == "2026-12-10")
    prova("le mostre di Milano ci sono", [x["id"] for x in u["mostre.js"][1]["mostre"]] == ["milano-m1"])
    prova("i file che mancano danno una lista vuota", u["cinema.js"][1]["sale"] == [])
    prova("una provincia spenta resta fuori", len(I.unisci(t, ["mi"])["eventi.js"][1]["eventi"]) == 1)
    prova("la prima volta si scrivono i file", "eventi.js" in I.scrivi(t, ["bo", "mi"]))
    prova("la seconda volta non cambia niente", I.scrivi(t, ["bo", "mi"]) == [])
    s = open(os.path.join(t, "italia", "eventi.js")).read()
    prova("il file si legge come gli altri", s.startswith("window.EVENTI_DATA=") and json.loads(s[s.index("{"):s.rindex("}") + 1])["eventi"][1]["id"] == "milano-e001")

print("prova_italia:", "riuscita" if not ERR else f"{len(ERR)} prove fallite")
sys.exit(1 if ERR else 0)
