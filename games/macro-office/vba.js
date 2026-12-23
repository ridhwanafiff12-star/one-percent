// A small VBA interpreter for a pretend worksheet. It covers beginner VBA, not all of Excel.
// run() is a generator: it yields before each statement, so the game can show code line by line.
export class VbaError extends Error { constructor(line, msg, long = false) { super(msg); this.line = line; this.long = long; this.game = long || /this game|small sheet/.test(msg); } }

export const colName = (c) => { let s = ''; for (; c > 0; c = Math.floor((c - 1) / 26)) s = String.fromCharCode(65 + ((c - 1) % 26)) + s; return s; };
export const addr = (r, c) => colName(c) + r;
const ROWS = 1048576, COLS = 16384;

export class VDate { constructor(n) { this.n = n; } }
export const day = (y, m, d) => new VDate(Date.UTC(y, m - 1, d) / 864e5 + 25569);
const parts = (n) => { const d = new Date(Math.round((Math.floor(n) - 25569) * 864e5)); return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate(), w: d.getUTCDay() }; };
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const WEEK = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const isDateFmt = (f) => !!f && !/[0#]/.test(f) && /[dmy]/i.test(f);
export function format(v, f) {
  if (v instanceof VDate) { f ||= 'dd/mm/yyyy'; v = v.n; }
  if (typeof v !== 'number' || !f || /^general$/i.test(f)) return show(v);
  if (isDateFmt(f)) {
    const p = parts(v), two = (x) => String(x).padStart(2, '0');
    return f.replace(/y+|m+|d+/gi, (t) => { const n = t.length; switch (t[0].toLowerCase()) { case 'y': return n > 2 ? String(p.y) : two(p.y % 100); case 'm': return n > 3 ? MONTHS[p.m - 1] : n === 3 ? MONTHS[p.m - 1].slice(0, 3) : n === 2 ? two(p.m) : p.m; default: return n > 3 ? WEEK[p.w] : n === 3 ? WEEK[p.w].slice(0, 3) : n === 2 ? two(p.d) : p.d; } });
  }
  const m = f.match(/^([^#0]*)([#0,]*)(?:\.([#0]+))?(.*)$/), clean = (t) => t.replace(/["\\]/g, '');
  const x = Math.abs(f.includes('%') ? v * 100 : v), dec = (m[3] || '').length, k = 10 ** dec;
  let [a, b] = (Math.round(+(x * k).toPrecision(15)) / k).toFixed(dec).split('.');
  a = a.padStart((m[2].match(/0/g) || []).length, '0');
  if (m[2].includes(',')) a = a.replace(/\B(?=(\d{3})+$)/g, ',');
  return (v < 0 && /[1-9]/.test(a + (b || '')) ? '-' : '') + clean(m[1]) + a + (b ? '.' + b : '') + clean(m[4]);
}

const BLANK = { v: null, fill: null, color: null, bold: false, fmt: null };
export class Sheet {
  constructor(grid = [], name = 'Sheet1') {
    this.name = name; this.cells = new Map();
    grid.forEach((row, r) => row.forEach((v, c) => { if (v === '' || v == null) return; const x = this.at(r + 1, c + 1); if (v instanceof VDate) { x.v = v.n; x.fmt = 'dd/mm/yy'; } else x.v = v; }));
  }
  at(r, c) { const k = `${r},${c}`; if (!this.cells.has(k)) this.cells.set(k, { ...BLANK }); return this.cells.get(k); }
  peek(r, c) { return this.cells.get(`${r},${c}`) || BLANK; }
  text(r, c) { const x = this.peek(r, c); return format(x.v, x.fmt); }
  used() { return [...this.cells].filter(([, x]) => x.v !== null).map(([k]) => k.split(',').map(Number)); }
  deleteRows(a, b) {
    const old = this.cells; this.cells = new Map();
    for (const [k, x] of old) { const [r, c] = k.split(',').map(Number); if (r < a) this.cells.set(k, x); else if (r > b) this.cells.set(`${r - (b - a + 1)},${c}`, x); }
  }
}
// A grid is one sheet (an array of rows) or several: { Data: [...], Report: [...] }.
export class Book {
  constructor(grid = []) { this.sheets = Array.isArray(grid) ? [new Sheet(grid)] : Object.entries(grid).map(([n, g]) => new Sheet(g, n)); this.active = this.sheets[0]; }
}
const sheetsOf = (x) => (x instanceof Book ? x.sheets : [x]);
const same = (a, b) => a === b || (typeof a === 'number' && typeof b === 'number' && Math.abs(a - b) < 1e-9);
export function diff(got, want) {
  for (const [i, w] of sheetsOf(want).entries()) {
    const g = sheetsOf(got)[i];
    let look = null;
    for (const k of new Set([...w.cells.keys(), ...g.cells.keys()])) {
      const [r, c] = k.split(',').map(Number), a = g.peek(r, c), b = w.peek(r, c), at = { sheet: w.name, r, c };
      if (!same(a.v, b.v)) return { ...at, got: a.v, want: b.v, what: 'value' };
      if (a.fill !== b.fill) look ??= { ...at, what: 'colour' };
      else if (b.v !== null && (a.bold !== b.bold || a.color !== b.color)) look ??= { ...at, what: 'font' };
      else if (b.v !== null && g.text(r, c) !== w.text(r, c)) look ??= { ...at, what: 'number format' };
    }
    if (look) return look;
  }
  return null;
}

/* reading the code */
const OPS = /^(:=|:|<>|<=|>=|[-+*/\\^&=<>(),.])/;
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
const TYPES = ['integer', 'long', 'byte', 'double', 'single', 'currency', 'string', 'boolean', 'variant', 'date', 'range', 'worksheet', 'object'];
class Line {
  constructor(tokens, n) { this.k = tokens; this.i = 0; this.n = n; }
  peek(v) { const t = this.k[this.i]; return !!t && t.t !== 'str' && t.v === v; }
  take(v) { if (!this.peek(v)) return false; this.i++; return true; }
  need(v, why) { if (!this.take(v)) this.fail(why || `Expected "${v}" here.`); }
  fail(m) { throw new VbaError(this.n, m); }
  done() { return this.i >= this.k.length; }
  type() { const raw = this.k[this.i]?.raw, t = this.name('a type, like Long'); if (!TYPES.includes(t)) { this.i--; this.fail(`"${raw}" is not a type VBA knows. Try Long, Double, String or Date.`); } return t; }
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
  args() { const a = []; if (this.take(')')) return a; do a.push(this.arg()); while (this.take(',')); this.need(')', 'A closing bracket ")" is missing.'); return a; }
  arg() {
    const t = this.k[this.i], n = this.k[this.i + 1];
    if (t?.t === 'id' && n?.t === 'op' && n.v === ':=') { this.i += 2; return { k: 'named', name: t.v, a: this.expr() }; }
    return this.expr();
  }
  post() {
    if (this.k[this.i]?.t === 'op' && this.k[this.i].v === '.') return this.dots({ k: 'with0' });
    const t = this.k[this.i++];
    if (!t) this.fail('This line stops too early. Something is missing at the end.');
    let a;
    if (t.t === 'num' || t.t === 'str') return { k: 'lit', v: t.v };
    if (t.t === 'op') { if (t.v !== '(') this.fail(`Did not expect "${t.v}" here.`); a = this.expr(); this.need(')', 'A closing bracket ")" is missing.'); return a; }
    a = { k: 'id', v: t.v, raw: t.raw, args: this.take('(') ? this.args() : null };
    return this.dots(a);
  }
  dots(a) {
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
  const block = (stops, opener, closer, isSub) => {
    const out = [];
    for (; p < lines.length; p++) {
      const l = lines[p];
      if (stops.some((s) => s.every((w, j) => l.k[j]?.v === w))) return out;
      const bad = ['next', 'loop', 'wend', 'else', 'elseif', 'case'].find((w) => l.peek(w)) || (l.peek('end') && l.k[1] && `end ${l.k[1].v}`);
      if ((bad === 'end sub' || bad === 'end function') && !isSub) opener.fail(`This block is never closed. Add "${closer}".`);
      if (bad) l.fail(!isSub ? `Found "${cap(bad)}", but "${closer}" should come first.` : `"${cap(bad)}" has no matching start.`);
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
      do {
        const name = l.name('a variable name'); let dims = null;
        if (l.take('(')) { dims = []; if (!l.take(')')) { do { const a = l.expr(); dims.push(l.take('to') ? [a, l.expr()] : [null, a]); } while (l.take(',')); l.need(')'); } }
        vars.push([name, l.take('as') ? l.type() : 'variant', dims]);
      } while (l.take(','));
      l.end(); return { k: 'dim', n, vars };
    }
    if (l.take('const')) { const v = l.name('a name'), t = l.take('as') ? l.type() : 'variant'; l.need('='); const a = l.expr(); l.end(); return { k: 'const', n, v, t, a }; }
    if (l.take('with')) { const o = l.expr(); l.end(); p++; const body = block([['end', 'with']], l, 'End With'); return { k: 'with', n, o, body }; }
    if (l.take('select')) {
      l.need('case', 'Expected "Select Case" here.'); const e = l.expr(), cases = []; l.end(); p++;
      if (lines[p] && !lines[p].peek('case') && !lines[p].peek('end')) lines[p].fail('The first line inside Select Case must start with "Case".');
      for (;;) {
        const z = lines[p]; if (!z) l.fail('This block is never closed. Add "End Select".');
        if (z.peek('end')) { if (z.k[1]?.v !== 'select') l.fail('This block is never closed. Add "End Select".'); return { k: 'select', n, e, cases }; }
        z.i = 1; let tests = null;
        if (!z.take('else')) { tests = []; do { if (z.take('is')) { const op = z.k[z.i++]?.v; if (!PREC[3].includes(op)) z.fail('Expected something like: Case Is > 10'); tests.push({ op, a: z.expr() }); } else { const a = z.expr(); tests.push(z.take('to') ? { a, b: z.expr() } : { op: '=', a }); } } while (z.take(',')); }
        z.end(); p++;
        cases.push({ n: z.n, tests, body: block([['case'], ['end', 'select']], l, 'End Select') });
      }
    }
    if (l.k.length === 2 && l.k[0].t === 'id' && l.k[1].t === 'op' && l.k[1].v === ':') return { k: 'label', n, v: l.k[0].v };
    if (l.peek('on') && l.k[1]?.v === 'error') {
      l.i = 2;
      if (l.take('resume')) { l.need('next', 'Expected: On Error Resume Next'); l.end(); return { k: 'onerr', n, mode: true }; }
      l.need('goto', 'Expected: On Error GoTo, or On Error Resume Next'); const t = l.k[l.i++]; l.end();
      if (!t || (t.t === 'num' ? t.v !== 0 : t.t !== 'id')) l.fail('After GoTo, write 0 or the name of a label.');
      return { k: 'onerr', n, mode: t.t === 'num' ? null : t.v };
    }
    for (const w of ['redim', 'goto', 'type', 'resume']) if (l.peek(w) && l.k[1]?.t === 'id') l.fail(`"${l.k[0].raw}" is real VBA, but it is not in this game yet.`);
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
    if (l.take('exit')) { const what = l.name('For, Do or Sub'); l.end(); return { k: 'exit', n, what: what === 'function' ? 'sub' : what }; }
    if (l.take('sub') || l.take('function')) l.fail('A new Sub or Function cannot start here. Close the first one with "End Sub" or "End Function".');
    const set = l.take('set'); l.take('let'); l.take('call');
    const to = l.post();
    if (l.take('=')) { const v = l.expr(); l.end(); return { k: 'set', n, to, v, obj: set }; }
    if (!l.done() && to.args == null) { to.args = []; do to.args.push(l.arg()); while (l.take(',')); }
    else if (!l.done() && to.v === 'msgbox') { l.i = 0; l.take('call'); l.i++; to.args = [l.expr()]; while (l.take(',')) to.args.push(l.expr()); }
    l.end(); return { k: 'call', n, e: to };
  };
  const subs = new Map();
  let explicit = false, main = null;
  for (; p < lines.length; p++) {
    const head = lines[p];
    if (head.take('option')) { if (head.take('explicit')) explicit = true; continue; }
    head.take('public') || head.take('private');
    const fn = head.take('function'), word = fn ? 'function' : 'sub', close = fn ? 'End Function' : 'End Sub';
    if (!fn && !head.take('sub')) head.fail(subs.size ? 'This line is outside your Sub. Move it above "End Sub".' : 'A macro starts with Sub and a name, like: Sub MyMacro()');
    const name = head.name('a macro name'), params = [];
    if (subs.has(name)) head.fail('Two macros have the same name.');
    if (head.take('(') && !head.take(')')) {
      do {
        if (head.peek('optional')) head.fail('Optional inputs are not in this game yet.');
        const byVal = head.take('byval'); if (!byVal) head.take('byref');
        const v = head.name('a name for the input'); params.push({ v, byVal, t: head.take('as') ? head.type() : 'variant' });
      } while (head.take(','));
      head.need(')', 'A closing bracket ")" is missing.');
    }
    const ret = fn && head.take('as') ? head.type() : 'variant';
    head.end(); p++;
    const x = { name, raw: head.k.find((t) => t.v === name).raw, fn, params, ret, start: head.n, body: block([['end', word]], head, close, true), end: lines[p].n };
    const jumps = (list) => list.forEach((y) => { if (y.k === 'onerr' && typeof y.mode === 'string' && !x.body.some((z) => z.k === 'label' && z.v === y.mode)) throw new VbaError(y.n, `Label not defined: "${y.mode}". Add a line like ${y.mode}: near the end.`); for (const k of ['body', 'other']) if (y[k]) jumps(y[k]); (y.arms || y.cases || []).forEach((a) => jumps(a.body)); });
    jumps(x.body);
    subs.set(name, x); if (!fn && !params.length) main ??= x;
  }
  if (!main && subs.size) throw new VbaError([...subs.values()][0].start, 'This cannot start by itself. Add a Sub without inputs that uses it.');
  if (!main) throw new VbaError(0, 'There is no code yet.');
  if (explicit) for (const sub of subs.values()) checkNames(sub, subs);
  return { ...main, subs };
}
// Option Explicit: every variable needs a Dim, or nothing runs.
function checkNames(sub, subs) {
  const seen = new Set();
  const walk = (x, n, f) => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) return x.forEach((y) => walk(y, n, f)); n = x.n ?? n; f(x, n); for (const k in x) if (typeof x[k] === 'object') walk(x[k], n, f); };
  if (sub.fn) seen.add(sub.name); sub.params.forEach((q) => seen.add(q.v));
  walk(sub.body, 0, (x) => { if (x.k === 'dim') x.vars.forEach(([v]) => seen.add(v)); if (x.k === 'const') seen.add(x.v); });
  const need = (v, raw, n) => { if (!seen.has(v)) throw new VbaError(n, `Variable not defined: "${raw}". Check the spelling, or add a Dim line.`); };
  walk(sub.body, 0, (x, n) => {
    if (x.k === 'id' && !x.args && !(x.v in CONST) && !KNOWN.has(x.v) && !subs.has(x.v)) need(x.v, x.raw, n);
    if (x.k === 'for' || x.k === 'each') need(x.v, x.v, n);
  });
}

/* running the code */
const CONST = { true: true, false: false, vbred: 255, vbgreen: 65280, vbblue: 16711680, vbyellow: 65535, vbwhite: 16777215, vbblack: 0, vbcyan: 16776960, vbmagenta: 16711935, xlup: -4162, xldown: -4121, xltoleft: -4159, xltoright: -4161, xlnone: -4142, vbnewline: '\n', vbcrlf: '\n', vblf: '\n', vbtab: '\t', empty: null, vbnullstring: '',
  xldescending: 2, xlascending: 1, xlyes: 1, xlno: 2, vbyesno: 4, vbyes: 6, vbno: 7, vbok: 1, vbokonly: 0, vbinformation: 64, vbexclamation: 48, vbquestion: 32, vbcritical: 16, vbuppercase: 1, vblowercase: 2, vbpropercase: 3 };
const KNOWN = new Set(['activesheet', 'worksheets', 'sheets', 'thisworkbook', 'activeworkbook', 'worksheetfunction', 'application', 'debug', 'range', 'cells', 'rows', 'columns', 'date', 'now', 'selection', 'activecell', 'msgbox', 'err']);
export const css = (n) => (n == null ? null : `rgb(${n & 255},${(n >> 8) & 255},${(n >> 16) & 255})`);
const half = (x) => { const f = Math.floor(x), d = x - f; return d === 0.5 ? (f % 2 ? f + 1 : f) : Math.round(x); };
const RANGE = Symbol('range');

export function* run(prog, book, log = {}) {
  if (book instanceof Sheet) { const b = new Book(); b.sheets = [book]; b.active = book; book = b; }
  let vars = new Map(), types = new Map(), fixed = new Set(), given = new Map(), onErr = null, trouble = { n: 0, text: '' }, depth = 0;
  const withs = [];
  log.vars = vars; log.reads = []; log.writes = []; log.says = []; log.loops = [];
  let line = prog.start, picked = null;
  const fail = (m) => { throw new VbaError(line, m); };
  const mismatch = (v) => fail(`Type mismatch (error 13). ${typeof v === 'string' ? `"${v}" is text, but a number is needed here.` : 'These two kinds of value do not go together.'}`);
  const rng = (sh, r1, c1, r2 = r1, c2 = c1) => { if (r1 < 1 || c1 < 1 || r2 > ROWS || c2 > COLS) fail('There is no such cell (error 1004). Rows and columns start at 1.'); return { [RANGE]: 1, sh, r1, c1, r2, c2 }; };
  const saw = (sh, r, c) => { log.reads.push([r, c, sh.name]); };
  const cell = (sh, r, c) => { const x = sh.peek(r, c); return typeof x.v === 'number' && isDateFmt(x.fmt) ? new VDate(x.v) : x.v; };
  const val = (v) => { if (v && v[RANGE]) { if (v.r1 !== v.r2 || v.c1 !== v.c2) mismatch(); saw(v.sh, v.r1, v.c1); return cell(v.sh, v.r1, v.c1); } if (v && typeof v === 'object' && !(v instanceof VDate)) mismatch(); return v; };
  const num = (v) => { v = val(v); if (v === null) return 0; if (v === true) return -1; if (v === false) return 0; if (v instanceof VDate) return v.n; if (typeof v === 'number') return v; if (v.trim() !== '' && isFinite(v)) return +v; return mismatch(v); };
  const str = (v) => { v = val(v); return v === null ? '' : v === true ? 'True' : v === false ? 'False' : v instanceof VDate ? format(v) : typeof v === 'number' ? String(+v.toPrecision(15)) : v; };
  const bool = (v) => { v = val(v); if (typeof v === 'string' && /^(true|false)$/i.test(v)) return /^t/i.test(v); return num(v) !== 0; };
  // Whole rows and columns are cut down to the part of the sheet that matters here.
  const trim = (o) => { let r = 40, c = 12; for (const k of o.sh.cells.keys()) { const [a, b] = k.split(',').map(Number); r = Math.max(r, a); c = Math.max(c, b); } return { ...o, [RANGE]: 1, r2: Math.min(o.r2, r), c2: Math.min(o.c2, c) }; };
  const each = function* (o) { if (!o?.[RANGE]) fail('This needs a range, like Range("A1:A5").'); if ((o.r2 - o.r1 + 1) * (o.c2 - o.c1 + 1) > 5000) fail('That range is too big for this small sheet.'); for (let r = o.r1; r <= o.r2; r++) for (let c = o.c1; c <= o.c2; c++) yield [r, c]; };
  const area = (o) => { if (!o?.[RANGE]) fail('This needs a range, like Range("A1:A5").'); return [...each(trim(o))]; };
  const makeArr = (dims, t) => { const size = dims.reduce((n, [a, b]) => n * (b - a + 1), 1); if (size > 20000 || dims.some(([a, b]) => b < a - 1)) fail('That list is too big, or its numbers are the wrong way round.'); return { kind: 'arr', dims, t, d: Array.from({ length: size }, () => empty(t)) }; };
  const spot = (a, idx) => {
    if (!a.dims.length) fail('This list is still empty (error 9). Fill it first.');
    if (idx.length !== a.dims.length) fail(`This list needs ${a.dims.length} ${a.dims.length === 1 ? 'number' : 'numbers'} in its brackets.`);
    return idx.map((x) => half(num(x))).reduce((n, i, k) => { const [lo, hi] = a.dims[k]; if (i < lo || i > hi) fail(`Subscript out of range (error 9). This list goes from ${lo} to ${hi}, but you asked for ${i}.`); return n * (hi - lo + 1) + i - lo; }, 0);
  };
  const list = (items, lo = 0) => ({ kind: 'arr', dims: [[lo, lo + items.length - 1]], t: 'variant', d: items });
  const fromCells = (o) => { const t = [...each(o)]; t.forEach(([r, c]) => saw(o.sh, r, c)); return { kind: 'arr', dims: [[1, o.r2 - o.r1 + 1], [1, o.c2 - o.c1 + 1]], t: 'variant', d: t.map(([r, c]) => cell(o.sh, r, c)) }; };
  const isMany = (v) => v?.[RANGE] && (v.r1 !== v.r2 || v.c1 !== v.c2);
  const needArr = (a, name) => (a?.kind === 'arr' ? a : fail(`${name} needs a list (an array).`));
  const nums = (args) => args.flatMap((a) => (a?.[RANGE] ? area(a).filter(([r, c]) => typeof a.sh.peek(r, c).v === 'number').map(([r, c]) => { saw(a.sh, r, c); return a.sh.peek(r, c).v; }) : [num(a)]));
  const col = (t) => [...t.toUpperCase()].reduce((n, ch) => n * 26 + ch.charCodeAt(0) - 64, 0);
  const ref = (sh, s) => {
    const t = String(s).replaceAll('$', '').toUpperCase();
    let m = t.match(/^([A-Z]{1,3}):([A-Z]{1,3})$/); if (m) return rng(sh, 1, Math.min(col(m[1]), col(m[2])), ROWS, Math.max(col(m[1]), col(m[2])));
    m = t.match(/^(\d+):(\d+)$/); if (m) return rng(sh, Math.min(m[1], m[2]), 1, Math.max(m[1], m[2]), COLS);
    m = t.match(/^([A-Z]{1,3})(\d+)(?::([A-Z]{1,3})(\d+))?$/);
    if (!m) fail(`"${s}" is not a cell address (error 1004). Try something like "A1".`);
    const r1 = +m[2], c1 = col(m[1]), r2 = m[4] ? +m[4] : r1, c2 = m[3] ? col(m[3]) : c1;
    return rng(sh, Math.min(r1, r2), Math.min(c1, c2), Math.max(r1, r2), Math.max(c1, c2));
  };
  const compare = (op, a, b) => {
    let x = a instanceof VDate ? a.n : a, y = b instanceof VDate ? b.n : b;
    if (x === null) x = typeof y === 'string' ? '' : 0;
    if (y === null) y = typeof x === 'string' ? '' : 0;
    if (typeof x !== typeof y) {
      // A number in a cell or Variant always sorts before text; text that is a number compares as one.
      const n = (v) => (typeof v === 'string' ? (v.trim() !== '' && isFinite(v) ? +v : Infinity) : num(v)); x = n(x); y = n(y);
    } else if (typeof x === 'boolean') { x = num(x); y = num(y); }
    return { '=': x === y, '<>': x !== y, '<': x < y, '>': x > y, '<=': x <= y, '>=': x >= y }[op];
  };
  // SumIf and CountIf: "North", 5 or ">10". Text ignores capital letters.
  const matcher = (crit) => {
    let c = val(crit); if (c instanceof VDate) c = c.n;
    const m = typeof c === 'string' ? c.match(/^(<>|<=|>=|<|>|=)?(.*)$/s) : [0, '=', c], op = m[1] || '=', x = m[2], n = typeof x === 'number' ? x : x !== '' && isFinite(x) ? +x : null;
    if (n !== null) return (v) => (typeof v === 'number' ? compare(op, v, n) : op === '<>');
    const re = new RegExp(`^${String(x ?? '').replace(/[.+^${}()|[\]\\]/g, '\\$&').replaceAll('*', '.*').replaceAll('?', '.')}$`, 'i');
    return (v) => { const hit = re.test(v === null ? '' : show(v)); return op === '=' ? hit : op === '<>' ? !hit : false; };
  };
  const hits = (range, crit) => { const ok = matcher(crit); return area(range).filter(([r, c]) => ok(range.sh.peek(r, c).v) && range.sh.peek(r, c).v !== null); };
  const argc = (a, lo, hi, name) => { if (a.length < lo || a.length > hi) fail(`${name} needs ${lo === hi ? lo : `${lo} or ${hi}`} values in its brackets.`); };
  const WF = {
    sum: (a) => nums(a).reduce((x, y) => x + y, 0), max: (a) => { const n = nums(a); return n.length ? Math.max(...n) : 0; }, min: (a) => { const n = nums(a); return n.length ? Math.min(...n) : 0; }, count: (a) => nums(a).length,
    average: (a) => { const n = nums(a); if (!n.length) fail('There are no numbers to average (error 1004).'); return n.reduce((x, y) => x + y, 0) / n.length; },
    counta: (a) => a.reduce((n, o) => n + (o?.[RANGE] ? area(o).filter(([r, c]) => o.sh.peek(r, c).v !== null).length : 1), 0),
    countif: (a) => { argc(a, 2, 2, 'CountIf'); return hits(a[0], a[1]).length; },
    sumif: (a) => { argc(a, 2, 3, 'SumIf'); const from = a[0], to = a[2] ?? a[0]; if (!to?.[RANGE]) fail('The last part of SumIf must be a range.'); return hits(from, a[1]).reduce((n, [r, c]) => { const R = to.r1 + r - from.r1, C = to.c1 + c - from.c1, v = to.sh.peek(R, C).v; saw(to.sh, R, C); return n + (typeof v === 'number' ? v : 0); }, 0); },
    vlookup: (a) => {
      argc(a, 3, 4, 'VLookup'); const o = a[1]; if (!o?.[RANGE]) fail('The second part of VLookup must be a range.');
      const key = val(a[0]), k = half(num(a[2])), exact = a[3] !== undefined && !bool(a[3]), t = trim(o);
      if (k < 1 || k > o.c2 - o.c1 + 1) fail(`The table has no column ${k} (error 1004).`);
      const at = (r) => { const v = o.sh.peek(r, o.c1).v; return typeof v === 'string' ? v.toLowerCase() : v; }, want = key instanceof VDate ? key.n : typeof key === 'string' ? key.toLowerCase() : key;
      let hit = 0;
      if (exact) { for (let r = t.r1; r <= t.r2 && !hit; r++) if (at(r) !== null && at(r) === want) hit = r; } else {
        // Like Excel, the "close match" trusts that the list is sorted.
        let lo = t.r1, hi = t.r1 - 1; for (let r = t.r1; r <= t.r2; r++) if (at(r) !== null) hi = r;
        while (lo <= hi) { const mid = (lo + hi) >> 1; if (at(mid) <= want) { hit = mid; lo = mid + 1; } else hi = mid - 1; }
      }
      if (!hit) fail(`VLookup could not find "${show(key)}" in the table (error 1004).`);
      saw(o.sh, hit, o.c1); saw(o.sh, hit, o.c1 + k - 1); return cell(o.sh, hit, o.c1 + k - 1);
    },
  };
  const when = (v) => parts(num(v));
  const FN = {
    len: (a) => str(a[0]).length, ucase: (a) => str(a[0]).toUpperCase(), lcase: (a) => str(a[0]).toLowerCase(), trim: (a) => str(a[0]).replace(/^ +| +$/g, ''),
    left: (a) => str(a[0]).slice(0, num(a[1])), right: (a) => { const s = str(a[0]); return s.slice(Math.max(0, s.length - num(a[1]))); }, mid: (a) => { const i = num(a[1]) - 1; return str(a[0]).slice(i, a[2] === undefined ? undefined : i + num(a[2])); },
    int: (a) => Math.floor(num(a[0])), abs: (a) => Math.abs(num(a[0])), sqr: (a) => Math.sqrt(num(a[0])), round: (a) => { const k = 10 ** (a[1] === undefined ? 0 : num(a[1])); return half(+(num(a[0]) * k).toPrecision(15)) / k; },
    cstr: (a) => str(a[0]), cint: (a) => half(num(a[0])), clng: (a) => half(num(a[0])), cdbl: (a) => num(a[0]), val: (a) => parseFloat(str(a[0])) || 0,
    isempty: (a) => val(a[0]) === null, isdate: (a) => val(a[0]) instanceof VDate, isnumeric: (a) => { const v = val(a[0]); return !(v instanceof VDate) && (v === null || typeof v !== 'string' || (v.trim() !== '' && isFinite(v))); },
    instr: (a) => str(a[0]).indexOf(str(a[1])) + 1, replace: (a) => str(a[0]).replaceAll(str(a[1]), str(a[2])), rgb: (a) => num(a[0]) + num(a[1]) * 256 + num(a[2]) * 65536,
    strconv: (a) => { const s = str(a[0]), k = num(a[1]); return k === 1 ? s.toUpperCase() : k === 2 ? s.toLowerCase() : s.toLowerCase().replace(/(^|\s)\S/g, (c) => c.toUpperCase()); },
    month: (a) => when(a[0]).m, year: (a) => when(a[0]).y, day: (a) => when(a[0]).d, weekday: (a) => when(a[0]).w + 1,
    monthname: (a) => { const m = MONTHS[num(a[0]) - 1] ?? fail('MonthName needs a number from 1 to 12 (error 5).'); return a[1] !== undefined && bool(a[1]) ? m.slice(0, 3) : m; },
    dateserial: (a) => day(num(a[0]), num(a[1]), num(a[2])), cdate: (a) => new VDate(num(a[0])),
    format: (a) => { let v = val(a[0]); if (a[1] === undefined) return str(v); if (typeof v === 'string' && v.trim() !== '' && isFinite(v)) v = +v; const f = str(a[1]); return format(v instanceof VDate && !isDateFmt(f) ? v.n : v, f); },
    iif: (a) => (bool(a[0]) ? val(a[1]) : val(a[2])),
    split: (a) => { const t = str(a[0]); return list(t === '' ? [] : t.split(a[1] === undefined ? ' ' : str(a[1]))); }, join: (a) => needArr(a[0], 'Join').d.map(str).join(a[1] === undefined ? ' ' : str(a[1])), array: (a) => list(a.map(val)),
    ubound: (a) => needArr(a[0], 'UBound').dims[a[1] === undefined ? 0 : num(a[1]) - 1]?.[1] ?? fail('Subscript out of range (error 9).'), lbound: (a) => needArr(a[0], 'LBound').dims[a[1] === undefined ? 0 : num(a[1]) - 1]?.[0] ?? fail('Subscript out of range (error 9).'),
    inputbox: (a) => { const t = log.answers?.length ? log.answers.shift() : a[2] === undefined ? '' : str(a[2]); log.says.push(`Input box: ${str(a[0])} (the game types ${t === '' ? 'nothing' : `"${t}"`})`); return t; },
    msgbox: (a) => { const ask = a[1] !== undefined && (num(a[1]) & 7) === 4; log.says.push('Message box: ' + str(a[0]) + (ask ? ' (this game answers Yes)' : '')); return ask ? 6 : 1; },
  };
  const NEED = { left: 2, right: 2, mid: 2, instr: 2, replace: 3, rgb: 3, strconv: 2, dateserial: 3, iif: 3 };
  const sheetBy = (v) => { v = val(v); const sh = typeof v === 'number' ? book.sheets[half(v) - 1] : book.sheets.find((x) => x.name.toLowerCase() === str(v).toLowerCase()); return { kind: 'sheet', sh: sh ?? fail(`Subscript out of range (error 9). There is no sheet called "${str(v)}".`) }; };
  const sheetPart = (sh, name, args) => {
    if (name === 'range') {
      if (!args?.length) fail('Range needs an address, like Range("A1").');
      if (args.length === 2) { const [a, b] = args.map((x) => (x?.[RANGE] ? x : ref(sh, str(x)))); if (a.sh !== sh || b.sh !== sh) fail('These cells are on a different sheet (error 1004). Put the sheet in front of Cells too.'); return rng(sh, Math.min(a.r1, b.r1), Math.min(a.c1, b.c1), Math.max(a.r2, b.r2), Math.max(a.c2, b.c2)); }
      return ref(sh, str(args[0]));
    }
    if (name === 'cells') { if (args?.length !== 2) fail('Cells needs two numbers: the row, then the column.'); const c = val(args[1]); return typeof c === 'string' && /^[a-z]+$/i.test(c) ? ref(sh, c + half(num(args[0]))) : rng(sh, half(num(args[0])), half(num(c))); }
    const whole = (max, line) => { if (!args) return { kind: 'rows', n: max }; const v = val(args[0]); if (typeof v === 'string' && !isFinite(v)) return ref(sh, v.includes(':') ? v : `${v}:${v}`); return line(half(num(v))); };
    if (name === 'rows') return whole(ROWS, (n) => rng(sh, n, 1, n, COLS));
    if (name === 'columns') return whole(COLS, (n) => rng(sh, 1, n, ROWS, n));
    return undefined;
  };
  const ident = (e) => {
    if (prog.subs.get(e.v)?.fn && (e.args || !vars.has(e.v))) return given.get(e);
    if (vars.has(e.v)) { const x = vars.get(e.v); if (e.args && x?.kind === 'arr') return x.d[spot(x, e.args.map(ev))]; if (e.args) fail(`"${e.raw}" is a variable, so it can't be followed by brackets.`); return x; }
    if (e.v in CONST && !e.args) return CONST[e.v];
    const args = e.args?.map(ev);
    if (e.v === 'activesheet') return { kind: 'sheet', sh: book.active };
    if (e.v === 'worksheets' || e.v === 'sheets') return args ? sheetBy(args[0]) : { kind: 'sheets' };
    if (e.v === 'thisworkbook' || e.v === 'activeworkbook') return { kind: 'book' };
    if (e.v === 'worksheetfunction' || e.v === 'application') return { kind: 'wf' };
    if (e.v === 'debug') return { kind: 'debug' };
    if (e.v === 'err') return { kind: 'err' };
    if (e.v === 'selection' || e.v === 'activecell') return picked && picked.sh === book.active ? picked : rng(book.active, 1, 1);
    if ((e.v === 'date' || e.v === 'now') && !args?.length) { const d = new Date(); return day(d.getFullYear(), d.getMonth() + 1, d.getDate()); }
    const part = sheetPart(book.active, e.v, args); if (part !== undefined) return part;
    if (FN[e.v]) { if (!args || args.length < (NEED[e.v] || 1)) fail(`${e.raw} needs ${NEED[e.v] ? 'more values' : 'a value'} in its brackets.`); return FN[e.v](args); }
    if (args) fail(WF[e.v] ? `${e.raw} is an Excel function. Write WorksheetFunction.${e.raw} instead.` : `Sub or Function not defined: "${e.raw}". Check the spelling.`);
    if (prog.subs.has(e.v)) fail(`${e.raw} is a Sub, so it gives nothing back. Use a Function for that.`);
    return null; // Without Option Explicit, VBA treats an unknown name as an empty variable.
  };
  const paint = (o, list) => { for (const [r, c] of list) log.writes.push([r, c, o.sh.name]); };
  const sortRange = (o, args) => {
    const by = Object.fromEntries((args || []).map((a, i) => (a?.kind === 'named' ? [a.name, a.v] : [['key1', 'order1'][i] ?? `x${i}`, a])));
    const key = typeof by.key1 === 'string' ? ref(o.sh, by.key1) : by.key1;
    if (!key?.[RANGE]) fail('Sort needs to know the column, like: Key1:=Range("B1")');
    if (key.sh !== o.sh || key.c1 < o.c1 || key.c1 > o.c2) fail('The sort key must be inside the range you sort (error 1004).');
    const t = trim(o), top = t.r1 + (by.header === 1 ? 1 : 0), way = by.order1 === 2 ? -1 : 1, rows = [];
    for (let r = top; r <= t.r2; r++) rows.push(Array.from({ length: t.c2 - t.c1 + 1 }, (_, c) => ({ ...o.sh.peek(r, t.c1 + c) })));
    const k = key.c1 - t.c1, kind = (v) => (typeof v === 'number' ? 0 : typeof v === 'string' ? 1 : 2);
    rows.sort((x, y) => { const a = x[k].v, b = y[k].v; if (a === null || b === null) return (a === null) - (b === null); return way * (kind(a) - kind(b) || (typeof a === 'string' ? a.localeCompare(b, undefined, { sensitivity: 'base' }) : a - b)); });
    rows.forEach((row, i) => row.forEach((x, c) => { if (x.v !== null || o.sh.peek(top + i, t.c1 + c).v !== null) { Object.assign(o.sh.at(top + i, t.c1 + c), x); log.writes.push([top + i, t.c1 + c, o.sh.name]); } }));
  };
  const member = (e) => {
    const o = ev(e.o), v = e.v, args = e.args?.map(ev);
    const no = () => fail(`"${e.raw}" does not work here (error 438). Check the spelling after the dot.`);
    if (o === null || typeof o !== 'object' || o instanceof VDate) fail(`Object required (error 424). ${e.o.raw ? `"${e.o.raw}" is not a cell or a sheet.` : ''}`);
    if (o.kind === 'book') { if (v === 'worksheets' || v === 'sheets') return args ? sheetBy(args[0]) : { kind: 'sheets' }; return v === 'activesheet' ? { kind: 'sheet', sh: book.active } : no(); }
    if (o.kind === 'sheets') return v === 'count' ? book.sheets.length : v === 'add' ? fail('Adding sheets is not in this game yet.') : no();
    if (o.kind === 'sheet') { if (v === 'name') return o.sh.name; if (v === 'activate' || v === 'select') { book.active = o.sh; return null; } const x = sheetPart(o.sh, v, args); return x === undefined ? no() : x; }
    if (o.kind === 'rows') return v === 'count' ? o.n : no();
    if (o.kind === 'wf') return v === 'worksheetfunction' ? o : WF[v] && args?.length ? WF[v](args) : no();
    if (o.kind === 'debug') { if (v !== 'print') no(); log.says.push('Immediate window: ' + (args || []).map(str).join(' ')); return null; }
    if (o.kind === 'err') { if (v === 'number') return trouble.n; if (v === 'description') return trouble.text; if (v === 'clear') { trouble = { n: 0, text: '' }; return null; } return no(); }
    if (o.kind === 'look') { const c = o.of.sh.peek(o.of.r1, o.of.c1); if (o.part === 'interior' && v === 'color') return c.fill ?? 16777215; if (o.part === 'font' && v === 'bold') return c.bold; if (o.part === 'font' && v === 'color') return c.color ?? 0; return no(); }
    if (!o[RANGE]) return no();
    const { sh } = o, move = (r, c) => rng(sh, o.r1 + r, o.c1 + c, o.r2 + r, o.c2 + c);
    switch (v) {
      case 'value': case 'value2': return isMany(o) ? fromCells(o) : val(o);
      case 'text': saw(sh, o.r1, o.c1); return sh.text(o.r1, o.c1);
      case 'row': return o.r1;
      case 'column': return o.c1;
      case 'count': return (o.r2 - o.r1 + 1) * (o.c2 - o.c1 + 1);
      case 'numberformat': return sh.peek(o.r1, o.c1).fmt ?? 'General';
      case 'address': return o.r1 === o.r2 && o.c1 === o.c2 ? `$${colName(o.c1)}$${o.r1}` : `$${colName(o.c1)}$${o.r1}:$${colName(o.c2)}$${o.r2}`;
      case 'rows': return { kind: 'rows', n: o.r2 - o.r1 + 1 };
      case 'columns': return { kind: 'rows', n: o.c2 - o.c1 + 1 };
      case 'entirerow': return rng(sh, o.r1, 1, o.r2, COLS);
      case 'entirecolumn': return rng(sh, 1, o.c1, ROWS, o.c2);
      case 'interior': case 'font': return { kind: 'look', part: v, of: o };
      case 'offset': return move(num(args?.[0] ?? 0), num(args?.[1] ?? 0));
      case 'resize': return rng(sh, o.r1, o.c1, o.r1 + num(args?.[0] ?? o.r2 - o.r1 + 1) - 1, o.c1 + num(args?.[1] ?? o.c2 - o.c1 + 1) - 1);
      case 'cells': { if (args?.length !== 2) no(); return rng(sh, o.r1 + num(args[0]) - 1, o.c1 + num(args[1]) - 1); }
      case 'end': return jump(o, num(args?.[0] ?? null));
      case 'select': case 'activate': if (sh !== book.active) fail(`You can only select cells on the sheet that is open (error 1004). "${sh.name}" is not open.`); picked = o; saw(sh, o.r1, o.c1); return null;
      case 'autofit': return null;
      case 'sort': sortRange(o, args); return null;
      case 'copy': {
        const to = args?.[0]?.kind === 'named' ? args[0].v : args?.[0]; if (!to?.[RANGE]) fail('In this game, Copy needs a place to paste, like: Range("A1").Copy Range("C1")');
        const t = trim(o), got = [...each(t)].map(([r, c]) => [to.r1 + r - o.r1, to.c1 + c - o.c1, { ...sh.peek(r, c) }]);
        for (const [r, c, x] of got) { Object.assign(to.sh.at(r, c), x); log.writes.push([r, c, to.sh.name]); } return null;
      }
      case 'delete': if (o.c1 !== 1 || o.c2 !== COLS) fail('In this game, Delete works on whole rows, like Rows(5).Delete. To empty cells, use ClearContents.'); sh.deleteRows(o.r1, o.r2); log.writes.push([o.r1, 1, sh.name]); return null;
      case 'clearcontents': case 'clear': { const list = area(o); for (const [r, c] of list) { if (!sh.cells.has(`${r},${c}`)) continue; const x = sh.at(r, c); x.v = null; if (v === 'clear') Object.assign(x, BLANK); } paint(o, list); return null; }
      case 'formula': return fail('Formulas are not in this game yet. Work the answer out in VBA instead.');
      default: return no();
    }
  };
  const jump = (o, way) => {
    const step = { [CONST.xlup]: [-1, 0], [CONST.xldown]: [1, 0], [CONST.xltoleft]: [0, -1], [CONST.xltoright]: [0, 1] }[way];
    if (!step) fail('End needs a direction: xlUp, xlDown, xlToLeft or xlToRight.');
    const [dr, dc] = step, sign = dr + dc, pos = dr ? o.r1 : o.c1, max = dr ? ROWS : COLS;
    const filled = o.sh.used().filter(([r, c]) => (dr ? c === o.c1 : r === o.r1)).map(([r, c]) => (dr ? r : c));
    const full = (p) => filled.includes(p);
    let to;
    if (full(pos) && full(pos + sign)) { to = pos; while (full(to + sign)) to += sign; } else { const ahead = filled.filter((p) => (p - pos) * sign > 0); to = ahead.length ? (sign > 0 ? Math.min(...ahead) : Math.max(...ahead)) : sign > 0 ? max : 1; }
    const out = dr ? rng(o.sh, to, o.c1) : rng(o.sh, o.r1, to); saw(o.sh, out.r1, out.c1); return out;
  };
  const ev = (e) => {
    if (e.k === 'lit') return e.v;
    if (e.k === 'id') return ident(e);
    if (e.k === 'mem') return member(e);
    if (e.k === 'with0') return withs.length ? withs.at(-1) : fail('A line that starts with a dot must be inside a With block.');
    if (e.k === 'named') return { kind: 'named', name: e.name, v: ev(e.a) };
    if (e.k === 'neg') return -num(ev(e.a));
    if (e.k === 'not') { const v = val(ev(e.a)); return typeof v === 'boolean' ? !v : ~num(v); }
    const a = val(ev(e.a)), b = val(ev(e.b));
    switch (e.op) {
      case '&': return str(a) + str(b);
      case '+': { if (typeof a === 'string' && typeof b === 'string') return a + b; const n = num(a) + num(b); return a instanceof VDate || b instanceof VDate ? new VDate(n) : n; }
      case '-': { const n = num(a) - num(b); return a instanceof VDate && !(b instanceof VDate) ? new VDate(n) : n; }
      case '*': return num(a) * num(b);
      case '^': return num(a) ** num(b);
      case '/': { const x = num(a), d = num(b); return d === 0 ? fail('Division by zero (error 11).') : x / d; }
      case '\\': case 'mod': { const x = half(num(a)), d = half(num(b)); return d === 0 ? fail('Division by zero (error 11).') : e.op === 'mod' ? x % d : Math.trunc(x / d); }
      case 'and': case 'or': case 'xor': { const both = typeof a === 'boolean' && typeof b === 'boolean', x = num(a), y = num(b), z = e.op === 'and' ? x & y : e.op === 'or' ? x | y : x ^ y; return both ? z !== 0 : z; }
      default: return compare(e.op, a, b);
    }
  };
  const OBJ = ['range', 'object', 'worksheet'];
  const cast = (v, t) => {
    const whole = { integer: 32767, long: 2147483647, byte: 255 }[t];
    if (whole) { const x = half(num(v)); if (Math.abs(x) > whole + (x < 0 ? 1 : 0) || (t === 'byte' && x < 0)) fail(`Overflow (error 6). ${x} is too big for ${t === 'integer' ? 'an Integer. Use Long instead.' : 'this type.'}`); return x; }
    if (t === 'double' || t === 'single' || t === 'currency') return num(v);
    if (t === 'date') return new VDate(num(v));
    if (t === 'string') return str(v);
    if (t === 'boolean') return bool(v);
    if (OBJ.includes(t)) return v;
    if (t === 'array') return { ...needArr(v, 'This variable'), d: [...v.d] };
    if (v?.kind === 'arr') return { ...v, d: [...v.d] };
    return isMany(v) ? fromCells(v) : val(v);
  };
  const empty = (t) => (t === 'string' ? '' : t === 'boolean' ? false : t === 'date' ? new VDate(0) : t === 'variant' || OBJ.includes(t) ? null : 0);
  const store = (name, v) => { if (fixed.has(name)) fail(`"${name}" is a Const, so it can't change.`); vars.set(name, cast(v, types.get(name))); };
  const assign = (s) => {
    const e = s.to, v = ev(s.v);
    if (e.k === 'id' && e.args && vars.get(e.v)?.kind === 'arr') { const a = vars.get(e.v); a.d[spot(a, e.args.map(ev))] = cast(v, a.t); return; }
    if (e.k === 'id' && !e.args && !(e.v in CONST) && !['range', 'cells', 'selection', 'activecell'].includes(e.v)) {
      if (s.obj) { if (!v || typeof v !== 'object' || v instanceof VDate) fail('Set is only for objects, like a Range or a Worksheet. Remove the word Set.'); vars.set(e.v, v); return; }
      const held = vars.get(e.v);
      if (held?.[RANGE]) { write(held, v); return; }
      if (OBJ.includes(types.get(e.v))) fail('Object variable not set (error 91). Start this line with Set.');
      store(e.v, v); return;
    }
    if (e.k === 'mem') {
      const o = ev(e.o);
      if (o?.kind === 'look') {
        const x = val(v), key = { 'interior.color': 'fill', 'font.color': 'color', 'font.bold': 'bold' }[`${o.part}.${e.v}`];
        if (!key) { if (o.part === 'font' && ['size', 'italic', 'name', 'underline'].includes(e.v)) return; fail(`"${e.raw}" does not work here (error 438). Check the spelling after the dot.`); }
        const list = area(o.of); for (const [r, c] of list) o.of.sh.at(r, c)[key] = key === 'bold' ? bool(x) : num(x) === CONST.xlnone ? null : num(x);
        paint(o.of, list); return;
      }
      if (o?.kind === 'wf' && ['screenupdating', 'displayalerts', 'calculation', 'enableevents', 'statusbar'].includes(e.v)) return;
      if (o?.[RANGE]) {
        if (e.v === 'value' || e.v === 'value2') { write(o, v); return; }
        if (e.v === 'numberformat') { const f = str(v), list = area(o); for (const [r, c] of list) o.sh.at(r, c).fmt = /^general$/i.test(f) ? null : f; paint(o, list); return; }
        if (['columnwidth', 'rowheight', 'horizontalalignment', 'wraptext'].includes(e.v)) return;
        if (e.v === 'formula') fail('Formulas are not in this game yet. Work the answer out in VBA instead.');
      }
      fail(`You can't put a value into "${e.raw}" (error 438).`);
    }
    const o = ev(e);
    if (!o?.[RANGE]) fail('The left side of = must be a variable or a cell.');
    write(o, v);
  };
  const write = (o, v) => {
    if (isMany(v)) v = fromCells(v);
    if (v?.kind === 'arr') {
      const two = v.dims.length === 2, [a, b] = two ? v.dims : [[1, 1], v.dims[0]], w = b[1] - b[0] + 1;
      for (const [r, c] of each(o)) { const y = two ? r - o.r1 : 0, x = c - o.c1; if (y <= a[1] - a[0] && x < w) write(rng(o.sh, r, c), v.d[y * w + x]); }
      return;
    }
    v = val(v);
    // Typing 5 or "5" into a real cell gives the number 5.
    const x = v instanceof VDate ? v.n : typeof v === 'string' && v.trim() !== '' && isFinite(v) ? +v : v === '' ? null : v;
    for (const [r, c] of each(o)) { const t = o.sh.at(r, c); t.v = x; if (v instanceof VDate && !isDateFmt(t.fmt)) t.fmt = 'dd/mm/yyyy'; log.writes.push([r, c, o.sh.name]); }
  };
  const at = (n) => { line = n; log.reads = []; log.writes = []; return n; };
  const note = (e) => { trouble = { n: +(e.message.match(/error (\d+)/)?.[1] ?? 1004), text: e.message }; };
  const caught = (e) => e instanceof VbaError && !e.game;
  // VBA works out every part of a line, so your own functions can run (and be shown) first.
  function* prep(e) {
    if (!e || typeof e !== 'object') return;
    if (Array.isArray(e)) { for (const x of e) yield* prep(x); return; }
    for (const k of ['o', 'a', 'b', 'args']) if (e[k]) yield* prep(e[k]);
    if (e.k === 'id' && prog.subs.get(e.v)?.fn && (e.args || !vars.has(e.v))) { const n = line, v = yield* proc(prog.subs.get(e.v), e.args || []); yield at(n); given.set(e, v); }
  }
  const work = function* (e) { yield* prep(e); return ev(e); };
  function* body(list, from = 0) {
    for (let i = from; i < list.length; i++) {
      const deep = withs.length, loops = log.loops.length;
      let out = null;
      try { out = yield* exec(list[i]); } catch (e) { if (!caught(e) || onErr !== true) throw e; note(e); withs.length = deep; log.loops.length = loops; }
      if (out) return out;
    }
    return null;
  }
  function* proc(x, nodes) {
    if (nodes.length !== x.params.length) fail(`${x.raw} needs ${x.params.length} ${x.params.length === 1 ? 'input' : 'inputs'}, but it got ${nodes.length}.`);
    const values = nodes.map(ev), mine = vars, kept = [vars, types, fixed, given, onErr], deep = withs.length, loops = log.loops.length;
    if (++depth > 20) fail('These macros keep calling each other (error 28).');
    vars = new Map(); types = new Map(); fixed = new Set(); given = new Map(); onErr = null; log.vars = vars;
    let result = null; const back = [];
    try {
      if (x.fn) { types.set(x.name, x.ret); vars.set(x.name, empty(x.ret)); }
      x.params.forEach((q, i) => { types.set(q.v, q.t); vars.set(q.v, cast(values[i], q.t)); });
      yield at(x.start);
      for (let from = 0; ;) {
        try {
          const out = yield* body(x.body, from);
          if (out && out !== 'sub') fail(`Exit ${out === 'for' ? 'For' : 'Do'} only works inside a loop.`);
          break;
        } catch (e) {
          if (!caught(e) || typeof onErr !== 'string') throw e;
          note(e); withs.length = deep; log.loops.length = loops; from = x.body.findIndex((y) => y.k === 'label' && y.v === onErr); onErr = null;
        }
      }
      yield at(x.end);
      if (x.fn) result = vars.get(x.name);
      // Without ByVal, a Sub can change the caller's own variable.
      x.params.forEach((q, i) => { const a = nodes[i]; if (!q.byVal && a.k === 'id' && !a.args && mine.has(a.v)) back.push([a.v, vars.get(q.v)]); });
    } finally {
      depth--; if (depth) { [vars, types, fixed, given, onErr] = kept; log.vars = vars; }
    }
    if (depth) for (const [k, v] of back) if (!fixed.has(k)) vars.set(k, cast(v, types.get(k)));
    return result;
  }
  function* exec(s) {
    yield at(s.n);
    if (s.k === 'label') return null;
    if (s.k === 'onerr') { onErr = s.mode; trouble = { n: 0, text: '' }; return null; }
    if (s.k === 'dim') { for (const [n, t, dims] of s.vars) if (!types.has(n)) { if (dims) { types.set(n, 'array'); vars.set(n, dims.length ? makeArr(dims.map(([a, b]) => [a ? num(ev(a)) : 0, num(ev(b))]), t) : { kind: 'arr', dims: [], t, d: [] }); } else { types.set(n, t); vars.set(n, empty(t)); } } }
    else if (s.k === 'const') { types.set(s.v, s.t); vars.set(s.v, cast(yield* work(s.a), s.t)); fixed.add(s.v); }
    else if (s.k === 'set') { yield* prep(s.v); yield* prep(s.to); assign(s); }
    else if (s.k === 'call') {
      if (s.e.k === 'id' && prog.subs.has(s.e.v)) { yield* prep(s.e.args); yield* proc(prog.subs.get(s.e.v), s.e.args || []); return null; }
      if (s.e.k === 'id' && !s.e.args && !vars.has(s.e.v) && !(s.e.v in FN)) fail(`Sub or Function not defined: "${s.e.raw}". Check the spelling.`);
      yield* work(s.e);
    } else if (s.k === 'exit') return s.what;
    else if (s.k === 'with') {
      const o = yield* work(s.o); if (!o || typeof o !== 'object' || o instanceof VDate) fail('With needs an object, like a sheet or a range.');
      withs.push(o); const out = yield* body(s.body); withs.pop(); return out;
    } else if (s.k === 'select') {
      const v = val(yield* work(s.e));
      for (const c of s.cases) {
        yield at(c.n); yield* prep((c.tests || []).flatMap((t) => [t.a, t.b]));
        if (!c.tests || c.tests.some((t) => { const a = val(ev(t.a)); return t.b ? compare('>=', v, a) && compare('<=', v, val(ev(t.b))) : compare(t.op, v, a); })) return yield* body(c.body);
      }
    } else if (s.k === 'if') {
      for (const a of s.arms) { if (a.n !== line) yield at(a.n); let yes; try { yes = bool(yield* work(a.c)); } catch (e) { if (!caught(e) || onErr !== true) throw e; note(e); yes = true; /* Resume Next really does go into the If */ } if (yes) return yield* body(a.body); }
      if (s.other) return yield* body(s.other);
    } else if (s.k === 'for') {
      store(s.v, yield* work(s.a));
      const to = num(yield* work(s.b)), by = s.by ? num(yield* work(s.by)) : 1;
      log.loops.push('for');
      while (by >= 0 ? num(vars.get(s.v)) <= to : num(vars.get(s.v)) >= to) {
        const out = yield* body(s.body); if (out === 'for') break; if (out) { log.loops.pop(); return out; }
        yield at(s.end); store(s.v, num(vars.get(s.v)) + by);
      }
      log.loops.pop();
    } else if (s.k === 'each') {
      const o = yield* work(s.o);
      if (o?.kind === 'arr') { for (const v of o.d) { vars.set(s.v, v); const out = yield* body(s.body); if (out === 'for') break; if (out) return out; yield at(s.end); } return null; }
      for (const [r, c] of each(o)) { vars.set(s.v, rng(o.sh, r, c)); saw(o.sh, r, c); const out = yield* body(s.body); if (out === 'for') break; if (out) return out; yield at(s.end); }
    } else if (s.k === 'do') {
      log.loops.push('do');
      while (!s.pre || bool(yield* work(s.pre))) {
        const out = yield* body(s.body); if (out === 'do') break; if (out) { log.loops.pop(); return out; }
        yield at(s.end); if (s.post && !bool(yield* work(s.post))) break; if (s.pre) at(s.n);
      }
      log.loops.pop();
    }
    return null;
  }
  yield* proc(prog, []);
}
// Said when a macro runs for far too long.
export const tooLong = (line, log) => new VbaError(line, log.loops?.at(-1) === 'for' ? 'This loop is running far too many times. Check the number after "To", or how you find lastRow.' : 'This loop never ends. In real Excel you would press Esc to stop it.', true);

// Runs to the end at once. Returns the workbook, or the error that stopped it.
export function runAll(src, grid, answers = [], limit = 5000) {
  const book = new Book(grid), log = { answers: [...answers] }, sheet = book.sheets[0];
  let steps = 0;
  try {
    for (const line of run(parse(src), book, log)) if (++steps > limit) throw tooLong(line, log);
    return { book, sheet, log, steps };
  } catch (error) { if (!(error instanceof VbaError)) throw error; return { book, sheet, log, steps, error }; }
}
export function show(v) {
  if (v === null || v === undefined) return '';
  if (typeof v === 'boolean') return v ? 'TRUE' : 'FALSE';
  if (typeof v === 'number') return String(+v.toPrecision(10));
  if (v instanceof VDate) return format(v);
  if (typeof v === 'object') return v[RANGE] ? `${v.sh.name}!${v.r2 === ROWS ? `${colName(v.c1)}:${colName(v.c2)}` : addr(v.r1, v.c1) + (v.r1 === v.r2 && v.c1 === v.c2 ? '' : `:${addr(v.r2, v.c2)}`)}` : v.kind === 'sheet' ? `sheet ${v.sh.name}` : v.kind === 'arr' ? (v.dims.length > 1 ? `list of ${v.dims.map(([a, b]) => b - a + 1).join(' x ')}` : `{${v.d.slice(0, 4).map(show).join(', ')}${v.d.length > 4 ? ', ...' : ''}}`) : 'object';
  return v;
}
