import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { WORDS, speak, ALSO } from '../words.js';
import { TOPICS, STATUS, GOALS } from '../core.js';
const app = readFileSync(new URL('../app.js', import.meta.url), 'utf8');

test('every text exists in both languages with the same blanks', () => {
  for (const [k, w] of Object.entries(WORDS)) {
    assert.equal(w.length, 2, k); assert.ok(w[0].trim() && w[1].trim(), k);
    const blanks = (s) => (s.match(/\{\w\}/g) ?? []).sort().join(); assert.equal(blanks(w[0]), blanks(w[1]), k);
  }
  for (const k of TOPICS) assert.ok(WORDS[`t_${k}`], k); for (const k of STATUS) assert.ok(WORDS[`st_${k}`], k); for (const k of Object.keys(GOALS)) assert.ok(WORDS[`g_${k}`], k);
  for (const k of Object.keys(ALSO)) assert.ok(TOPICS.includes(k), k);
});
test('the app only uses texts that exist, and every text is used', () => {
  const used = new Set([...app.matchAll(/\bt\('(\w+)'/g)].map((x) => x[1])); for (const k of used) assert.ok(WORDS[k], k);
  const lost = Object.keys(WORDS).filter((k) => !/^(t|st|g|k|so)_/.test(k) && !app.includes(`'${k}'`)); assert.deepEqual(lost, []);
});
test('dates, counts and time in both languages', () => {
  const en = speak('en'), ms = speak('ms');
  assert.equal(en.date('2026-12-29'), '29 December 2026'); assert.equal(ms.date('2027-03-01', false), '1 Mac'); assert.equal(en.weekday('2027-01-01'), 'Friday'); assert.equal(ms.weekday('2027-01-01'), 'Jumaat');
  assert.deepEqual(ms.stamp('2026-12-29'), { d: 29, m: 'DIS', y: 2026 });
  assert.equal(en.count(1, 'page'), '1 page'); assert.equal(en.count(7850, 'page'), '7,850 pages'); assert.equal(ms.count(2, 'book'), '2 buku');
  assert.equal(en.time(219), '3 hours 39 minutes'); assert.equal(en.time(60), '1 hour'); assert.equal(ms.time(5), '5 minit'); assert.equal(en.topic('My own'), 'My own'); assert.equal(ms.topic('finance'), 'Kewangan');
});
