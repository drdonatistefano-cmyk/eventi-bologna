"""Prova (17/12/2026, Stefano: «a Roma non vedo la mostra di Raffaella Carrà, è in arrivo. Com'è possibile?»).
1. la riserva parte anche dopo ogni «Versioni dei dati» (svegliata ogni 2 ore dal timer di Cloudflare): gli orari di
   GitHub su questo repository partono con 9-17 ore di ritardo e un giro saltato restava fermo fino a sera;
2. la riserva rilancia dalle 7, non dalle 9;
3. arte.it si legge per tre mesi (corrente e due successivi), così le mostre in arrivo entrano prima."""
import os, re, sys, yaml
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = []
def prova(n, c):
    print(("ok    " if c else "FALLITA ") + n)
    if not c: F.append(n)
y = yaml.safe_load(open(os.path.join(R, ".github", "workflows", "riserva.yml"), encoding="utf-8"))
on = y.get(True) or y.get("on") or {}
wr = on.get("workflow_run") or {}
prova("riserva: parte alla fine di «Versioni dei dati»", "Versioni dei dati" in (wr.get("workflows") or []) and "completed" in (wr.get("types") or []))
nomi = [yaml.safe_load(open(os.path.join(R, ".github", "workflows", f), encoding="utf-8")).get("name")
        for f in os.listdir(os.path.join(R, ".github", "workflows")) if f.endswith(".yml")]
prova("il flusso «Versioni dei dati» esiste con questo nome", "Versioni dei dati" in nomi)
t = open(os.path.join(R, ".github", "workflows", "riserva.yml"), encoding="utf-8").read()
prova("riserva: rilancia dalle 7", "ora.hour < 7" in t and "ora.hour < 9" not in t)
prova("riserva: un giro alla volta", (y.get("concurrency") or {}).get("group") == "riserva")
s = open(os.path.join(R, "scripts", "eventi_auto.py"), encoding="utf-8").read()
prova("arte.it: tre mesi", "for k in range(3):" in s)
if F: print(f"{len(F)} prove fallite"); sys.exit(1)
print("prova_mostre_in_arrivo: riuscita")
