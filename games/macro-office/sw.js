// Macro Office moved to /macro-office/. This replaces its old offline copy, cleans up, and removes itself.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil((async () => {
  for (const key of await caches.keys()) if (key.startsWith('macro-office-')) await caches.delete(key);
  await self.clients.claim();
  await self.registration.unregister();
  for (const page of await self.clients.matchAll({ type: 'window' })) page.navigate('/macro-office/').catch(() => {});
})()));
