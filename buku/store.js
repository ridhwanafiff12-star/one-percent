// Saves everything on this phone (IndexedDB). Each book and each day is saved by itself.
const STORES = ['books', 'entries', 'weeks', 'kv', 'pics'];
let db;
const done = (tx) => new Promise((ok, no) => { tx.oncomplete = () => ok(); tx.onabort = tx.onerror = () => no(tx.error ?? new Error('not saved')); });
const ask = (req) => new Promise((ok, no) => { req.onsuccess = () => ok(req.result); req.onerror = () => no(req.error); });
export async function open() {
  const req = indexedDB.open('buku', 1);
  req.onupgradeneeded = () => { const d = req.result; d.createObjectStore('books', { keyPath: 'id' }); d.createObjectStore('entries', { keyPath: 'id' }); d.createObjectStore('weeks', { keyPath: 'week' }); d.createObjectStore('kv'); d.createObjectStore('pics'); };
  db = await ask(req); db.onversionchange = () => db.close();
}
export async function load() {
  const tx = db.transaction(['books', 'entries', 'weeks', 'kv']);
  const [books, entries, weeks, goals, settings, drafts] = await Promise.all([...['books', 'entries', 'weeks'].map((s) => ask(tx.objectStore(s).getAll())), ...['goals', 'settings', 'drafts'].map((k) => ask(tx.objectStore('kv').get(k)))]);
  return { data: { books, entries, weeks, goals: goals ?? {} }, settings: settings ?? {}, drafts: drafts ?? {} };
}
/** One step for the whole change: [[store, value, key?], ...]. A value of null deletes. */
export async function write(changes) {
  if (!changes.length) return;
  const tx = db.transaction([...new Set(changes.map((c) => c[0]))], 'readwrite'), end = done(tx);
  for (const [store, value, key] of changes) { const s = tx.objectStore(store); if (value === null) s.delete(key); else if (key === undefined) s.put(value); else s.put(value, key); }
  await end;
}
export const pic = (id) => ask(db.transaction('pics').objectStore('pics').get(id));
export const picIds = () => ask(db.transaction('pics').objectStore('pics').getAllKeys());
export async function wipe() { const tx = db.transaction(STORES, 'readwrite'), end = done(tx); for (const s of STORES) tx.objectStore(s).clear(); await end; }
