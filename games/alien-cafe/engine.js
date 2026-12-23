// Alien Cafe rules. No DOM here, so every order can be checked in Node.
// A dish is { food: 0-3, color: 0-3, count: 1-3 }. The language: a food word said
// n times means n of them; "not" bans the next word; "same" is the last plate; "more" adds one.
export const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
export const TALKERS = 5;
export const WORDS = ['f0', 'f1', 'f2', 'f3', 'c0', 'c1', 'c2', 'c3', 'not', 'same', 'more'];
export const GLYPHS = 14;

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function shuffle(list, r) {
  const a = [...list];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

export function planet(seed) {
  const r = rng(seed);
  const marks = shuffle([...Array(GLYPHS).keys()], r);
  return {
    seed,
    glyph: Object.fromEntries(WORDS.map((w, i) => [w, marks[i]])),
    foods: shuffle([0, 1, 2, 3], r), // the order in which words are met
    colors: shuffle([0, 1, 2, 3], r),
  };
}

// What the cook can choose on a given day.
export const menu = (p, day) => ({
  food: p.foods.slice(0, day < 3 ? 3 : 4).sort(),
  color: day < 1 ? [] : p.colors.slice(0, day < 3 ? 3 : 4).sort(),
  count: day < 2 ? [] : [1, 2, 3],
});
export const parts = (day) => ['food', 'color', 'count'].slice(0, Math.min(day + 1, 3));

// [food, color, count]; '!1' means "not 1"; S same, SC same in another colour, SM same and one more, SMC both.
const SCRIPT = [
  [[0], [1], [0], [2], [1]],
  [[0, 0], [1, 0], [2, 1], [0, 2], [1, 1]],
  [[0, 0, 2], [1, 1, 1], [2, 2, 3], [1, 0, 2], [0, 2, 3]],
  [[3, 0, 1], [1, 3, 2], [3, 3, 1], [2, 3, 3], [3, 1, 2]],
  [[0, '!1', 1], [2, 0, 2], ['!1', 3, 1], [3, '!0', 2], ['!2', '!2', 1]],
  [[1, 2, 2], 'S', [3, 0, 1], 'SC', 'SC'],
  [[0, 3, 1], 'SM', ['!3', 1, 1], 'SMC', [2, '!0', 3]],
];
// How the silent customer's plates change: Keep, Alternate, Cycle, Pairs.
const SILENT = ['C', 'AC', 'KAC', 'CAK', 'ACC', 'PCK', 'CPA'];

export function customer(p, day, i, last) {
  const r = rng(p.seed * 131 + day * 17 + i);
  if (i >= TALKERS) return silent(p, day, r);
  const s = SCRIPT[day][i];
  if (typeof s === 'string') {
    const o = { same: true, more: s.includes('M') };
    if (s.includes('C')) o.color = shuffle(p.colors.filter((c) => c !== last.color), r)[0];
    return { ...o, words: ['same', ...(o.more ? ['more'] : []), ...(o.color != null ? ['c' + o.color] : [])] };
  }
  const [f, c, count = 1] = s;
  const o = { count, words: [] };
  const add = (v, from, key, not, letter, times) => {
    if (v == null) return;
    const id = from[+String(v).replace('!', '')];
    if (String(v)[0] === '!') { o[not] = id; o.words.push('not'); } else o[key] = id;
    for (let n = 0; n < times; n++) o.words.push(letter + id);
  };
  add(f, p.foods, 'food', 'notFood', 'f', count);
  add(c, p.colors, 'color', 'notColor', 'c', 1);
  return o;
}

function silent(p, day, r) {
  const m = menu(p, day), rules = SILENT[day], keys = parts(day);
  const order = { K: [0, 0, 0, 0, 0, 0], A: [0, 1, 0, 1, 0, 1], C: [0, 1, 2, 0, 1, 2], P: [0, 0, 1, 1, 0, 0] };
  const seq = keys.map((k, j) => { const v = shuffle(m[k], r); return order[rules[j]].map((n) => v[n]); });
  const plates = [0, 1, 2, 3, 4, 5].map((n) => ({ food: null, color: null, count: 1, ...Object.fromEntries(keys.map((k, j) => [k, seq[j][n]])) }));
  return { silent: true, past: plates.slice(0, 5), ...plates[5], words: [] };
}

export function judge(o, dish, last, day) {
  const ok = {
    food: o.same ? dish.food === last.food : o.notFood != null ? dish.food !== o.notFood : dish.food === o.food,
    color: o.color != null ? dish.color === o.color : o.same ? dish.color === last.color : dish.color !== o.notColor,
    count: dish.count === (o.same ? last.count + (o.more ? 1 : 0) : o.count),
  };
  const keys = parts(day);
  const right = keys.filter((k) => ok[k]).length;
  return { right, of: keys.length, done: right === keys.length };
}

// One dish that would have made this customer happy.
export function wanted(p, o, last, day) {
  const m = menu(p, day);
  for (const food of m.food) for (const color of m.color.length ? m.color : [null]) for (const count of m.count.length ? m.count : [1]) {
    const d = { food, color, count };
    if (judge(o, d, last, day).done) return d;
  }
  return null;
}
export const coins = (tries, done) => (done ? 4 - tries : 0);
export const rating = (n) => (n >= 15 ? 3 : n >= 10 ? 2 : 1);
