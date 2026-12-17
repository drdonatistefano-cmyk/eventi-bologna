"""Prova (17/12/2026, Stefano: «a Roma non vedo la mostra di Raffaella Carrà, è in arrivo. Com'è possibile?»).
1. la riserva parte anche dopo ogni «Versioni dei dati» (svegliata ogni 2 ore dal timer di Cloudflare): gli orari di
   GitHub su questo repository partono con 9-17 ore di ritardo e un giro saltato restava fermo fino a sera;
2. la riserva rilancia dalle 7, non dalle 9;
3. arte.it si legge per tre mesi (corrente e due successivi), così le mostre in arrivo entrano prima;
4. (Stefano 08:58 «fai in modo che gli aggiornamenti settimanali recepiscano le nuove fonti») le pagine nazionali di arte.it
   dei prossimi 90 giorni, una volta per giro; cosedicasa per regione se la pagina della provincia non c'è più."""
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
# 4. pagine nazionali di arte.it (scripts/arte_aperture.py): stesso riquadro delle pagine della provincia
import datetime, json as _j
sys.path.insert(0, os.path.join(R, "scripts"))
import arte_aperture as AA
def riquadro(href, tit, data, occ):
    return (f'<a href="{href}" class="link_mostre_list"><span class="data">{data}</span>'
            f'<span class="occhiello">{occ}</span><h3>{tit}</h3><span class="sommario">x</span></a>')
pagine = {"2026/12/17": riquadro("/calendario-arte/lucca/mostra-giappone-1", "GIAPPONE. Manga, Geisha e Samurai",
                                 "Dal 16 Gennaio 2027 al 6 Giugno 2027", "Lucca | Palazzo Guinigi")
                        + riquadro("/calendario-arte/roma/mostra-finita-2", "Finita", "Dal 1 Gennaio 2026 al 1 Marzo 2026", "Roma | MAXXI"),
          "2026/12/18": riquadro("/calendario-arte/lucca/mostra-giappone-1", "GIAPPONE. Manga, Geisha e Samurai",
                                 "Dal 16 Gennaio 2027 al 6 Giugno 2027", "Lucca | Palazzo Guinigi")}
prendi = lambda u: pagine.get("/".join(u.rstrip("/").split("/")[-3:]))
r = AA.leggi(3, oggi=datetime.date(2026, 12, 17), prendi=prendi, pausa=0)
prova("pagine nazionali: la mostra di Lucca entra una volta sola", [m["titolo"] for m in r["mostre"]] == ["GIAPPONE. Manga, Geisha e Samurai"])
prova("pagine nazionali: città e sede lette", r["mostre"] and r["mostre"][0]["citta"] == "Lucca" and r["mostre"][0]["sede"] == "Palazzo Guinigi")
prova("pagine nazionali: le mostre finite restano fuori", all(m["titolo"] != "Finita" for m in r["mostre"]))
prova("pagine nazionali: una pagina che non risponde si conta", r["pagine_non_lette"] == 1)
y2 = yaml.safe_load(open(os.path.join(R, ".github", "workflows", "eventi_auto.yml"), encoding="utf-8"))
prova("flusso settimanale: passo «aperture» prima delle province", "aperture" in y2["jobs"] and "aperture" in y2["jobs"]["leggi"]["needs"])
prova("flusso settimanale: le province si leggono anche se «aperture» non riesce", "!cancelled()" in str(y2["jobs"]["leggi"].get("if")))
prova("arte(): legge dati/arte_aperture.json", "arte_aperture.json" in s)
prova("cosedicasa: se la provincia dà 404 si legge la regione", "/mostre/regione/" in s)

# 5. stessa mostra con due titoli (MAXXI, 17/12/2026)
import regole_auto as RA5
t1 = {"villaggio", "olimpico", "roma", "mondo", "300", "000", "mq"}
t2 = {"villaggio", "olimpico", "roma", "mondo", "trecentomila", "metri", "quadri"}
dove = ("MAXXI Museo nazionale delle arti del XXI secolo", "2026-12-18", "2027-04-25")
prova("doppione: stessa sede e date, titoli simili", RA5.stessa_mostra(t1, t2, dove, dove))
prova("doppione: titoli simili ma altra sede restano due", not RA5.stessa_mostra(t1, t2, dove, ("Altra sede",) + dove[1:]))
prova("doppione: titoli quasi uguali sempre uno", RA5.stessa_mostra({"giappone", "manga", "geisha"}, {"giappone", "manga", "geisha", "samurai"}, dove, ("x", "", "")))
prova("doppione: mostre diverse nella stessa sede restano due", not RA5.stessa_mostra({"geopolitica", "architettura", "avamposti"}, t1, dove, dove))

if F: print(f"{len(F)} prove fallite"); sys.exit(1)
print("prova_mostre_in_arrivo: riuscita")
