// BFM Cell Service Worker (PWA Offline & App List Installation)
const CACHE_NAME = 'bfm-charlie-cell-v1';
const STATIC_ASSETS = [
  '/cell.html',
  '/manifest.json',
  '/icon-192.png',
  '/icon-512.png',
  '/bfm.ico'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS)).catch((err) => { console.warn('[MIL-SPEC HANDLED FAULT] SW cache pre-warm failed:', err); })
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys.map((k) => {
          if (k !== CACHE_NAME) return caches.delete(k);
        })
      );
    })
  );
  self.clients.claim();
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const reqUrl = e.request.url || '';
  if (reqUrl.includes('/api/')) return;
  const isNetworkFirst = reqUrl.includes('/cell') || e.request.mode === 'navigate';
  if (isNetworkFirst) {
    e.respondWith(
      fetch(e.request, { cache: 'no-store' }).then((networkRes) => {
        const clone = networkRes.clone();
        caches.open(CACHE_NAME).then((c) => c.put(e.request, clone)).catch((err) => { console.warn('[MIL-SPEC HANDLED FAULT] SW cache update failed:', err); });
        return networkRes;
      }).catch((err) => {
        console.warn('[MIL-SPEC HANDLED FAULT] SW offline cache fallback:', err);
        return caches.match(e.request);
      })
    );
  } else {
    e.respondWith(
      caches.match(e.request).then((res) => {
        return res || fetch(e.request).then((networkRes) => {
          return caches.open(CACHE_NAME).then((cache) => {
            cache.put(e.request, networkRes.clone());
            return networkRes;
          });
        });
      }).catch((err) => {
        console.warn('[MIL-SPEC HANDLED FAULT] SW static fetch failed:', err);
        return fetch(e.request);
      })
    );
  }
});
