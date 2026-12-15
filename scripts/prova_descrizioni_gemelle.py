import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import descrizioni_gemelle as G

altri = [{"artista": "Shamzy - Wasabi", "descrizione": "Shamzy, alter ego di Andrea Di Raimo, torna a teatro con la sua nuova stand-up."},
         {"artista": "Paolo Ruffini - Din Don Down", "descrizione": "Paolo Ruffini porta al Teatro Verdi «Din Don Down», spettacolo comico."},
         {"artista": "Tizia Inventata", "descrizione": "Spettacolo dal vivo di Tizia Inventata."},
         {"artista": "4Dummies", "descrizione": "Danzare la scrittura è una lezione musicale del ciclo 4Dummies, guide per esordienti."}]
lib = G.libreria(altri)
ev = [{"artista": "SHAMZY – Wasabi", "descrizione": "Spettacolo comico."},
      {"artista": "Paolo Ruffini - Din Don Down", "descrizione": "Spettacolo comico."},
      {"artista": "Tizia Inventata", "descrizione": ""},
      {"artista": "4Dummies", "descrizione": ""},
      {"artista": "Shamzy - Wasabi", "descrizione": "Una descrizione già buona e lunga che resta com'è."}]
n = G.applica(ev, lib)
ok = (n == 1 and ev[0]["descrizione"].startswith("Shamzy, alter ego") and ev[1]["descrizione"] == "Spettacolo comico."
      and ev[2]["descrizione"] == "" and ev[3]["descrizione"] == "" and ev[4]["descrizione"].startswith("Una descrizione già buona"))
# 8/12/2026 23:50: le descrizioni a mano valgono anche per mostre (titolo), visite e club (artista), solo sulle schede vuote
_m = [{"titolo": "Mostra X!", "descrizione": "Mostra."}, {"titolo": "Mostra X", "descrizione": "Una descrizione già scritta e lunga abbastanza da restare così com'è."}]
_lib = {"mostrax": "Trenta opere su materia, tempo ed esperienza, in tre sezioni."}
ok = ok and G.applica_sezione(_m, "Mostre", "titolo", _lib) == 1 and _m[0]["descrizione"].startswith("Trenta") and _m[1]["descrizione"].startswith("Una descrizione")
_c = [{"artista": "Serata Y", "descrizione": ""}]
ok = ok and G.applica_sezione(_c, "Club", "artista", {"seratay": "Funk brasiliano ogni giovedì."}) == 1
# 15/12/2026: un testo che parla di un altro giorno non si copia (Laura Morante a Potenza)
_ev = [{"artista": "Laura Morante", "data": "2027-01-15", "fino": "2027-01-15", "descrizione": "", "luogo": "Cineteatro", "genere": "Teatro"}]
assert G.applica(_ev, {G.norm("Laura Morante"): ("Il 16 dicembre, a Officina Pasolini, Laura Morante presenta il suo libro.", None)}) == 0
print("prova_descrizioni_gemelle: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
