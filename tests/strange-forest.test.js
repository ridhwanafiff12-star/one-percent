import test from 'node:test';
import assert from 'node:assert/strict';
import { parse, simulate, solve, mirror, stars } from '../games/strange-forest/engine.js';
import { LEVELS } from '../games/strange-forest/levels.js';

const run = (map, placed, opt = {}) => simulate(parse({ map, bag: [], ...opt }), placed);

test('jump leaps over one tile', () => {
  assert.equal(run(['H', 'W', '.', 'S'], {}).end, 'water');
  assert.equal(run(['H', 'W', '.', 'S'], { 2: 'jump' }).end, 'home');
});
test('turn goes right in the dark and left with the light', () => {
  assert.equal(run(['..H', '.S.'], { 1: 'turn' }).end, 'home');
  assert.equal(run(['H..', '.S.'], { 1: 'turn' }, { light: true }).end, 'home');
});
test('light switches the light, which changes the turn', () => {
  assert.equal(run(['H..', '...', '.S.'], { 4: 'light', 1: 'turn' }).end, 'home');
});
test('copy repeats the last animal, and does nothing first', () => {
  assert.equal(run(['H', 'W', '.', 'W', '.', 'S'], { 4: 'jump', 2: 'copy' }).end, 'home');
  assert.equal(run(['H', '.', 'S'], { 1: 'copy' }).end, 'home');
});
test('walking in circles is detected', () => {
  assert.equal(run(['...', '.S.', 'H..'], { 4: 'turn', 5: 'turn', 8: 'turn', 7: 'turn' }).end, 'loop');
});
LEVELS.forEach((lv, i) => test(`level ${i + 1} is solvable, needs every animal, and works mirrored`, () => {
  const g = parse(lv);
  assert.ok(lv.map.every((r) => r.length === g.w));
  const sols = solve(g);
  assert.ok(sols.length > 0 && sols.length <= 6, `${sols.length} solutions`);
  const m = parse(mirror(lv));
  for (const s of sols) {
    assert.equal(Object.keys(s).length, lv.bag.length);
    assert.equal(simulate(g, s).end, 'home');
    const flipped = Object.fromEntries(Object.entries(s).map(([c, p]) => [Math.floor(c / g.w) * g.w + g.w - 1 - (c % g.w), p]));
    assert.equal(simulate(m, flipped, true).end, 'home');
  }
}));
test('leaves drop with tries and a hint caps them at one', () => {
  assert.deepEqual([stars(2, 2), stars(3, 2), stars(6, 2), stars(1, 2, true)], [3, 2, 1, 1]);
});
