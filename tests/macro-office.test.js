import test from 'node:test';
import assert from 'node:assert/strict';
import { runAll, diff, day, format } from '../games/macro-office/vba.js';
import { LEVELS, PLAY, TOOLS, CHAPTERS, source, answers } from '../games/macro-office/levels.js';
import { NOTES, WORDS, ERRORS } from '../games/macro-office/notes.js';

const go = (body, grid) => runAll(`Sub Test()\n${body}\nEnd Sub`, grid);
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
  const want = runAll(source(lv), lv.grid, lv.answers);
  assert.equal(want.error, undefined);
  if (lv.other) assert.equal(runAll(source(lv), lv.other, lv.otherAnswers).error, undefined);
  const typed = (g) => (g === lv.other ? lv.otherAnswers : lv.answers), at = (g) => runAll(source(lv), g, typed(g)).book;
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
    const passes = [lv.grid, lv.other].filter(Boolean).every((g) => { const r = runAll(src, g, typed(g)); return !r.error && !diff(r.book, at(g)); });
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
});
test('every toolbox macro runs, and the monthly report is right twice in a row', () => {
  for (const t of TOOLS) assert.equal(runAll(t.code, PLAY.grid).error, undefined, t.name);
  const twice = TOOLS[0].code.replace('Sub MonthlyReport', 'Sub Main()\nWorksheets("Report").Range("B1").Value = DateSerial(2026, 3, 15)\nMonthlyReport\nMonthlyReport\nEnd Sub\n\nSub MonthlyReport');
  const r = runAll(twice, PLAY.grid), rep = r.book.sheets[2];
  assert.equal(r.error, undefined);
  assert.deepEqual([1, 3, 4, 5, 6, 7, 8].map((i) => `${rep.text(i, 1)} ${rep.text(i, 2)}`.trim()), ['Month Mar 2026', 'Team Total', 'South 200.00', 'North 150.00', 'East 90.00', 'Total 440.00', '']);
});
test('chapters start at the right lessons', () => assert.deepEqual(CHAPTERS.map((c) => LEVELS[c.from].title), ['Say hello', 'Two sheets', 'Clean the names', 'Bonus list', 'Both must be true', 'Be a detective', 'Cut the text', 'Write a function']));

test('Functions and Subs with inputs, ByRef and ByVal', () => {
  const f = (src, r = 1, c = 1) => { const x = runAll(src); assert.equal(x.error?.message, undefined); return x.sheet.peek(r, c).v; };
  assert.equal(f('Sub M()\nRange("A1") = Tax(100) + Tax(10) * 2\nEnd Sub\nFunction Tax(p As Double) As Double\nTax = p * 1.5\nEnd Function'), 180);
  assert.equal(f('Function Fib(n As Long) As Long\nIf n < 2 Then\nFib = n\nElse\nFib = Fib(n - 1) + Fib(n - 2)\nEnd If\nEnd Function\nSub M()\nRange("A1") = Fib(8)\nEnd Sub'), 21);
  assert.equal(f('Sub M()\nx = 1\nGrow x, 5\nRange("A1") = x\nEnd Sub\nSub Grow(n, by)\nn = n + by\nEnd Sub'), 6);
  assert.equal(f('Sub M()\nx = 1\nCall Grow(x)\nRange("A1") = x\nEnd Sub\nSub Grow(ByVal n)\nn = n + 5\nEnd Sub'), 1);
  assert.match(runAll('Sub M()\nGrow\nEnd Sub\nSub Grow(n)\nEnd Sub').error.message, /needs 1 input/);
  assert.match(runAll('Function A()\nEnd Function').error.message, /cannot start/);
});
test('error handling: Resume Next, labels, and errors from called Subs', () => {
  assert.equal(a1('On Error Resume Next\nx = 5\nx = 1 / 0\nRange("A1") = x & "," & Err.Number\nOn Error GoTo 0'), '5,11');
  assert.equal(a1('On Error GoTo Oops\nRange("B1") = 1\nx = "a" * 2\nRange("B1") = 2\nExit Sub\nOops:\nRange("A1") = Err.Number & Range("B1").Value'), 131);
  assert.match(err('On Error GoTo Oops\nx = 1 / 0\nOops:\nx = 1 / 0').message, /zero/);
  assert.match(err('On Error GoTo Nowhere').message, /Label not defined/);
  assert.equal(runAll('Sub M()\nOn Error GoTo E\nBad\nExit Sub\nE:\nRange("A1") = "saved"\nEnd Sub\nSub Bad()\nx = 1 / 0\nEnd Sub').sheet.peek(1, 1).v, 'saved');
  assert.match(err('On Error Resume Next\nDo\nLoop').message, /never ends/);
});
test('lists: Split, Dim with sizes, whole ranges, UBound', () => {
  assert.equal(a1('p = Split("a-b-c", "-")\nRange("A1") = p(1) & UBound(p) & Join(p, "+")'), 'b2a+b+c');
  assert.equal(a1('Dim n(1 To 3) As Long\nn(2) = 4.6\nRange("A1") = n(1) + n(2)'), 5);
  assert.match(err('Dim n(1 To 3) As Long\nn(4) = 1').message, /error 9.*1 to 3/);
  const s = go('v = Range("A1:B2").Value\nFor i = 1 To UBound(v)\nv(i, 2) = v(i, 2) * 10\nNext\nRange("A1:B2").Value = v', [['x', 1], ['y', 2]]).sheet;
  assert.deepEqual([s.peek(1, 1).v, s.peek(1, 2).v, s.peek(2, 2).v], ['x', 10, 20]);
});
test('InputBox answers, unknown types, and a clear message for huge loops', () => {
  assert.equal(runAll('Sub A()\nRange("A1") = InputBox("Month?")\nEnd Sub', [], ['3']).sheet.peek(1, 1).v, 3);
  assert.match(err('Dim x As Text').message, /not a type/);
  assert.match(err('For i = 2 To Cells(Rows.Count, 1).End(xlDown).Row\nNext').message, /too many times/);
});

const example = (c) => runAll(/^(Option|Sub|Function)/.test(c) ? c : `Sub Try()\n${c}\nEnd Sub`, PLAY.grid);
test('there is one note for every lesson, and its code runs', () => {
  assert.equal(NOTES.length, LEVELS.length);
  NOTES.forEach(([code, use], i) => { assert.equal(example(code).error?.message, undefined, `note ${i + 1}`); assert.match(use, /[.!]$/); });
});
test('every example in the word guide runs', () => {
  for (const g of WORDS) for (const [w, what, when, code] of g.words) { assert.ok(what && when, w); assert.equal(example(code).error?.message, undefined, w); }
  assert.ok(ERRORS.every((e) => e.length === 2));
});
test('the year totals macro is right', () => {
  const rep = runAll(TOOLS.find((t) => t.name.startsWith('Totals')).code, PLAY.grid).book.sheets[2];
  assert.deepEqual([2, 3, 4, 5, 13].map((r) => `${rep.text(r, 1)} ${rep.text(r, 2)}`), ['January 0.00', 'February 120.00', 'March 440.00', 'April 60.00', 'December 0.00']);
});
