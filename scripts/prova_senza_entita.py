"""Prova: niente entità HTML doppie nei luoghi e nei testi (12/12/2026: Balarm e Mentelocale scrivono «Teatro&amp;#x20;Pirandello»)."""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locali_sito as LS
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = [("una entità doppia si toglie", LS.senza_entita("Teatro&amp;#x20;Val&amp;#x20;D&amp;#x27;Agr&amp;#x00F2;") == "Teatro Val D'Agrò"),
      ("un testo normale non cambia", LS.senza_entita("Teatro Curci") == "Teatro Curci")]
ok.append(("luogo tutto maiuscolo con le iniziali", LS.senza_maiuscolo("TEATRO ZANCANARO") == "Teatro Zancanaro" and LS.senza_maiuscolo("AUDITORIUM C.C. ZOTTI") == "Auditorium C.C. Zotti" and LS.senza_maiuscolo("TEATRO DEI RINNOVATI") == "Teatro dei Rinnovati"))
ok.append(("un nome normale non cambia", LS.senza_maiuscolo("Teatro Curci") == "Teatro Curci" and LS.senza_maiuscolo("TAU") == "TAU"))
a = open(os.path.join(R, "scripts", "aggiorna.py"), encoding="utf-8").read()
ok.append(("aggiorna.py pulisce luogo, artista e descrizione", "_LSe.senza_entita(e[_k])" in a))
sporchi = [f for f in glob.glob(os.path.join(R, "*", "eventi.js")) if "&amp;#x" in open(f, encoding="utf-8").read()]
ok.append((f"nessun eventi.js con entità doppie ({', '.join(os.path.basename(os.path.dirname(f)) for f in sporchi[:5])})", not sporchi))
# 12/12/2026: codici di Divi (Teatro Alfieri di Asti) fuori dai testi
_t = LS.senza_entita('[et_pb_section fb_built="1" admin_label="X"][et_pb_row]Uno spettacolo di danza.[/et_pb_row][/et_pb_section]')
ok.append((f"codici di Divi tolti ({_t})", _t == "Uno spettacolo di danza."))
for d, v in ok: print(("ok   " if v else "MALE ") + d)
print("prova_senza_entita: " + ("riuscita" if all(v for _, v in ok) else "FALLITA"))
sys.exit(0 if all(v for _, v in ok) else 1)
