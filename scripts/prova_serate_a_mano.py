import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serate as S

tab = {"https://x/ev/1": "Ilario Alicante suona tutta la notte."}
r = [{"fonte": "https://x/ev/1", "descrizione": "Serata di musica elettronica all'Amnesia."},
     {"fonte": "https://x/ev/2", "descrizione": "Serata di musica elettronica al VOLT."}]
n = S.a_mano(r, tab)
ok = n == 1 and r[0]["descrizione"].startswith("Ilario") and r[1]["descrizione"].endswith("VOLT.")
print("prova_serate_a_mano: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
