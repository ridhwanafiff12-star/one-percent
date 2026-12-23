// A small VBA interpreter for a pretend worksheet. It covers beginner VBA, not all of Excel.
// run() is a generator: it yields before each statement, so the game can show code line by line.
export class VbaError extends Error { constructor(line, msg) { super(msg); this.line = line; } }

export const colName = (c) => { let s = ''; for (; c > 0; c = Math.floor((c - 1) / 26)) s = String.fromCharCode(65 + ((c - 1) % 26)) + s; return s; };
export const addr = (r, c) => colName(c) + r;
const ROWS = 1048576, COLS = 16384;

export class Sheet {
  constructor(grid = []) {
    this.cells = new Map();
    grid.forEach((row, r) => row.forEach((v, c) => { if (v !== '' && v != null) this.at(r + 1, c + 1).v = v; }));
  }
  at(r, c) { const k = `${r},${c}`; if (!this.cells.has(k)) this.cells.set(k, { v: null, fill: null, color: null, bold: false }); return this.cells.get(k); }
  peek(r, c) { return this.cells.get(`${r},${c}`) || { v: null, fill: null, color: null, bold: false }; }
  used() { return [...this.cells].filter(([, x]) => x.v !== null).map(([k]) => k.split(',').map(Number)); }
}
export function diff(got, want) {
  for (const k of [...new Set([...want.cells.keys(), ...got.cells.keys()])]) {
    const [r, c] = k.split(',').map(Number), a = got.peek(r, c), b = want.peek(r, c);
    if (a.v !== b.v) return { r, c, got: a.v, want: b.v, what: 'value' };
    if (a.fill !== b.fill || a.color !== b.color || a.bold !== b.bold) return { r, c, what: 'look' };
  }
  return null;
}

