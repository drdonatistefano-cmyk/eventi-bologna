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
# 6/12/2026 (Stefano: «il link che mandiamo non è quello di achevents ma quello diretto della mostra»): il messaggio porta
# ad Achevents (?apri=…) e quel link apre la guida proprio su quella mostra o su quel film; niente siti esterni per le mostre
try:
    import subprocess, time, urllib.parse
    from playwright.sync_api import sync_playwright
    # 8/12/2026 (Cobra): se la porta risponde già, è un server rimasto da un'altra prova: si dice subito
    # invece di provare il sito sbagliato
    try:
        import urllib.request as _ur
        _ur.urlopen("http://localhost:8893/", timeout=1).close()
        raise SystemExit("ERRORE: la porta 8893 è già occupata da un altro server (rimasto da un'altra prova?)")
    except SystemExit:
        raise
    except Exception:
        pass
    srv = subprocess.Popen([sys.executable, "-m", "http.server", "8893"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # 8/12/2026 (Cobra, REGOLE 12.20): nel giro notturno, con il carico, un secondo fisso non bastava al server per partire
    # (prova_scorri di Dinners, 6/12): si aspetta che risponda, fino a 30 s; se il server si ferma (porta occupata) lo si dice
    import urllib.request as _ur
    for _ in range(60):
        if srv.poll() is not None:
            raise SystemExit("ERRORE: il server locale sulla porta 8893 non è partito (porta già occupata da un'altra prova?)")
        try:
            _ur.urlopen("http://localhost:8893/", timeout=2).close()
            break
        except Exception:
            time.sleep(0.5)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            for cart, sez in (("ravenna/", "Mostre"), ("milano/", "Cinema")):
                pg.goto(f"http://localhost:8893/{cart}"); pg.wait_for_timeout(2500)
                pg.evaluate("(s)=>{const b=[...document.querySelectorAll('#sezioni button')].find(b=>b.textContent.includes(s));b.click()}", sez)
                pg.wait_for_timeout(600)
                pg.evaluate("()=>{const t=[...document.querySelectorAll('#tempo button')].find(b=>/^(Tutte|Tutto)$/.test(b.textContent.trim()));t&&t.click()}")
                pg.wait_for_timeout(500)
                v = pg.evaluate("()=>{const a=document.querySelector('.voce');return a?[a.querySelector('h4').textContent,a.querySelector('a.va.wa').href]:null}")
                if not v:
                    err.append(f"{cart} {sez}: nessuna scheda"); continue
                testo = urllib.parse.unquote(v[1].split("text=", 1)[1])
                link = [w for w in testo.split() if "achevents.com" in w]
                if not link or "?apri=" not in link[-1] and "/evento/" not in link[-1]:
                    err.append(f"{cart} {sez}: il messaggio non porta alla scheda su Achevents: {testo[-160:]!r}"); continue
                if sez == "Mostre" and "🎟" in testo:
                    err.append(f"{cart} {sez}: il messaggio di una mostra porta ancora un sito esterno")
                q = link[-1].split("?", 1)[1]
                pg.goto(f"http://localhost:8893/{cart}?{q}"); pg.wait_for_timeout(3500)
                h2 = pg.evaluate("()=>{const F=document.getElementById('flusso');if(!F)return '';const t=F.getBoundingClientRect().top;const c=[...F.querySelectorAll('.carta')].find(c=>Math.abs(c.getBoundingClientRect().top-t)<50);return c?c.querySelector('h2').textContent:''}")
                if h2.strip() != v[0].strip():
                    err.append(f"{cart} {sez}: il link ?{q} apre «{h2}» invece di «{v[0]}»")
            b.close()
    finally:
        srv.terminate()
except ImportError:
    pass
if err:
    print("\n".join(err)); print(f"prova_whatsapp: {len(err)} errori"); sys.exit(1)
print("prova_whatsapp: tutto bene")
