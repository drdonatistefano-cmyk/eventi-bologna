#!/usr/bin/env python3
"""Prova: nella ricerca, toccando un risultato si arriva proprio a quello.

19/12/2026 (Stefano): «in Tutta Italia cerco Picasso, tocco la mostra della Camera di Commercio di Bari
e mi porta a una mostra di Bologna». Il risultato toccato deve essere la prima scheda dell'elenco,
nella sua sezione, in Tutta Italia e nelle province.
"""
import os, subprocess, sys, time, urllib.request

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8797
PAGINE = ["", "milano/", "roma/", "bari/", "aosta/"]
PAROLE = ["Picasso", "Natale", "jazz", "teatro", "concerto"]

try:
    urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=1).close()
    raise SystemExit(f"ERRORE: la porta {PORTA} è già occupata da un altro server (rimasto da un'altra prova?)")
except SystemExit:
    raise
except Exception:
    pass
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    if srv.poll() is not None:
        raise SystemExit(f"ERRORE: il server locale sulla porta {PORTA} non è partito")
    try:
        urllib.request.urlopen(f"http://localhost:{PORTA}/", timeout=2).close()
        break
    except Exception:
        time.sleep(0.5)

err, provati = [], 0
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for pag in PAGINE:
            pg = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
            js = []
            pg.on("pageerror", lambda e: js.append(str(e)))
            pg.goto(f"http://localhost:{PORTA}/{pag}")
            pg.wait_for_function("document.querySelectorAll('.voce').length>0", timeout=20000)
            pg.wait_for_timeout(1500)
            for parola in PAROLE:
                for i in range(6):
                    pg.locator('nav.basso button[data-v="cerca"]').tap()
                    pg.wait_for_timeout(300)
                    pg.fill("#q", parola)
                    pg.wait_for_timeout(600)
                    r = pg.locator("#ris .risultato")
                    if r.count() <= i:
                        break
                    titolo = r.nth(i).locator("b").inner_text().strip()
                    sez = r.nth(i).locator("span").inner_text().split(" · ")[0].strip()
                    r.nth(i).tap()
                    pg.wait_for_timeout(700)
                    v = pg.locator(".voce")
                    primo = v.nth(0).inner_text() if v.count() else ""
                    on = pg.locator("#sezioni button.on, .sezioni button.on").all_inner_texts()
                    provati += 1
                    if titolo not in primo:
                        err.append(f"/{pag} «{parola}»: toccato «{titolo}», prima scheda «{primo[:90]!r}»")
                    elif on and not any(sez in o for o in on):
                        err.append(f"/{pag} «{parola}»: «{titolo}» è in {sez}, si apre la sezione {on}")
            if js:
                err.append(f"/{pag}: errori della pagina {js[:2]}")
            pg.close()
        b.close()
finally:
    srv.terminate()

for e in err:
    print("DIFETTO:", e)
print(f"prova_cerca_tocco: {provati} risultati toccati, {len(err)} difetti")
sys.exit(1 if err or not provati else 0)
