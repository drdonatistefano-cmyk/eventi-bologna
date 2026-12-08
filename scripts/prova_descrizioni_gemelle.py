import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import descrizioni_gemelle as G

altri = [{"artista": "Shamzy - Wasabi", "descrizione": "Shamzy, alter ego di Andrea Di Raimo, torna a teatro con la sua nuova stand-up."},
         {"artista": "Paolo Ruffini - Din Don Down", "descrizione": "Paolo Ruffini porta al Teatro Verdi «Din Don Down», spettacolo comico."},
         {"artista": "Silvia Gavarotti", "descrizione": "Spettacolo dal vivo di Silvia Gavarotti."},
         {"artista": "4Dummies", "descrizione": "Danzare la scrittura è una lezione musicale del ciclo 4Dummies, guide per esordienti."}]
lib = G.libreria(altri)
ev = [{"artista": "SHAMZY – Wasabi", "descrizione": "Spettacolo comico."},
      {"artista": "Paolo Ruffini - Din Don Down", "descrizione": "Spettacolo comico."},
      {"artista": "Silvia Gavarotti", "descrizione": ""},
      {"artista": "4Dummies", "descrizione": ""},
      {"artista": "Shamzy - Wasabi", "descrizione": "Una descrizione già buona e lunga che resta com'è."}]
n = G.applica(ev, lib)
ok = (n == 1 and ev[0]["descrizione"].startswith("Shamzy, alter ego") and ev[1]["descrizione"] == "Spettacolo comico."
      and ev[2]["descrizione"] == "" and ev[3]["descrizione"] == "" and ev[4]["descrizione"].startswith("Una descrizione già buona"))
print("prova_descrizioni_gemelle: " + ("riuscita" if ok else "FALLITA"))
sys.exit(0 if ok else 1)
