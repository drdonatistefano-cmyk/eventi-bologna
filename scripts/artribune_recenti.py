#!/usr/bin/env python3
"""Le schede nuove delle mostre di Artribune in tutta Italia (15/12/2026, Stefano: «non esiste una singola mostra a Matera?
… almeno 10 metodi»). La ricerca per città (eventi_auto.artribune_mostre) perde le schede che non nominano la città nel testo
(«Atlanti Babelici», Matera). Qui, due volte alla settimana prima del giro degli eventi, si legge l'elenco ufficiale delle schede
più nuove (/wp-json/wp/v2/event, le più nuove prima) e di ognuna si tengono titolo, date, sede e comune (dati schema.org).
Memoria in dati/artribune_recenti.json: una scheda già letta e non cambiata non si rilegge; quelle chiuse escono.
Ogni provincia poi prende le sue (eventi_auto.artribune_mostre). Gratis: giro su GitHub, repository pubblico."""
import datetime, json, os, sys, time, urllib.parse

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
P = os.path.join(os.path.dirname(QUI), "dati", "artribune_recenti.json")


def aggiorna(memoria, elenco, leggi, oggi):
    """memoria: {link: scheda con «modified»}; elenco: [{link, modified}]; leggi(link) → scheda o None. Restituisce la memoria
    nuova (senza le schede chiuse) e quante schede ha letto davvero."""
    nuova, lette = {}, 0
    for x in elenco:
        l, m = x.get("link"), x.get("modified") or ""
        if not l: continue
        v = memoria.get(l)
        if v is None or v.get("modified") != m:
            s = leggi(l); lette += 1
            v = dict(s, modified=m) if s else {"modified": m, "vuota": True}
        nuova[l] = v
    for l, v in memoria.items():
        if l not in nuova: nuova[l] = v
    return {l: v for l, v in nuova.items() if v.get("vuota") or (v.get("fine") or "") >= oggi}, lette


if __name__ == "__main__":
    import regole_auto as RA, locali_sito as LS
    oggi = datetime.date.today().isoformat()
    try: memoria = json.load(open(P, encoding="utf-8")).get("schede", {})
    except (OSError, ValueError): memoria = {}
    elenco = []
    for pagina in range(1, 7):   # fino a 600 schede, le più nuove
        u = "https://www.artribune.com/wp-json/wp/v2/event?" + urllib.parse.urlencode({"per_page": 100, "page": pagina, "_fields": "link,modified"})
        if not LS.permesso(u): print("robots.txt vieta"); break
        _, t = LS.get(u)
        try: el = json.loads(t or "[]")
        except ValueError: el = []
        if not isinstance(el, list) or not el: break
        elenco += [x for x in el if isinstance(x, dict)]
        time.sleep(1.5)
    def leggi(l):
        time.sleep(1.0); _, h = LS.get(l); return RA.artribune_scheda(h or "")
    memoria, lette = aggiorna(memoria, elenco, leggi, oggi)
    # le schede vuote (senza date o comune) si tengono solo per non rileggerle: escono dopo un giro senza vederle nell'elenco
    visti = {x.get("link") for x in elenco}
    memoria = {l: v for l, v in memoria.items() if not v.get("vuota") or l in visti}
    json.dump({"_nota": "scripts/artribune_recenti.py: schede delle mostre di Artribune non chiuse (titolo, date, sede, comune)",
               "_aggiornato": oggi, "schede": memoria}, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"Artribune: {len(elenco)} schede nell'elenco, {lette} lette, {sum(1 for v in memoria.values() if not v.get('vuota'))} mostre non chiuse in memoria")
