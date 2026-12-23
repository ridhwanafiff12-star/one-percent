import test from 'node:test';
import assert from 'node:assert/strict';
import { planet, menu, parts, customer, judge, wanted, WORDS, DAYS, TALKERS, coins, rating } from '../games/alien-cafe/engine.js';

test('a planet gives every word its own symbol, and the same seed gives the same planet', () => {
  const p = planet(5);
  assert.equal(new Set(Object.values(p.glyph)).size, WORDS.length);
  assert.deepEqual(p, planet(5));
  assert.notDeepEqual(p.glyph, planet(6).glyph);
});
test('every order on 300 planets can be cooked from that day\'s menu, whichever good plate came before', () => {
  for (let seed = 1; seed <= 300; seed++) {
    const p = planet(seed);
    DAYS.forEach((_, day) => {
      let last = null;
      const m = menu(p, day);
      for (let i = 0; i <= TALKERS; i++) {
        const o = customer(p, day, i, last);
        const good = [];
        for (const food of m.food) for (const color of m.color.length ? m.color : [null]) for (const count of m.count.length ? m.count : [1]) {
          const d = { food, color, count };
          if (judge(o, d, last, day).done) good.push(d);
        }
        assert.ok(good.length, `seed ${seed} day ${day} customer ${i}`);
        assert.ok(judge(o, wanted(p, o, last, day), last, day).done);
        if (o.silent) assert.equal(good.length, 1);
        last = good[(seed + i) % good.length];
      }
    });
  }
});
test('words follow the grammar', () => {
  const p = planet(3), [f0, f1] = p.foods, [c0, c1] = p.colors;
  assert.deepEqual(customer(p, 2, 0).words, ['f' + f0, 'f' + f0, 'c' + c0]);
  assert.deepEqual(customer(p, 4, 0).words, ['f' + f0, 'not', 'c' + c1]);
  const last = { food: f1, color: c0, count: 1 };
  const o = customer(p, 6, 1, last);
  assert.deepEqual(o.words, ['same', 'more']);
  assert.ok(judge(o, { ...last, count: 2 }, last, 6).done);
  assert.equal(judge(o, last, last, 6).right, 2);
});
test('the menu grows through the week', () => {
  const p = planet(1);
  assert.deepEqual([0, 1, 2, 3].map((d) => parts(d).length), [1, 2, 3, 3]);
  assert.equal(menu(p, 2).food.length, 3);
  assert.equal(menu(p, 3).food.length, 4);
});
test('coins and stars', () => {
  assert.deepEqual([coins(1, true), coins(3, true), coins(3, false)], [3, 1, 0]);
  assert.deepEqual([rating(18), rating(12), rating(3)], [3, 2, 1]);
});
