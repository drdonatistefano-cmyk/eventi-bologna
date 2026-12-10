"""Prova (10/12/2026): aggiorna.py riconosce i comuni bilingui di TicketOne («Bozen/bolzano», «Sterzing/vipiteno»)."""
import json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ev = [{"artista": "Prova bilingue", "data": "2099-01-10", "fino": "2099-01-10", "ora": "21:00", "luogo": "Teatro Comunale",
       "citta": "Bozen/bolzano", "genere": "Teatro", "tipo": "", "url": "https://example.org/a", "disponibilita": "disponibile",
       "fonte": "TicketOne", "descrizione": "Uno spettacolo di prova."},
      {"artista": "Prova bilingue due", "data": "2099-01-11", "fino": "2099-01-11", "ora": "21:00", "luogo": "Stadttheater",
       "citta": "Sterzing/vipiteno", "genere": "Teatro", "tipo": "", "url": "https://example.org/b", "disponibilita": "disponibile",
       "fonte": "TicketOne", "descrizione": "Un altro spettacolo di prova."}]
with tempfile.TemporaryDirectory() as t:
    f = os.path.join(t, "e.json"); json.dump(ev, open(f, "w")); out = os.path.join(t, "eventi.js")
    r = subprocess.run([sys.executable, os.path.join(R, "scripts", "aggiorna.py"), f, "--citta", "bz", "--out", out, "--oggi", "2098-12-01"],
                       capture_output=True, text=True, cwd=t)
    testo = open(out).read() if os.path.exists(out) else ""
ok = r.returncode == 0 and '"citta":"Bolzano"' in testo.replace(" ", "") and '"citta":"Vipiteno"' in testo.replace(" ", "")
print("prova_comune_bilingue: " + ("riuscita" if ok else "FALLITA\n" + (r.stdout + r.stderr)[-800:]))
sys.exit(0 if ok else 1)
