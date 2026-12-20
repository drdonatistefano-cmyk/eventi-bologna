#!/usr/bin/env python3
"""Prova: «Qui vicino» / «Vicino a me» sceglie la provincia in cui si è (quella del comune più vicino), non il capoluogo più vicino.

20/12/2026 (Stefano a Solarolo: «mi manda nella provincia di Forlì-Cesena; Solarolo è in provincia di Ravenna e Faenza è più vicina»).
Forlì è a 20 km da Solarolo, Ravenna a 35: col capoluogo più vicino si sbagliava. Si provano comuni di confine, all'apertura della
pagina principale e dal menu delle province.
"""
import json, os, subprocess, sys, time, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8798
err = []

# il file dei comuni: tutte le province della guida ci sono
sys.path.insert(0, os.path.join(R, "scripts"))
import citta_cfg as CC
J = json.load(open(os.path.join(R, "dati", "comuni_punti.json"), encoding="utf-8"))
mancano = sorted({k.upper() for k in CC.TUTTE} - set(J["p"]))
if mancano: err.append(f"comuni_punti.json: mancano le province {mancano}")
if sum(len(v) for v in J["p"].values()) // 2 < 7500: err.append("comuni_punti.json: meno di 7.500 comuni")
# nessun comune lontano dalla sua provincia (omonimi finiti nella provincia sbagliata); Lampedusa e Linosa sono lontane davvero
import math
for s, a in J["p"].items():
    pts = [(a[i], a[i + 1]) for i in range(0, len(a), 2)]
    cla = sum(p[0] for p in pts) / len(pts); clo = sum(p[1] for p in pts) / len(pts)
    for p in pts:
        if math.hypot(p[0] - cla, (p[1] - clo) * 0.72) > 1.3 and not (s == "AG" and p[0] < 36): err.append(f"comuni_punti.json: {s} ha un comune in {p}, lontano dalla provincia")

srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    try:
        urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close(); break
    except Exception:
        time.sleep(0.5)
LUOGHI=[("Solarolo",44.3602,11.8438,"Ravenna"),("Faenza",44.2856,11.8834,"Ravenna"),("Lugo",44.4206,11.9097,"Ravenna"),("Castel Bolognese",44.3197,11.7990,"Ravenna"),
        ("Imola",44.3530,11.7146,"Bologna"),("Cesena",44.1391,12.2431,"Forlì-Cesena"),("Rolo",44.8868,10.8582,"Reggio Emilia"),("Bologna",44.4949,11.3426,"Bologna"),("Cervia",44.2600,12.3560,"Ravenna"),
        # comuni omonimi (20/12/2026): Livo e Peglio esistono in due province
        ("Livo (Como)",46.168,9.304,"Como"),("Livo (Trento)",46.405,11.019,"Trento"),("Peglio (Como)",46.16,9.295,"Como"),("Peglio (Pesaro)",43.696,12.496,"Pesaro")]
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for nome, la, lo, att in LUOGHI:
            for modo in ("apertura", "menu"):
                ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True,
                                    geolocation={"latitude": la, "longitude": lo}, permissions=["geolocation"])
                pg = ctx.new_page(); js = []; pg.on("pageerror", lambda e: js.append(str(e)))
                if modo == "apertura":
                    pg.goto(f"http://localhost:{PORTA}/"); pg.wait_for_timeout(6000)
                else:
                    pg.goto(f"http://localhost:{PORTA}/italia/"); pg.wait_for_timeout(3000)
                    pg.get_by_role("button", name="Cambia provincia").click(); pg.wait_for_timeout(600)
                    pg.locator("button", has_text="Qui vicino").first.click(); pg.wait_for_timeout(4000)
                got = pg.get_by_role("button", name="Cambia provincia").inner_text().replace("\n", " ")
                if att not in got: err.append(f"{nome} ({modo}): si apre «{got.strip()}», doveva essere {att}")
                if js: err.append(f"{nome} ({modo}): errori della pagina {js[:1]}")
                ctx.close()
        b.close()
finally:
    srv.terminate()

for e in err: print("DIFETTO:", e)
print(f"prova_vicino_provincia: {len(LUOGHI) * 2} prove, {len(err)} difetti")
sys.exit(1 if err else 0)
