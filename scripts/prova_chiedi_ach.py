#!/usr/bin/env python3
"""Prova di «Chiedi ad Ach» (29/12/2026, scorri/ach.js; Stefano: «deve essere davvero utile … aiutare l'utente a trovare quello
che vuole dove vuole o offrire delle opzioni in base a gusti o geografia»).
1. le frasi scritte si capiscono (quando, dove, che cosa, gratis, bambini, nomi);
2. in ogni provincia, per ogni gusto e periodo, le proposte ci sono davvero nella guida, sono del gusto, nel giorno, nella zona,
   non esaurite e senza doppioni; ognuna dice perché;
3. il giro col dito (telefono piccolo e grande, tablet, PC): domande, proposte, «Vedi» apre proprio quella scheda col suo giorno,
   chiudendola si torna alle proposte; niente esce dallo schermo e i tasti sono abbastanza grandi;
4. se non c'è, lo dice e allarga; un nome che qui non c'è si cerca in tutta Italia.
Uso: python3 scripts/prova_chiedi_ach.py          (sei province e Tutta Italia)
     python3 scripts/prova_chiedi_ach.py --tutte  (tutte le province accese)"""
import json, os, subprocess, sys, time, urllib.request
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORTA = 8937
BASE = f"http://localhost:{PORTA}/"
DIFETTI, MISURE = [], [0]
FRASI = [  # frase, gusti, dettagli, quando (k o fine del nome), dove, extra, nome da cercare
    ("jazz sabato a Faenza", "musica", "jazz", 1, "Faenza", "", ""), ("bambini domenica vicino a me", "", "", 1, "qui", "bimbi", ""),
    ("ridere a gennaio", "ridere", "", 1, None, "", ""), ("stasera a teatro", "teatro", "", 1, None, "sera", ""), ("Scanzi", "", "", 0, None, "", "scanzi"),
    ("qualcosa di gratis questo weekend in Emilia-Romagna", "tutto", "", 1, "Emilia-Romagna", "gratis", ""),
    ("concerto rock a febbraio entro 40 km da Imola", "musica", "rock", 1, "Imola", "", ""), ("capodanno a Rimini", "", "", 1, "Rimini", "", ""),
    ("musical per la famiglia a Roma", "teatro", "musical", 0, "Roma", "bimbi", ""), ("opera lirica a Verona", "teatro", "opera", 0, "Verona", "", ""),
    ("Modena City Ramblers", "", "", 0, None, "", "modena city ramblers"), ("spettacolo comico il 16 gennaio", "ridere", "", 1, None, "", ""),
    ("tributo ai Queen", "musica", "tributo", 0, None, "", "queen"), ("san valentino a lume di candela Firenze", "musica", "candele", 1, "Firenze", "", ""),
    ("reggio emilia teatro", "teatro", "", 0, "Reggio nell'Emilia", "", ""), ("jazz faenza", "musica", "jazz", 0, "Faenza", "", ""), ("Picasso", "", "", 0, None, "", "picasso"),
    ("weekend a Napoli con i miei figli", "", "", 1, "Napoli", "bimbi", ""), ("in tutta Italia balletto", "teatro", "danza", 0, "ita", "", "")]
LEGGI = """f=>{const r=ACH_CHIEDI.prova.leggi(f),d=r.dove;return {g:r.gusti.join('+'),s:Object.values(r.subs).flat().join('+'),q:r.quando?1:0,
  d:d?(d.nome||d.n||d.k):null,e:Object.keys(r.ex).filter(k=>r.ex[k]).join('+'),n:r.q}}"""
# tutte le proposte di una provincia, controllate una per una sui dati della pagina
GIRO = """async([citta])=>{const P=ACH_CHIEDI.prova,out=[],oggi=new Date();oggi.setHours(12);const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),O=iso(oggi);
  const S=P.S;S.dove=citta==='Italia'?{k:'ita'}:{k:'prov',n:citta};await P.comuni();S.pr=await P.porta(S.dove,null,['tutto']);let n=0;
  for(const g of P.G)for(const k of ['oggi','domani','weekend','mese','sempre'])for(const ex of [{},{gratis:true},{bimbi:true},{sera:true}]){
    if(citta==='Italia'&&(k==='oggi'||Object.keys(ex).length))continue;
    S.gusti=[g.k];S.subs={};S.ex=ex;S.q='';S.quando=P.quando(k);const l=P.trova(P.criteri()),v={};
    for(const o of l){n++;const x=o.x,q=S.quando,w=citta+' · '+g.k+' · '+k+' · '+x.titolo;
      if(o.d<q.a||o.d>q.b||o.d<O)out.push(w+': giorno '+o.d+' fuori da '+q.a+'/'+q.b);
      if(x.sez!=='c'&&(x.inizio>o.d||x.fine<o.d))out.push(w+': quel giorno non c\\'è');
      if(x.sez==='c'&&!(x.giorni[o.d]||(o.d===O&&x.orariOggi.length)))out.push(w+': il film quel giorno non è in sala');
      if(x.sez==='c'&&o.h&&!((x.giorni[o.d]||x.orariOggi).includes(o.h)))out.push(w+': orario del film sbagliato');
      if(!g.f(x)||!g.sez.includes(x.sez))out.push(w+': non è del gusto chiesto');if(x.disp==='Esaurito')out.push(w+': esaurito');
      if(ex.gratis&&!x.gratis)out.push(w+': non è gratis');if(ex.bimbi&&!P.bimbi(x))out.push(w+': non è per bambini');if(ex.sera&&!(o.h>='18:00'||o.h<'05:00'))out.push(w+': non è di sera '+o.h);
      const c=x.sez+'|'+x.titolo.toLowerCase()+'|'+(x.sez==='c'?'':x.luogo.toLowerCase());if(v[c])out.push(w+': proposto due volte');v[c]=1}}
  return {n:n,out:out.slice(0,12)}}"""
