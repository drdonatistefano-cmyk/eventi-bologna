"""robots.txt e sitemap.xml di achevents.com (18/11/2026, lavoro SEO approvato da Stefano).

Uso: python3 scripts/mappa_sito.py   (lo lancia il flusso «Pagine delle città» dopo scripts/citta.py)
La mappa elenca la pagina di Bologna, le pagine delle città accese (dati/citta_attive.json; fino al 3/12/2026 CITTA_ATTIVE nella guida di prima) e le pagine fisse.
Non ci vanno le pagine di servizio (statistiche, velocità: hanno noindex) né la pagina per l'app.
Riscrive i file solo se il contenuto cambia, così una pubblicazione normale non li tocca.
"""
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as _CC  # noqa: E402  (28/11/2026: elenco unico delle città)

ROBOTS_AI = """# Chiuso alle intelligenze artificiali e ai raccoglitori di dati (Stefano 30/11/2026 «chiudi tutte le AI»; 13/12/2026 «voglio bloccare tutti i bot»).
# Restano liberi Google, Bing, Apple e le anteprime dei link sui social (gruppo «*» in fondo): senza, le guide sparirebbero dalle ricerche.
User-agent: GPTBot
User-agent: ChatGPT-User
User-agent: OAI-SearchBot
User-agent: ClaudeBot
User-agent: Claude-User
User-agent: Claude-SearchBot
User-agent: Claude-Web
User-agent: anthropic-ai
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Google-Extended
User-agent: Google-CloudVertexBot
User-agent: GoogleOther
User-agent: Applebot-Extended
User-agent: CCBot
User-agent: Bytespider
User-agent: TikTokSpider
User-agent: meta-externalagent
User-agent: meta-externalfetcher
User-agent: Meta-WebIndexer
User-agent: FacebookBot
User-agent: Amazonbot
User-agent: MistralAI-User
User-agent: MistralAI-Index
User-agent: MistralAI-Training
User-agent: cohere-ai
User-agent: cohere-training-data-crawler
User-agent: AI2Bot
User-agent: Ai2Bot-Dolma
User-agent: Diffbot
User-agent: DuckAssistBot
User-agent: YouBot
User-agent: ExaBot
User-agent: FirecrawlAgent
User-agent: ImagesiftBot
User-agent: Omgilibot
User-agent: Timpibot
User-agent: PanguBot
User-agent: ShapBot
User-agent: Shap-User
User-agent: iaskspider
User-agent: img2dataset
User-agent: Scrapy
Disallow: /

"""   # copia di ristoranti-archivio/strumenti/robots_ai.txt (prova: prove_robots_ai.py)


SITO = "https://achevents.com/"
CARTELLE = {k: (c + "/" if c else "") for k, (n, c) in _CC.TUTTE.items()}
FISSE = ["collaborano/", "chi-siamo/", "privacy/"]


def scrivi(nome, testo):
    if os.path.exists(nome) and open(nome, encoding="utf-8").read() == testo:
        return False
    open(nome, "w", encoding="utf-8").write(testo)
    return True


def main():
    attive = _CC.attive(".")   # 3/12/2026: dati/citta_attive.json (prima CITTA_ATTIVE nella guida di prima)
    indirizzi = [SITO + CARTELLE[k] for k in attive if k in CARTELLE and os.path.exists(os.path.join(CARTELLE[k] or ".", "index.html"))]
    indirizzi += [SITO + p for p in FISSE if os.path.exists(os.path.join(p, "index.html"))]
    # 18/11/2026: le pagine dei singoli spettacoli (scripts/pagine_eventi.py), dall'elenco che il generatore lascia
    if os.path.exists(os.path.join("evento", "elenco.json")):
        indirizzi += [f"{SITO}evento/{v['nome']}/" for v in json.load(open(os.path.join("evento", "elenco.json"), encoding="utf-8"))
                      if os.path.exists(os.path.join("evento", v["nome"], "index.html"))]
    mappa = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + "".join(f"<url><loc>{u}</loc></url>\n" for u in indirizzi) + "</urlset>\n")
    robots = ROBOTS_AI + f"User-agent: *\nAllow: /\n\nSitemap: {SITO}sitemap.xml\n"
    a, b = scrivi("sitemap.xml", mappa), scrivi("robots.txt", robots)
    print(f"mappa del sito: {len(indirizzi)} pagine ({'riscritta' if a else 'invariata'}); robots.txt {'riscritto' if b else 'invariato'}")


if __name__ == "__main__":
    main()
