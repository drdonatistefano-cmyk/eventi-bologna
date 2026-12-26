"""Prova di scripts/esplora_teatri.py (26/12/2026): conta solo le date future, sceglie le pagine col programma dello stesso sito e
non apre quelle che robots.txt vieta."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esplora_teatri as E

O = datetime.date(2026, 12, 26)
H = '<script>9 gennaio 2027</script><p>9 gennaio 2027 Gin Game</p><p>3 marzo 2025</p>{"startDate": "2027-04-02T21:00"}{"startDate": "2026-01-01"}'
assert E.date_future(H, O) == ["2027-01-09", "2027-04-02"], E.date_future(H, O)
C = ('<a href="/stagione-2026-2027/">Stagione</a><a href="/eventi">Eventi</a><a href="/privacy">Privacy eventi</a><a href="https://altro.it/stagione">Stagione</a>'
     '<a href="/stagione-2023-2024/">Stagione</a><a href="/contatti">Contatti</a><a href="/cartellone.pdf">Cartellone</a>')
assert E.collegamenti("https://www.t.it/", C) == ["https://www.t.it/stagione-2026-2027/", "https://www.t.it/eventi"], E.collegamenti("https://www.t.it/", C)

aperte = []
E.LS.permesso = lambda u: "eventi" not in u and "vietato" not in u
E.pagina = lambda u: aperte.append(u) or (C if u == "https://www.t.it/" else H + "<p>10 gennaio 2027 Closer</p>")
r = E.esplora({"nome": "T", "sito": "https://www.t.it/"})
assert r["esito"] == "letto" and r["pagine"][0][:2] == ["https://www.t.it/stagione-2026-2027/", 3] and "https://www.t.it/eventi" not in aperte and r["testo"], r
assert E.esplora({"nome": "V", "sito": "vietato.it"})["esito"] == "robots.txt vieta"
E.pagina = lambda u: ""
assert E.esplora({"nome": "M", "sito": "https://m.it"})["esito"] == "non risponde"
print("prova_esplora_teatri: riuscita")