/* reading the code */
const OPS = /^(<>|<=|>=|[-+*/\\^&=<>(),.])/;
function lex(text, line) {
  const out = [];
  let s = text;
  while ((s = s.replace(/^\s+/, ''))) {
    let m;
    if (s[0] === "'") break;
    if ((m = s.match(/^"((?:[^"]|"")*)"/))) out.push({ t: 'str', v: m[1].replaceAll('""', '"') });
    else if (s[0] === '"') throw new VbaError(line, 'A text is missing its closing quote mark (").');
    else if ((m = s.match(/^(\d+\.?\d*|\.\d+)[#&!@]?(?![A-Za-z_])/))) out.push({ t: 'num', v: +m[1] });
    else if ((m = s.match(/^[A-Za-z][A-Za-z0-9_]*/))) out.push({ t: 'id', v: m[0].toLowerCase(), raw: m[0] });
    else if ((m = s.match(OPS))) out.push({ t: 'op', v: m[0] });
    else throw new VbaError(line, `VBA does not understand "${s[0]}" here.`);
    s = s.slice(m[0].length);
  }
  return out;
}

const PREC = [['or', 'xor'], ['and'], null, ['=', '<>', '<', '>', '<=', '>='], ['&'], ['+', '-'], ['mod'], ['\\'], ['*', '/']];
class Line {
  constructor(tokens, n) { this.k = tokens; this.i = 0; this.n = n; }
  peek(v) { const t = this.k[this.i]; return !!t && t.t !== 'str' && t.v === v; }
  take(v) { if (!this.peek(v)) return false; this.i++; return true; }
  need(v, why) { if (!this.take(v)) this.fail(why || `Expected "${v}" here.`); }
  fail(m) { throw new VbaError(this.n, m); }
  done() { return this.i >= this.k.length; }
  end() { if (!this.done()) this.fail(`Did not expect "${this.k[this.i].raw ?? this.k[this.i].v}" here.`); }
  name(what) { const t = this.k[this.i++]; if (!t || t.t !== 'id') this.fail(`Expected ${what} here.`); return t.v; }
  expr(p = 0) {
    if (p === PREC.length) return this.unary();
    if (PREC[p] === null) return this.take('not') ? { k: 'not', a: this.expr(p) } : this.expr(p + 1);
    let a = this.expr(p + 1);
    for (let op; (op = PREC[p].find((o) => this.peek(o)));) { this.i++; a = { k: 'bin', op, a, b: this.expr(p + 1) }; }
    return a;
  }
  unary() { if (this.take('-')) return { k: 'neg', a: this.unary() }; if (this.take('+')) return this.unary(); return this.power(); }
  power() { let a = this.post(); while (this.take('^')) a = { k: 'bin', op: '^', a, b: this.peek('-') ? this.unary() : this.post() }; return a; }
  args() { const a = []; if (this.take(')')) return a; do a.push(this.expr()); while (this.take(',')); this.need(')', 'A closing bracket ")" is missing.'); return a; }
  post() {
    const t = this.k[this.i++];
    if (!t) this.fail('This line stops too early. Something is missing at the end.');
    let a;
    if (t.t === 'num' || t.t === 'str') return { k: 'lit', v: t.v };
    if (t.t === 'op') { if (t.v !== '(') this.fail(`Did not expect "${t.v}" here.`); a = this.expr(); this.need(')', 'A closing bracket ")" is missing.'); return a; }
    a = { k: 'id', v: t.v, raw: t.raw, args: this.take('(') ? this.args() : null };
    while (this.take('.')) { const v = this.name('a word after the dot'); a = { k: 'mem', o: a, v, raw: this.k[this.i - 1].raw, args: this.take('(') ? this.args() : null }; }
    return a;
  }
}

export function parse(src) {
  const lines = [];
  let held = '', from = 0;
  src.split(/\r?\n/).forEach((text, i) => {
    if (!held) from = i;
    if (/\s_\s*$/.test(text)) { held += text.replace(/_\s*$/, ' '); return; }
    const k = lex(held + text, from); held = '';
    if (k.length) lines.push(new Line(k, from));
  });
  let p = 0;
  const block = (stops, opener, closer) => {
    const out = [];
    for (; p < lines.length; p++) {
      const l = lines[p];
      if (stops.some((s) => s.every((w, j) => l.k[j]?.v === w))) return out;
      const bad = ['next', 'loop', 'wend', 'else', 'elseif'].find((w) => l.peek(w)) || (l.peek('end') && l.k[1] && `end ${l.k[1].v}`);
      if (bad === 'end sub' && opener !== head) opener.fail(`This block is never closed. Add "${closer}".`);
      if (bad) l.fail(opener && opener !== head ? `Found "${cap(bad)}", but "${closer}" should come first.` : `"${cap(bad)}" has no matching start.`);
      out.push(stmt(l));
    }
    if (opener) opener.fail(`This block is never closed. Add "${closer}".`);
    return out;
  };
  const cap = (w) => w.replace(/\b\w/g, (c) => c.toUpperCase()).replace('Elseif', 'ElseIf');
  const stmt = (l) => {
    const n = l.n;
    if (l.take('dim')) {
      const vars = [];
      do { const name = l.name('a variable name'); if (l.peek('(')) l.fail('Arrays are not in this game yet.'); vars.push([name, l.take('as') ? l.name('a type, like Long') : 'variant']); } while (l.take(','));
      l.end(); return { k: 'dim', n, vars };
    }
    if (l.take('option')) return { k: 'skip', n };
    if (l.take('for')) {
      if (l.take('each')) {
        const v = l.name('a variable name'); l.need('in'); const o = l.expr(); l.end(); p++;
        const body = block([['next']], l, 'Next'); return { k: 'each', n, v, o, body, end: lines[p].n };
      }
      const v = l.name('a variable name'); l.need('='); const a = l.expr(); l.need('to', 'A For line needs "To", like: For i = 1 To 5'); const b = l.expr();
      const by = l.take('step') ? l.expr() : null; l.end(); p++;
      const body = block([['next']], l, 'Next'), z = lines[p]; z.i = 1;
      if (!z.done()) { const w = z.name('a variable name'); if (w !== v) z.fail(`This Next says "${w}", but the loop uses "${v}".`); }
      return { k: 'for', n, v, a, b, by, body, end: z.n };
    }
    if (l.take('do') || l.peek('while')) {
      const wend = l.k[0].v === 'while', s = { k: 'do', n };
      const cond = (x) => { const u = x.peek('until'); if (x.take('while') || x.take('until')) { const e = x.expr(); return u ? { k: 'not', a: e } : e; } return null; };
      s.pre = cond(l); l.end(); p++;
      s.body = block([[wend ? 'wend' : 'loop']], l, wend ? 'Wend' : 'Loop');
      const z = lines[p]; z.i = 1; s.post = wend ? null : cond(z); z.end(); s.end = z.n; return s;
    }
    if (l.take('if')) {
      const c = l.expr(); l.need('then', 'An If line must end with "Then".');
      if (!l.done()) {
        const cut = l.k.findIndex((t, j) => j >= l.i && t.t === 'id' && t.v === 'else');
        const sub = (a, b) => { const x = new Line(l.k.slice(a, b), n); return [stmt(x)]; };
        return { k: 'if', n, arms: [{ n, c, body: sub(l.i, cut < 0 ? undefined : cut) }], other: cut < 0 ? null : sub(cut + 1) };
      }
      const arms = [], stops = [['elseif'], ['else'], ['end', 'if']];
      let arm = { n, c }, other = null; p++;
      for (;;) {
        const body = block(stops, l, 'End If'), z = lines[p];
        if (arm) { arm.body = body; arms.push(arm); } else other = body;
        if (z.peek('end')) return { k: 'if', n, arms, other };
        if (!arm) z.fail('Nothing but "End If" can come after Else.');
        z.i = 1; p++;
        if (z.k[0].v === 'elseif') { arm = { n: z.n, c: z.expr() }; z.need('then', 'An ElseIf line must end with "Then".'); z.end(); } else { z.end(); arm = null; }
      }
    }
    if (l.take('exit')) { const what = l.name('For, Do or Sub'); l.end(); return { k: 'exit', n, what }; }
    if (l.take('sub') || l.take('function')) l.fail('Keep one Sub at a time in this game.');
    const set = l.take('set'); l.take('let'); l.take('call');
    const to = l.post();
    if (l.take('=')) { const v = l.expr(); l.end(); return { k: 'set', n, to, v, obj: set }; }
    if (!l.done() && to.args == null) { to.args = []; do to.args.push(l.expr()); while (l.take(',')); }
    else if (!l.done() && to.v === 'msgbox') { l.i = 0; l.take('call'); l.i++; to.args = [l.expr()]; while (l.take(',')) to.args.push(l.expr()); }
    l.end(); return { k: 'call', n, e: to };
  };
  while (lines[p]?.peek('option')) p++;
  const head = lines[p];
  if (!head) throw new VbaError(0, 'There is no code yet.');
  head.take('public') || head.take('private');
  if (!head.take('sub')) head.fail('A macro starts with Sub and a name, like: Sub MyMacro()');
  head.name('a macro name'); if (head.take('(')) head.need(')'); head.end(); p++;
  const body = block([['end', 'sub']], head, 'End Sub'), end = lines[p].n; p++;
  if (lines[p]) lines[p].fail('Keep one Sub at a time in this game.');
  return { start: head.n, body, end };
}

/* running the code */
const CONST = { true: true, false: false, vbred: 255, vbgreen: 65280, vbblue: 16711680, vbyellow: 65535, vbwhite: 16777215, vbblack: 0, vbcyan: 16776960, vbmagenta: 16711935, xlup: -4162, xldown: -4121, xltoleft: -4159, xltoright: -4161, xlnone: -4142, vbnewline: '\n', vbcrlf: '\n', vblf: '\n', vbtab: '\t', empty: null, vbnullstring: '' };
export const css = (n) => (n == null ? null : `rgb(${n & 255},${(n >> 8) & 255},${(n >> 16) & 255})`);
const half = (x) => { const f = Math.floor(x), d = x - f; return d === 0.5 ? (f % 2 ? f + 1 : f) : Math.round(x); };
const RANGE = Symbol('range');

export function* run(prog, sheet, log = {}) {
  const vars = new Map(), types = new Map();
  log.vars = vars; log.reads = []; log.writes = []; log.says = [];
  let line = prog.start;
  const fail = (m) => { throw new VbaError(line, m); };
  const mismatch = (v) => fail(`Type mismatch (error 13). ${typeof v === 'string' ? `"${v}" is text, but a number is needed here.` : 'These two kinds of value do not go together.'}`);
  const rng = (r1, c1, r2 = r1, c2 = c1) => { if (r1 < 1 || c1 < 1 || r2 > ROWS || c2 > COLS) fail('There is no such cell (error 1004). Rows and columns start at 1.'); return { [RANGE]: 1, r1, c1, r2, c2 }; };
  const one = (o) => { if (o.r1 !== o.r2 || o.c1 !== o.c2) mismatch(); return sheet.peek(o.r1, o.c1); };
  const val = (v) => { if (v && v[RANGE]) { const x = one(v).v; log.reads.push([v.r1, v.c1]); return x; } if (v && typeof v === 'object') mismatch(); return v; };
  const num = (v) => { v = val(v); if (v === null) return 0; if (v === true) return -1; if (v === false) return 0; if (typeof v === 'number') return v; if (v.trim() !== '' && isFinite(v)) return +v; return mismatch(v); };
  const str = (v) => { v = val(v); return v === null ? '' : v === true ? 'True' : v === false ? 'False' : typeof v === 'number' ? String(+v.toPrecision(15)) : v; };
  const bool = (v) => { v = val(v); if (typeof v === 'string' && /^(true|false)$/i.test(v)) return /^t/i.test(v); return num(v) !== 0; };
  const each = function* (o) { if (!o?.[RANGE]) fail('This needs a range, like Range("A1:A5").'); if ((o.r2 - o.r1 + 1) * (o.c2 - o.c1 + 1) > 5000) fail('That range is too big for this small sheet.'); for (let r = o.r1; r <= o.r2; r++) for (let c = o.c1; c <= o.c2; c++) yield [r, c]; };
  const nums = (args) => args.flatMap((a) => (a?.[RANGE] ? [...each(a)].map(([r, c]) => { log.reads.push([r, c]); return sheet.peek(r, c).v; }).filter((v) => typeof v === 'number') : [num(a)]));
  const ref = (s) => {
    const m = String(s).replaceAll('$', '').toUpperCase().match(/^([A-Z]{1,3})(\d+)(?::([A-Z]{1,3})(\d+))?$/);
    if (!m) fail(`"${s}" is not a cell address (error 1004). Try something like "A1".`);
    const col = (t) => [...t].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
    const r1 = +m[2], c1 = col(m[1]), r2 = m[4] ? +m[4] : r1, c2 = m[3] ? col(m[3]) : c1;
    return rng(Math.min(r1, r2), Math.min(c1, c2), Math.max(r1, r2), Math.max(c1, c2));
  };
  const WF = {
    sum: (a) => nums(a).reduce((x, y) => x + y, 0), max: (a) => { const n = nums(a); return n.length ? Math.max(...n) : 0; }, min: (a) => { const n = nums(a); return n.length ? Math.min(...n) : 0; }, count: (a) => nums(a).length,
    average: (a) => { const n = nums(a); if (!n.length) fail('There are no numbers to average (error 1004).'); return n.reduce((x, y) => x + y, 0) / n.length; },
  };
  const FN = {
    len: (a) => str(a[0]).length, ucase: (a) => str(a[0]).toUpperCase(), lcase: (a) => str(a[0]).toLowerCase(), trim: (a) => str(a[0]).replace(/^ +| +$/g, ''),
    left: (a) => str(a[0]).slice(0, num(a[1])), right: (a) => { const s = str(a[0]); return s.slice(Math.max(0, s.length - num(a[1]))); }, mid: (a) => { const i = num(a[1]) - 1; return str(a[0]).slice(i, a[2] === undefined ? undefined : i + num(a[2])); },
    int: (a) => Math.floor(num(a[0])), abs: (a) => Math.abs(num(a[0])), sqr: (a) => Math.sqrt(num(a[0])), round: (a) => { const k = 10 ** (a[1] === undefined ? 0 : num(a[1])); return half(+(num(a[0]) * k).toPrecision(15)) / k; },
    cstr: (a) => str(a[0]), cint: (a) => half(num(a[0])), clng: (a) => half(num(a[0])), cdbl: (a) => num(a[0]), val: (a) => parseFloat(str(a[0])) || 0,
    isempty: (a) => val(a[0]) === null, isnumeric: (a) => { const v = val(a[0]); return v === null || typeof v !== 'string' || (v.trim() !== '' && isFinite(v)); },
    instr: (a) => str(a[0]).indexOf(str(a[1])) + 1, replace: (a) => str(a[0]).replaceAll(str(a[1]), str(a[2])), rgb: (a) => num(a[0]) + num(a[1]) * 256 + num(a[2]) * 65536,
    msgbox: (a) => { log.says.push(str(a[0])); return 1; },
  };
  const NEED = { left: 2, right: 2, mid: 2, instr: 2, replace: 3, rgb: 3 };
  const SHEET = { kind: 'sheet' };
  const sheetPart = (name, args) => {
    if (name === 'range') { if (!args?.length) fail('Range needs an address, like Range("A1").'); if (args.length === 2) { const [a, b] = args.map((x) => (x?.[RANGE] ? x : ref(str(x)))); return rng(Math.min(a.r1, b.r1), Math.min(a.c1, b.c1), Math.max(a.r2, b.r2), Math.max(a.c2, b.c2)); } return ref(str(args[0])); }
    if (name === 'cells') { if (args?.length !== 2) fail('Cells needs two numbers: the row, then the column.'); const c = val(args[1]); return typeof c === 'string' && /^[a-z]+$/i.test(c) ? ref(c + half(num(args[0]))) : rng(half(num(args[0])), half(num(c))); }
    if (name === 'rows') return args ? rng(half(num(args[0])), 1, half(num(args[0])), COLS) : { kind: 'rows', n: ROWS };
    if (name === 'columns') return args ? rng(1, half(num(args[0])), ROWS, half(num(args[0]))) : { kind: 'rows', n: COLS };
    return undefined;
  };
  const ident = (e) => {
    if (vars.has(e.v)) { if (e.args) fail(`"${e.raw}" is a variable, so it can't be followed by brackets.`); return vars.get(e.v); }
    if (e.v in CONST && !e.args) return CONST[e.v];
    const args = e.args?.map(ev);
    if (['activesheet', 'worksheets', 'sheets', 'thisworkbook', 'activeworkbook'].includes(e.v)) return SHEET;
    if (e.v === 'worksheetfunction' || e.v === 'application') return { kind: 'wf' };
    if (e.v === 'debug') return { kind: 'debug' };
    const part = sheetPart(e.v, args); if (part !== undefined) return part;
    if (FN[e.v]) { if (!args || args.length < (NEED[e.v] || 1)) fail(`${e.raw} needs ${NEED[e.v] ? 'more values' : 'a value'} in its brackets.`); return FN[e.v](args); }
    if (args) fail(`Sub or Function not defined: "${e.raw}". Check the spelling.`);
    return null; // Without Option Explicit, VBA treats an unknown name as an empty variable.
  };
  const member = (e) => {
    const o = ev(e.o), v = e.v, args = e.args?.map(ev);
    const no = () => fail(`"${e.raw}" does not work here (error 438). Check the spelling after the dot.`);
    if (o === null || typeof o !== 'object') fail(`Object required (error 424). ${e.o.raw ? `"${e.o.raw}" is not a cell or a sheet.` : ''}`);
    if (o.kind === 'sheet') { if (['worksheets', 'sheets', 'activesheet'].includes(v)) return SHEET; const x = sheetPart(v, args); return x === undefined ? no() : x; }
    if (o.kind === 'rows') return v === 'count' ? o.n : no();
    if (o.kind === 'wf') return v === 'worksheetfunction' ? o : WF[v] && args?.length ? WF[v](args) : no();
    if (o.kind === 'debug') { if (v !== 'print') no(); log.says.push((args || []).map(str).join(' ')); return null; }
    if (o.kind === 'look') { const c = sheet.peek(o.of.r1, o.of.c1); if (o.part === 'interior' && v === 'color') return c.fill ?? 16777215; if (o.part === 'font' && v === 'bold') return c.bold; if (o.part === 'font' && v === 'color') return c.color ?? 0; return no(); }
    switch (v) {
      case 'value': case 'value2': case 'text': return val(o);
      case 'row': return o.r1;
      case 'column': return o.c1;
      case 'count': return (o.r2 - o.r1 + 1) * (o.c2 - o.c1 + 1);
      case 'address': return o.r1 === o.r2 && o.c1 === o.c2 ? `$${colName(o.c1)}$${o.r1}` : `$${colName(o.c1)}$${o.r1}:$${colName(o.c2)}$${o.r2}`;
      case 'rows': return { kind: 'rows', n: o.r2 - o.r1 + 1 };
      case 'columns': return { kind: 'rows', n: o.c2 - o.c1 + 1 };
      case 'interior': case 'font': return { kind: 'look', part: v, of: o };
      case 'offset': { const r = num(args?.[0] ?? 0), c = num(args?.[1] ?? 0); return rng(o.r1 + r, o.c1 + c, o.r2 + r, o.c2 + c); }
      case 'cells': { if (args?.length !== 2) no(); return rng(o.r1 + num(args[0]) - 1, o.c1 + num(args[1]) - 1); }
      case 'end': return jump(o, num(args?.[0] ?? null));
      case 'select': case 'activate': log.reads.push([o.r1, o.c1]); return null;
      case 'clearcontents': case 'clear': for (const [r, c] of each(o)) { const x = sheet.at(r, c); x.v = null; if (v === 'clear') Object.assign(x, { fill: null, color: null, bold: false }); log.writes.push([r, c]); } return null;
      default: return no();
    }
  };
  const jump = (o, way) => {
    const step = { [CONST.xlup]: [-1, 0], [CONST.xldown]: [1, 0], [CONST.xltoleft]: [0, -1], [CONST.xltoright]: [0, 1] }[way];
    if (!step) fail('End needs a direction: xlUp, xlDown, xlToLeft or xlToRight.');
    const [dr, dc] = step, sign = dr + dc, pos = dr ? o.r1 : o.c1, max = dr ? ROWS : COLS;
    const line = sheet.used().filter(([r, c]) => (dr ? c === o.c1 : r === o.r1)).map(([r, c]) => (dr ? r : c));
    const full = (p) => line.includes(p);
    let to;
    if (full(pos) && full(pos + sign)) { to = pos; while (full(to + sign)) to += sign; } else { const ahead = line.filter((p) => (p - pos) * sign > 0); to = ahead.length ? (sign > 0 ? Math.min(...ahead) : Math.max(...ahead)) : sign > 0 ? max : 1; }
    const out = dr ? rng(to, o.c1) : rng(o.r1, to); log.reads.push([out.r1, out.c1]); return out;
  };
  const ev = (e) => {
    if (e.k === 'lit') return e.v;
    if (e.k === 'id') return ident(e);
    if (e.k === 'mem') return member(e);
    if (e.k === 'neg') return -num(ev(e.a));
    if (e.k === 'not') { const v = val(ev(e.a)); return typeof v === 'boolean' ? !v : ~num(v); }
    const a = val(ev(e.a)), b = val(ev(e.b));
    switch (e.op) {
      case '&': return str(a) + str(b);
      case '+': return typeof a === 'string' && typeof b === 'string' ? a + b : num(a) + num(b);
      case '-': return num(a) - num(b);
      case '*': return num(a) * num(b);
      case '^': return num(a) ** num(b);
      case '/': { const x = num(a), d = num(b); return d === 0 ? fail('Division by zero (error 11).') : x / d; }
      case '\\': case 'mod': { const x = half(num(a)), d = half(num(b)); return d === 0 ? fail('Division by zero (error 11).') : e.op === 'mod' ? x % d : Math.trunc(x / d); }
      case 'and': case 'or': case 'xor': { const both = typeof a === 'boolean' && typeof b === 'boolean', x = num(a), y = num(b), z = e.op === 'and' ? x & y : e.op === 'or' ? x | y : x ^ y; return both ? z !== 0 : z; }
      default: {
        let x = a, y = b;
        if (x === null) x = typeof y === 'string' ? '' : 0;
        if (y === null) y = typeof x === 'string' ? '' : 0;
        if (typeof x !== typeof y) {
          // A number in a cell or Variant always sorts before text; text that is a number compares as one.
          const n = (v) => (typeof v === 'string' ? (v.trim() !== '' && isFinite(v) ? +v : Infinity) : num(v)); x = n(x); y = n(y);
        } else if (typeof x === 'boolean') { x = num(x); y = num(y); }
        return { '=': x === y, '<>': x !== y, '<': x < y, '>': x > y, '<=': x <= y, '>=': x >= y }[e.op];
      }
    }
  };
  const cast = (v, t) => {
    const whole = { integer: 32767, long: 2147483647, byte: 255 }[t];
    if (whole) { const x = half(num(v)); if (Math.abs(x) > whole + (x < 0 ? 1 : 0) || (t === 'byte' && x < 0)) fail(`Overflow (error 6). ${x} is too big for ${t === 'integer' ? 'an Integer. Use Long instead.' : 'this type.'}`); return x; }
    if (t === 'double' || t === 'single' || t === 'currency') return num(v);
    if (t === 'string') return str(v);
    if (t === 'boolean') return bool(v);
    if (t === 'range' || t === 'object' || t === 'worksheet') return v;
    return val(v);
  };
  const store = (name, v) => vars.set(name, cast(v, types.get(name)));
  const assign = (s) => {
    const e = s.to, v = ev(s.v);
    if (e.k === 'id' && !e.args && !(e.v in CONST) && !['range', 'cells', ...Object.keys(FN)].includes(e.v)) {
      if (s.obj) { if (!v || typeof v !== 'object') fail('Set is only for objects, like a Range. Remove the word Set.'); vars.set(e.v, v); return; }
      const held = vars.get(e.v);
      if (held?.[RANGE]) { write(held, val(v)); return; }
      if (['range', 'worksheet', 'object'].includes(types.get(e.v))) fail('Object variable not set (error 91). Start this line with Set.');
      store(e.v, v); return;
    }
    if (e.k === 'mem') {
      const o = ev(e.o);
      if (o?.kind === 'look') {
        const x = val(v), key = { 'interior.color': 'fill', 'font.color': 'color', 'font.bold': 'bold' }[`${o.part}.${e.v}`];
        if (!key) fail(`"${e.raw}" does not work here (error 438). Check the spelling after the dot.`);
        for (const [r, c] of each(o.of)) { sheet.at(r, c)[key] = key === 'bold' ? bool(x) : num(x) === CONST.xlnone ? null : num(x); log.writes.push([r, c]); }
        return;
      }
      if (o?.[RANGE] && (e.v === 'value' || e.v === 'value2')) { write(o, val(v)); return; }
      fail(`You can't put a value into "${e.raw}" (error 438).`);
    }
    const o = ev(e);
    if (!o?.[RANGE]) fail('The left side of = must be a variable or a cell.');
    write(o, val(v));
  };
  const write = (o, v) => {
    // Typing 5 or "5" into a real cell gives the number 5.
    const x = typeof v === 'string' && v.trim() !== '' && isFinite(v) ? +v : v === '' ? null : v;
    for (const [r, c] of each(o)) { sheet.at(r, c).v = x; log.writes.push([r, c]); }
  };
  const at = (n) => { line = n; log.reads = []; log.writes = []; return n; };
  function* body(list) {
    for (const s of list) { const out = yield* exec(s); if (out) return out; }
    return null;
  }
  function* exec(s) {
    if (s.k === 'skip') return null;
    yield at(s.n);
    if (s.k === 'dim') for (const [n, t] of s.vars) { if (vars.has(n) && types.has(n)) continue; types.set(n, t); vars.set(n, { string: '', boolean: false, variant: null, range: null, worksheet: null, object: null }[t] === undefined ? 0 : { string: '', boolean: false }[t] ?? null); }
    else if (s.k === 'set') assign(s);
    else if (s.k === 'call') { if (s.e.k === 'id' && !s.e.args && !vars.has(s.e.v) && !(s.e.v in FN)) fail(`Sub or Function not defined: "${s.e.raw}". Check the spelling.`); ev(s.e); }
    else if (s.k === 'exit') return s.what;
    else if (s.k === 'if') {
      for (const a of s.arms) { if (a.n !== line) yield at(a.n); if (bool(ev(a.c))) return yield* body(a.body); }
      if (s.other) return yield* body(s.other);
    } else if (s.k === 'for') {
      store(s.v, ev(s.a));
      const to = num(ev(s.b)), by = s.by ? num(ev(s.by)) : 1;
      while (by >= 0 ? num(vars.get(s.v)) <= to : num(vars.get(s.v)) >= to) {
        const out = yield* body(s.body); if (out === 'for') break; if (out) return out;
        yield at(s.end); store(s.v, num(vars.get(s.v)) + by);
      }
    } else if (s.k === 'each') {
      for (const [r, c] of each(ev(s.o))) { vars.set(s.v, rng(r, c)); log.reads.push([r, c]); const out = yield* body(s.body); if (out === 'for') break; if (out) return out; yield at(s.end); }
    } else if (s.k === 'do') {
      while (!s.pre || bool(ev(s.pre))) {
        const out = yield* body(s.body); if (out === 'do') break; if (out) return out;
        yield at(s.end); if (s.post && !bool(ev(s.post))) break; if (s.pre) at(s.n);
      }
    }
    return null;
  }
  yield at(prog.start);
  yield* body(prog.body);
  yield at(prog.end);
}

// Runs to the end at once. Returns the sheet, or the error that stopped it.
export function runAll(src, grid, limit = 5000) {
  const sheet = new Sheet(grid), log = {};
  let steps = 0;
  try {
    for (const line of run(parse(src), sheet, log)) if (++steps > limit) throw new VbaError(line, 'This loop never ends. In real Excel you would press Esc to stop it.');
    return { sheet, log, steps };
  } catch (error) { if (!(error instanceof VbaError)) throw error; return { sheet, log, steps, error }; }
}
export const show = (v) => (v === null || v === undefined ? '' : v === true ? 'TRUE' : v === false ? 'FALSE' : typeof v === 'number' ? String(+v.toPrecision(10)) : typeof v === 'object' ? (v[RANGE] ? addr(v.r1, v.c1) : 'object') : v);
