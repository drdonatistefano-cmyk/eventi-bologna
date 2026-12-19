"""Prova dell'anteprima «Serate speciali» nella guida vera (1/12/2026, Stefano 18:55).
La scheda del locale entra SOLO con ?sv=1 e un nome; ogni pagina di città la porta (citta.py); la pagina serate-speciali
manda alla guida della provincia giusta. Uso: python3 scripts/prova_serate_anteprima.py"""
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
err = []
for f in ["index.html", "milano/index.html", "modena/index.html", "firenze/index.html", "ravenna/index.html",
          "ferrara/index.html", "forli-cesena/index.html"]:
    t = (R / f).read_text(encoding="utf-8")
    # 3/12/2026: le pagine del sito sono quelle nuove (scripts/pagine_scorri.py); l'anteprima ?sv=1 c'è anche lì
    if 'Q.get("sv")==="1"' not in t:
        err.append(f"{f}: manca l'anteprima ?sv=1")
    if 'if(a.id==="sv"||b.id==="sv")return' not in t:   # 3/12/2026: l'avviso dice «la prima dell'elenco»: l'ordine per ora non la sposta
        err.append(f"{f}: la serata d'anteprima deve restare la prima dell'elenco")
    if "seguici su TikTok" not in t:   # 2/12/2026 «pubblica» di Stefano; perso il 3/12 col passaggio alla pagina nuova
        err.append(f"{f}: manca il link TikTok nel piede")
    if t.count("d.z.unshift(SV)") != 1:   # 3/12/2026: la mette costruisci() (anche dopo il resto dei dati); dal 18/12 (Serate, «pubblica» di Stefano 20:45) va nella sezione Serate
        err.append(f"{f}: la scheda dell'anteprima deve entrare una volta sola")
s = (R / "serate-speciali/index.html").read_text(encoding="utf-8")
paths = dict(re.findall(r'(BO|MI|RA|FE|MO|FC|FI):"([^"]+)"', s))
for sig, cart in {"MI": "milano", "RA": "ravenna", "FE": "ferrara", "MO": "modena", "FC": "forli-cesena", "FI": "firenze"}.items():
    if paths.get(sig) != f"/{cart}/?" or not (R / cart / "index.html").exists():
        err.append(f"serate-speciali: provincia {sig} non porta a /{cart}/")
if paths.get("BO") != "/?citta=bo&":
    err.append("serate-speciali: Bologna deve portare a /?citta=bo")
if "qui la vostra" in (R / "eventi.js").read_text(encoding="utf-8"):
    err.append("eventi.js: la serata d'anteprima non deve stare nei dati veri")
print("\n".join(err) or "prova_serate_anteprima: tutto bene")
sys.exit(1 if err else 0)
