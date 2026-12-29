/* 29/12/2026 (Stefano: «un assistente che chiamiamo "Chiedi ad Ach": tramite alcune domande ti guida tra i vari eventi in base alle
   caratteristiche delle fonti … in basso a destra al posto di Scorri, deve essere davvero utile … trovare quello che vuole dove
   vuole o offrire delle opzioni in base a gusti o geografia»).
   Lavora tutto nel telefono di chi guarda, sui dati della guida: niente intelligenza artificiale a pagamento, niente mandato fuori.
   Arriva solo al primo tocco del tasto (apriAch in scorri/index.html, che gli passa le funzioni della pagina in A).
   Regole: propone solo appuntamenti che ci sono nella guida; ogni proposta dice perché; se allarga la ricerca lo dice; le
   affiliazioni e i link dei biglietti non contano mai nella scelta. Prova: scripts/prova_chiedi_ach.py */
(function(){
"use strict";
var casa0=null,A=null,B=null,S=null,COM=null,ultimiX=[],turno=0;
function n(s){return String(s==null?"":s).normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[’`]/g,"'").toLowerCase()}
function e(s){return A.esc(s)}

/* ---------- le caratteristiche, lette da tipo, genere, titolo e descrizione delle fonti ---------- */
var R={
 ridere:/\bcomic[oai]\b|comicita|cabaret|stand.?up|risate|esilarant|umoris|si ride|far ridere|ridere\b/,
 bimbi:/\bbambin[ie]\b|\bbimb[ie]\b|per (tutta la famiglia|famiglie|le famiglie|ragazzi|i piu piccoli)|adatto a tutta la famiglia|teatro (ragazzi|famiglie|per ragazzi)|burattin|marionett|fiab[ae]|\bfavol[ae]\b|\bdai \d+ anni|a partire dai \d+ anni|\bclown\b|\bdisney\b|cartoni animati|baby ?dance|letture animate/,
 tributo:/\btribut[eo]\b|cover band|omaggio (a|al|alla|ai|agli)\b|le canzoni di\b/,
 candele:/candle ?light|candle concert|lume di candela|a luce di candela/,
 classici:/shakespeare|pirandello|goldoni|moliere|cechov|\bibsen\b|eduardo de filippo|\bdi eduardo\b|euripide|sofocle|eschilo|aristofane|\bplauto\b|beckett|\bbrecht\b|\bdante\b|\bfeydeau\b|cyrano|\bamleto\b|\bmacbeth\b|romeo e giulietta/,
 pensare:/giornata della memoria|\bshoah\b|olocausto|teatro civile|impegno civile|\bmafi[ae]\b|migranti|violenza (di genere|sulle donne|contro le donne)|diritti (umani|civili)|storia vera|inchiesta/,
 insolito:/immersiv|interattiv|itinerant|improvvisazion|illusionis|\bmagia\b|mentalis|acrobat|\bcirco\b|sul ghiaccio|ice show|cena con delitto|al buio|realta virtuale|ombre cinesi/,
 feste:/capodann|\bnatal|epifania|befana|san silvestro/,
 cantautori:/cantautor|canzone d'autore|\bacustic/
};
function testo(x){return x._at||(x._at=n(x.titolo+" . "+(x.tipo||"")+" . "+(x.rassegna||"")+" . "+(x.descr||"")))}
function ha(k){return function(x){return R[k].test(testo(x))}}
function gen(){var g=[].slice.call(arguments);return function(x){return g.indexOf(x.genere)>=0}}
function tip(re){return function(x){return re.test(x.tipo||"")}}
function comico(x){return x.sez==="s"&&(/^Comic/i.test(x.tipo||"")||(!musica(x)&&R.ridere.test(testo(x))))}
function musica(x){return x.sez==="s"&&(/^(Pop|Rock|Jazz|Classica)$/.test(x.genere)||/concert|sinfonic|cameristic|corale|recital/i.test(x.tipo||""))&&!/^(Musical|Danza|Opera|Prosa|Comic)/i.test(x.tipo||"")}
function teatro(x){return x.sez==="s"&&!musica(x)}
function bimbi(x){return x.sez!=="k"&&(/^Family$/i.test(x.tipo||"")||(x.sez==="c"&&/Animazione|Ragazzi|Famiglia/.test((x.generiFilm||[]).join()))||R.bimbi.test(testo(x)))}
function sub(k,nome,f){return {k:k,nome:nome,f:f}}
/* i gusti: ognuno sa riconoscere le sue schede; «dopo» sono i dettagli della seconda domanda */
var ICO={ridere:'<circle cx="12" cy="12" r="9"/><path d="M7.5 13.500a4.600 4.600 0 0 0 9 0zM8.500 9h.01M15.500 9h.01"/>',musica:'<path d="M9 18V6l11-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="17.500" cy="16" r="2.500"/>',
 teatro:'<path d="M4 5c5 2 11 2 16 0v7a8 8 0 0 1-16 0zM8.500 10h.01M15.500 10h.01M9 14.500c2 1.500 4 1.500 6 0"/>',ballare:'<circle cx="12" cy="12" r="7"/><path d="M12 2v3M5 12h14M12 5c-3 4-3 10 0 14M12 5c3 4 3 10 0 14"/>',
 arte:'<rect x="4" y="4" width="16" height="16" rx="1.500"/><path d="m5 17 5-5 3 3 3-4 3 3"/>',cinema:'<rect x="3" y="6" width="18" height="13" rx="2"/><path d="m3 10 18 0M8 6l-2 4M14 6l-2 4M20 6l-2 4"/>',
 bimbi:'<circle cx="12" cy="8" r="4.500"/><path d="M12 12.500V21M12 21c-2-2 2-3 0-5M10.500 7h.01M13.500 7h.01"/>',visite:'<circle cx="12" cy="12" r="9"/><path d="m15.500 8.500-2 5-5 2 2-5z"/>',
 incontri:'<path d="M12 6c-2-1.500-5-2-8-1.500V18c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V4.500C17 4 14 4.500 12 6zM12 6v13.500"/>',insolito:'<path d="m12 3 2.400 6 6.100.5-4.700 4 1.500 6L12 16.200 6.700 19.500l1.500-6-4.700-4 6.100-.5z"/>',
 tutto:'<path d="M4 8h3c5 0 5 8 10 8h3M4 16h3c2 0 3.200-1.300 4.200-2.800M13.800 10C14.700 8.700 15.700 8 17 8h3M18 5.500 20.500 8 18 10.500M18 13.500l2.500 2.500-2.500 2.500"/>'};
var G=[
 {k:"ridere",nome:"Ridere",s:"comici e cabaret",sez:"s",f:comico},
 {k:"musica",nome:"Musica",s:"concerti di ogni genere",sez:"s",f:musica,dom:"Che musica?",dopo:function(){return [sub("rock","Rock",gen("Rock")),sub("pop","Pop e italiana",gen("Pop")),sub("jazz","Jazz e blues",function(x){return x.genere==="Jazz"||/\bjazz\b|\bblues\b|swing/.test(testo(x))}),
  sub("classica","Classica",gen("Classica")),sub("tributo","Tributi e omaggi",ha("tributo")),sub("cantautori","Cantautori",ha("cantautori")),sub("candele","A lume di candela",ha("candele"))]}},
 {k:"teatro",nome:"Teatro",s:"prosa, musical, opera",sez:"s",f:teatro,dom:"Che spettacolo?",dopo:function(){return [sub("prosa","Prosa",tip(/^Prosa|Dialettale/)),sub("musical","Musical",tip(/^Musical/)),sub("danza","Danza e balletto",function(x){return /^Danza/.test(x.tipo||"")||/\bballetto\b/.test(testo(x))}),
  sub("opera","Opera lirica",tip(/^Opera/)),sub("classici","Grandi classici",ha("classici")),sub("pensare","Che fa pensare",ha("pensare")),sub("brillante","Commedie",function(x){return /\bcommedia\b/.test(testo(x))})]}},
 {k:"ballare",nome:"Ballare",s:"club, dj e feste",sez:"k",f:function(x){return x.sez==="k"},dom:"Che serata?",dopo:"genere"},
 {k:"arte",nome:"Mostre",s:"musei e gallerie",sez:"m",f:function(x){return x.sez==="m"},dom:"Che mostre?",dopo:"genere"},
 {k:"cinema",nome:"Cinema",s:"i film in sala",sez:"c",f:function(x){return x.sez==="c"},dom:"Che film?",dopo:"generiFilm"},
 {k:"bimbi",nome:"Bambini",s:"spettacoli e film per loro",sez:"scmivz",f:bimbi},
 {k:"visite",nome:"Visite",s:"visite guidate",sez:"v",f:function(x){return x.sez==="v"}},
 {k:"incontri",nome:"Incontri",s:"autori e conferenze",sez:"i",f:function(x){return x.sez==="i"}},
 {k:"insolito",nome:"Insolito",s:"magia, circo, immersivi",sez:"smivz",f:function(x){return x.sez==="z"||(x.sez!=="k"&&R.insolito.test(testo(x)))}},
 {k:"tutto",nome:"Sorprendimi",s:"scelgo io, un po' di tutto",sez:"skzmciv",f:function(){return true}}];
function gu(k){return G.filter(function(g){return g.k===k})[0]}
function subDi(g){if(typeof g.dopo==="function")return g.dopo();if(!g.dopo)return [];
  var c={};dati().forEach(function(x){if(g.f(x))[].concat(x[g.dopo]||[]).forEach(function(v){if(v&&v!=="Altri"&&v!=="Mostra")c[v]=(c[v]||0)+1})});
  return Object.keys(c).sort(function(a,b){return c[b]-c[a]}).slice(0,12).map(function(v){return sub("="+v,v,function(x){return [].concat(x[g.dopo]||[]).indexOf(v)>=0})})}
function subNome(g,k){if(k.charAt(0)==="=")return k.slice(1);var q=typeof g.dopo==="function"?g.dopo().filter(function(z){return z.k===k})[0]:null;return q?q.nome:k}
function subF(g,k){if(k.charAt(0)==="=")return function(x){return [].concat(x[g.dopo]||[]).indexOf(k.slice(1))>=0};
  return (g.dopo().filter(function(z){return z.k===k})[0]||{f:function(){return true}}).f}

/* ---------- quando ---------- */
function gg(k){return A.piu(k)}
function dataT(d){var p=d.split("-");return new Date(+p[0],+p[1]-1,+p[2])}
function dataN(d,lungo){var t=dataT(d).toLocaleDateString("it-IT",lungo?{weekday:"long",day:"numeric",month:"long"}:{weekday:"short",day:"numeric",month:"short"});return t}
function quando(k){var o=A.oggi,w=A.weekend();
  if(k==="oggi")return {k:k,a:o,b:o,nome:"Oggi"};
  if(k==="domani")return {k:k,a:gg(1),b:gg(1),nome:"Domani"};
  if(k==="weekend")return {k:k,a:w[0],b:w[1],nome:"Questo weekend"};
  if(k==="weekend2")return {k:k,a:A.spostaG(w[1],5),b:A.spostaG(w[1],7),nome:"Il weekend seguente"};
  if(k==="sette")return {k:k,a:o,b:gg(7),nome:"Nei prossimi 7 giorni"};
  if(k==="mese")return {k:k,a:o,b:gg(30),nome:"Nel prossimo mese"};
  if(k==="sempre")return {k:k,a:o,b:"9999-12-31",nome:"Quando capita"};
  if(/^\d{4}-\d\d-\d\d$/.test(k))return {k:k,a:k,b:k,nome:dataN(k)};
  var m=/^(\d{4}-\d\d-\d\d)\/(\d{4}-\d\d-\d\d)\/(.+)$/.exec(k);return m?{k:k,a:m[1],b:m[2],nome:m[3]}:quando("sempre")}

/* ---------- dove ---------- */
function km(a,b){var r=Math.PI/180,dl=(b[0]-a[0])*r,dg=(b[1]-a[1])*r,s=Math.pow(Math.sin(dl/2),2)+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.pow(Math.sin(dg/2),2);return 12742*Math.asin(Math.sqrt(s))}
function comuni(){if(COM)return Promise.resolve(COM);
  return fetch("../scorri/comuni.json").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(J){var l=[],per={},pv={};for(var k in A.SIGLA)pv[String(A.SIGLA[k]).toUpperCase()]=k;
    for(var s in J.p)for(var i=0;i<J.p[s].length;i+=3){var c={n:J.p[s][i],p:[J.p[s][i+1],J.p[s][i+2]],prov:pv[s]||null,sg:s};l.push(c);var q=n(c.n);(per[q]=per[q]||[]).push(c)}
    COM={l:l,per:per};return COM})}
/* come si dice di solito → il nome del comune */
var ALIAS={"reggio emilia":"reggio nell'emilia","reggio calabria":"reggio di calabria"};
function comuneDi(nome,prov){var q=n(nome),l=COM&&(COM.per[ALIAS[q]||q]);if(!l)return null;return l.filter(function(c){return c.prov===prov})[0]||l[0]}
function provAccesa(p){return A.CITTA.some(function(c){return c[0]===p})}
function zonaKm(p,k,nome){return {k:"km",p:p,km:k,nome:nome}}
function doveNome(d){if(!d)return "";if(d.k==="prov")return d.n+" e provincia";if(d.k==="reg")return d.n;if(d.k==="ita")return "Tutta Italia";return (d.nome==="te"?"Vicino a te":d.nome)+" · "+d.km+" km"}
function province(d){if(d.k==="prov")return [d.n];if(d.k==="ita")return ["Italia"];
  if(d.k==="reg")return A.CITTA.filter(function(c){return c[0]!=="Italia"&&c[2]===d.n}).map(function(c){return c[0]});
  var v={};COM.l.forEach(function(c){if(c.prov&&!v[c.prov]&&km(d.p,c.p)<=d.km&&provAccesa(c.prov))v[c.prov]=1});return Object.keys(v)}
/* i dati che servono: le province della zona, intere; di Tutta Italia solo le sezioni e il periodo chiesti */
function porta(d,q,gusti){var pr=province(d);
  return Promise.all(pr.map(function(p){return A.prepara(p).then(function(){
    if(p!=="Italia")return A.completo(p);
    var s={};(gusti.length?gusti:["tutto"]).forEach(function(k){gu(k).sez.split("").forEach(function(z){s[z]=1})});
    var l=Object.keys(s).filter(function(z){return z!=="s"});if(s.s&&(!q||q.b>gg(13)))l.push("resto");return A.serve("Italia",l)})})).then(function(){return pr})}
function dati(){var out=[],pr=S.pr||[];pr.forEach(function(p){var d=A.D()[p];if(!d)return;A.SEZ.forEach(function(s){(d[s.k]||[]).forEach(function(x){x._ap=p;out.push(x)})})});return out}
function puntoX(x){if(x._apt!==undefined&&(x._apt||COM===null))return x._apt;var C=A.coord(),p=x._lat&&x._lon?[x._lat,x._lon]:null,v=C&&C[x.luogo+"|"+x.citta];
  if(!p&&v&&v[0])p=[v[0],v[1]];
  if(!p&&COM){var c=comuneDi(x.citta,x._ap==="Italia"?A.provDi(x):x._ap);if(c)p=c.p}
  x._apt=p||null;return x._apt}

/* ---------- la scelta ---------- */
function minuti(h){var m=/^(\d{1,2})[:.](\d\d)/.exec(h||"");return m?+m[1]*60+ +m[2]:null}
function quandoX(x,q){   // il primo giorno (e l'ora) della scheda dentro il periodo, o null
  var ora=A.adesso();
  if(x.sez==="c"){var g=Object.keys(x.giorni||{});if(!g.length&&(x.orariOggi||[]).length)g=[A.oggi];g=g.filter(function(d){return d>=q.a&&d<=q.b&&d>=A.oggi}).sort();
    for(var i=0;i<g.length;i++){var o=((x.giorni&&x.giorni[g[i]])||(g[i]===A.oggi?x.orariOggi:[])||[]).filter(function(h){return g[i]!==A.oggi||h>=ora||h<"05:00"});
      var f=o.filter(function(h){return fascia(h)});if(f.length)return {d:g[i],h:f[0],tutti:f}}return null}
  var a=x.inizio<A.oggi?A.oggi:x.inizio;if(a<q.a)a=q.a;if(a>q.b||a>x.fine)return null;
  if(x.sez==="m")return S.ex.sera?null:{d:a,h:""};
  var h=A.oraDi(x);if(h&&h!==""&&x.sez!=="v"&&a===A.oggi&&h<ora&&h>="05:00"){if(x.fine<=a||q.b<=a)return null;a=A.spostaG(a,1);if(a>x.fine||a>q.b)return null}
  if(!fascia(h))return null;return {d:a,h:h}}
function fascia(h){var m=minuti(h);if(S.ex.sera)return m!=null&&(m>=1080||m<300);if(S.ex.giorno)return m!=null&&m>=300&&m<1080;return true}
function gustiX(x,gusti,subs){var r=[];gusti.forEach(function(k){var g=gu(k);if(g.sez.indexOf(x.sez)<0||!g.f(x))return;
  var s=subs[k]||[];if(s.length){var q=s.filter(function(z){return subF(g,z)(x)});if(!q.length)return;r.push({g:k,s:q})}else r.push({g:k,s:[]})});return r}
function parole(q,x){return A.cercaIn(q,x.titolo+" "+x.luogo+" "+x.citta+" "+(x.descr||"")+" "+(x.regia||"")+" "+(x.interpreti||"")+" "+x.genere)}
function seme(s){var h=7;for(var i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))%9973;return h/9973}
/* quanto dice davvero la descrizione: tolte le parole del titolo, del luogo e della data («MercoleGin», serata al Lab 16, mercoledì…) */
var COMUNI_=/^(appuntamento|serata|scena|programma|concerto|spettacolo|teatro|stagione|rassegna|circuito|regionale|agenda|gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|lunedi|martedi|mercoledi|giovedi|venerdi|sabato|domenica|alle|dalle|della|delle|dello|degli|nella|sulla|biglietti|ingresso|orario|ore)$/;
function ricca(x){if(x._ar!=null)return x._ar;var no={};n(x.titolo+" "+x.luogo+" "+x.citta).split(/[^a-z0-9]+/).forEach(function(w){no[w]=1});
  var c={};n(x.descr).split(/[^a-z]+/).forEach(function(w){if(w.length>3&&!no[w]&&!COMUNI_.test(w))c[w]=1});return x._ar=Object.keys(c).length}
function trova(C){   // C = criteri {gusti, subs, quando, dove, ex, q}
  var c=C.dove.k==="km"?C.dove.p:null,out=[],film={},cose={},gusti=C.gusti.length?C.gusti:["tutto"];
  dati().forEach(function(x){
    if(x.id==="sv"||x.fine<A.oggi||x.disp==="Esaurito"||/^(annullat|rinviat)/i.test(x.titolo))return;
    if(C.q){if(!parole(C.q,x))return}
    var gm=gustiX(x,gusti,C.subs);if(!gm.length)return;
    if(C.ex.bimbi&&!bimbi(x))return;if(C.ex.gratis&&!x.gratis)return;
    var t=quandoX(x,C.quando);if(!t)return;
    var p=null,d=null;if(c){p=puntoX(x);if(!p)return;d=km(c,p);if(d>C.dove.km)return}
    var v=0;gm.forEach(function(m){v+=2+Math.min(2,m.s.length)});
    v+=Math.min(3,ricca(x)*.3);
    if(x.sez!=="m"&&x.sez!=="v"&&x.inizio===x.fine)v+=1;
    if(d!=null)v-=d/Math.max(8,C.dove.km/4);
    v-=Math.min(3,Math.max(0,(A.giorniFra(C.quando.a,t.d)))*.12);
    if(x.gratis)v+=.6;if(x.sez==="v"&&gusti.indexOf("visite")<0)v-=3;if(x.sez==="s"&&!t.h)v-=.8;
    if(C.q&&A.cercaIn(C.q,x.titolo))v+=6;
    v+=seme(x.id+"|"+S.giro)*1.6;
    var o={x:x,d:t.d,h:t.h,tutti:t.tutti,km:d,g:gm,v:v};
    if(x.sez==="c"){var kt=n(x.titolo);if(film[kt]){film[kt].altre++;if((d!=null?d:0)<(film[kt].km||0)){o.altre=film[kt].altre;out[out.indexOf(film[kt])]=o;film[kt]=o}return}o.altre=0;film[kt]=o}
    else{var kk=n(x.titolo).replace(/[^a-z0-9]/g,"").slice(0,28)+"|"+n(x.luogo);if(cose[kk]){if(o.d<cose[kk].d){o.date=(cose[kk].date||1)+1;out[out.indexOf(cose[kk])]=o;cose[kk]=o}else cose[kk].date=(cose[kk].date||1)+1;return}cose[kk]=o}
    out.push(o)});
  return ordina(out)}
/* le prime proposte sono diverse fra loro: non tre volte lo stesso teatro, artista o genere */
function ordina(l){l.sort(function(a,b){return b.v-a.v});var pool=l.slice(0,160),r=[],L={},T={},Q={};
  while(pool.length&&r.length<60){var bi=0,bv=-1e9;for(var i=0;i<pool.length;i++){var o=pool[i],t=n(o.x.titolo).slice(0,18),w=o.v-(L[o.x.luogo]||0)*3-(T[t]||0)*5-(Q[o.x.sez+o.x.genere+(o.x.tipo||"")]||0)*(S.gusti.length===1?.5:1.1);if(w>bv){bv=w;bi=i}}
    var s=pool.splice(bi,1)[0];r.push(s);L[s.x.luogo]=(L[s.x.luogo]||0)+1;var ti=n(s.x.titolo).slice(0,18);T[ti]=(T[ti]||0)+1;var qq=s.x.sez+s.x.genere+(s.x.tipo||"");Q[qq]=(Q[qq]||0)+1}
  r.scelte=r.length;var gia_={};r.forEach(function(o){gia_[o.x._ap+o.x.id+o.d]=1});l.forEach(function(o){if(!gia_[o.x._ap+o.x.id+o.d])r.push(o)});r.totale=l.length;r.tutte=l;return r}
function criteri(){return {gusti:S.gusti.slice(),subs:S.subs,quando:S.quando||quando("sempre"),dove:S.dove,ex:S.ex,q:S.q}}
/* quando c'è poco: si allarga una cosa sola alla volta e si dice quale; «con i bambini» e «gratis» non si tolgono mai da soli */
function allarga(C,visti){
  var prove=[],q=C.quando,conSub=C.gusti.some(function(k){return (C.subs[k]||[]).length});
  function P(dico,mod,serve){var N=Object.assign({},C);mod(N);prove.push({dico:dico,C:N,serve:serve})}
  if(q.b<"9999"){var fino=A.spostaG(q.b,q.a===q.b?7:30);P("Ho guardato anche "+(q.a===q.b?"nei giorni vicini":"nelle settimane dopo"),function(N){N.quando={k:"x",a:q.a===q.b&&A.spostaG(q.a,-2)>=A.oggi?A.spostaG(q.a,-2):q.a===q.b?A.oggi>q.a?A.oggi:q.a:q.a,b:fino,nome:""}})}
  var c=centro(C.dove);if(c){var kk=C.dove.k==="km"?Math.min(120,Math.max(40,C.dove.km*2)):60;if(C.dove.k!=="km"||kk>C.dove.km)P("Ho allargato a "+kk+" km da "+(C.dove.nome==="te"?"te":C.dove.nome||C.dove.n),function(N){N.dove=zonaKm(c,kk,C.dove.nome||C.dove.n)},true)}
  if(conSub)P("Ho lasciato stare il dettaglio sul genere",function(N){N.subs={}});
  if(q.b<"9999")P("Ho tolto il limite della data",function(N){N.quando=quando("sempre")});
  var i=0;return (function passo(){if(i>=prove.length)return Promise.resolve(null);var p=prove[i++];
    return (p.serve?porta(p.C.dove,p.C.quando,p.C.gusti):Promise.resolve(null)).then(function(pr){var prima=S.pr;if(pr)S.pr=pr;var l=trova(p.C),tot=l.totale;S.pr=prima;
      l=l.filter(function(o){return !visti[o.x.id+"|"+o.x.titolo]});if(l.length>=1)return {dico:p.dico,l:l};return passo()},passo)})()}
function centro(d){if(d.k==="km")return d.p;if(d.k!=="prov")return null;var c=comuneDi(A.capo(d.n),d.n);return c?c.p:(window.PM_LL||{})[d.n]||null}

/* ---------- capire una frase scritta, senza AI: quando, dove, che cosa; il resto si cerca come nome ---------- */
var MESI=["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"],
 SETT=["domenica","lunedi","martedi","mercoledi","giovedi","venerdi","sabato"];
var CHE=[["musica","tributo",/\btribut[oi]\b|cover band|\bcover\b/],["musica","candele",/candle ?light|lume di candela|candele/],["musica","jazz",/\bjazz\b|\bblues\b|\bswing\b/],["musica","classica",/musica classica|\bclassica\b|\borchestra\b|sinfonic[ao]|\bcoro\b/],["musica","rock",/\brock\b|\bmetal\b|\bpunk\b/],["musica","cantautori",/cantautor[ei]/],["musica","pop",/\bpop\b|musica italiana/],
 ["teatro","musical",/\bmusicals?\b/],["teatro","danza",/\bdanza\b|\bballett[oi]\b/],["teatro","opera",/\bopera lirica\b|\blirica\b|\bopera\b/],["teatro","prosa",/\bprosa\b|dialettale/],["teatro","brillante",/\bcommedi[ae]\b/],
 ["ridere","",/\brider[ei]\b|\brisate\b|\bcomic[oai]\b|\bcomicita\b|\bcabaret\b|stand.?up|divertente/],["ballare","",/\bballare\b|\bdiscotec[ah]e?\b|\bclub\b|\bdj\b|\btechno\b|\bhouse\b/],
 ["arte","",/\bmostr[ae]\b|\bmuse[oi]\b|\barte\b|\bpittura\b|\bquadri\b|\bgalleri[ae]\b/],["cinema","",/\bcinema\b|\bfilm\b/],["visite","",/visit[ae] guidat[ae]|\btour\b|scoprire la citta/],["incontri","",/\blibr[oi]\b|\bincontr[oi]\b|conferenz[ae]|presentazion[ei]|\bautor[ei]\b/],
 ["insolito","",/insolit[oa]|\bcirco\b|\bmagia\b|\bmaghi?\b|immersiv[oaie]|originale|particolare|strano/],["musica","",/\bconcert[oi]\b|\bmusica\b|dal vivo/],["teatro","",/\bteatro\b|\bspettacol[oi]\b/],["tutto","",/sorprendimi|\bqualcosa\b|\bqualsiasi\b|cosa fare|cosa c'e|\beventi\b|\bevento\b/]];
var VUOTE=/^(a|ad|al|allo|alla|alle|ai|agli|all|in|nel|nella|nei|nelle|di|da|dal|dalla|del|della|dei|delle|dell|per|con|su|sul|sulla|tra|fra|il|lo|la|i|gli|le|l|un|uno|una|e|o|che|chi|cosa|dove|quando|come|c|ce|cerco|cerca|cercami|vorrei|voglio|vogliamo|trovami|trova|consigliami|consiglia|proponi|dammi|dimmi|mi|ti|ci|si|andare|vedere|uscire|fare|sentire|ascoltare|passare|serata|sera|bello|bella|belli|buono|buona|bel|bell|qualche|qualcosa|po|piu|meno|vicino|vicina|zona|zone|dintorni|provincia|citta|paese|me|noi|io|sono|siamo|ho|abbiamo|adatto|adatta|adatti|spettacolo|spettacoli|evento|eventi|dopo|prima|entro|km|chilometri|mattina|pomeriggio|prossimo|prossima|questo|questa|fine|settimana|weekend|due|tre|mio|mia|figlio|figlia|figli|bambino|bambina|bambini|bimbi|famiglia|ragazza|ragazzo|moglie|marito|amici|amiche|coppia|anni|ingresso|gratis|grazie|ciao|ach|poco|costa|economico|non|troppo|lontano|qui)$/;
function leggi(frase){
  var t=" "+n(frase).replace(/[^a-z0-9'\/ .:-]/g," ").replace(/\s+/g," ").trim()+" ",r={gusti:[],subs:{},ex:{},quando:null,dove:null,q:""};
  function togli(re,fa){var m=re.exec(t);if(!m)return false;t=t.slice(0,m.index)+" "+t.slice(m.index+m[0].length);fa(m);return true}
  function anno(me,g){var o=dataT(A.oggi),y=o.getFullYear(),s=y+"-"+String(me+1).padStart(2,"0")+"-"+String(g).padStart(2,"0");return s<A.oggi?(y+1)+s.slice(4):s}
  // quando
  togli(/\b(stasera|stanotte|questa sera)\b/,function(){r.quando=quando("oggi");r.ex.sera=true});
  togli(/\bdopodomani\b/,function(){r.quando=quando(gg(2))});togli(/\bdomani\b/,function(){r.quando=quando("domani")});togli(/\boggi\b/,function(){r.quando=quando("oggi")});
  togli(/\b(weekend|week end|fine settimana)( prossimo| dopo)\b|\bprossimo (weekend|week end|fine settimana)\b/,function(){r.quando=quando("weekend2")});
  togli(/\b(nel |questo )?(weekend|week end|fine settimana)\b/,function(){r.quando=quando("weekend")});
  togli(/\b(questa settimana|in settimana|prossimi giorni|nei prossimi 7 giorni)\b/,function(){r.quando=quando("sette")});
  togli(/\b(a |per |notte di )?(capodanno|san silvestro)\b/,function(){r.quando=quando(anno(11,31)+"/"+A.spostaG(anno(11,31),1)+"/Capodanno")});
  togli(/\b(per |alla )?(epifania|befana)\b/,function(){r.quando=quando(A.spostaG(anno(0,6),-1)+"/"+anno(0,6)+"/Epifania");if(r.quando.a<A.oggi)r.quando.a=A.oggi});
  togli(/\b(a |per )?san valentino\b/,function(){r.quando=quando(anno(1,14))});
  togli(new RegExp("\\b(il |l')?(\\d{1,2})[° ]*(?:di )?("+MESI.join("|")+")\\b"),function(m){if(+m[2]>=1&&+m[2]<=31)r.quando=quando(anno(MESI.indexOf(m[3]),+m[2]))});
  togli(/\b(il )?(\d{1,2})[\/.](\d{1,2})\b/,function(m){if(+m[3]>=1&&+m[3]<=12&&+m[2]<=31)r.quando=quando(anno(+m[3]-1,+m[2]))});
  togli(new RegExp("\\b(a |ad |in |di )?("+MESI.join("|")+")\\b"),function(m){if(r.quando)return;var k=MESI.indexOf(m[2]),o=dataT(A.oggi),y=o.getFullYear()+(k<o.getMonth()?1:0),a=y+"-"+String(k+1).padStart(2,"0")+"-01",b=y+"-"+String(k+1).padStart(2,"0")+"-"+new Date(y,k+1,0).getDate();r.quando=quando((a<A.oggi?A.oggi:a)+"/"+b+"/"+m[2].charAt(0).toUpperCase()+m[2].slice(1))});
  togli(new RegExp("\\b(di |il )?("+SETT.join("|")+")( prossimo| prossima)?\\b"),function(m){var k=(SETT.indexOf(m[2])-dataT(A.oggi).getDay()+7)%7;if(m[3]&&k===0)k=7;if(!r.quando)r.quando=quando(gg(k))});
  togli(/\b(di |la )?sera\b/,function(){r.ex.sera=true});togli(/\b(di |il |al |la )?(pomeriggio|mattina|giorno)\b/,function(){if(!r.ex.sera)r.ex.giorno=true});
  // con chi, quanto
  togli(/\bgratis\b|\bgratuit[oaie]\b|ingresso libero|senza spendere|gratuitamente/,function(){r.ex.gratis=true});
  togli(/\b(con |per |coi |con i |per i )?(miei |mio |mia )?(bambin[oaie]|bimb[oaie]|figl[io]o?|figlia|famiglia|famiglie|nipotin[oaie])\b/,function(){r.ex.bimbi=true});
  // che cosa
  CHE.forEach(function(c){var gia=r.gusti.length,vistoG=r.gusti.indexOf(c[0])>=0,larga=!c[1]&&/^(tutto|teatro|musica)$/.test(c[0]),preso=false;
    while(togli(c[2],function(){preso=true}));if(!preso||(larga&&gia)||(!c[1]&&vistoG))return;   // «spettacolo comico» = ridere, non anche teatro
    if(!vistoG)r.gusti.push(c[0]);if(c[1])(r.subs[c[0]]=r.subs[c[0]]||[]).push(c[1])});
  // dove
  var kmq=0;togli(/\b(entro|a|nel raggio di) (\d{1,3}) ?(km|chilometri)\b( da)?/,function(m){kmq=Math.max(3,Math.min(150,+m[2]));t+=""});
  if(!togli(/\b(vicino a (me|noi|casa)|qui vicino|qua vicino|nei dintorni|in zona|dove sono)\b/,function(){r.dove={k:"qui",km:kmq||25}}))
  if(!togli(/\b(in |per )?(tutta (l')?italia|ovunque|dappertutto)\b/,function(){r.dove={k:"ita"}})){
    var reg=A.CITTA.map(function(c){return c[2]}).filter(function(v,i,a){return v&&v!=="Italia"&&a.indexOf(v)===i});
    var provin=null;togli(/\bprovincia di ([a-z' -]+?)(?= (?:oggi|stasera|domani|gratis)| $)/,function(m){provin=A.CITTA.filter(function(c){return n(c[0])===m[1].trim()})[0];if(!provin)t+=m[1]+" "});
    if(provin)r.dove={k:"prov",n:provin[0]};
    else{var w=t.trim().split(" ").filter(Boolean),bst=null;
      for(var L=5;L>=1&&!bst;L--)for(var i=0;i+L<=w.length;i++){var f=w.slice(i,i+L).join(" "),pre=/^(a|ad|in|da|di|nel|vicino|presso|zona)$/.test(w[i-1]||""),nd=f.replace(/^(nell|dell|all|l)'/,"");
        var rg=reg.filter(function(x){return n(x)===nd||(nd.length>4&&n(x).split(/[-/ ]/)[0]===nd&&/^(trentino|friuli)$/.test(nd))})[0];if(rg){bst={i:i,L:L,d:{k:"reg",n:rg}};break}
        if(VUOTE.test(f)||CHE.some(function(c){return c[2].test(f)&&f.length<11&&L===1&&!pre}))continue;
        var c=comuneDi(f,S.casa);if(!c||!c.prov)continue;var capol=A.CITTA.some(function(z){return n(z[0])===f||n(A.capo(z[0]))===f}),grande=new RegExp("\\b"+f.replace(/[^a-z0-9 ]/g,".").replace(/^./,function(q){return q.toUpperCase()})).test(String(frase).normalize("NFD").replace(/[\u0300-\u036f]/g,""));
        if(pre||capol||L>1||(grande&&f.length>3)||f.length>5){bst={i:i,L:L,pre:pre,d:zonaKm(c.p,kmq||(capol?20:25),c.n)};break}}
      if(bst){r.dove=bst.d;r.dubbio=!bst.pre&&w.join(" ");w.splice(bst.i-(bst.pre?1:0),bst.L+(bst.pre?1:0));t=" "+w.join(" ")+" "}}}
  if(r.gusti.length>1)r.gusti=r.gusti.filter(function(g){return g!=="tutto"});
  r.q=t.split(/[^a-z0-9]+/).filter(function(p){return p.length>1&&!VUOTE.test(p)}).join(" ");
  /* «Modena City Ramblers» è un nome, non un posto: se il comune non è introdotto da «a», «in», «da» e restano altre parole, si cerca tutto come nome */
  if(r.dubbio&&r.q&&!r.gusti.length&&!r.quando&&!r.ex.bimbi&&!r.ex.gratis){r.q=r.dubbio.split(/[^a-z0-9]+/).filter(function(p){return p.length>1&&!VUOTE.test(p)}).join(" ");r.dove=null;r.nome=true}
  return r}

/* ---------- la conversazione ---------- */
var CSS=".achA{position:fixed;inset:0;z-index:28;background:rgba(35,29,24,.45);display:flex;justify-content:center}.achA[hidden]{display:none}"+
".achP{position:relative;width:100%;max-width:680px;height:100%;background:var(--bg);display:flex;flex-direction:column;outline:0}"+
"@media(min-width:760px){.achA{align-items:center;padding:24px}.achP{height:min(860px,100%);border-radius:24px;overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.35)}}"+
".achT{display:flex;align-items:center;gap:10px;padding:calc(10px + env(safe-area-inset-top)) 12px 10px 16px;border-bottom:1px solid var(--line)}.achT svg.sig{width:36px;height:36px;flex:none}.achT b{font-family:var(--serif);font-size:20px;color:var(--terra-ink);flex:1}"+
".achT button{width:44px;height:44px;border-radius:50%;font-size:19px;color:var(--mute);flex:none}.achT button:hover{background:var(--paper)}"+
".achB{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:18px 16px 26px;color:var(--ink)}"+
".achQ{font-family:var(--serif);font-size:26px;line-height:1.2;color:var(--terra-ink);font-weight:700;margin:2px 0 4px;outline:0}.achS{color:var(--mute);font-size:15px;line-height:1.45;margin-bottom:14px}"+
".achF{display:flex;gap:8px;background:var(--paper);border:1.5px solid var(--line);border-radius:999px;padding:5px 5px 5px 16px;margin:4px 0 6px}.achF:focus-within{border-color:var(--terra)}.achF input{flex:1;min-width:0;border:0;background:none;font:inherit;font-size:16px;color:var(--ink);outline:0}"+
".achF button{flex:none;background:var(--terra);color:#fff;border-radius:999px;font-weight:750;font-size:15px;padding:0 16px;min-height:44px}.achEs{font-size:13.5px;color:var(--mute);margin:0 4px 18px;line-height:1.5}"+
".achO{font-size:14px;font-weight:750;color:var(--mute);margin:6px 2px 10px}"+
".achR{display:flex;flex-direction:column;gap:8px}.achR button{display:flex;align-items:center;gap:12px;text-align:left;background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:12px 14px;min-height:56px;width:100%}"+
".achR button svg{width:24px;height:24px;flex:none;fill:none;stroke:var(--terra);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.achR span{flex:1;min-width:0}.achR span b{display:block;font-size:16px;font-weight:750}.achR span small{display:block;font-size:13.5px;color:var(--mute);margin-top:1px}.achR button:disabled{cursor:default;color:var(--mute);background:none}.achR em{font-style:normal;font-size:13px;color:var(--mute);font-weight:700}"+
".achG{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}"+
".achG button{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;background:var(--paper);border:1.5px solid var(--line);border-radius:18px;padding:12px 4px 10px;min-height:92px}.achG button:hover{border-color:var(--terra)}.achG svg{width:30px;height:30px;fill:none;stroke:var(--g,var(--terra));stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}"+
".achG b{font-size:14.5px;line-height:1.2;font-weight:750}.achG small{font-size:12.5px;color:var(--mute);font-weight:700}.achG .largo{grid-column:span 2;flex-direction:row;gap:12px;background:var(--terra);border-color:var(--terra);color:#fff}.achG .largo svg{stroke:#fff}.achG .largo span{text-align:left}.achG .largo b{display:block;font-size:16px}.achG .largo small{color:#fff}"+
".achI{display:flex;align-items:center;gap:4px;margin:-6px 0 4px -10px}.achI button{width:44px;height:44px;flex:none;display:grid;place-items:center;border-radius:50%}.achI svg{width:26px;height:26px;fill:none;stroke:var(--terra-ink);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}.achI .achQ{margin:0;min-width:0;overflow-wrap:anywhere}.achPo{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}.achPo button{display:inline-flex;align-items:center;gap:7px;min-height:44px;border-radius:999px;padding:0 15px 0 12px;background:var(--paper);border:1.5px solid var(--line);font-size:15px;font-weight:750;color:var(--terra-ink);max-width:100%}.achPo svg{width:19px;height:19px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}.achPo button::after{content:'▾';font-size:12px}"+
".achA [aria-pressed=true]{background:var(--terra-soft)!important;border-color:var(--terra)!important;color:var(--terra-ink)}"+
".achC{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}.achC button,.achC label{display:inline-flex;align-items:center;gap:6px;background:var(--paper);border:1.5px solid var(--line);border-radius:999px;padding:0 15px;min-height:44px;font-size:15px;font-weight:650;cursor:pointer}.achC small{color:var(--mute);font-size:12.5px;font-weight:700}.achC label{position:relative}.achC label input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px}.achC label:focus-within{outline:2px solid var(--terra);outline-offset:2px}"+
".achV{border-top:1px solid var(--line);padding:10px 16px calc(12px + env(safe-area-inset-bottom));display:flex;gap:10px}.achV[hidden]{display:none}.achV button{min-height:50px;border-radius:999px;font-weight:750;font-size:16px;padding:0 20px}.achV .via{flex:1;background:var(--terra);color:#fff}.achV .ind{border:1.5px solid var(--line);background:var(--paper)}"+
".achZ{display:flex;gap:7px;overflow-x:auto;scrollbar-width:none;margin:0 -16px 14px;padding:2px 16px}.achZ::-webkit-scrollbar{display:none}.achZ{margin-bottom:4px}.achZ button,.achZ label{position:relative;flex:none;display:inline-flex;align-items:center;gap:6px;background:var(--paper);border:1.5px solid var(--line);border-radius:999px;min-height:42px;padding:0 13px;font-size:14.5px;font-weight:700;cursor:pointer}.achZ small{font-size:12.5px;color:var(--mute);font-weight:700}.achZ [aria-pressed=true]{background:var(--terra)!important;color:#fff!important}.achZ [aria-pressed=true] small{color:#fff}.achZ button:disabled{color:var(--mute);background:none;cursor:default}.achZ input{position:absolute;inset:0;width:100%;height:100%;opacity:0;font-size:16px}.achZ label:focus-within{outline:2px solid var(--terra);outline-offset:2px}"+
".achM{position:relative;border-radius:22px;color:#fff;padding:18px 18px 16px;margin:12px 0 8px;cursor:pointer}.achM .eti{font-size:14px;font-weight:750}.achM h3{font-family:var(--serif);font-size:27px;line-height:1.13;margin:7px 0 9px;overflow-wrap:anywhere}.achM .q{font-size:17px;font-weight:800}.achM .l{font-size:15px;line-height:1.4;margin-top:3px}.achM .p{font-size:15px;line-height:1.45;margin-top:10px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.achM .pe{font-size:14px;line-height:1.4;font-weight:650;margin-top:11px;padding-top:10px;border-top:1px solid rgba(255,255,255,.35)}"+
".achM .achN{margin-top:14px}.achM .achN>*{border-color:rgba(255,255,255,.65);color:#fff}.achM .achN .via{background:#fff;color:#1d1a17;border-color:#fff}.achM .achN .salvato{background:rgba(255,255,255,.25)}"+
".achAl{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:48px;border-radius:999px;border:1.5px solid var(--terra);color:var(--terra-ink);font-weight:750;font-size:15.5px;margin-bottom:20px}.achAl svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}"+
".achY{display:grid;grid-template-columns:minmax(0,1fr) 48px;align-items:center;border-bottom:1px solid var(--line)}.achY .apri{display:grid;grid-template-columns:52px minmax(0,1fr);gap:12px;align-items:center;text-align:left;padding:11px 0;min-height:76px}.achY .gi{border-radius:12px;color:#fff;text-align:center;padding:6px 0 7px;line-height:1.1;font-size:12px;font-weight:750}.achY .gi b{display:block;font-family:var(--serif);font-size:22px}.achY .te b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-family:var(--serif);font-size:17px;line-height:1.22;overflow-wrap:anywhere}.achY .te small{display:block;font-size:13.5px;line-height:1.35;color:var(--mute);margin-top:2px}.achY .te em{font-style:normal;font-weight:700;color:var(--terra-ink)}"+
".achY .cu{width:48px;height:48px;border-radius:50%;display:grid;place-items:center}.achY .cu svg{width:23px;height:23px;fill:none;stroke:var(--mute);stroke-width:1.8}.achY .cu.salvato svg{fill:var(--terra);stroke:var(--terra)}"+
".achW{grid-column:1/-1;font-size:14px;line-height:1.4;background:var(--terra-soft);color:var(--terra-ink);border-radius:12px;padding:8px 11px;margin-top:8px}.achN{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:8px;margin-top:9px}.achN button,.achN a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;border-radius:999px;padding:0 16px;font-size:14.5px;font-weight:750;border:1.5px solid var(--line);color:var(--terra-ink);text-decoration:none;background:none}.achN .via{background:var(--terra);color:#fff;border-color:var(--terra)}.achN .salvato{background:var(--terra-soft);border-color:var(--terra)}"+
".achH{font-size:15px;line-height:1.45;font-weight:700;color:var(--terra-ink);margin:18px 2px 10px}.achK{width:100%;min-height:50px;border:1.5px solid var(--terra);color:var(--terra-ink);border-radius:999px;font-weight:750;font-size:15.5px;margin:2px 0 14px}"+
".achL{display:flex;flex-direction:column;align-items:center;gap:14px;padding:70px 20px;color:var(--mute);font-size:16px;text-align:center}.achL i{width:38px;height:38px;border-radius:50%;border:3.5px solid var(--line);border-top-color:var(--terra);animation:achg .8s linear infinite}@keyframes achg{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){.achL i{animation:none}}"+
".achA button:focus-visible,.achA a:focus-visible{outline:2px solid var(--terra);outline-offset:2px}"+
"@media(max-width:350px){.achQ{font-size:23px}.achG{gap:6px}.achG b{font-size:13.5px}.achM{padding:15px 14px}.achM h3{font-size:23px}.achM .achN>*{padding:0 12px}}";
var IP='<path d="M12 21s6.500-5.800 6.500-11.200a6.500 6.500 0 0 0-13 0C5.500 15.200 12 21 12 21z"/><circle cx="12" cy="9.600" r="2.300"/>',IL='<circle cx="11" cy="11" r="7"/><path d="m20 20-3.500-3.500"/>',IT='<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',IR='<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14"/>',IS='<path d="M4 12a8 8 0 1 0 2.500-5.800M4 4v4h4"/>';
function svg(p){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+p+"</svg>"}
function el(id){return B.querySelector(id)}
function corpo(h,titolo){var C=el(".achB");C.innerHTML=h;C.scrollTop=0;turno++;var q=C.querySelector(".achQ");if(q){q.tabIndex=-1;q.focus({preventScroll:true})}return C}
function piede(via,indietro){var V=el(".achV");V.innerHTML="";V.hidden=!via&&!indietro;
  if(indietro){var i=document.createElement("button");i.className="ind";i.textContent="Indietro";i.onclick=indietro;V.appendChild(i)}
  if(via){var v=document.createElement("button");v.className="via";v.textContent=via[0];v.onclick=via[1];V.appendChild(v)}}
function aspetta(t){corpo('<div class="achL" role="status"><i></i>'+e(t)+"</div>");piede()}
function guasto(riprova){corpo('<h2 class="achQ">Non riesco a leggere gli eventi</h2><p class="achS">Forse la connessione è debole.</p>');piede(["Riprova",riprova])}
function campo(ph,fa,bott){var f=document.createElement("form");f.className="achF";f.innerHTML='<input type="search" enterkeyhint="search" autocomplete="off" aria-label="'+e(ph)+'" placeholder="'+e(ph)+'"><button>'+(bott||"Trova")+"</button>";
  f.onsubmit=function(ev){ev.preventDefault();var v=f.firstChild.value.trim();if(v)fa(v,f)};return f}
function riga(ico,tit,sot,fa,num){var b=document.createElement("button");b.innerHTML=svg(ico)+"<span><b></b><small></small></span>"+(num?"<em></em>":"");b.querySelector("b").textContent=tit;b.querySelector("small").textContent=sot||"";if(num)b.querySelector("em").textContent=num;b.onclick=function(){fa(b)};return b}
function gusti0(){try{var g=JSON.parse(localStorage.getItem("ach-gusti")||"null");return g&&g.gusti&&g.gusti.length&&g.gusti.every(gu)?g:null}catch(x){return null}}   // resta nel telefono
function salvaGusti(){try{if(S.gusti.length&&S.gusti[0]!=="tutto")localStorage.setItem("ach-gusti",JSON.stringify({gusti:S.gusti,subs:S.subs}))}catch(x){}}
function nuovo(){S={passo:"dove",dove:null,gusti:[],subs:{},quando:null,ex:{},q:"",pr:[],giro:Math.floor(Math.random()*1e6),casa:casa0,quanti:6,scelta:0}}

function vicinoAMe(k,poi,dove){function dico(t){if(dove)dove.textContent=t}
  if(!navigator.geolocation)return dico("Questo telefono non dà la posizione: scrivi il comune");
  dico("Cerco dove sei…");navigator.geolocation.getCurrentPosition(function(p){S.dove=zonaKm([p.coords.latitude,p.coords.longitude],k,"te");poi()},
    function(){if(dove)dico("Posizione non concessa: scrivi il comune");else passoComune()},{timeout:9000,maximumAge:600000})}
function passoComune(){
  var C=corpo('<h2 class="achQ">In quale posto?</h2><p class="achS">Basta l\'inizio del nome.</p>'),f=campo("Comune, provincia o regione",function(){var b=w.querySelector("button");if(b)b.click()},"Vai"),w=document.createElement("div");w.className="achR";C.appendChild(f);C.appendChild(w);w.style.marginTop="12px";
  var I=f.firstChild;function cerca(){var q=n(I.value).trim();w.innerHTML="";if(q.length<2||!COM)return;var l=[];
    A.CITTA.forEach(function(c){if(c[0]!=="Italia"&&n(c[0]).indexOf(q)===0)l.push([IR,c[0]+" e provincia",c[2],{k:"prov",n:c[0]}])});
    var rv={};A.CITTA.forEach(function(c){if(c[2]&&c[0]!=="Italia"&&!rv[c[2]]&&n(c[2]).indexOf(q)===0){rv[c[2]]=1;l.push([IR,c[2],"tutta la regione",{k:"reg",n:c[2]}])}});
    COM.l.filter(function(c){return c.prov&&(n(c.n).indexOf(q)===0||(q.length>3&&n(c.n).indexOf(" "+q)>0))}).sort(function(a,b){return (n(a.n)===q?0:1)-(n(b.n)===q?0:1)||(a.prov===S.casa?0:1)-(b.prov===S.casa?0:1)||a.n.length-b.n.length}).slice(0,8).forEach(function(c){l.push([IP,c.n,"e dintorni, entro 25 km · "+c.prov,zonaKm(c.p,25,c.n)])});
    if(!l.length){w.innerHTML='<p class="achS">Non conosco questo posto. Prova con il comune più vicino.</p>';return}
    l.slice(0,10).forEach(function(z){w.appendChild(riga(z[0],z[1],z[2],function(){S.dove=z[3];dopoDove()}))})}
  I.oninput=cerca;I.focus();comuni().then(cerca,function(){w.innerHTML='<p class="achS">L\'elenco dei comuni non è arrivato: controlla la connessione.</p>'});
  piede(null,S.gusti.length||S.q?mostra:passoCosa)}
/* carica i dati della zona e va avanti */
function vai(poi){var t=turno+1;aspetta("Guardo che cosa c'è…");
  Promise.all([comuni().catch(function(){}),A.coordinate()]).then(function(){return porta(S.dove,S.quando,S.gusti)}).then(function(pr){if(turno!==t||!B||B.hidden)return;S.pr=pr;poi()},function(x){if(window.console)console.warn("ach",x);if(turno===t)guasto(function(){vai(poi)})})}
function chiediFrase(v){aspetta("Vediamo…");comuni().catch(function(){}).then(function(){var r=leggi(v);S.frase=v;S.scelta=0;S.gusti=r.gusti;S.subs=r.subs;S.ex=r.ex;S.quando=r.quando;S.q=r.q;S.quanti=6;S.cercatoItalia=false;
    function poi(){if(S.q&&!S.quando&&!S.gusti.length)S.quando=quando("sempre");vai(mostra)}
    if(r.dove&&r.dove.k==="qui")return vicinoAMe(r.dove.km,poi,null);
    if(r.dove){S.dove=r.dove;return poi()}
    if(S.casa){S.dove={k:"prov",n:S.casa};return poi()}
    if(S.q){S.dove={k:"ita"};return poi()}
    S.dove={k:"ita"};poi()})}

/* 1. che cosa (Stefano 29/12: «dovresti partire con la seconda videata»): si parte dai gusti, il posto è quello che si sta guardando
   e si cambia da una pillola; un tocco e ci sono le proposte */
function dopoDove(){vai(S.gusti.length||S.q?mostra:passoCosa)}
function pronti(){return S.pr.length&&S.pr[0]!=="Italia"}
function numeri(){if(!pronti())return null;var c={},q=quando("sempre"),l=dati().filter(function(x){return x.fine>=A.oggi&&x.id!=="sv"&&x.disp!=="Esaurito"&&(S.dove.k!=="km"||(puntoX(x)&&km(S.dove.p,puntoX(x))<=S.dove.km))&&quandoX(x,q)});
  G.forEach(function(g){var v={};l.forEach(function(x){if(g.sez.indexOf(x.sez)>=0&&g.f(x))v[x.sez==="c"?n(x.titolo):x._ap+x.id]=1});c[g.k]=Object.keys(v).length});return c}
function pillolaDove(C){var w=document.createElement("div"),b=document.createElement("button");w.className="achPo";b.innerHTML=svg(IP)+"<span></span>";b.lastChild.textContent=doveNome(S.dove);b.setAttribute("aria-label","Dove: "+doveNome(S.dove)+". Cambia");b.onclick=passoDoveCambia;w.appendChild(b);C.appendChild(w);return w}
var COLG={ridere:"#8a6512",musica:"#7d4f9a",teatro:"#3f7a4c",ballare:"#a8466e",arte:"#9a6a2e",cinema:"#4c5a6b",bimbi:"#b0602a",visite:"#2f7a60",incontri:"#4a6f96",insolito:"#2a7f7a"};
function passoCosa(){S.ex={};S.subs={};S.gusti=[];S.quando=null;S.q="";S.scelta=0;
  var N=numeri(),C=corpo('<h2 class="achQ">Che cosa ti va?</h2>');pillolaDove(C);var w=document.createElement("div");w.className="achG";C.appendChild(w);
  G.forEach(function(g){if(N&&!N[g.k])return;var b=document.createElement("button"),u=N?N[g.k]:"";b.dataset.k=g.k;if(COLG[g.k])b.style.setProperty("--g",COLG[g.k]);
    if(g.k==="tutto"){b.className="largo";b.innerHTML=svg(ICO.tutto)+"<span><b>Sorprendimi</b><small>scelgo io per te</small></span>"}else b.innerHTML=svg(ICO[g.k])+"<b>"+e(g.nome)+"</b>"+(u?"<small>"+u+"</small>":"");
    b.setAttribute("aria-label",g.nome+", "+g.s+(u?", "+u+" appuntamenti":""));b.onclick=function(){S.gusti=[g.k];vai(mostra)};w.appendChild(b)});
  if(!w.children.length){var v=document.createElement("p");v.className="achS";v.textContent="Qui per ora non c'è niente in programma. Cambia posto qui sopra.";C.appendChild(v)}
  var gu0=gusti0();if(gu0&&w.children.length){var s=(gu0.subs[gu0.gusti[0]]||[]).map(function(k){return subNome(gu(gu0.gusti[0]),k)}).join(", ");if(s){var l=document.createElement("button");l.className="achAl";l.style.margin="12px 0 0";l.innerHTML=svg(IS)+"<span></span>";l.lastChild.textContent="Come l'altra volta: "+s;l.onclick=function(){S.gusti=gu0.gusti.slice();S.subs=JSON.parse(JSON.stringify(gu0.subs));vai(mostra)};C.appendChild(l)}}
  var o=document.createElement("p");o.className="achO";o.style.marginTop="20px";o.textContent="Oppure scrivilo";C.appendChild(o);C.appendChild(campo("Che cosa cerchi?",chiediFrase));
  var es=document.createElement("p");es.className="achEs";es.textContent="Per esempio: «jazz sabato a "+(S.casa?A.capo(S.casa):"Faenza")+"», oppure il nome di un artista.";C.appendChild(es);piede()}

/* ---------- le proposte ---------- */
function mostraDi(x){var g=x.genere;return /^(Pittura|Fotografia|Scultura|Grafica|Design)$/.test(g)?"Mostra di "+g.toLowerCase():g==="Contemporanea"?"Arte contemporanea":g==="Immersive"?"Esperienza immersiva":"Mostra"}
function perche(o){var x=o.x,p=[];
  o.g.forEach(function(m){var g=gu(m.g);if(g.k==="tutto")return;m.s.length?m.s.forEach(function(s){p.push(subNome(g,s))}):p.push(g.k==="ridere"?"Per ridere":g.k==="bimbi"?"Adatto ai bambini":g.k==="cinema"?(x.generiFilm||[])[0]||"Film":g.k==="arte"?mostraDi(x):g.k==="visite"?"Visita guidata":g.k==="insolito"?"Fuori dal solito":(g.k==="teatro"||x.genere==="Pop")&&x.tipo?x.tipo:x.genere||g.nome)});
  if(!p.length&&!S.q)p.push(x.sez==="c"?(x.generiFilm||["Film"])[0]:x.sez==="m"?mostraDi(x):x.sez==="v"?"Visita guidata":x.tipo||x.genere||"Da vedere");
  /* che cosa ha di particolare, dalla descrizione della fonte: al massimo due tratti che non sono già detti */
  var tr=[[bimbi(x),"Adatto ai bambini"],[x.sez==="s"&&!musica(x)&&R.classici.test(testo(x)),"Un grande classico"],[R.candele.test(testo(x)),"A lume di candela"],[musica(x)&&R.tributo.test(testo(x)),"Tributo"],[x.sez==="s"&&R.pensare.test(testo(x)),"Fa pensare"],[comico(x),"Si ride"],[R.insolito.test(testo(x))&&x.sez!=="c","Fuori dal solito"],[R.feste.test(testo(x)),"Clima di feste"],[x.sez!=="c"&&x.tipo&&!/^(Concerto|Serata|Spettacolo|Prosa)$/.test(x.tipo),x.tipo]],k=0;
  tr.forEach(function(z){if(z[0]&&k<2&&!p.some(function(y){return n(y).indexOf(n(z[1]).slice(0,6))>=0||(z[1]==="Si ride"&&y==="Per ridere")||(z[1]==="Fuori dal solito"&&/insolito/.test(y))||(z[1]==="Tributo"&&/Tribut/.test(y))})){p.push(z[1]);k++}});
  if(S.q)p.push("Corrisponde a «"+S.q+"»");
  if(o.km!=null)p.push(o.km<1.5?"a due passi "+(S.dove.nome==="te"?"da te":"da "+S.dove.nome):"a circa "+Math.round(o.km)+" km da "+(S.dove.nome==="te"?"te":S.dove.nome));
  if(x.gratis)p.push("ingresso gratuito");if(x.sez==="m"&&A.giorniFra(A.oggi,x.fine)<=14)p.push("sta per chiudere");
  if(o.date>1)p.push("altre "+(o.date-1)+(o.date===2?" data":" date"));
  return p.filter(function(z,i){return p.indexOf(z)===i}).map(function(z,i){return i?z.charAt(0).toLowerCase()+z.slice(1):z}).join(" · ")}
function quandoT(o,corto){var x=o.x;if(x.sez==="m")return x.inizio<=A.oggi?"Aperta fino al "+dataN(x.fine):"Dal "+dataN(x.inizio)+" al "+dataN(x.fine);
  return (o.d===A.oggi?"Oggi":o.d===gg(1)?"Domani":dataN(o.d,!corto).replace(/^./,function(z){return z.toUpperCase()}))+(o.h?" alle "+o.h:x.sez==="v"||corto?"":" · orario da verificare")+(!corto&&o.tutti&&o.tutti.length>1?" (e altri "+(o.tutti.length-1)+")":"")+(!corto&&x.sez!=="c"&&x.fine>o.d?" · fino al "+dataN(x.fine):"")}
function luogoT(o){var x=o.x;return x.luogo+(x.citta&&n(x.luogo).indexOf(n(x.citta))<0?", "+x.citta:"")+(o.altre?" · anche in "+(o.altre===1?"un'altra sala":"altre "+o.altre+" sale"):"")}
/* il consiglio, in grande */
function grande(o,i,eti){var x=o.x;return '<article class="achM" data-i="'+i+'" style="background:'+A.sfondo(A.colore(x))+'"><div class="eti">'+eti+'</div><h3>'+e(x.titolo)+'</h3><div class="q">'+e(quandoT(o))+'</div><div class="l">'+e(luogoT(o))+"</div>"+(ricca(x)>2?'<p class="p">'+e(x.descr)+"</p>":"")+'<div class="pe">'+e(perche(o))+'</div>'+
  '<div class="achN"><button class="via" data-a="vedi">Vedi</button><button data-a="salva" class="'+(salvata(x)?"salvato":"")+'">'+(salvata(x)?"Salvato":"Salva")+"</button>"+(puntoVero(x)?'<a target="_blank" rel="noopener" href="'+e(dinners(x))+'">Dove mangiare</a>':"")+"</div></article>"}
/* le altre, una riga ciascuna: tutta la riga apre la scheda, il cuore salva */
function rigaE(o,i){var x=o.x,p=dataT(o.d),g=p.toLocaleDateString("it-IT",{weekday:"short"}).replace(".",""),me=p.toLocaleDateString("it-IT",{month:"short"}).replace(".",""),s=salvata(x);
  return '<div class="achY" data-i="'+i+'"><button class="apri" data-a="vedi"><span class="gi" style="background:'+A.colore(x)+'">'+e(g)+"<b>"+p.getDate()+"</b>"+e(me)+'</span><span class="te"><b>'+e(x.titolo)+"</b><small><em>"+e(quandoT(o,true))+"</em> · "+e(luogoT(o))+(o.km!=null&&o.km>=1.5?" · "+Math.round(o.km)+" km":"")+(x.gratis?" · gratis":"")+'</small></span></button><button class="cu'+(s?" salvato":"")+'" data-a="cuore" aria-pressed="'+s+'" aria-label="Salva '+e(x.titolo)+'">'+svg('<path d="M12 20s-7-4.400-9.300-8.800C1.200 8 3 4.500 6.400 4.500c2.300 0 3.900 1.300 5.600 3.500 1.700-2.200 3.300-3.500 5.600-3.500 3.400 0 5.200 3.500 3.700 6.700C19 15.600 12 20 12 20z"/>')+"</button></div>"}
function puntoVero(x){var C=A.coord(),v=C&&C[x.luogo+"|"+x.citta];return x._lat&&x._lon?[x._lat,x._lon]:v&&v[0]&&v[2]!=="comune"?v:null}
function dinners(x){var p=puntoVero(x);return "https://achdinners.com/#vicino="+(+p[0]).toFixed(5)+","+(+p[1]).toFixed(5)+",2,"+encodeURIComponent(x.luogo)}
function conCitta(x,f){var c=A.stato.citta;A.stato.citta=x._ap;var r=f();A.stato.citta=c;return r}
function salvata(x){return conCitta(x,function(){return A.eSalvato(x)})}
/* il periodo da cui partire, se non è stato detto: il più vicino che ha abbastanza scelta */
function periodoAuto(){var K=["sette","mese","sempre"];if(S.q)return quando("sempre");for(var i=0;i<K.length;i++){var c=criteri();c.quando=quando(K[i]);if(trova(c).totale>=4)return c.quando}return quando("sempre")}
var PERIODI=[["oggi","Oggi"],["domani","Domani"],["weekend","Weekend"],["sette","7 giorni"],["mese","30 giorni"],["sempre","Tutte le date"]];
function rifai(fuoco){S.scelta=0;S.quanti=6;if(pronti())mostra(fuoco);else vai(function(){mostra(fuoco)})}
function mostra(fuoco){fuoco=typeof fuoco==="string"?fuoco:"";
  if(!S.gusti.length&&!S.q)S.gusti=["tutto"];if(!S.quando)S.quando=periodoAuto();S.quanti=S.quanti||6;S.scelta=S.scelta||0;salvaGusti();
  var C=criteri(),l=trova(C),nota=S.nota||"";S.nota="";
  if(!l.length&&S.q){
    /* un nome che qui non c'è si cerca in tutta Italia: «Brunori» da Bologna trova dove suona */
    if(S.dove.k!=="ita"&&!S.cercatoItalia){S.cercatoItalia=true;var qui=S.dove,t1=turno+1;aspetta("Qui non c'è: cerco «"+S.q+"» in tutta Italia…");
      return porta({k:"ita"},C.quando,S.gusti.length?S.gusti:["tutto"]).then(function(pr){if(turno!==t1||B.hidden)return;var prima=S.pr;S.dove={k:"ita"};S.pr=pr;var z=trova(criteri());if(!z.length){S.dove=qui;S.pr=prima}else S.nota="«"+S.q+"» non è in programma "+(qui.k==="km"?"vicino a "+(qui.nome==="te"?"te":qui.nome):qui.k==="reg"?"in "+qui.n:"a "+qui.n+" e provincia")+": ecco dove.";mostra()},function(){guasto(mostra)})}
    // una parola che non si trova non deve nascondere il resto della richiesta
    if(S.gusti.length||S.ex.bimbi||S.ex.gratis){nota="Non ho trovato «"+S.q+"»: ti propongo quello che gli somiglia.";S.q="";C=criteri();l=trova(C)}}
  function disegna(al){
    var tutte=l.concat(al?al.l:[]);ultimiX=tutte;
    var chi=S.q?"«"+S.q+"»":S.gusti.map(function(k){return gu(k).nome}).join(" e "),K=corpo('<div class="achI"><button aria-label="Torna a «Che cosa ti va?»">'+svg('<path d="m15 5-7 7 7 7"/>')+'</button><h2 class="achQ">'+e(chi)+"</h2></div>");K.querySelector(".achI button").onclick=function(){vai(passoCosa)};pillolaDove(K);
    /* le domande sono qui sopra le risposte: si tocca e l'elenco cambia subito */
    function fila(nome,id){var z=document.createElement("div");z.className="achZ";z.setAttribute("role","group");z.setAttribute("aria-label",nome);K.appendChild(z);
      return function(k,t,num,on,fa,no){var b=document.createElement("button");b.innerHTML="<span></span>"+(num?"<small>"+num+"</small>":"");b.firstChild.textContent=t;b.setAttribute("aria-pressed",!!on);b.dataset.f=id+k;b.disabled=!!no;b.onclick=function(){fa();rifai(id+k)};z.appendChild(b);return z}}
    var conta=pronti(),f1=fila("Quando","q"),zq;
    if(!PERIODI.some(function(x){return x[0]===S.quando.k})&&S.quando.k!=="x")zq=f1("altro",S.quando.nome,conta?l.totale:"",true,function(){});
    PERIODI.forEach(function(x){var q=quando(x[0]),m="",c;if(conta){c=criteri();c.quando=q;m=trova(c).totale}zq=f1(x[0],x[1],m,S.quando.k===x[0],function(){S.quando=q},conta&&!m&&S.quando.k!==x[0])});
    var lab=document.createElement("label");lab.innerHTML='Un giorno<input type="date" aria-label="Scegli un giorno" min="'+A.oggi+'">';zq.appendChild(lab);var I=lab.lastChild;I.onclick=function(){try{I.showPicker()}catch(x){/* muto: dove manca il telefono apre da solo il suo calendario */}};I.onchange=function(){if(I.value>=A.oggi){S.quando=quando(I.value);rifai("qaltro")}};
    var g=S.gusti.length===1&&!S.q?gu(S.gusti[0]):null,base=criteri();base.subs={};var tb=g?trova(base).tutte:[];
    if(g&&g.dopo){var sb=subDi(g).map(function(z){z.n=tb.filter(function(o){return z.f(o.x)}).length;return z}).filter(function(z){return z.n||(S.subs[g.k]||[]).indexOf(z.k)>=0});
      if(sb.length>1){var f2=fila("Genere","s"),ora_=S.subs[g.k]||[];f2("","Tutti","",!ora_.length,function(){delete S.subs[g.k]});sb.forEach(function(z){f2(z.k,z.nome,z.n,ora_.indexOf(z.k)>=0,function(){S.subs[g.k]=ora_.indexOf(z.k)>=0?ora_.filter(function(v){return v!==z.k}):ora_.concat(z.k)})})}}
    var E=[["gratis","Gratis",function(o){return o.x.gratis}],["bimbi","Per bambini",function(o){return bimbi(o.x)}],["sera","Di sera",function(o){return o.h&&(o.h>="18:00"||o.h<"05:00")}],["giorno","Di giorno",function(o){return o.h&&o.h>="05:00"&&o.h<"18:00"}]].filter(function(x){if(S.ex[x[0]])return true;if(x[0]==="bimbi"&&S.gusti[0]==="bimbi")return false;var c=(l.tutte||[]).filter(x[2]).length;return c>0&&c<l.totale});
    if(E.length){var f3=fila("Altro","e");E.forEach(function(x){f3(x[0],x[1],"",S.ex[x[0]],function(){S.ex[x[0]]=!S.ex[x[0]];if(x[0]==="sera")S.ex.giorno=false;if(x[0]==="giorno")S.ex.sera=false})})}
    if(nota){var np=document.createElement("p");np.className="achS";np.style.margin="12px 2px 0";np.textContent=nota;K.appendChild(np)}
    var L=document.createElement("div");L.setAttribute("aria-live","polite");K.appendChild(L);
    function elenco(){var h="",su=l.length?S.scelta%l.scelte:0,m=l.length;
      if(m){h+=grande(l[su],su,m===1?"Ho trovato questo":"Il mio consiglio");if(m>1)h+='<button class="achAl" data-a="altra">'+svg(ICO.tutto)+"Un'altra idea</button>";
        var resto=l.map(function(o,i){return i}).filter(function(i){return i!==su}).sort(function(a,b){var p=l[a],q=l[b];return p.d<q.d?-1:p.d>q.d?1:(p.h||"99")<(q.h||"99")?-1:(p.h||"99")>(q.h||"99")?1:a-b});if(resto.length)h+='<p class="achH">'+(l.totale-1===1?"C'è anche":"Le altre "+(l.totale-1)+", in ordine di data")+"</p>"+resto.slice(0,S.quanti).map(function(i){return rigaE(l[i],i)}).join("");
        if(resto.length>S.quanti)h+='<button class="achK" data-a="altre" style="margin-top:14px">Mostra altre</button>'}
      if(al){h+='<p class="achH">'+(m?"":"Proprio così non c'è. ")+e(al.dico)+":</p>";if(!m)h+=grande(al.l[0],0,"La più vicina a quello che cerchi");h+=al.l.slice(m?0:1,m?4:7).map(function(o,i){return rigaE(o,m+i+(m?0:1))}).join("")}
      if(!m&&!al)h='<p class="achH">Non ho trovato niente.</p><p class="achS">Prova un altro periodo o un altro posto qui sopra.</p>';
      L.innerHTML=h}
    elenco();
    if(fuoco){var fb=K.querySelector('[data-f="'+fuoco.replace(/"/g,"")+'"]');if(fb)fb.focus({preventScroll:true})}
    K.querySelectorAll(".achZ").forEach(function(z){var on=z.querySelector("[aria-pressed=true]");if(on)z.scrollLeft=Math.max(0,on.offsetLeft-z.offsetLeft-60)});
    L.onclick=function(ev){var b=ev.target.closest("[data-a]"),w=ev.target.closest("[data-i]");if(ev.target.closest("a"))return;if(!b){if(w)apri(+w.dataset.i);return}
      var a=b.dataset.a;if(a==="altra"){S.scelta=(S.scelta||0)+1;elenco();var nb=L.querySelector("[data-a=altra]");if(nb)nb.focus({preventScroll:true});return}
      if(a==="altre"){var y=S.quanti;S.quanti+=10;elenco();var pr=L.querySelectorAll(".achY .apri")[y];if(pr)pr.focus({preventScroll:true});return}
      var x=tutte[+w.dataset.i].x;
      if(a==="salva"||a==="cuore"){var on=conCitta(x,function(){return A.alterna(x)});b.classList.toggle("salvato",on);if(a==="salva")b.textContent=on?"Salvato":"Salva";else b.setAttribute("aria-pressed",on);A.contaSalvati();return}
      apri(+w.dataset.i)};
    piede()}
  if(!fuoco)A.track("ach/proposte","Chiedi ad Ach: proposte");
  if(l.length>=3)return disegna(null);
  var visti={};l.forEach(function(o){visti[o.x.id+"|"+o.x.titolo]=1});var t0=turno;
  allarga(C,visti).then(function(al){if(turno===t0&&B&&!B.hidden)disegna(al)},function(){if(turno===t0)disegna(null)})}
function passoDoveCambia(){
  var C=corpo('<h2 class="achQ">Dove?</h2><p class="achS">Ora: '+e(doveNome(S.dove))+".</p>"),w=document.createElement("div");w.className="achC";
  if(S.dove.k==="km"){C.appendChild(w);[10,25,50,80].forEach(function(k){var b=document.createElement("button");b.textContent="entro "+k+" km";b.setAttribute("aria-pressed",S.dove.km===k);b.onclick=function(){S.dove=zonaKm(S.dove.p,k,S.dove.nome);dopoDove()};w.appendChild(b)})}
  var r=document.createElement("div");r.className="achR";C.appendChild(r);
  r.appendChild(riga(IP,"Vicino a me","entro 25 km da dove sei",function(b){vicinoAMe(25,function(){dopoDove()},b.querySelector("small"))}));
  if(S.casa&&!(S.dove.k==="prov"&&S.dove.n===S.casa))r.appendChild(riga(IR,"A "+S.casa+" e provincia","",function(){S.dove={k:"prov",n:S.casa};dopoDove()}));
  var rg=S.dove.k==="prov"?(A.CITTA.filter(function(c){return c[0]===S.dove.n})[0]||[])[2]:"";if(rg)r.appendChild(riga(IR,"Ovunque in "+rg,"tutte le sue province",function(){S.dove={k:"reg",n:rg};dopoDove()}));
  r.appendChild(riga(IL,"In un altro posto","scrivi il comune, la provincia o la regione",passoComune));r.appendChild(riga(IT,"In tutta Italia","",function(){S.dove={k:"ita"};dopoDove()}));piede(null,S.gusti.length||S.q?mostra:passoCosa)}
/* la scheda grande è quella di sempre (vistaScorri); chiudendola si torna alle proposte */
function apri(i){var o=ultimiX[i];if(!o)return;var x=o.x,l=ultimiX.filter(function(z){return z.x._ap===x._ap});
  A.apriSchede(x._ap,l.map(function(z){return z.x}),l.indexOf(o),S.quando.b<"9999"?[o.d,S.quando.b>o.d?S.quando.b:o.d]:[o.d,"9999-12-31"])}

function chiudi(){if(!B||B.hidden)return;B.hidden=true;A.chiuso();if(chiudi.da&&chiudi.da.isConnected)chiudi.da.focus({preventScroll:true});else{var b=document.getElementById("chiediAch");if(b)b.focus({preventScroll:true})}}
function apriTutto(api){A=api;
  if(!B){var st=document.createElement("style");st.textContent=CSS;document.head.appendChild(st);B=document.createElement("div");B.className="achA";B.id="ach";
    B.innerHTML='<div class="achP" role="dialog" aria-modal="true" aria-label="Chiedi ad Ach"><div class="achT">'+A.sigillo+'<b>Chiedi ad Ach</b><button class="achx" aria-label="Chiudi">✕</button></div><div class="achB"></div><div class="achV" hidden></div></div>';
    document.body.appendChild(B);B.onclick=function(ev){if(ev.target===B)chiudi()};B.querySelector(".achx").onclick=chiudi;
    document.addEventListener("keydown",function(ev){if(B.hidden)return;var sc=document.getElementById("schermo");if(sc&&!sc.hidden)return;
      if(ev.key==="Escape"){ev.stopPropagation();chiudi();return}
      if(ev.key==="Tab"){var f=[].slice.call(B.querySelectorAll("button,a[href],input")).filter(function(z){return z.offsetParent});if(!f.length)return;var a=document.activeElement;
        if(ev.shiftKey&&(a===f[0]||!B.contains(a))){ev.preventDefault();f[f.length-1].focus()}else if(!ev.shiftKey&&(a===f[f.length-1]||!B.contains(a))){ev.preventDefault();f[0].focus()}}},true)}
  chiudi.da=document.activeElement;B.hidden=false;casa0=A.stato.citta==="Italia"?null:A.stato.citta;nuovo();S.dove=casa0?{k:"prov",n:casa0}:{k:"ita"};A.track("ach/apri","Chiedi ad Ach: aperto");if(casa0)vai(passoCosa);else{S.pr=[];passoCosa();comuni().catch(function(){})}}
window.ACH_CHIEDI={apri:apriTutto,chiudi:chiudi,aperto:function(){return !!B&&!B.hidden},
  prova:{get S(){return S},set S(v){S=v},leggi:leggi,trova:trova,criteri:criteri,quando:quando,porta:porta,comuni:comuni,G:G,bimbi:bimbi,comico:comico,musica:musica,ultimi:function(){return ultimiX},km:km,punto:puntoX}};   // per scripts/prova_chiedi_ach.py
})();
