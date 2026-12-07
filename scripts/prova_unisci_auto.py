"""Prova (7/12/2026) di scripts/unisci_auto.py, la raccolta della lettura automatica fatta in parallelo: i file di ogni città
vanno al loro posto, le memorie in comune si uniscono senza perdere voci, le città fallite si segnalano."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unisci_auto as U
D = []
t = tempfile.mkdtemp(); rad = os.path.join(t, "repo"); arr = os.path.join(t, "arrivi"); out = os.path.join(t, "out")
for p in (rad + "/dati", rad + "/piacenza", arr + "/citta-pc/piacenza", arr + "/citta-pc/dati", arr + "/citta-bo/dati", out): os.makedirs(p, exist_ok=True)
json.dump({"vecchio": "Rock"}, open(rad + "/dati/generi_artisti.json", "w"))
open(arr + "/citta-pc/piacenza/eventi.js", "w").write("window.EVENTI_DATA={};")
json.dump({"A": "Jazz"}, open(arr + "/citta-pc/dati/generi_artisti.json", "w"))
json.dump({"B": "Pop"}, open(arr + "/citta-bo/dati/generi_artisti.json", "w"))
open(arr + "/citta-pc/esito_pc.txt", "w").write("success\n"); open(arr + "/citta-bo/esito_bo.txt", "w").write("failure\n")
sal, fal = U.unisci(arr, rad, out)
if not os.path.exists(rad + "/piacenza/eventi.js"): D.append("eventi di Piacenza non copiati")
g = json.load(open(rad + "/dati/generi_artisti.json"))
if g != {"vecchio": "Rock", "A": "Jazz", "B": "Pop"}: D.append(f"memorie unite male: {g}")
if fal != ["bo"]: D.append(f"città fallite: {fal}")
if "piacenza/eventi.js" not in open(out + "/file_da_salvare.txt").read(): D.append("elenco dei file da salvare")
for x in D: print("FALLITA", x)
print("prova_unisci_auto:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
