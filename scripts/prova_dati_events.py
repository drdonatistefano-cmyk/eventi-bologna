#!/usr/bin/env python3
"""Prove dei due programmi che cambiano i dati di Events: scripts/aggiorna.py e scripts/eventi_auto.py (29/11/2026,
Stefano: «ok per tutte e 4»; REGOLE 2.9).

aggiorna.py si prova davvero, in una cartella temporanea, sul file eventi.js vero più alcuni casi messi apposta: toglie gli
eventi finiti, unisce i doppioni, dà un id a chi non l'ha, ordina, e se trova un errore NON scrive nulla.
eventi_auto.py legge i siti appena lo si avvia: qui si caricano solo le sue funzioni (senza farlo partire) e si provano le
regole con cui decide se un evento è già in guida, come pulisce i titoli e che aggiunge senza mai togliere.
Non tocca la rete né i file della guida. Uso: python3 scripts/prova_dati_events.py (esce con 1 se una prova fallisce).
"""
import ast
import json
import os
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
RAD = os.path.dirname(QUI)
OGGI = "2026-11-29"
FALLITE = []


def prova(nome, cond):
    print(("ok    " if cond else "FALLITA ") + nome)
    if not cond:
        FALLITE.append(nome)


def leggi_js(f):
    t = open(f, encoding="utf-8").read()
    return json.loads(t[t.index("{"): t.rindex("}") + 1].replace("<\\/", "</"))


# ---------------------------------------------------------------- aggiorna.py
vero = leggi_js(os.path.join(RAD, "eventi.js"))["eventi"]
futuri = [e for e in vero if (e.get("fino") or e["data"]) >= OGGI]
base = dict(futuri[0]); base.pop("date", None)   # 4/12/2026: i casi di prova hanno date proprie, non le date sparse del primo evento vero
casi = [
    dict(base, id="", data="2026-11-01", fino="2026-11-02", artista="Concerto già finito ZZ"),        # finito: va tolto
    dict(base, id="e999999"),                                                                          # doppione di base
    dict(base, id="", data="2027-03-03", fino="", artista="Prova senza id ZZ", ora="21:00"),          # senza id
    dict(base, id="", data="2027-03-04", fino="", artista="I mercatini di Natale ZZ", ora="10:00"),    # 8/12/2026: non è uno spettacolo
]
with tempfile.TemporaryDirectory() as t:
    src, out = os.path.join(t, "in.json"), os.path.join(t, "eventi.js")
    json.dump({"eventi": futuri + casi}, open(src, "w"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), src, "--oggi", OGGI, "--out", out],
                       cwd=t, capture_output=True, text=True, timeout=300)
    prova("aggiorna: l'elenco vero più i casi di prova si convalida", r.returncode == 0 and os.path.exists(out))
    if os.path.exists(out):
        d = leggi_js(out)
        ev = d["eventi"]
        prova("aggiorna: la data dell'aggiornamento è quella di oggi", d["aggiornato"] == OGGI)
        prova("aggiorna: nessun evento finito resta nel file", all((e.get("fino") or e["data"]) >= OGGI for e in ev))
        prova("aggiorna: l'evento finito apposta è tolto", not any(e["artista"] == "Concerto già finito ZZ" for e in ev))
        prova("aggiorna: il doppione è unito (una scheda sola)",
              sum(1 for e in ev if (e["data"], e["artista"], e["luogo"]) == (base["data"], base["artista"], base["luogo"])) == 1)
        prova("aggiorna: un mercatino non entra fra gli spettacoli", not any(e["artista"] == "I mercatini di Natale ZZ" for e in ev))
        nuovo = [e for e in ev if e["artista"] == "Prova senza id ZZ"]
        prova("aggiorna: chi non ha l'id ne riceve uno nuovo", len(nuovo) == 1 and nuovo[0]["id"].startswith("e"))
        prova("aggiorna: gli id sono tutti diversi", len({e["id"] for e in ev}) == len(ev))
        prova("aggiorna: «fino» vuoto diventa il giorno stesso", nuovo and nuovo[0]["fino"] == "2027-03-03")
        prova("aggiorna: eventi in ordine di data e ora", [(e["data"], e["ora"]) for e in ev] == sorted((e["data"], e["ora"]) for e in ev))
        prova("aggiorna: nessun giorno-luogo degli eventi veri si perde (al più si uniscono i doppioni)",
              {(e["data"], e["luogo"]) for e in futuri} <= {(e["data"], e["luogo"]) for e in ev})

    # un errore (data impossibile) → niente scritto
    out2 = os.path.join(t, "rotto.js")
    json.dump({"eventi": futuri + [dict(base, id="", data="2026-13-45", artista="Data sbagliata ZZ")]}, open(src, "w"), ensure_ascii=False)
    r2 = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), src, "--oggi", OGGI, "--out", out2],
                        cwd=t, capture_output=True, text=True, timeout=300)
    # 16/12/2026 (Stefano 12:48, prova_aggiornamento_mai_fermo.py): una scheda sbagliata si scarta da sola, il resto si scrive
    prova("aggiorna: una scheda con un errore si scarta, le altre si scrivono", r2.returncode == 0 and os.path.exists(out2)
          and "Data sbagliata ZZ" not in open(out2, encoding="utf-8").read() and "scartata:" in r2.stdout)
    out2 = os.path.join(t, "nuova.js")   # la provincia nuova qui sotto parte da un file che non c'è
    prova("aggiorna: l'errore si legge", "data non valida" in r2.stdout)
    # troppo pochi eventi (elenco incompleto) → niente scritto
    # 11/12/2026: dal 9/12 (Stefano 19:06, «nessun numero minimo») il freno vale solo per un CROLLO rispetto alla guida che
    # c'è già (Bologna da 400 a 12); prima la prova scriveva in un file che non esisteva e cadeva da due giorni. Ora la
    # guida c'è (la copia dell'elenco vero) e deve restare uguale.
    import shutil
    out3 = os.path.join(t, "guida.js")
    shutil.copy(out if os.path.exists(out) else os.path.join(RAD, "eventi.js"), out3)
    prima3 = open(out3, encoding="utf-8").read()
    json.dump({"eventi": futuri[:3]}, open(src, "w"), ensure_ascii=False)
    r3 = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), src, "--oggi", OGGI, "--out", out3],
                        cwd=t, capture_output=True, text=True, timeout=300)
    prova("aggiorna: un elenco troppo corto non sovrascrive la guida", r3.returncode == 1
          and open(out3, encoding="utf-8").read() == prima3)
    r4 = subprocess.run([sys.executable, os.path.join(QUI, "aggiorna.py"), src, "--oggi", OGGI, "--out", out2],
                        cwd=t, capture_output=True, text=True, timeout=300)
    prova("aggiorna: una provincia nuova con pochi eventi veri si scrive (Stefano 9/12: nessun numero minimo)",
          r4.returncode == 0 and os.path.exists(out2))


