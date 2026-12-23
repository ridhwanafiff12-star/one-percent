// Strange Forest rules. No DOM here, so the levels can be tested and solved in Node.
// Powers: jump = leap over the next tile; turn = left with the light, right without it;
// light = switches the light on or off; copy = repeats the last animal's power.
export const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]]; // up, right, down, left

export function parse(level) {
  const rows = level.map;
  const g = { w: rows[0].length, h: rows.length, cells: rows.join('').split(''), light: !!level.light, dir: level.dir ?? 0, bag: level.bag };
  g.start = g.cells.indexOf('S');
  g.home = g.cells.indexOf('H');
  return g;
}

export const canPlace = (g, i) => g.cells[i] === '.';

export function step(g, s, power, flip = false) {
  // Applies the animal on the current tile (if any), then moves. Returns the next state.
  let { pos, dir, light, last } = s;
  let len = 1;
  let did = null;
  if (power) {
    did = power === 'copy' ? last : power;
    if (did === 'jump') len = 2;
    if (did === 'turn') dir = (dir + (light !== flip ? 3 : 1)) % 4;
    if (did === 'light') light = !light;
    if (power !== 'copy') last = power;
  }
  const x = (pos % g.w) + DIRS[dir][0] * len;
  const y = Math.floor(pos / g.w) + DIRS[dir][1] * len;
  const out = x < 0 || y < 0 || x >= g.w || y >= g.h;
  const next = out ? -1 : y * g.w + x;
  const cell = out ? 'edge' : g.cells[next];
  const end = out ? 'edge' : { H: 'home', T: 'tree', W: 'water' }[cell] || null;
  return { pos: next, x, y, dir, light, last, len, did, end };
}

export const begin = (g) => ({ pos: g.start, dir: g.dir, light: g.light, last: null });

export function simulate(g, placed, flip = false) {
  const path = [];
  const seen = new Set();
  let s = begin(g);
  for (;;) {
    const key = [s.pos, s.dir, s.light, s.last].join();
    if (seen.has(key)) return { path, end: 'loop' };
    seen.add(key);
    s = step(g, s, placed[s.pos], flip);
    path.push(s);
    if (s.end) return { path, end: s.end };
  }
}

export function solve(g, limit = Infinity) {
  // Decides what sits on each tile the first time the spirit reaches it.
  const found = [];
  const bag = {};
  for (const p of g.bag) bag[p] = (bag[p] || 0) + 1;
  const walk = (s, placed, seen) => {
    if (found.length >= limit) return;
    const go = (pl) => {
      const n = step(g, s, pl[s.pos]);
      if (n.end === 'home') found.push(Object.fromEntries(Object.entries(pl).filter(([, v]) => v)));
      else if (!n.end) walk(n, pl, seen2);
    };
    const key = [s.pos, s.dir, s.light, s.last].join();
    if (seen.has(key)) return;
    const seen2 = new Set(seen).add(key);
    if (s.pos in placed || !canPlace(g, s.pos)) return go(placed);
    go({ ...placed, [s.pos]: null });
    for (const p of Object.keys(bag)) {
      if (!bag[p]) continue;
      bag[p]--;
      go({ ...placed, [s.pos]: p });
      bag[p]++;
    }
  };
  walk(begin(g), {}, new Set());
  return found;
}

export const mirror = (level) => ({ ...level, map: level.map.map((r) => [...r].reverse().join('')), dir: [0, 3, 2, 1][level.dir ?? 0] });

export const stars = (tries, par, hinted) => (hinted ? 1 : tries <= par ? 3 : tries <= par + 3 ? 2 : 1);
