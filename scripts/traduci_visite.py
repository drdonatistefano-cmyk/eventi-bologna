"""Titoli in italiano per le visite dei partner (11/12/2026, Stefano: «Io voglio in italiano … che cazzo mi dai titoli
uguali?»). GetYourGuide dà i nomi delle visite solo in inglese: si traducono col modello aperto Opus-MT
(Helsinki-NLP/opus-mt-en-it, CC BY 4.0, lo stesso tipo che usa Places per l'inglese), gratis, su GitHub Actions.

Memoria: dati/visite_partner_it.json {titolo inglese: titolo italiano}; si traducono solo i titoli nuovi.
Uso (nel flusso traduci_visite.yml, dopo aver preparato il modello nella cartella «modello»):
     python3 scripts/traduci_visite.py modello
visite_partner.schede() prende il titolo italiano dalla memoria e lo ripulisce (nomi dei comuni con la maiuscola).
Prova: scripts/prova_visite_partner.py (la pulizia; il modello gira solo su GitHub)."""
import json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(QUI)
sys.path.insert(0, QUI)
import visite_partner as VP  # noqa: E402


def da_tradurre():
    d = json.load(open(VP.FILE, encoding="utf-8"))
    mem = VP.memoria_it()
    # il modello riceve il titolo coi nomi dei luoghi in maiuscolo («Sassi of Matera»): così non li traduce («madre»)
    return sorted({(r[2], VP.pulisci(r[2], r[1])) for v in d.values() for r in v if r[3] == "GetYourGuide" and r[2] not in mem}), mem


def main():
    cart = sys.argv[1] if len(sys.argv) > 1 else "modello"
    testi, mem = da_tradurre()
    print(f"traduci_visite: {len(testi)} titoli nuovi ({len(mem)} già in memoria)", flush=True)
    if not testi: return
    import ctranslate2, transformers
    tok = transformers.AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-en-it")
    tr = ctranslate2.Translator(cart, device="cpu", compute_type="int8", intra_threads=os.cpu_count() or 2)
    B = 48
    for a in range(0, len(testi), B):
        blocco = testi[a:a + B]
        toks = [tok.convert_ids_to_tokens(tok.encode(x[1])) for x in blocco]
        out = tr.translate_batch(toks, beam_size=4, max_decoding_length=200)
        for (en, _m), o in zip(blocco, out):
            it = tok.decode(tok.convert_tokens_to_ids(o.hypotheses[0]), skip_special_tokens=True).strip()
            if it: mem[en] = it
        if a % 480 == 0: print(f"  {a + len(blocco)}/{len(testi)}", flush=True)
    json.dump(dict(sorted(mem.items())), open(VP.FILE_IT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"traduci_visite: memoria {len(mem)} titoli → {os.path.relpath(VP.FILE_IT, R)}")


if __name__ == "__main__":
    main()
