import test from 'node:test';
import assert from 'node:assert/strict';
import { parse, begin, tick, replay, solve, won, stars, isOpen } from '../games/yesterday-me/engine.js';
import { LEVELS } from '../games/yesterday-me/levels.js';

test('a door blocks until its plate is held', () => {
  const g = parse(['SAH', 'a..'].map((r) => r.replace('.', '#').replace('.', '#')));
  assert.deepEqual(replay(g, ['R']).pos, [0]);
  assert.ok(won(g, replay(g, ['D', 'WRR'])));
});
test('a door with two plates needs both', () => {
  const g = parse(['aSa', '#A#', '#H#']);
  assert.ok(!isOpen(g, 'A', [0]));
  assert.ok(won(g, replay(g, ['L', 'R', 'WDD'])));
  assert.ok(!won(g, replay(g, ['L', 'WDD'])));
});
test('past selves replay buttons, so a blocked step can work tomorrow', () => {
  const g = parse(['aSAH']);
  assert.deepEqual(replay(g, ['WRR']).pos, [1]);
  assert.ok(won(g, replay(g, ['WRR', 'LWW'])));
});
test('a cracked floor breaks when everyone has left it', () => {
  const g = parse(['Sc.']);
  assert.deepEqual(replay(g, ['RRL']).pos, [2]);
  let s = tick(g, begin(g, 2), ['R', 'W']);
  s = tick(g, s, ['R', 'R']);
  assert.deepEqual([s.pos, s.holes], [[2, 1], 0]);
});
LEVELS.forEach((lv, i) => test(`level ${i + 1} fits in the day, needs exactly ${lv.need} selves, and its plan replays`, () => {
  const g = parse(lv.map);
  assert.ok(lv.map.every((r) => r.length === g.w));
  const s = solve(g, lv.need, lv.time);
  assert.ok(s, 'solvable in time');
  assert.ok(won(g, replay(g, s.days)));
  assert.equal(solve(g, lv.need - 1), null);
  // Levels 7 to 10 are the ones about trusting tomorrow.
  assert.equal(solve(g, lv.need, lv.time, true) === null, i >= 6);
}));
test('stars reward using fewer days', () => assert.deepEqual([stars(2, 2), stars(3, 2), stars(4, 2)], [3, 2, 1]));
