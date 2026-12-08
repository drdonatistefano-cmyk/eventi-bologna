#!/usr/bin/env python3
"""Controlli sul testo delle descrizioni, in comune fra i programmi di Events (8/12/2026, Stefano: «vedi tutto in qualità»).
Si importa senza effetti: niente letture di siti, niente file scritti.

- italiano(t): la frase è in italiano? (parole comuni italiane contro inglesi, spagnole, tedesche)
- chiudi(t): una descrizione non finisce mai a metà frase. Molte fonti (Il Tacco di Bacco, siti dei teatri, Xceed) danno solo
  i primi 150 caratteri circa: si tiene fino all'ultima frase intera; se non c'è una frase intera abbastanza lunga si toglie
  le parole vuote in fondo («di», «la», «e»…) e si chiude con «…». Toglie anche i pezzi di dati grezzi («"Campo": "valore"») finiti nel testo.
"""
import re

IT = set("il lo la i gli le di da del della dei delle con per tra fra un una che e è al alla nel nella sul sulla ogni serata"
         " torna nei sono suo sua dal alle anche più come questo questa dopo".split())
STRANIERE = set("the and with for night join taking over our your this you we el los las una noche vuelve con nuestra fiesta der die das und".split()) - {"una", "con"}
VUOTE_FINE = {"e", "ed", "o", "di", "a", "da", "in", "con", "su", "per", "tra", "fra", "il", "lo", "la", "i", "gli", "le", "un",
              "uno", "una", "del", "della", "dei", "degli", "delle", "al", "alla", "ai", "agli", "alle", "nel", "nella", "nei",
              "sul", "sulla", "che", "come", "dal", "dalla", "dai", "dalle", "ma", "se", "non", "è", "suo", "sua", "loro", "–", "-"}
FINE = (".", "!", "?", "…", "»", '"', "”", ")")
GREZZO = re.compile(r'"?\s*,?\s*"[A-Za-z_]{3,30}"\s*:\s*"?')     # «…", "TitoloCompleto": "…»


def italiano(t):
    t = re.sub(r"[“\"«][^”\"»]{0,80}[”\"»]", " ", t or "")        # i titoli fra virgolette non contano («Thank You for the Music»)
    w = re.findall(r"[a-zàèéìòù]+", t.lower())
    f = sum(x in STRANIERE for x in w)
    return not (f >= 2 and f > sum(x in IT for x in w))


def chiudi(t, minimo=40, quota=0.4):
    t = re.sub(r"\s+", " ", t or "").strip()
    if re.match(r"^[{\[]\s*\"", t):
        return ""                                               # è un pezzo di dati, non un testo (Genova, 8/12)
    m = GREZZO.search(t)
    if m:
        t = t[:m.start()].rstrip(' ",;:')
    t = t.rstrip(" ,;:–-")
    if not t or t.endswith(FINE):
        return t
    fine = max(t.rfind(x) for x in (". ", "! ", "? ", "… "))
    if fine + 1 >= minimo and fine + 1 >= quota * len(t):         # non si butta via più di metà del testo
        return t[:fine + 1]
    parole = t.split()
    while len(parole) > 3 and parole[-1].lower().strip(",;:") in VUOTE_FINE:
        parole.pop()
    return " ".join(parole).rstrip(" ,;:–-") + "…"