ESCE = """()=>{const W=innerWidth,r=[];document.querySelectorAll('.achP *').forEach(e=>{if(e.closest('.achZ')||e.closest('svg'))return;const b=e.getBoundingClientRect();if(b.width&&(b.right>W+1||b.left<-1))r.push('esce '+e.className+' '+(e.textContent||'').slice(0,30))});
  document.querySelectorAll('.achP button,.achP a').forEach(e=>{const b=e.getBoundingClientRect();if(b.width&&(b.height<40||b.width<40))r.push('tasto piccolo '+(e.textContent||'').slice(0,20)+' '+Math.round(b.width)+'x'+Math.round(b.height))});
  document.querySelectorAll('.achP button b,.achP h2,.achP h3,.achN>*').forEach(e=>{if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline')r.push('tagliato '+e.textContent.slice(0,30))});return r.slice(0,6)}"""


def ok(c, t):
    MISURE[0] += 1
    if not c: DIFETTI.append(t)


def apri(g, url=""):
    g.goto(BASE + url, wait_until="load"); g.wait_for_selector("#chiediAch", timeout=30000)
    g.evaluate("document.getElementById('chiediAch').click()"); g.wait_for_selector(".achR button", timeout=20000)
    g.evaluate("ACH_CHIEDI.prova.comuni()")


def frase(g, t):
    g.fill(".achF input", t); g.click(".achF button"); g.wait_for_selector(".achV .via", timeout=60000); g.wait_for_timeout(250)


def dito(b, nome, w, h, tocco):
    c = b.new_context(viewport={"width": w, "height": h}, is_mobile=tocco, has_touch=tocco, geolocation={"latitude": 44.286, "longitude": 11.883}, permissions=["geolocation"])
    g = c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200])); apri(g, "ravenna/")
    def misura(dove): r = g.evaluate(ESCE); ok(not r, f"{nome}, {dove}: {r}")
    misura("dove")
    g.locator(".achR button", has_text="Vicino a me").click(); g.wait_for_selector(".achG button", timeout=40000); misura("che cosa")
    n1 = int(g.inner_text(".achG [data-k=teatro] i")); ok(n1 > 0, f"{nome}: nessuno spettacolo vicino a Solarolo")
    g.click(".achG [data-k=teatro]"); g.click(".achG [data-k=musica]"); g.click(".achV .via"); g.wait_for_timeout(200); misura("dettaglio")
    g.click(".achV .via"); g.wait_for_timeout(300); misura("quando"); g.locator(".achR button", has_text="prossimo mese").click(); g.wait_for_timeout(300)
    if g.locator(".achX").count() == 0: misura("ultima cosa"); g.locator(".achV .via").click()
    g.wait_for_selector(".achX", timeout=40000); misura("proposte")
    ok(g.locator(".achX").count() == 3, f"{nome}: non tre proposte"); per = g.locator(".achW").all_inner_texts()
    ok(all("km da te" in p or "due passi" in p for p in per), f"{nome}: manca la distanza nel perché {per}")
    g.click("[data-a=altre]"); ok(g.locator(".achX").count() > 3, f"{nome}: «Altre proposte» non aggiunge")
    for i in range(3):
        a = g.locator(".achX").nth(i); tit = a.locator("h3").inner_text(); gio = a.locator(".achD b").inner_text(); ora = a.locator(".achD u").inner_text() if a.locator(".achD u").count() else ""
        a.locator("[data-a=vedi]").click(); g.wait_for_selector("#flusso .carta", timeout=20000); g.wait_for_timeout(500)
        v = g.evaluate("()=>{const F=document.getElementById('flusso'),c=[...F.querySelectorAll('.carta')].find(c=>{const a=c.getBoundingClientRect(),b=F.getBoundingClientRect();return Math.abs(a.top-b.top)<30});return c?c.innerText:''}")
        ok(tit.lower()[:25] in v.lower(), f"{nome}: «Vedi» di {tit} apre {v[:60]!r}"); ok(gio in v and ora in v, f"{nome}: {tit}: il giorno {gio} {ora} non è nella scheda")
        g.keyboard.press("Escape"); g.wait_for_timeout(200); ok(g.evaluate("ACH_CHIEDI.aperto()&&document.getElementById('schermo').hidden"), f"{nome}: chiusa la scheda non si torna alle proposte")
    s = g.locator(".achX").first.locator("[data-a=salva]"); s.click(); ok(s.inner_text() == "Salvato", f"{nome}: Salva non salva")
    ok(g.evaluate("JSON.parse(localStorage.getItem('ach-salvati')||'[]').length") == 1, f"{nome}: il salvato non è nei Salvati")
    d = g.locator(".achN a").first
    if d.count(): ok("achdinners.com/#vicino=" in d.get_attribute("href"), f"{nome}: «Dove mangiare» non porta a Dinners")
    g.locator(".achZ button").first.click(); g.wait_for_timeout(200); misura("cambia zona"); g.locator(".achC button", has_text="50 km").click(); g.wait_for_selector(".achX", timeout=60000)
    ok("50 km" in g.inner_text(".achZ"), f"{nome}: la zona non cambia")
    g.locator(".achV .via").click(); g.wait_for_timeout(200); ok("A Ravenna e provincia" in g.inner_text(".achB"), f"{nome}: dopo una scheda di un'altra provincia Ach dimentica da dove si è partiti")
    g.keyboard.press("Escape"); g.wait_for_timeout(150); ok(not g.evaluate("ACH_CHIEDI.aperto()"), f"{nome}: Esc non chiude")
    ok(not err, f"{nome}: errori {err}"); c.close()


