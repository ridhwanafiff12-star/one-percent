import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { build } from '../scripts/build.mjs';
const read = (f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8');
test('sw.js knows the newest files (run "npm run build")', () => { assert.equal(read('sw.js'), build()); });
test('every file the page and the look ask for is saved for offline', () => {
  const sw = read('sw.js'), all = [...read('index.html').matchAll(/(?:href|src)="([^":]+)"/g), ...read('style.css').matchAll(/url\(([^)]+)\)/g), ...read('app.js').matchAll(/from '\.\/([^']+)'/g)].map((m) => m[1]);
  for (const f of all) { assert.ok(existsSync(new URL(`../${f}`, import.meta.url)), f); assert.ok(sw.includes(`'${f}'`), f); }
  assert.ok(all.length > 10);
});
test('the app has its own address and only cleans its own old files', () => {
  assert.equal(JSON.parse(read('manifest.webmanifest')).id, '/buku/'); assert.ok(!/vba-office|macro-office|kaizen/i.test(read('sw.js'))); assert.match(read('sw.js'), /startsWith\('buku-'\)/);
});
