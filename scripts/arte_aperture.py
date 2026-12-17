"""Le mostre che aprono nei prossimi giorni in tutta Italia, dalle pagine nazionali di arte.it (17/12/2026).

Stefano 17/12 08:00 e 08:58: «A Roma non vedo la mostra della Carrà… rifai una ricerca su tutta Italia per capire come gestire le
fonti e metterle dentro» · «fai in modo che gli aggiornamenti settimanali recepiscono le nuove fonti e logiche».
Le pagine di arte.it per provincia e mese sono incomplete: «GIAPPONE. Manga, Geisha e Samurai» (Lucca, Palazzo Guinigi, dal
16/01/2027) è nelle pagine nazionali ma non in quella di Lucca di gennaio. Le pagine nazionali di un giorno
(https://www.arte.it/calendario-arte/AAAA/MM/GG/) hanno lo stesso riquadro («Dal … al …», «Città | Sede», titolo) e
mostrano le mostre che aprono quel giorno: si leggono una volta sola per giro, per GIORNI giorni, e ogni provincia prende le
sue (scripts/eventi_auto.py, arte()). Scrive dati/arte_aperture.json.

Uso: python3 scripts/arte_aperture.py [--giorni 90]   (nel flusso «Eventi e mostre automatici», passo «aperture»)
Prova: scripts/prova_mostre_in_arrivo.py"""
import datetime, json, os, sys, time, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
import regole_auto as RA  # noqa: E402

UA = "Mozilla/5.0 (compatible; AchEventsBot/1.0; +https://achevents.com)"
GIORNI = 90


def pagina(u, tent=2):
    for i in range(tent):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "it"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:   # muto per la pagina: si conta in «errori» e si va avanti
            ultimo = str(e)[:120]
            time.sleep(3 * (i + 1))
    return None


def unisci(blocchi, visti, oggi):
    """Tiene i riquadri nuovi (per indirizzo) di mostre non finite."""
    nuovi = []
    for b in blocchi:
        if b["href"] in visti or b["fine"] < oggi:
            continue
        visti.add(b["href"]); nuovi.append(b)
    return nuovi


def leggi(giorni=GIORNI, oggi=None, prendi=pagina, pausa=1.2):
    oggi = oggi or datetime.date.today()
    visti, tutte, errori, motivi = set(), [], 0, {}
    for k in range(giorni):
        d = oggi + datetime.timedelta(days=k)
        s = prendi(f"https://www.arte.it/calendario-arte/{d.year}/{d.month:02d}/{d.day:02d}/")
        if not s:
            errori += 1
            continue
        blocchi, m = RA.arte_blocchi(s)
        for x, n in m.items():
            motivi[x] = motivi.get(x, 0) + n
        tutte += unisci(blocchi, visti, oggi.isoformat())
        if pausa: time.sleep(pausa)
    return {"aggiornato": oggi.isoformat(), "giorni": giorni, "pagine_non_lette": errori, "scarti": motivi, "mostre": tutte}


if __name__ == "__main__":
    g = int(sys.argv[sys.argv.index("--giorni") + 1]) if "--giorni" in sys.argv else GIORNI
    r = leggi(g)
    json.dump(r, open(os.path.join(R, "dati", "arte_aperture.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"arte.it, pagine nazionali: {g} giorni, {len(r['mostre'])} mostre, pagine non lette {r['pagine_non_lette']}")
    if r["pagine_non_lette"] > g // 2:
        sys.exit("arte.it: più di metà delle pagine nazionali non lette")