def main():
    from playwright.sync_api import sync_playwright
    try:
        urllib.request.urlopen(BASE, timeout=1).close(); raise SystemExit(f"ERRORE: la porta {PORTA} è già occupata")
    except SystemExit: raise
    except Exception: pass   # muto: porta libera, è quello che si vuole
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORTA)], cwd=RADICE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        try: urllib.request.urlopen(BASE, timeout=2).close(); break
        except Exception: time.sleep(.5)
    try:
        citta = {k: v for k, v in json.load(open(os.path.join(RADICE, "dati", "citta_pubbliche.json"), encoding="utf-8"))["citta"].values()}
        scelte = citta if "--tutte" in sys.argv else {k: citta[k] for k in ("Bologna", "Ravenna", "Milano", "Napoli", "Sud Sardegna", "Isernia") if k in citta}
        with sync_playwright() as p:
            b = p.chromium.launch(); g = b.new_page(viewport={"width": 390, "height": 844}); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            apri(g, "?citta=bo")
            for f, gu, su, q, d, ex, n in FRASI:
                r = g.evaluate(LEGGI, f); ok((r["g"], r["s"], r["q"], r["d"], r["e"], r["n"]) == (gu, su, q, d, ex, n), f"frase «{f}»: capito {r}")
            for nome, cart in list(scelte.items()) + [("Italia", "italia")]:
                if nome != "Bologna": apri(g, cart + "/")
                r = g.evaluate(GIRO, [nome]); MISURE[0] += r["n"]; DIFETTI.extend(r["out"])
                if r["n"] == 0: DIFETTI.append(f"{nome}: nessuna proposta")
                if "--tutte" in sys.argv: print(nome, r["n"], flush=True)
            apri(g, "isernia/"); frase(g, "Picasso"); ok(g.locator(".achX").count() > 0 and "Tutta Italia" in g.inner_text(".achZ"), "Picasso da Isernia non si cerca in tutta Italia")
            apri(g, "isernia/"); frase(g, "zzqwx inesistente"); ok("Non ho trovato niente" in g.inner_text(".achQ"), "una parola inesistente dovrebbe dirlo")
            apri(g, "isernia/"); frase(g, "ridere domani a Isernia"); t = g.inner_text(".achB"); ok("Ho " in t or "Ti propongo" in t or "Ecco" in t, "quando c'è poco non spiega come ha allargato")
            ok(not err, f"errori della pagina: {err[:4]}")
            for nome, w, h, to in (("telefono piccolo", 320, 568, True), ("telefono", 390, 844, True), ("tablet", 820, 1180, True), ("PC", 1440, 900, False)): dito(b, nome, w, h, to)
            b.close()
    finally: srv.terminate()


if __name__ == "__main__":
    main()
    print(f"prova_chiedi_ach: {MISURE[0]} controlli, {len(DIFETTI)} difetti")
    for d in DIFETTI[:40]: print("  -", d)
    sys.exit(1 if DIFETTI else 0)
