// Conteggi della pagina Italia (12/12/2026, Stefano: «velocità della guida in rosso … i numeri delle sezioni restano giusti
// fin dall'inizio, presi da un file piccolo dei conteggi»).
// Nella pagina Italia eventi-resto.js, cinema.js e visite.js arrivano solo quando servono. Perché i numeri delle sezioni
// siano giusti subito, questo programma conta le schede con LE STESSE FUNZIONI DELLA PAGINA (prese da scorri/index.html:
// normalizza, isClub, ltS…) e scrive italia/conteggi.js: per Spettacoli, Clubs, Visite, Mostre, Sport e Incontri quante schede hanno ogni coppia
// inizio-fine, per il Cinema i giorni di ogni film. La pagina applica a questi il suo nelPeriodo(), quindi i numeri
// valgono per qualunque giorno e periodo. Prova: scripts/prova_italia_leggera.py.
// Uso: node scripts/conteggi_italia.js [cartella del sito]   (lo lancia scripts/versioni.py)
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const RADICE = process.argv[2] || path.join(__dirname, "..");
const PAGINA = fs.readFileSync(path.join(RADICE, "scorri", "index.html"), "utf8");

// un pezzo del codice della pagina: «function NOME(…){…}» o «var NOME=…;» fino alla fine dell'istruzione
function pezzo(nome) {
  let i = PAGINA.search(new RegExp("(^|[\\n;\\s])(function " + nome + "\\(|var " + nome + "=)"));
  if (i < 0) throw new Error("nella pagina manca " + nome);
  while (/[\n;\s]/.test(PAGINA[i])) i++;
  let j = i, prof = 0, str = null, re = false, visto = false;
  const funz = PAGINA.startsWith("function", i);
  for (; j < PAGINA.length; j++) {
    const c = PAGINA[j], p = PAGINA[j - 1];
    if (str) { if (c === "\\") { j++; continue } if (c === str) str = null; continue }
    if (re) { if (c === "\\") { j++; continue } if (c === "[") { re = "["; continue } if (re === "[" ) { if (c === "]") re = true; continue } if (c === "/") re = false; continue }
    if (c === '"' || c === "'" || c === "`") { str = c; continue }
    if (c === "/" && PAGINA[j + 1] === "/" ) { j = PAGINA.indexOf("\n", j) - 1; continue }
    if (c === "/" && PAGINA[j + 1] === "*") { j = PAGINA.indexOf("*/", j) + 1; continue }
    if (c === "/" && /[(,=:!&|?{};\[]/.test(PAGINA.slice(0, j).trimEnd().slice(-1))) { re = true; continue }
    if ("({[".includes(c)) { prof++; visto = true }
    if (")}]".includes(c)) { prof--; if (funz && prof === 0 && c === "}") return PAGINA.slice(i, j + 1) }
    if (!funz && prof === 0 && c === ";") return PAGINA.slice(i, j + 1);
  }
  throw new Error("fine di " + nome + " non trovata");
}

const NOMI = ["pianoT", "norm", "ltS", "BALLO", "BALLO2", "SPET_T", "isClub", "vkey", "VISITA_SP", "GCLUB", "CORTO",
  "ULT", "corto", "accorcia", "genereClub", "SERATA_T", "SERATA_D", "SERATE_CONCORDATE", "serataDi", "dispDi", "tipoLuogo", "chiaveSala", "unisciSale", "normalizza"];
function oggiRoma() { return new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Rome" }).format(new Date()) }

function leggiJs(f, campo) {
  if (!fs.existsSync(f)) return [];
  const t = fs.readFileSync(f, "utf8");
  try { const o = JSON.parse(t.slice(t.indexOf("{"), t.lastIndexOf("}") + 1)); return o[campo] || [] } catch (e) { return [] }
}

function conta(cart, oggi) {
  const ctx = { oggi, console };
  vm.createContext(ctx);
  vm.runInContext(NOMI.map(pezzo).join("\n"), ctx);
  const ISO = /^\d{4}-\d{2}-\d{2}$/;
  // come costruisci() della pagina
  const ev0 = leggiJs(path.join(cart, "eventi.js"), "eventi").filter(e => e && ISO.test(e.data || "") && e.artista);
  const gia = {};
  ev0.forEach(e => (gia[e.data] = gia[e.data] || []).push(ctx.vkey(e.luogo)));
  const doppio = e => { const v = ctx.vkey(e.luogo); return (gia[e.data] || []).some(k => k === v || (k.length >= 4 && v.length >= 4 && (k.indexOf(v) === 0 || v.indexOf(k) === 0))) };
  let tutti = ev0.concat(leggiJs(path.join(cart, "serate.js"), "serate").filter(e => e && ISO.test(e.data || "") && e.artista && e.luogo && !doppio(e)));
  tutti = tutti.filter(e => !ctx.VISITA_SP.test(e.artista || "") && e.sezione !== "v");   // 19/12/2026: come la pagina
  // 18/12/2026: le Serate (tornei, karaoke, quiz, degustazioni, cene a tema e con delitto) escono da spettacoli e club
  const ser = [], resto = [];
  tutti.forEach(e => { const g = ctx.serataDi(e); if (g) ser.push(Object.assign({}, e, { genere: g, tipo: "" })); else resto.push(e) });
  const club = resto.filter(e => ctx.isClub(e)), spet = resto.filter(e => !ctx.isClub(e));
  const coppie = l => { const m = {}; l.forEach(x => { const k = x.inizio + "|" + x.fine; m[k] = (m[k] || 0) + 1 }); return Object.keys(m).sort().map(k => k.split("|").concat([m[k]])) };
  const film = {};
  ctx.normalizza("c", leggiJs(path.join(cart, "cinema.js"), "sale"), "Italia").forEach(x => {
    // per film: i giorni di tutte le sale, l'ultimo giorno e se ha orari «di oggi» senza giorni (come nelPeriodo della pagina)
    const t = ctx.pianoT(x.titolo), f = film[t] = film[t] || { g: {}, fine: "", oggi: 0 };
    Object.keys(x.giorni || {}).forEach(d => f.g[d] = 1);
    if (x.fine > f.fine) f.fine = x.fine;
    if ((x.orariOggi || []).length && !Object.keys(x.giorni || {}).length) f.oggi = 1;   // 30/12/2026: con i giorni scritti non serve, e dopo mezzanotte contava ancora i film di ieri
  });
  return {
    aggiornato: oggi,
    s: coppie(ctx.normalizza("s", spet, "Italia")),
    k: coppie(ctx.normalizza("k", club, "Italia")),
    z: coppie(ctx.normalizza("z", ser, "Italia")),
    v: coppie(ctx.normalizza("v", leggiJs(path.join(cart, "visite.js"), "visite"), "Italia")),
    m: coppie(ctx.normalizza("m", leggiJs(path.join(cart, "mostre.js"), "mostre"), "Italia")),
    p: coppie(ctx.normalizza("p", leggiJs(path.join(cart, "sport.js"), "eventi"), "Italia")),
    i: coppie(ctx.normalizza("i", leggiJs(path.join(cart, "incontri.js"), "incontri"), "Italia")),
    c: Object.keys(film).sort().map(t => [Object.keys(film[t].g).sort(), film[t].fine, film[t].oggi])
  };
}

if (require.main === module) {
  const cart = path.join(RADICE, "italia");
  const c = conta(cart, oggiRoma());
  const testo = "window.ACH_CONTEGGI=" + JSON.stringify(c) + ";\n", dest = path.join(cart, "conteggi.js");
  if (!fs.existsSync(dest) || fs.readFileSync(dest, "utf8") !== testo) fs.writeFileSync(dest, testo);
  console.log("conteggi Italia:", c.s.length, "coppie spettacoli,", c.k.length, "club,", c.v.length, "visite,", c.c.length, "film,",
    Math.round(testo.length / 1024), "KB");
}
module.exports = { conta, pezzo };
