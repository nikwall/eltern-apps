// Hält die App-Dateien für unterwegs bereit: immer zuerst das Netz, sonst die letzte Fassung.
const LAGER = "ea-dateien-1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const lager = await caches.open(LAGER);
    try {
      const r = await fetch(e.request);
      if (r.ok) e.waitUntil(lager.put(e.request, r.clone()));
      return r;
    } catch (f) {
      const alt = await lager.match(e.request, { ignoreSearch: e.request.mode === "navigate" });
      if (alt) return alt;
      throw f;
    }
  })());
});
