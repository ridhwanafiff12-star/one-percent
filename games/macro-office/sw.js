/*
 * Macro Office service worker: works offline and updates itself.
 * FILES is written by `node scripts/macro-office-app.mjs`; a test fails when it is out of date.
 * Every file is checked against its fingerprint, so a half-finished update is never used.
 */
// <files>
const VERSION = 'E12lX59ad5';
const FILES = {
  'fonts/cousine-latin-400-normal.woff2': '+1Qrs2eyAonnG2gtxF2PAd5bCgZYRk25BTgB8w58E6g=',
  'fonts/cousine-latin-700-normal.woff2': 'Y8O8Fzv0g7V5BS2hplMthNZdD7/dCB8c5Q1P6JU0NiU=',
  'fonts/pixelify-sans-latin-600-normal.woff2': 'nuR8A5qZHK6mBy7s/gPPNt6/T3C7JWa9YCueraGrERI=',
  'icons/apple-180.png': 'pbXhzpmE40H9UewP3RyHcx5DYdlE9b7XWg2BmAYC+6w=',
  'icons/icon-192.png': 'lMIpGChojnv4pUWfppZJSOu0a0Mhz2GkrEGWPLnWbKs=',
  'icons/icon-512.png': 'H9SXSpl5s9seQmzpFxvwrC/u4zPklPeLgYLU2ZIULKM=',
  'icons/maskable-512.png': 'Y9b3M91Wa9vFH6hXX8ZJzW6o1lorF1zaO6LjpEOC1ik=',
  'index.html': 'WEWBqWJfSZWkiRmbYXAb9i6YepchCrz6sjn3NjeX6Hc=',
  'levels.js': 'fSEOMiZMZL4DIiQz7N0GocWnUJhTs46bRXPhQaQXuCw=',
  'manifest.webmanifest': 'nCxtroX7xRmQJS+9knUjGrx0bYDmR6hZp9SIOxnMjgg=',
  'notes.js': 'VZQy04CE1tTbVz6xd7FjETiVnuA0Ei8/c/7WJbwMzwI=',
  'vba.js': 'DVdMdSvzGWIV1RyC79nIirMiJlEIE6z7QCgSZQwVXao=',
};
// </files>
const CACHE = `macro-office-${VERSION}`;

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => Promise.all(Object.entries(FILES).map(async ([file, hash]) => {
    const res = await fetch(file, { cache: 'reload', integrity: `sha256-${hash}` });
    if (!res.ok) throw new Error(`${file}: ${res.status}`);
    await cache.put(file, res);
  }))));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('macro-office-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// The page says when it is a good moment to switch to the new version.
self.addEventListener('message', (event) => { if (event.data === 'use') self.skipWaiting(); });

self.addEventListener('fetch', (event) => {
  const req = event.request, base = self.registration.scope, url = req.url.split(/[?#]/)[0];
  if (req.method !== 'GET' || !url.startsWith(base)) return;
  const file = url.slice(base.length) || 'index.html';
  if (!Object.hasOwn(FILES, file)) return;
  event.respondWith(caches.open(CACHE).then((c) => c.match(file)).then((hit) => hit ?? fetch(req)));
});
