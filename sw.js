/* DailyLootCodes service worker - offline ready, fast repeat visits.
   Strategy: network-first for pages, stale-while-revalidate for same-origin assets. */
const CACHE = "dlc-cache-v1";
const CORE = [
  "/",
  "/assets/style.css",
  "/assets/app.js",
  "/assets/ads-config.js",
  "/assets/fonts/inter-latin-var.woff2",
  "/assets/fonts/space-grotesk-latin-var.woff2",
  "/manifest.json",
  "/favicon.ico",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE)
      .then((cache) => Promise.all(CORE.map((url) => cache.add(url).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Pages: network first, cached copy when offline.
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match("/")))
    );
    return;
  }

  // Assets: stale-while-revalidate, keyed without cache-busting query strings.
  const key = new URL(req.url);
  key.search = "";
  event.respondWith(
    caches.match(key.href).then((cached) => {
      const network = fetch(req)
        .then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(key.href, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || network;
    })
  );
});
