/* Service worker van Mijn ETF-portefeuille (PWA-build, v2.10).
 * Doel: de app ook zonder internet openen. Bewaart alleen de eigen bestanden van de app (index.html, manifest, iconen) in
 * een cache met het versienummer in de naam. Verstuurt niets en leest niets van je gegevens: die staan in IndexedDB en
 * blijven buiten deze worker. Verzoeken naar andere sites (de optionele koppelingen) gaan ongewijzigd door. */
'use strict';
var VERSION = '2.15.0-4ccdc337cc';
var CACHE = 'etf-portefeuille-' + VERSION;
var FILES = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/maskable-192.png', './icons/maskable-512.png', './icons/apple-touch-icon.png', './icons/favicon-32.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); })); }));
  // geen skipWaiting hier: de app vraagt eerst of je wilt bijwerken, zodat een open scherm niet halverwege wisselt
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k.indexOf('etf-portefeuille-') === 0 && k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('message', function (e) {
  if (e.data === 'skipWaiting') self.skipWaiting();
  if (e.data === 'version' && e.source) e.source.postMessage({ type: 'version', version: VERSION });
});
self.addEventListener('fetch', function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return; // andere sites: niet aanraken
  if (req.mode === 'navigate') {
    // de app is één pagina: altijd index.html uit de cache (offline), anders van het net
    e.respondWith(caches.match('./index.html', { ignoreSearch: true }).then(function (hit) { return hit || fetch(req); }));
    return;
  }
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(function (hit) { return hit || fetch(req); }));
});