# ---------------------------------------------------------------- eventi_auto.py (solo le funzioni, nessuna lettura di siti)
def carica_funzioni():
    """Esegue eventi_auto.py fino al primo giro sulle fonti, senza le chiamate: definizioni, costanti e dati della guida."""
    sorgente = open(os.path.join(QUI, "eventi_auto.py"), encoding="utf-8").read()
    albero = ast.parse(sorgente)
    tieni = []
    for n in albero.body:
        if isinstance(n, ast.For) and "dice" in ast.unparse(n.iter):   # «for f in (dice, ticketmaster, …)»: da qui
            break                                                      # partirebbe la lettura dei siti
        if isinstance(n, ast.Expr):           # chiamate libere: non servono alle regole
            continue
        tieni.append(n)
    vecchio = sys.argv
    sys.argv = [os.path.join(QUI, "eventi_auto.py"), "bo", "--prova"]
    sys.path.insert(0, QUI)
    ns = {"__file__": os.path.join(QUI, "eventi_auto.py"), "__name__": "eventi_auto_prova"}
    try:
        exec(compile(ast.Module(body=tieni, type_ignores=[]), "eventi_auto.py", "exec"), ns)
    finally:
        sys.argv = vecchio
    return ns


EA = carica_funzioni()
prova("eventi_auto: le regole si caricano senza leggere siti", callable(EA.get("gia")) and callable(EA.get("aggiungi")))
prova("eventi_auto: titolo ripulito da «@ luogo» e dalla città",
      EA["pulisci_titolo"]("Nick Cave @ Unipol Arena - Bologna", "Unipol Arena") == "Nick Cave"
      and EA["pulisci_titolo"]("Afterhours (Bologna)", "Estragon Club") == "Afterhours")
prova("titoli: niente «<BR/>» (Pistoia, 14/12/2026)", "<" not in EA["pulisci_titolo"]("I filosofi e la guerra&lt;BR/&gt;Leopardi", "Fondazione Collodi"))
import locali_sito as _LS  # noqa: E402
prova("titoli: «Vita – Diego Longhin» resta intero (Vita è un comune, 14/12/2026)", _LS.pulisci_titolo("Vita – Diego Longhin", "teatroartegna.it")[0] == "Vita – Diego Longhin")
prova("titoli: «Amleto – Teatro Artegna» perde il nome del sito", _LS.pulisci_titolo("Amleto – Teatro Artegna", "teatroartegna.it")[0] == "Amleto")
prova("eventi_auto: un titolo vuoto diventa il nome del luogo", EA["pulisci_titolo"]("   ", "Locomotiv Club") == "Locomotiv Club")
prova("eventi_auto: date italiane lette giuste", EA["data_it"]("5 dicembre 2026") == "2026-12-05" and EA["data_it"]("boh") == "")
prova("eventi_auto: comune scritto in un altro modo riconosciuto", EA["comune"]("bologna") == "Bologna" and EA["comune"]("Atlantide") == "")
prova("eventi_auto: comune ricavato dall'indirizzo", EA["comune"]("", "Via Roma 1, Casalecchio di Reno") == "Casalecchio di Reno")
n = EA["nuovo"]("Gruppo Prova ZZ", "2027-01-10", "2027-01-10", "21:00", "Estragon Club", "Bologna", "Rock", "", "https://x.it/b", "da verificare", "https://x.it")
prova("eventi_auto: una scheda nuova ha descrizione, link d'acquisto e id da dare", n["descrizione"] and n["biglietti_tipo"] == "Acquista" and n["id"] == "")

g = EA["ev"]
gia_in = next(e for e in g if (e.get("fino") or e["data"]) >= OGGI)
copia = dict(gia_in, id="", biglietti="")
prova("eventi_auto: un evento già in guida si riconosce", EA["gia"](copia) is not None)
prima = len(g)
prova("eventi_auto: un evento già in guida non si aggiunge una seconda volta", EA["aggiungi"](copia, "prova") is False and len(g) == prima)
prova("eventi_auto: un evento nuovo si aggiunge", EA["aggiungi"](n, "prova") is True and len(g) == prima + 1)
prova("eventi_auto: aggiungere non toglie mai niente", all(any(x is e for x in g) for e in list(g)[:prima]))
prova("eventi_auto: lo stesso evento nuovo, la seconda volta, non si raddoppia",
      EA["aggiungi"](dict(n), "prova") is False and len(g) == prima + 1)

print(f"\n{len(FALLITE)} prove fallite" if FALLITE else "\nTutte le prove passano")
sys.exit(1 if FALLITE else 0)
