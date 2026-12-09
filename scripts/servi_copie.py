#!/usr/bin/env python3
"""Serve le copie dei siti come le serve GitHub Pages (9/12/2026, coordinamento).

Bot Fight Mode di Cloudflare (acceso sui quattro domini, Stefano 5/12/2026) ferma il browser di GitHub sui siti veri: la
Verifica (prove nel browser) e la misura della velocità aprono le copie scaricate da scripts/copie_siti.sh e servite qui.
Come GitHub Pages: i file di testo (html, js, json, css, svg, xml, webmanifest) arrivano compressi con gzip, così i KB
scaricati e i tempi su 4G/3G sono quelli veri; le foto (webp, png, jpg) e i font arrivano così come sono.

Uso nei programmi:  from servi_copie import servi, copie
                    srv, url = servi("/tmp/copie/achplaces/_site")
                    copie("/tmp/copie") -> {"places": "/tmp/copie/achplaces/_site", ...} solo per le cartelle che ci sono
"""
import functools
import gzip
import http.server
import io
import os
import socketserver
import threading

CARTELLE = {"places": "achplaces/_site", "dinners": "achdinners.com/_site", "events": "eventi-bologna", "dishes": "achdishes"}
DA_COMPRIMERE = (".html", ".js", ".mjs", ".json", ".css", ".svg", ".xml", ".txt", ".webmanifest", ".map")


class _Gestore(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "max-age=600")   # come GitHub Pages: 10 minuti
        super().end_headers()

    def send_head(self):
        percorso = self.translate_path(self.path)
        if os.path.isdir(percorso):
            percorso = os.path.join(percorso, "index.html")
        if (percorso.endswith(DA_COMPRIMERE) and os.path.isfile(percorso)
                and "gzip" in (self.headers.get("Accept-Encoding") or "")):
            if not self.path.split("?")[0].split("#")[0].endswith("/") and os.path.isdir(self.translate_path(self.path)):
                return super().send_head()   # cartella senza «/» finale: il rimando lo fa la classe di base
            with open(percorso, "rb") as f:
                dati = gzip.compress(f.read(), 6)
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(percorso))
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(dati)))
            self.end_headers()
            return io.BytesIO(dati)
        return super().send_head()


class _Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request, client_address):   # il browser chiude presto i file grandi: non è un errore
        pass


def servi(cartella):
    """Avvia un server sulla cartella; restituisce (server, indirizzo con «/» finale)."""
    srv = _Server(("127.0.0.1", 0), functools.partial(_Gestore, directory=cartella))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://localhost:{srv.server_address[1]}/"


def copie(radice):
    """Le copie che ci sono davvero sotto «radice» (una per guida)."""
    out = {}
    for g, c in CARTELLE.items():
        d = os.path.join(radice, c)
        if radice and os.path.isfile(os.path.join(d, "index.html")):
            out[g] = d
    return out
