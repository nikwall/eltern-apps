// Damit die Ausgabe auch ohne Netz aufgeht. Seiten, Skripte und Inhalte: zuerst das Netz, sonst die letzte Fassung.
// Bilder und Schriften ändern sich nie unter demselben Namen: zuerst der Speicher.
const DATEI = "eltern-apps-datei-1", BILD = "eltern-apps-bild-1", HOECHSTENS = 90;
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("eltern-apps-") && k !== DATEI && k !== BILD) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  const schrift = u.hostname === "fonts.gstatic.com" || u.hostname === "fonts.googleapis.com";
  if (u.origin !== location.origin && !schrift) return;
  e.respondWith(schrift || u.pathname.includes("/bilder/") || u.pathname.includes("/icons/") ? ausSpeicher(e) : ausNetz(e));
});
async function ausSpeicher(e) {
  const lager = await caches.open(BILD), da = await lager.match(e.request);
  if (da) return da;
  const r = await fetch(e.request);
  if (r.ok) e.waitUntil(lager.put(e.request, r.clone()).then(async () => {
    const alle = await lager.keys();
    for (const k of alle.slice(0, Math.max(0, alle.length - HOECHSTENS))) await lager.delete(k);
  }));
  return r;
}
async function ausNetz(e) {
  const lager = await caches.open(DATEI);
  const netz = fetch(e.request).then((r) => { if (r.ok) e.waitUntil(lager.put(e.request, r.clone())); return r; });
  const alt = () => lager.match(e.request, { ignoreSearch: true });
  // Schlechtes Netz: nach vier Sekunden lieber die letzte Fassung als ein leerer Schirm.
  const uhr = new Promise((gut) => setTimeout(async () => gut(await alt()), 4000));
  try { return (await Promise.race([netz, uhr])) ?? (await netz); } catch (f) { const r = await alt(); if (r) return r; throw f; }
}
