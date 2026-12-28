"""Titoli e orari che si leggono bene (28/12/2026, Stefano: «assessment sotto tutti i punti di vista»).
Uso: python3 scripts/titoli.py [file.js ...]   (senza file: tutti). Lo lancia scripts/salva.sh prima di ogni salvataggio.
  - un titolo TUTTO MAIUSCOLO (107 spettacoli, 20 mostre, 20 serate) diventa «Tutto Maiuscolo»; sigle e numeri romani restano;
  - un orario impossibile per uno spettacolo («Tape» al Filodrammatici alle 03:28) diventa «n.d.»: la sera di un club no.
Cambia solo il testo dentro le virgolette, il resto del file resta identico."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIGLE = set("DJ MC EP LP TV UK USA NY NYE NYD NYE/NYD XL XXL ORT KOB WTF MAXXI MAMBO GAM MAST UNESCO RAI FIAT BMW AC/DC ABBA CCCP REM U2 PFM B2B B3B VIP LGBTQ LGBT DNA CD DVD VR AI SOS BTS NATO ONU".split())
ROMANI = re.compile(r"^(?=[IVXL]+$)(X{0,3})(IX|IV|V?I{0,3})$")
PICCOLE = set("e ed o di a da in con su per tra fra il lo la i gli le l un uno una del dello della dei degli delle al allo alla ai agli alle dal dalla dai nel nella nei sul sulla che the of and to by at de el y et for from".split())


def titolo_leggibile(t):
    lettere = [c for c in t or "" if c.isalpha()]
    if len(lettere) < 9 or not (t or "").isupper() or len(t.split()) < 2: return t
    inizio, out = True, []
    for w in re.split(r"(\s+)", t):
        if not w.strip(): out.append(w); continue
        nudo = re.sub(r"^\W+|\W+$", "", w)
        if not nudo: out.append(w); inizio = inizio or w in ("-", "–", "—", "|", "/", ":", "·"); continue
        inizio = inizio or w[0] in "«“\"(["
        if re.fullmatch(r"\d+(ST|ND|RD|TH)", nudo): out.append(w.lower())
        elif nudo in SIGLE or (ROMANI.match(nudo) and nudo != "I") or not re.search(r"[AEIOUÀÈÉÌÒÙY]", nudo): out.append(w)
        elif nudo.lower() in PICCOLE and not inizio: out.append(w.lower())
        else:
            # la prima lettera di ogni pezzo; dopo l'apostrofo maiuscola solo se prima c'è un articolo («L’Opera», «Sant’Elia», non «Year’S»)
            x = re.sub(r"[^\W\d_]+", lambda m: m.group(0).capitalize(), w)
            x = re.sub(r"(?i)(['’])(S|T|RE|LL|M|D|VE)\b(?![’'])", lambda m: m.group(1) + m.group(2).lower(), x)
            x = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m.group(1) + m.group(2).lower(), x)
            if not inizio: x = re.sub(r"^(\W*)(L|Un|D|Dell|All|Nell|Dall|Sull|Degl)(['’])(?=\w)", lambda m: m.group(1) + m.group(2).lower() + m.group(3), x)
            out.append(x)
        inizio = bool(re.search(r"[.:!?]$", w))
    return "".join(out)


def ora_impossibile(e):
    """Niente comincia fra le 2:30 e le 6 (salvo la notte di Capodanno): a teatro è un errore della fonte, nei club è l'ora di chiusura
    («Chupame» al Club Modà alle 04:00). Fra l'1:30 e le 2:30 vale solo per club e feste."""
    m = re.match(r"(\d\d):(\d\d)$", str(e.get("ora") or ""))
    if not m or not ("01:30" <= m.group(0) < "06:00") or (e.get("data") or "")[5:] == "01-01": return False
    if m.group(0) >= "02:30": return True
    return bool(re.search(r"(?i)\b(teatro|auditorium|cinema|chiesa|basilica|duomo|museo|palazzo|biblioteca|conservatorio)\b", e.get("luogo") or ""))


def sistema(txt):
    """(testo nuovo, quanti titoli, quanti orari) di un file dati."""
    n = [0, 0]

    def tit(m):
        t = json.loads(m.group(2)); x = titolo_leggibile(t)
        if x == t: return m.group(0)
        n[0] += 1; return m.group(1) + json.dumps(x, ensure_ascii=False)
    txt = re.sub(r'("(?:artista|titolo)"\s*:\s*)("(?:[^"\\]|\\.)*")', tit, txt)
    try: dati = json.JSONDecoder().raw_decode(txt[txt.index("{"):])[0]
    except ValueError: return txt, n[0], 0
    for v in dati.values():
        for e in v if isinstance(v, list) else ():
            if isinstance(e, dict) and e.get("id") and ora_impossibile(e):
                y, k = re.subn(r'("id"\s*:\s*%s\s*,(?:(?!"id"\s*:).)*?"ora"\s*:\s*)"%s"' % (re.escape(json.dumps(e["id"])), re.escape(e["ora"])), r'\1"n.d."', txt, count=1, flags=re.S)
                txt = y; n[1] += k
    return txt, n[0], n[1]


def main(arg):
    nomi = ("eventi.js", "mostre.js", "serate.js", "incontri.js", "visite.js")
    fs = [f if os.path.isabs(f) else os.path.join(R, f) for f in arg] or [f for n in nomi for f in [os.path.join(R, n)] + glob.glob(os.path.join(R, "*", n))]
    tot = [0, 0]
    for f in fs:
        if os.path.basename(f) not in nomi or not os.path.exists(f) or os.sep + "italia" + os.sep in f: continue
        v = open(f, encoding="utf-8").read(); x, a, b = sistema(v)
        if x != v: open(f, "w", encoding="utf-8").write(x); tot[0] += a; tot[1] += b
    if any(tot): print(f"titoli.py: {tot[0]} titoli maiuscoli resi leggibili, {tot[1]} orari impossibili tolti")


if __name__ == "__main__":
    main(sys.argv[1:])
