import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { build } from '../scripts/macro-office-app.mjs';

const DIR = new URL('../games/macro-office/', import.meta.url), read = (f) => readFileSync(new URL(f, DIR), 'utf8');
test('the app update list is fresh', () => assert.equal(read('sw.js'), build(), 'Run: node scripts/macro-office-app.mjs'));
test('every file the page and manifest use is in the app, and nothing loads from other sites', () => {
  const html = read('index.html'), sw = read('sw.js'), m = JSON.parse(read('manifest.webmanifest'));
  const used = [...html.matchAll(/(?:href|src)="([^"#:$]+)"|url\(([^)]+)\)|from '\.\/([^']+)'/g)].map((x) => x[1] || x[2] || x[3]).concat(m.icons.map((i) => i.src));
  assert.ok(used.length >= 10);
  for (const f of new Set(used)) { assert.ok(existsSync(new URL(f, DIR)), f); assert.ok(sw.includes(`'${f}':`), `${f} is not saved for offline use`); }
  assert.doesNotMatch(html, /<(?:link|script)[^>]+https?:/);
});
