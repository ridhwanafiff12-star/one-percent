// Yesterday Me rules. No DOM here, so every level can be solved and tested in Node.
// Map: # wall, S start, H way out, a/b floor plates, A/B doors, c cracked floor.
// A door is open while every plate with its letter has someone on it.
// Past selves replay the buttons you pressed, not the places you stood.
export const MOVES = { U: [0, -1], R: [1, 0], D: [0, 1], L: [-1, 0], W: [0, 0] };
const KEYS = Object.keys(MOVES);

export function parse(map) {
  const w = map[0].length, h = map.length, cells = [...map.join('')];
  const at = (c) => cells.flatMap((x, i) => (x === c ? [i] : []));
  const next = cells.map((_, i) => KEYS.map((k) => {
    const x = (i % w) + MOVES[k][0], y = Math.floor(i / w) + MOVES[k][1];
    return x < 0 || y < 0 || x >= w || y >= h || cells[y * w + x] === '#' ? i : y * w + x;
  }));
  return { w, h, cells, next, start: cells.indexOf('S'), home: cells.indexOf('H'), plates: { A: at('a'), B: at('b') }, cracks: at('c') };
}

export const isOpen = (g, door, pos) => g.plates[door].every((p) => pos.includes(p));
export const begin = (g, n) => ({ pos: Array(n).fill(g.start), holes: 0 });

// Everyone moves at once. Doors are judged by where people stood before the move.
export function tick(g, s, moves) {
  const pos = s.pos.map((p, i) => {
    const to = g.next[p][KEYS.indexOf(moves[i] ?? 'W')], c = g.cells[to];
    if (to === p) return p;
    if ((c === 'A' || c === 'B') && !isOpen(g, c, s.pos)) return p;
    if (c === 'c' && s.holes & (1 << g.cracks.indexOf(to))) return p;
    return to;
  });
  let holes = s.holes;
  g.cracks.forEach((c, k) => { if (s.pos.includes(c) && !pos.includes(c)) holes |= 1 << k; });
  return { pos, holes };
}

// days: one string of buttons per self, today last.
export function replay(g, days, upTo = days[days.length - 1].length) {
  let s = begin(g, days.length);
  for (let t = 0; t < upTo; t++) s = tick(g, s, days.map((d) => d[t]));
  return s;
}
export const won = (g, s) => s.pos.includes(g.home);

// Finds the shortest shared plan for n selves. With noTrust, no self may use a door
// that only a later self would open, so the answer needs no blind steps.
export function solve(g, n, maxT = Infinity, noTrust = false) {
  const size = g.cells.length;
  const key = (s) => { const p = noTrust ? s.pos : [...s.pos].sort((a, b) => a - b); return p.reduce((k, x) => k * size + x, s.holes); };
  const combos = [''];
  while (combos[0].length < n) combos.push(...KEYS.map((k) => combos[0] + k)), combos.shift();
  let edge = [{ ...begin(g, n), up: null, by: null }];
  const seen = new Set([key(edge[0])]);
  for (let t = 1; edge.length && t <= maxT; t++) {
    const fresh = [];
    for (const s of edge) for (const c of combos) {
      const e = tick(g, s, c);
      if (noTrust && e.pos.some((p, i) => p !== s.pos[i] && 'AB'.includes(g.cells[p]) && !isOpen(g, g.cells[p], s.pos.slice(0, i + 1)))) continue;
      const k = key(e);
      if (seen.has(k)) continue;
      seen.add(k);
      e.up = s; e.by = c;
      if (won(g, e)) {
        const days = Array(n).fill('');
        for (let x = e; x.up; x = x.up) for (let i = 0; i < n; i++) days[i] = x.by[i] + days[i];
        return { time: t, days };
      }
      fresh.push(e);
    }
    edge = fresh;
  }
  return null;
}
export const stars = (used, need) => Math.max(1, 3 - (used - need));
