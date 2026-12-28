/*
 * Buku service worker: works offline and updates itself.
 * FILES is written by `node scripts/build.mjs`; a test fails when it is out of date.
 * Every file is checked against its fingerprint, so a half-finished update is never used.
 */
// <files>
const VERSION = 'vwAGb5GgQl';
const FILES = {
  'app.js': 'SzJKC/Ox29Qc5e9xrz83vPCqY7YIuBifuy+tOfbJhrg=',
  'core.js': 'TUalHkeES7ME8i6cTDj7GyfC3BPYusXIWYXDIQuXHoU=',
  'fonts/anton.woff2': '0PoH/2PdYMvA4vWOKcgC3KKlrgJ2yZn1nGERq3u67Ds=',
  'fonts/courier.woff2': 'XHrhzJquGDRTVlyDa3ShuYj18uUrZQmN7LkJs5MJV+w=',
  'fonts/gloock.woff2': 'k4mtqNNXVGNUMsVWXwPo484PN/UpIHNWQm0dmYOxvCk=',
  'fonts/hanken.woff2': '6SAe3fHUHQtiJTKV2GnOPPZXaPcQK3l/Asf4yHa0qdU=',
  'fonts/nanum.woff2': 'iZqgM1wUfwV08XoJ/OLjARecsCMryW4X/t7Z0aBq1ao=',
  'icons/apple-180.png': 'CSZKB6iD8nZH3aHJ22A9iXvQXc0pZOKQkaEAPbOQj80=',
  'icons/icon-192.png': 'iaNuXBcQRwLYoeOfv0rN2Dlen38mBmTvmauCo1Uhtfg=',
  'icons/icon-512.png': 'JzxXUvp/jsC03jExnfxloFMmdxPk2aBNkY2KLE++v6o=',
  'icons/maskable-512.png': '54heYNU779Ex5WusEX/VrnEnDALPL8mba7MT7ytbHVU=',
  'index.html': 'JcX1ATdfTPPa7O4GFKz090AdaVfuBExEz3frbRwpz3I=',
  'manifest.webmanifest': 'do820ZoooJmSqQQiCtUTFYGcUgfqEq4TrU5TTKAJROw=',
  'store.js': 'jtdsdqSLGoMzk0P4rStxojqHPXdDShJdG9cY/oQHwe4=',
  'style.css': 'Of5D3y0KB+UDjkI+YWYFAOtr67pyFrX29+/gKk9OQJ8=',
  'words.js': 'pk17fVUCMnmLCm5y9Pp/CT0RmJTEOoEZa8PJfjTnmV4=',
};
// </files>
const CACHE = `buku-${VERSION}`;

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => Promise.all(Object.entries(FILES).map(async ([file, hash]) => {
    const res = await fetch(file, { cache: 'reload', integrity: `sha256-${hash}` });
    if (!res.ok) throw new Error(`${file}: ${res.status}`);
    await cache.put(file, res);
  }))));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('buku-') && k !== CACHE).map((k) => caches.delete(k))))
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
