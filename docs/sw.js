// Hede service worker — the template. tools/build_site.py fills VERSION and
// ASSETS and writes docs/sw.js. Do not edit docs/sw.js.
//
// Strategy: network first, cache second. Online, the newest rules always win.
// With no signal, the copy already on this device answers. Only same-origin
// GETs are touched; nothing is sent anywhere.
const VERSION = "cd8ccae8956d";
const ASSETS = [
  "./",
  "./index.html",
  "./clinical/data.js",
  "./clinical/labels.js",
  "./clinical/evaluator.js",
  "./clinical/agent.js",
  "./app.js",
  "./manifest.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png"
];
const CACHE = "hede-" + VERSION;

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE)
      .then((cache) => cache.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith("hede-") && k !== CACHE)
            .map((k) => caches.delete(k))
        )
      )
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res && res.ok && res.type === "basic") {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy));
        }
        return res;
      })
      .catch(() =>
        caches
          .match(req, { ignoreSearch: true })
          .then((hit) => hit || caches.match("index.html"))
      )
  );
});
