"""Applica a tutti i dati già scritti la regola dei link dei biglietti (11/12/2026, Stefano 19:48: «verifica che tutti i
link dei biglietti portano effettivamente agli operatori che vendono effettivamente… falli tutti»).
La regola è una sola, regole_auto.tipo_link_biglietti, e la applica già aggiorna.py a ogni giro; questo programma porta
subito alla regola i dati di tutte le province (eventi, serate, mostre, incontri) e i link TicketOne a un'altra data
(ticketone_ponte.controlla_date, con gli elenchi del ramo cartelloni).
uso: python3 scripts/pulisci_biglietti.py [--git] [--secco]   (--git: elenchi TicketOne dalla copia locale; --secco: solo i conti)
Poi: python3 scripts/versioni.py (file divisi e impronte)."""
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import citta_cfg as CC, regole_auto as RA, ticketone_ponte as TP, verifica_link as VL
VERIFICA = VL.carica()

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = {"eventi.js": ("EVENTI_DATA", "eventi"), "serate.js": ("SERATE_DATA", "serate"), "mostre.js": ("MOSTRE_DATA", "mostre"),
        "incontri.js": ("INCONTRI_DATA", "incontri")}


def leggi(p):
    s = open(p, encoding="utf-8").read()
    i = s.index("="); nome = s[:i].replace("window.", "").strip()
    return nome, json.loads(s[i + 1:].rstrip().rstrip(";"))


def scrivi(p, nome, d):
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    open(p, "w", encoding="utf-8").write(f"window.{nome}=" + blob + ";\n")


def pulisci(lista, sezione):
    conti = collections.Counter()
    for e in lista:
        if not isinstance(e, dict): continue
        t = RA.tipo_link_biglietti(e.get("biglietti"))
        if t == "no":
            e["biglietti"] = ""; e["biglietti_tipo"] = ""; conti["tolti (non vendono)"] += 1
        elif t == "generico" and sezione in ("eventi", "serate"):
            if e.get("biglietti_tipo") != "Biglietteria": conti["segnati Biglietteria"] += 1
            e["biglietti_tipo"] = "Biglietteria"
    return conti


def main():
    secco, da_git = "--secco" in sys.argv, "--git" in sys.argv
    tot = collections.Counter()
    for sigla, (nome_c, cart) in CC.TUTTE.items():
        for f, (_, chiave) in FILE.items():
            p = os.path.join(RADICE, cart, f) if cart else os.path.join(RADICE, f)
            if not os.path.exists(p): continue
            nome, d = leggi(p)
            lista = d.get(chiave) if isinstance(d, dict) else None
            if not isinstance(lista, list): continue
            prima = json.dumps(lista, ensure_ascii=False)
            c = pulisci(lista, chiave)
            if chiave in ("eventi", "serate"):   # 22/12/2026: decisioni del controllo dei link (scripts/verifica_link.py)
                tenute = []
                for e in lista:
                    fatto = VL.applica(e, sigla, VERIFICA) if isinstance(e, dict) else ""
                    if fatto == "quarantena": c["schede di fonti in quarantena: tolte"] += 1; continue
                    if fatto: c["verifica dei link: " + fatto.split(":")[0].split(" (")[0]] += 1
                    tenute.append(e)
                lista[:] = tenute
            if chiave == "eventi":
                G = TP.gruppi(sigla, da_git)
                cam, tol = TP.controlla_date(lista, G) if G else (0, 0)
                c["TicketOne a un'altra data: cambiati"] += cam; c["TicketOne a un'altra data: tolti"] += tol
                c["TicketOne: date corrette con quelle di chi vende"] += getattr(TP.controlla_date, "date_corrette", 0) if G else 0
            tot.update(c)
            if json.dumps(lista, ensure_ascii=False) != prima and not secco:
                scrivi(p, nome, d)
    for k, v in sorted(tot.items()): print(f"{k}: {v}")


if __name__ == "__main__":
    main()
