"""Prova (7/12/2026 15:05, Stefano: i concerti nei locali vanno negli «Spettacoli», nei Clubs solo le serate): estrae dalla
pagina scorri/index.html le regole BALLO, BALLO2 e isClub e le prova con node su casi tipici."""
import json, os, re, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = open(os.path.join(R, "scorri", "index.html"), encoding="utf-8").read()
pezzi = [re.search(r"var BALLO=.*?;\n", t).group(0), re.search(r"var BALLO2=.*?;", t).group(0), re.search(r"var SPET_T=.*?;", t).group(0)]
i = t.index("function isClub(e){"); j = t.index("\n}", i) + 2
pezzi.append(t[i:j])
CASI = [  # (evento, tipo di luogo, nei Clubs?)
    ({"artista": "Amore Audio", "genere": "Rock", "tipo": "", "descrizione": "Concerto dal vivo al Covo Club."}, "Club e locali", False),
    ({"artista": "Gazebo Penguins", "genere": "Rock", "tipo": "", "descrizione": "Indie punk dal vivo."}, "Club e locali", False),
    ({"artista": "Rapper X live", "genere": "Hip hop", "tipo": "", "descrizione": "Il rapper presenta il nuovo disco."}, "Club e locali", False),
    ({"artista": "Techno Night con DJ Y", "genere": "Pop e altra musica", "tipo": "", "descrizione": ""}, "Club e locali", True),
    ({"artista": "Sabato Cupole", "genere": "Serate e club", "tipo": "", "descrizione": "Serata di ballo liscio."}, "Club e locali", True),
    ({"artista": "Disco Party anni 80", "genere": "Pop e altra musica", "tipo": "", "descrizione": ""}, "Club e locali", True),
    # 8/12/2026 21:23: «Serate e club» della fonte non basta per un musical, un'orchestra, un coro gospel
    ({"artista": "Lupin il Musical", "genere": "Serate e club", "tipo": "", "descrizione": "", "luogo": "Teatro Alighieri"}, "Club e locali", False),
    ({"artista": "Orchestra Giovanile Luigi Cherubini - James Conlon", "genere": "Serate e club", "tipo": "", "descrizione": "", "luogo": "Teatro Rossini"}, "Club e locali", False),
    ({"artista": "To Be Choir - Coro Gospel", "genere": "Serate e club", "tipo": "", "descrizione": "", "luogo": "Jazzamore"}, "Club e locali", False),
    ({"artista": "Serata Folk con Orchestra Storia di Romagna", "genere": "Serate e club", "tipo": "", "descrizione": "", "luogo": "Euroclub Dancing"}, "Club e locali", True),
    # 11/12/2026 10:35 (Stefano: «i teatri stanno negli spettacoli»): anche una serata «Serate e club» dentro un teatro
    ({"artista": "Vida Loca - Teatro Verdi", "genere": "Serate e club", "tipo": "", "descrizione": "", "luogo": "Teatro Verdi Cesena"}, "Club e locali", False),
    ({"artista": "Aida", "genere": "Classica", "tipo": "Opera", "descrizione": ""}, "Teatri", False),
]
js = "\n".join(pezzi) + "\nvar LT;function ltS(e){return LT}\nvar casi=" + json.dumps(CASI) + \
     ";console.log(JSON.stringify(casi.map(function(c){LT=c[1];return isClub(c[0])===c[2]})));"
out = subprocess.run(["node", "-e", js], capture_output=True, text=True)
D = []
if out.returncode: D.append("node: " + out.stderr[:200])
else:
    for ok, c in zip(json.loads(out.stdout), CASI):
        if not ok: D.append(f"«{c[0]['artista']}» ({c[1]}) dovrebbe stare {'nei Clubs' if c[2] else 'negli Spettacoli'}")
for x in D: print("FALLITA", x)
print("prova_concerti_spettacoli:", "riuscita" if not D else f"{len(D)} problemi"); sys.exit(1 if D else 0)
