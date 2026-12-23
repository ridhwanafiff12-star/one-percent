import test from 'node:test';
import assert from 'node:assert/strict';
import { runAll, diff, Sheet } from '../games/macro-office/vba.js';
import { LEVELS, PLAY, source, answers } from '../games/macro-office/levels.js';

const go = (body, grid) => runAll(`Sub T()\n${body}\nEnd Sub`, grid);
const a1 = (body, grid) => { const r = go(body, grid); assert.equal(r.error?.message, undefined); return r.sheet.peek(1, 1).v; };
const err = (body, grid) => go(body, grid).error;

test('expressions follow VBA rules', () => {
  for (const [e, v] of [['2 + 3 * 4', 14], ['-2 ^ 2', -4], ['7 \\ 2', 3], ['7 Mod 4', 3], ['"a" & 1 + 2', 'a3'], ['"5" + 3', 8], ['Round(2.5)', 2], ['Round(2.345, 1)', 2.3], ['Not (1 = 1)', false], ['1 < 2 And 3 < 2', false], ['UCase(Left("hello", 2))', 'HE'], ['Mid("hello", 2, 3)', 'ell'], ['True + 1', null], ['"say ""hi"""', 'say "hi"'], ['10 / 4', 2.5], ['InStr("abc", "c")', 3], ['2 * -3', -6]])
    assert.equal(a1(`Range("A1").Value = ${e}`), v === null ? 0 : v, e);
});
test('names ignore case, unknown names are empty, and cells are the default value', () => {
  assert.equal(a1('X = 4\nrange("a1") = x + Nothing_here'), 4);
  assert.equal(a1('Range("A1").Value = Hello'), null);
  assert.equal(a1('Cells(1, 1) = Cells(1, 2) + 1', [['', 6]]), 7);
  assert.equal(a1('Cells(1, "A").Value = 3'), 3);
});
test('loops, including Step, Exit, Do and For Each', () => {
  assert.equal(a1('For i = 10 To 1 Step -3\nt = t & i & " "\nNext\nRange("A1") = t'), '10 7 4 1 ');
  assert.equal(a1('For i = 1 To 9\nIf i = 4 Then Exit For\nNext i\nRange("A1") = i'), 4);
  assert.equal(a1('For i = 1 To 3\nNext i\nRange("A1") = i'), 4);
  assert.equal(a1('Do While n < 5\nn = n + 2\nLoop\nRange("A1") = n'), 6);
  assert.equal(a1('Do\nn = n + 1\nLoop Until n = 3\nRange("A1") = n'), 3);
  assert.equal(a1('Dim c As Range\nFor Each c In Range("B1:B3")\nt = t + c.Value\nNext c\nRange("A1") = t', [['', 1], ['', 2], ['', 3]]), 6);
  assert.match(err('Do\nLoop').message, /never ends/);
});
test('If chains and one-line If', () => {
  const f = (x) => a1(`x = ${x}\nIf x > 9 Then\nr = "big"\nElseIf x > 4 Then\nr = "mid"\nElse\nr = "small"\nEnd If\nRange("A1") = r`);
  assert.deepEqual([f(10), f(5), f(1)], ['big', 'mid', 'small']);
  assert.equal(a1('If 1 > 2 Then Range("A1") = "a" Else Range("A1") = "b"'), 'b');
});
test('End finds the last row, and formats are stored', () => {
  assert.equal(a1('Range("A1") = Cells(Rows.Count, 2).End(xlUp).Row', [['', 1], ['', 2], ['', ''], ['', 9]]), 4);
  assert.equal(a1('Range("A1") = Range("B1").End(xlDown).Row', [['', 1], ['', 2], ['', ''], ['', 9]]), 2);
  const c = go('Range("A1").Interior.Color = RGB(255, 0, 0)\nRange("A1").Font.Bold = True\nSet r = Range("A1")\nr.Offset(1, 0).Value = "x"').sheet;
  assert.deepEqual([c.peek(1, 1).fill, c.peek(1, 1).bold, c.peek(2, 1).v], [255, true, 'x']);
});
test('types round and overflow like VBA', () => {
  assert.equal(a1('Dim n As Integer\nn = 3.7\nRange("A1") = n'), 4);
  assert.match(err('Dim n As Integer\nn = 40000').message, /Overflow/);
  assert.match(err('Dim r As Range\nr = Range("A1")').message, /Set/);
});
test('errors name the right line and problem', () => {
  for (const [b, line, m] of [['x = 1\ny = "a" * 2', 2, /mismatch/i], ['x = 1 / 0', 1, /zero/], ['Rang("A1").Value = 1', 1, /not defined.*Rang/], ['Range("A1").Valu = 1', 1, /Valu/], ['Cells(0, 1) = 1', 1, /1004/], ['For i = 1 To 3\nx = 1', 1, /Next/], ['If x = 1\nEnd If', 1, /Then/], ['Range("A1).Value = 2', 1, /quote/], ['Range("A1".Value = 2', 1, /bracket/], ['Next i', 1, /no matching/], ['x = ', 1, /too early/], ['For i = 1 To 2\nNext j', 2, /"j"/], ['Range("A1") = ___', 1, /understand/]]) {
    const e = err(b); assert.ok(e, b); assert.match(e.message, m, b); assert.equal(e.line, line, b);
  }
});
LEVELS.forEach((lv, i) => test(`level ${i + 1}: the answer runs on both sheets, and wrong starts do not pass`, () => {
  const want = runAll(source(lv), lv.grid);
  assert.equal(want.error, undefined);
  if (lv.other) assert.equal(runAll(source(lv), lv.other).error, undefined);
  if (lv.ask) {
    assert.ok(lv.ask.includes(lv.answer));
    const cells = [...want.sheet.cells].filter(([, c]) => c.v !== null).map(([k]) => { const [r, c] = k.split(','); return 'ABC'[c - 1] + r; }).join(', ');
    assert.ok(cells === lv.answer || String(want.sheet.peek(1, 1).v) === lv.answer);
    return;
  }
  const right = answers(lv), all = [...right, ...lv.chips];
  // Swapping any one gap for any other chip must fail on at least one sheet.
  right.forEach((a, k) => all.forEach((c) => {
    if (c === a) return;
    const src = source(lv, right.map((x, j) => (j === k ? c : x)));
    const passes = [lv.grid, lv.other].filter(Boolean).every((g) => { const r = runAll(src, g); return !r.error && !diff(r.sheet, runAll(source(lv), g).sheet); });
    assert.ok(!passes, `${c} also works for ${a}`);
  }));
}));
test('free play sample runs', () => assert.equal(runAll(PLAY.code, PLAY.grid).sheet.peek(7, 2).v, 8));
