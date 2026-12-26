"""Prova: i testi grigi della guida si leggono (contrasto almeno 4,5 a 1, la soglia WCAG AA per i testi piccoli).

26/12/2026, Stefano «Sì» all'anteprima dei testi grigi più scuri: prima --mute era #7a6f63 (4,29 sullo sfondo della pagina,
3,65 sui riquadri beige) e --faint #a99d8f (2,33). Controlla i colori nel modello scorri/index.html, da cui nascono tutte le pagine.
Controlla anche che il flusso «Pagine delle città» salvi la pagina di Tutta Italia: la rifaceva senza salvarla, così restava coi
colori vecchi (26/12/2026).
uso: python3 scripts/prova_contrasto_testi.py"""
import os
import re
import sys

MODELLO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scorri", "index.html")
SOGLIA = 4.5
# colore del testo → sfondi su cui compare
COPPIE = {"mute": ("bg", "paper", "line"), "faint": ("bg", "paper")}


def luce(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrasto(a, b):
    a, b = sorted((luce(a), luce(b)), reverse=True)
    return (a + .05) / (b + .05)


def errori(testo):
    fuori = []
    for nome, sfondi in COPPIE.items():
        for s in sfondi:
            t, f = (re.search(r"--%s:(#[0-9a-fA-F]{6})" % x, testo) for x in (nome, s))
            if not t or not f:
                fuori.append("colore --%s o --%s non trovato" % (nome, s))
            elif contrasto(t[1], f[1]) < SOGLIA:
                fuori.append("--%s su --%s: %.2f, sotto %.1f" % (nome, s, contrasto(t[1], f[1]), SOGLIA))
    return fuori


def italia_salvata(flusso):
    """La riga «git add» del flusso citta.yml comprende italia/index.html."""
    return any("italia/index.html" in r.split() for r in flusso.splitlines() if r.strip().startswith("git add"))


if __name__ == "__main__":
    vecchio = "--bg:#f6efe4;--paper:#fffdf9;--mute:#7a6f63;--faint:#a99d8f;--line:#e8ddcc;"
    assert len(errori(vecchio)) == 4, "la prova non riconosce i colori di prima"
    e = errori(open(MODELLO, encoding="utf-8").read())
    assert not italia_salvata("git add milano index.html"), "la prova non riconosce il flusso di prima"
    flusso = os.path.join(os.path.dirname(os.path.dirname(MODELLO)), ".github", "workflows", "citta.yml")
    if not italia_salvata(open(flusso, encoding="utf-8").read()):
        e.append("citta.yml non salva italia/index.html")
    print("\n".join(e) or "contrasto dei testi grigi: tutto sopra %.1f" % SOGLIA)
    sys.exit(1 if e else 0)
