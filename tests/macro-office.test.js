import test from 'node:test';
import assert from 'node:assert/strict';
import { runAll, diff, day, format } from '../games/macro-office/vba.js';
import { LEVELS, PLAY, TOOLS, CHAPTERS, source, answers } from '../games/macro-office/levels.js';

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
  const at = (g) => runAll(source(lv), g).book;
  if (lv.write) {
    // The unfinished start must run without errors but not pass.
    const r = runAll(lv.start, lv.grid); assert.equal(r.error, undefined); assert.ok(diff(r.book, at(lv.grid)));
    return;
  }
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
    const passes = [lv.grid, lv.other].filter(Boolean).every((g) => { const r = runAll(src, g); return !r.error && !diff(r.book, at(g)); });
    assert.ok(!passes, `${c} also works for ${a}`);
  }));
}));
test('free play sample runs', () => assert.equal(runAll(PLAY.code, PLAY.grid).sheet.peek(7, 2).v, 8));

const two = { Data: [['Name', 'N'], ['a', 1], ['b', 2]], Report: [['x']] };
const book = (body, grid = two) => { const r = go(body, grid); assert.equal(r.error?.message, undefined, body); return r.book.sheets; };
test('sheets: Set, names, active sheet and mixed-sheet mistakes', () => {
  assert.equal(book('Dim w As Worksheet\nSet w = Worksheets("report")\nw.Range("A2").Value = Sheets(1).Cells(3, 2).Value & w.Name')[1].peek(2, 1).v, '2Report');
  assert.equal(book('Worksheets("Report").Activate\nRange("B1") = 5')[1].peek(1, 2).v, 5);
  assert.equal(book('With ThisWorkbook.Worksheets("Report")\n.Range(.Cells(1, 2), .Cells(2, 2)).Value = 7\nEnd With')[1].peek(2, 2).v, 7);
  assert.match(err('Worksheets("Dta").Range("A1") = 1', two).message, /error 9.*"Dta"/);
  assert.match(err('Dim w As Worksheet\nw = Worksheets("Data")', two).message, /error 91/);
  assert.match(err('Worksheets("Report").Range(Cells(1, 1), Cells(2, 2)).Value = 1', two).message, /different sheet/);
  assert.match(err('.Range("A1") = 1').message, /With/);
});
test('dates and number formats', () => {
  const g = [['', day(2026, 3, 9)]];
  assert.equal(a1('Range("A1") = Month(Range("B1").Value) & "/" & Year(Range("B1").Value)', g), '3/2026');
  assert.equal(a1('Range("A1") = Format(Range("B1").Value, "ddd d mmmm yy")', g), 'Mon 9 March 26');
  assert.equal(a1('Dim d As Date\nd = DateSerial(2026, 13, 1)\nRange("A1") = "" & (d - 1)'), '31/12/2026');
  assert.equal(a1('Range("A1") = Range("B1").Value - DateSerial(2026, 3, 1)', g), 8);
  assert.deepEqual([[1234.5, '#,##0.00'], [0.256, '0%'], [-0.5, '0.0%'], [7, '000'], [1234567, '#,##0'], [2.675, '0.00'], [5, '"RM" 0.00'], [-0.001, '0.00']].map(([v, f]) => format(v, f)), ['1,234.50', '26%', '-50.0%', '007', '1,234,567', '2.68', 'RM 5.00', '0.00']);
});
test('sheet tools: SumIf, CountIf, VLookup, Sort, Delete, Copy, clear', () => {
  const g = [['', 'n', 10], ['', 'S', 5], ['', 'N', 1], ['', 'x', '']];
  assert.equal(a1('Range("A1") = WorksheetFunction.SumIf(Range("B:B"), "N", Range("C:C"))', g), 11);
  assert.equal(a1('Range("A1") = WorksheetFunction.CountIf(Range("C1:C4"), ">4")', g), 2);
  assert.equal(a1('Range("A1") = WorksheetFunction.VLookup("s", Range("B1:C4"), 2, False)', g), 5);
  assert.match(err('x = WorksheetFunction.VLookup("zz", Range("B1:C4"), 2, False)', g).message, /could not find/);
  const col = (b, c = 2) => { const s = go(b, g).sheet; return [1, 2, 3, 4].map((r) => s.peek(r, c).v); };
  assert.deepEqual(col('Range("B1:C4").Sort Key1:=Range("C1"), Order1:=xlDescending, Header:=xlNo'), ['n', 'S', 'N', 'x']);
  assert.deepEqual(col('Range("B1:C4").Sort Key1:=Range("C1"), Order1:=xlAscending, Header:=xlYes', 3), [10, 1, 5, null]);
  assert.deepEqual(col('Rows(2).Delete'), ['n', 'N', 'x', null]);
  assert.deepEqual(col('Range("B1:B2").Copy Range("B3")'), ['n', 'S', 'n', 'S']);
  assert.deepEqual(col('Range("B2:B100").ClearContents'), ['n', null, null, null]);
});
test('several Subs keep their own variables, and Exit Sub returns to the caller', () => {
  const r = runAll('Sub Main()\nx = 1\nCall Other\nRange("A1") = x\nEnd Sub\nSub Other()\nx = 9\nRange("A2") = x\nExit Sub\nRange("A2") = 0\nEnd Sub');
  assert.deepEqual([r.sheet.peek(1, 1).v, r.sheet.peek(2, 1).v], [1, 9]);
  assert.match(runAll('Sub A()\nA\nEnd Sub').error.message, /calling each other/);
});
test('Option Explicit, Const and Select Case', () => {
  const e = runAll('Option Explicit\nSub A()\nDim total As Long\nRange("A1") = 1\ntotal = totl + 1\nEnd Sub');
  assert.match(e.error.message, /"totl"/); assert.equal(e.error.line, 4); assert.equal(e.sheet.peek(1, 1).v, null, 'nothing ran');
  assert.match(err('Const R As Double = 2\nR = 3').message, /Const/);
  const f = (x) => a1(`Select Case ${x}\nCase 1, 2\nr = "low"\nCase 3 To 5\nr = "mid"\nCase Is > 100\nr = "huge"\nCase Else\nr = "high"\nEnd Select\nRange("A1") = r`);
  assert.deepEqual([f(2), f(4), f(500), f(50)], ['low', 'mid', 'huge', 'high']);
  assert.match(err('Exit For').message, /inside a loop/);
  assert.match(err('On Error Resume Next').message, /not in this game/);
});
test('every toolbox macro runs, and the monthly report is right twice in a row', () => {
  for (const t of TOOLS) assert.equal(runAll(t.code, PLAY.grid).error, undefined, t.name);
  const twice = TOOLS[0].code.replace('Sub MonthlyReport', 'Sub Main()\nWorksheets("Report").Range("B1").Value = DateSerial(2026, 3, 15)\nMonthlyReport\nMonthlyReport\nEnd Sub\n\nSub MonthlyReport');
  const r = runAll(twice, PLAY.grid), rep = r.book.sheets[2];
  assert.equal(r.error, undefined);
  assert.deepEqual([1, 3, 4, 5, 6, 7, 8].map((i) => `${rep.text(i, 1)} ${rep.text(i, 2)}`.trim()), ['Month Mar 2026', 'Team Total', 'South 200.00', 'North 150.00', 'East 90.00', 'Total 440.00', '']);
});
test('chapters start at the right lessons', () => assert.deepEqual(CHAPTERS.map((c) => LEVELS[c.from].title), ['Say hello', 'Two sheets', 'Clean the names', 'Bonus list']));
