/* 15/11/2026 – la guida come un'app: serve ad Android per offrire «Installa».
   30/11/2026 18:45 (Stefano: «velocizza l'app»):
   - la pagina: prima la rete, ma se la rete non risponde entro 1,5 secondi si apre subito la copia salvata
     (la rete intanto finisce e aggiorna la copia per la prossima volta); senza copia si aspetta la rete;
   - i file dei dati con l'impronta (?h=…): non cambiano mai, quindi si prendono dalla memoria del telefono
     senza chiedere niente alla rete (prima il sito li teneva solo 10 minuti); di ogni file resta l'ultima impronta;
   - la carta (lib/mappa): dalla memoria, è sempre la stessa.
   Foto, statistiche e altri siti passano com'è. */
const V = "app-3", DATI = "dati-1";   // 3/12/2026: app-3, la pagina nuova prende il posto della vecchia: si buttano le copie salvate
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if ((k.startsWith("app-") && k !== V) || (k.startsWith("dati-") && k !== DATI)) await caches.delete(k);
  await self.clients.claim();
})()));
async function pagina(r, u) {
  const c = await caches.open(V);
  const rete = fetch(r).then(n => { if (n.ok) c.put(u.pathname, n.clone()); return n; });
  const salvata = await c.match(u.pathname);
  if (!salvata) {
    try { return await rete; } catch (x) { const h = await c.match("/"); if (h) return h; throw x; }
  }
  const tempo = new Promise(ok => setTimeout(() => ok(null), 1500));
  try { return (await Promise.race([rete, tempo])) || salvata; } catch (x) { return salvata; }
}
async function fisso(r, u, conImpronta) {
  const c = await caches.open(DATI);
  const h = await c.match(r);
  if (h) return h;
  const n = await fetch(r);
  if (n.ok && n.type === "basic") {
    if (conImpronta) for (const k of await c.keys()) { const ku = new URL(k.url); if (ku.pathname === u.pathname) await c.delete(k); }
    await c.put(r, n.clone());
  }
  return n;
}
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;
  if (r.mode === "navigate") { e.respondWith(pagina(r, u)); return; }
  if (/\.js$/.test(u.pathname) && u.searchParams.has("h")) { e.respondWith(fisso(r, u, true)); return; }
  if (u.pathname.startsWith("/lib/mappa/")) { e.respondWith(fisso(r, u, false)); return; }
});
