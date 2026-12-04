"""Prova: tasto WhatsApp nello Scorri di Events (4/12/2026, Stefano «se manca metti»).
Ogni pagina generata ha la funzione waEv, il tasto nella scheda che scorre e quello dell'elenco."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
err = []
for f in ["scorri/index.html", "index.html", "milano/index.html", "modena/index.html", "firenze/index.html",
          "ferrara/index.html", "ravenna/index.html", "forli-cesena/index.html"]:
    t = (R / f).read_text(encoding="utf-8")
    if t.count("function waEv(") != 1:
        err.append(f"{f}: manca la funzione waEv (o è doppia)")
    if 'class="tasto wa"' not in t:
        err.append(f"{f}: manca il tasto WhatsApp nella scheda che scorre")
    if 'class="va wa"' not in t:
        err.append(f"{f}: manca il tasto WhatsApp nell'elenco")
    if "https://wa.me/?text=" not in t:
        err.append(f"{f}: il tasto non porta a wa.me")
if err:
    print("\n".join(err)); print(f"prova_whatsapp: {len(err)} errori"); sys.exit(1)
print("prova_whatsapp: tutto bene")
