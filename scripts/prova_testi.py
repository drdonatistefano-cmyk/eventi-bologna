#!/usr/bin/env python3
"""Prova di scripts/testi.py (8/12/2026, Stefano: «vedi tutto in qualità»): le descrizioni non finiscono a metà frase,
non portano pezzi di dati grezzi, e i testi copiati in inglese o spagnolo si riconoscono."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from testi import chiudi, italiano

casi = [
    # testo intero: resta com'è
    ("Concerto di Natale del coro della cattedrale.", "Concerto di Natale del coro della cattedrale."),
    ("Lo spettacolo «Il giardino dei ciliegi»", "Lo spettacolo «Il giardino dei ciliegi»"),
    # taglio della fonte a ~150 caratteri: si torna all'ultima frase intera
    ("Coez torna dal vivo con il nuovo tour nei teatri italiani, accompagnato dalla sua band storica. La nuova tournée porta una delle formule più intime",
     "Coez torna dal vivo con il nuovo tour nei teatri italiani, accompagnato dalla sua band storica."),
    # la frase intera sarebbe meno di metà del testo: si tiene tutto e si chiude con «…»
    ("Coez dal vivo. La nuova tournée porta nei principali teatri italiani una delle formule più intime della",
     "Coez dal vivo. La nuova tournée porta nei principali teatri italiani una delle formule più intime…"),
    # nessuna frase intera lunga abbastanza: parole vuote tolte e «…»
    ("Uno spettacolo che racconta la vita quotidiana, delle sue contraddizioni e delle",
     "Uno spettacolo che racconta la vita quotidiana, delle sue contraddizioni…"),
    # crediti: nessuna parola tolta, solo «…»
    ("Direttore Gigi Cristoforetti Direttrice di compagnia Sveva Berti",
     "Direttore Gigi Cristoforetti Direttrice di compagnia Sveva Berti…"),
    # dati grezzi finiti nel testo (Teatro della Tosse, Genova)
    ('Serata di canzoni vecchie e nuove dedicato a Francesco Guccini", "TitoloCompleto": "Assemblea Musicale Teatrale -',
     "Serata di canzoni vecchie e nuove dedicato a Francesco Guccini…"),
    ('{ "Id": "377", "Titolo": "Assemblea"', ""),
    ("", ""),
]
ok = True
for dentro, atteso in casi:
    fuori = chiudi(dentro)
    if fuori != atteso:
        ok = False
        print(f"FALLITA chiudi({dentro[:50]!r}…)\n   atteso {atteso!r}\n   avuto  {fuori!r}")
    else:
        print(f"ok    chiudi: {atteso[:60]!r}")

lingua = [
    ("Club Souls at Basic Club: join the dancefloor.", False),
    ("El Mercado vuelve a encenderse con la noche más esperada.", False),
    ("The evening is followed by a party featuring the latest hits and special guests", False),
    ("ABBAdream torna protagonista nei teatri italiani con “Thank You for the Music, 50 Anniversary”, un tributo.", True),
    ("Serata techno con Ellen Allien in consolle.", True),
]
for t, atteso in lingua:
    if italiano(t) != atteso:
        ok = False
        print(f"FALLITA italiano({t[:50]!r}) dovrebbe essere {atteso}")
    else:
        print(f"ok    italiano={atteso}: {t[:50]!r}")

print("prova_testi: riuscita" if ok else "prova_testi: FALLITA")
sys.exit(0 if ok else 1)
