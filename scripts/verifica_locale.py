#!/usr/bin/env python3
"""Prova una guida appena generata PRIMA del «pubblica» (REGOLE 10; Stefano 29/11/2026: «ok per tutte e 4»).

Il 24/11 Dinners ha cambiato il nome del file dell'indice (idx → ix1) e la verifica di ogni mattina è rimasta rossa per
cinque giorni: nessuno l'aveva fatta girare sulla copia nuova prima di pubblicarla. Questo strumento serve la cartella
generata su un indirizzo locale e le fa fare gli stessi controlli dei dati della verifica vera (scripts/verifica.py,
vista «Dati»), solo per la guida indicata. Non legge siti, non scrive nulla nella cartella.

Uso:  python3 scripts/verifica_locale.py <dinners|places|events> <cartella>
Esce con 1 se c'è anche un solo errore (gli avvisi si stampano ma non fermano): chi pubblica si ferma e corregge il
programma che genera la guida, oppure il controllo se è diventato vecchio (prima una prova, REGOLE 2.9).
"""
import functools
import http.server
import importlib
import os
import socketserver
import sys
import threading

GUIDE = ("dinners", "places", "events")


class _Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class _Server(socketserver.ThreadingTCPServer):
    def handle_error(self, request, client_address):   # il controllo chiude presto i file grandi: non è un errore
        pass


def servi(cartella):
    """Avvia un piccolo server sulla cartella; restituisce (server, indirizzo)."""
    gestore = functools.partial(_Zitto, directory=cartella)
    srv = _Server(("127.0.0.1", 0), gestore)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://localhost:{srv.server_address[1]}/"


def controlla(guida, cartella):
    """Fa i controlli dei dati di una guida su una cartella. Restituisce l'elenco dei controlli [(esito, nome, dettaglio)]."""
    if guida not in GUIDE:
        raise ValueError(f"guida sconosciuta: {guida} (una fra {', '.join(GUIDE)})")
    if not os.path.isfile(os.path.join(cartella, "index.html")):
        return [("errore", f"{guida}: manca index.html nella cartella", cartella)]
    srv, url = servi(cartella)
    try:
        os.environ["VER_" + guida.upper()] = url
        for g in GUIDE:                                  # le altre guide: indirizzo locale vuoto, tanto non si guardano
            os.environ.setdefault("VER_" + g.upper(), "http://localhost:9/")
        os.environ["VER_SOLO"] = guida
        sys.argv = sys.argv[:1]
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        V = importlib.reload(sys.modules["verifica"]) if "verifica" in sys.modules else importlib.import_module("verifica")
        V.VISTE.clear()
        V.vista_dati()
        esiti = [(c["esito"], c["nome"], c["dettaglio"]) for vi in V.VISTE for c in vi["controlli"]]
        if guida == "events":   # 8/12/2026 (Stefano: «fai in modo che non accada più»): i testi di tutte le città prima del «pubblica»
            import qualita_dati as QD
            for citta, r in QD.tutte().items():
                g = [x for x in r if x[1]]
                esiti.append(("errore" if g else "ok", f"Events {citta}: qualità dei testi",
                              f"{len(g)} errori (es. {'; '.join(f'{i} {t}' for t, _g, i, _x in g[:3])}); elenco: python3 scripts/qualita_dati.py" if g else "frasi intere, niente dati grezzi, date sane, nessun doppione"))
            import completezza as K   # 8/12/2026 (Stefano: «non deve accadere che una provincia esca incompleta»)
            acc = K.attive(); sp = K.sale_principali(); fo = K.fonti_sorvegliate(); der = K.deroghe()
            for s, (nome, cart) in K.C.TUTTE.items():
                if s not in acc: continue
                p = K.controlla(s, cart, sp, fo)
                esiti.append(("avviso" if p and s in der else "errore" if p else "ok", f"Events {nome}: provincia completa" + (" (in deroga)" if p and s in der else ""),
                              "; ".join(p) + "; elenco: python3 scripts/completezza.py" if p else "spettacoli, mostre, cinema, club e sale principali"))
        return esiti
    finally:
        srv.shutdown()
        for g in GUIDE + ("SOLO",):
            os.environ.pop("VER_" + g.upper(), None)
        importlib.reload(sys.modules["verifica"])     # chi ha importato verifica ritrova gli indirizzi veri


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in GUIDE:
        print(__doc__)
        sys.exit(2)
    guida, cartella = sys.argv[1], os.path.abspath(sys.argv[2])
    esiti = controlla(guida, cartella)
    err = [e for e in esiti if e[0] == "errore"]
    for esito, nome, det in esiti:
        if esito != "ok":
            print(f"  [{esito}] {nome} · {det}")
    print(f"verifica locale di {guida}: {len(esiti)} controlli, {len(err)} errori" + ("" if err else " — si può pubblicare"))
    sys.exit(1 if err or not esiti else 0)


if __name__ == "__main__":
    main()
