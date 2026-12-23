// [[...]] marks a gap and holds its answer. "bug" fills gaps with a wrong start value.
// "other" is a second sheet: the macro must work there too, so typed-in answers don't pass.
const sub = (name, ...lines) => [[`Sub ${name}()`, 'Sub starts a macro and gives it a name.'], ...lines, ['End Sub', 'End Sub is where the macro stops.']];
const NEXT = ['Next i', 'Go back to the For line with the next number.'];
const ENDIF = ['  End If', 'The If ends here.'];
const shop = [['Item', 'Price', 'Qty', 'Total'], ['Coffee', 5, 3], ['Tea', 3, 4], ['Cake', 8, 2], ['Juice', 6, 5]];

export const LEVELS = [
  { title: 'Say hello', say: 'My first day! Make the macro write Hello in cell B2.', grid: [[], [], [], []],
    code: sub('SayHello', ['  [[Range]]("B2").Value = [["Hello"]]', 'Put the text Hello into cell B2. Text always needs quote marks.']), chips: ['Hello', 'Cell'],
    learn: 'Range("B2").Value means "what is inside cell B2". Text needs quote marks. Without them, VBA thinks Hello is a variable.' },
  { title: 'Row first', say: 'Read the code. Which cell will get the star?', grid: [[], [], [], []], ask: ['B3', 'C2', 'A3'], answer: 'B3',
    code: sub('PutStar', ['  Cells(3, 2).Value = "STAR"', 'Cells(row, column): row 3, column 2.']),
    learn: 'Cells takes the row first, then the column. Column 2 is B, so Cells(3, 2) is B3.' },
  { title: 'Do the maths', say: 'Total is price times quantity. Put it in C2.', grid: [['Price', 'Qty', 'Total'], [5, 4]], other: [['Price', 'Qty', 'Total'], [7, 3]], rows: 4,
    code: sub('GetTotal', ['  Range([["C2"]]).Value = Range("A2").Value [[*]] Range("B2").Value', 'Take A2, multiply it by B2, and put the answer in C2.']), chips: ['"A2"', '+', 'x'],
    learn: 'The right side is worked out first, then the answer goes into the left side. In VBA, * means multiply.' },
  { title: 'A labelled box', say: 'A variable is a box with a name. Use it to double the price.', grid: [['Price', 6], ['Double', '']], other: [['Price', 9], ['Double', '']], rows: 4,
    code: sub('DoublePrice', ['  Dim price As Double', 'Make a box called price. Double means it can hold decimals.'], ['  price = Range([["B1"]]).Value', 'Copy the number from B1 into the box.'], ['  Range("B2").Value = [[price]] * 2', 'Take the number in the box, times 2, and write it in B2.']), chips: ['"price"', '"B2"'],
    learn: 'Dim makes a variable. Use its name without quote marks: price is the box, but "price" is only a word.' },
  { title: 'Read the box', say: 'What number will end up in A1?', grid: [[], [], []], ask: ['5', '7', '2'], answer: '7',
    code: sub('ChangeBox', ['  Dim x As Long', 'Make a box called x. Long holds whole numbers.'], ['  x = 5', 'Put 5 in the box.'], ['  x = x + 2', 'Take what is in the box, add 2, and put it back.'], ['  Range("A1").Value = x', 'Write what is in the box into A1.']),
    learn: 'x = x + 2 is not a maths equation. It means "the new x is the old x plus 2".' },
  { title: 'Count for me', say: 'Writing 1 to 5 by hand is boring. Let a loop do it.', grid: [[], [], [], [], []],
    code: sub('CountToFive', ['  Dim i As Long', 'A box to count with.'], ['  For i = 1 To [[5]]', 'Repeat the lines below. i is 1, then 2, up to 5.'], ['    Cells([[i]], 1).Value = i', 'Row i, column 1. The row changes every time.'], ['  Next i', 'Go back to the For line with the next number.']), chips: ['1', '4', '"i"'],
    learn: 'A For loop repeats the lines between For and Next. Because i changes, Cells(i, 1) moves down one row each time.' },
  { title: 'Follow the loop', say: 'Which cells will get an X?', grid: [[], [], [], []], ask: ['A1, B2, C3', 'A1, A2, A3', 'A1, B1, C1'], answer: 'A1, B2, C3',
    code: sub('MakeXs', ['  Dim i As Long', 'A box to count with.'], ['  For i = 1 To 3', 'Repeat with i as 1, 2, then 3.'], ['    Cells(i, i).Value = "X"', 'Both the row and the column are i.'], ['  Next i', 'Go back with the next number.']),
    learn: 'To read a loop, try each number yourself: Cells(1, 1), Cells(2, 2), Cells(3, 3). That goes down and right.' },
  { title: 'Every row', say: 'Now fill in the total for every item. Mind the heading in row 1!', grid: shop, other: [shop[0], ['Rice', 2, 9], ['Eggs', 4, 1], ['Milk', 7, 2], ['Bread', 3, 3]],
    code: sub('AllTotals', ['  Dim i As Long', 'A box to count with.'], ['  For i = [[2]] To 5', 'Start at row 2, because row 1 is the heading.'], ['    Cells(i, [[4]]).Value = Cells(i, 2).Value * Cells(i, 3).Value', 'Total (column 4) is price (column 2) times quantity (column 3).'], ['  Next i', 'Go to the next row.']), chips: ['1', 'i'],
    learn: 'This is the most useful pattern in VBA: loop over the rows, read some columns, write another column.' },
  { title: 'Time to order', say: 'Write Order next to anything with less than 10 in stock.', grid: [['Item', 'Stock', 'Note'], ['Pens', 4], ['Paper', 25], ['Clips', 9], ['Tape', 10]], other: [['Item', 'Stock', 'Note'], ['Pens', 40], ['Paper', 2], ['Clips', 10], ['Tape', 0]],
    code: sub('CheckStock', ['  Dim i As Long', 'A box to count with.'], ['  For i = 2 To 5', 'Go through rows 2 to 5.'], ['    If Cells(i, 2).Value [[<]] [[10]] Then', 'Is the stock in this row less than 10?'], ['      Cells(i, 3).Value = "Order"', 'Only happens when the answer is yes.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next row.']), chips: ['>', '=', '9'],
    learn: 'If checks a question. The lines inside run only when the answer is True. "Less than 10" does not include 10.' },
  { title: 'Fix the bug', say: 'Oh no! 50 is a pass, but Ben failed. Fix the code.', grid: [['Name', 'Mark', 'Result'], ['Ana', 80], ['Ben', 50], ['Cik', 49], ['Dev', 65]], other: [['Name', 'Mark', 'Result'], ['Ana', 50], ['Ben', 12], ['Cik', 51], ['Dev', 49]], bug: ['>'],
    code: sub('PassOrFail', ['  Dim i As Long', 'A box to count with.'], ['  For i = 2 To 5', 'Go through rows 2 to 5.'], ['    If Cells(i, 2).Value [[>=]] 50 Then', 'Is the mark 50 or more?'], ['      Cells(i, 3).Value = "Pass"', 'Yes: write Pass.'], ['    Else', 'If the answer was no, do this instead.'], ['      Cells(i, 3).Value = "Fail"', 'No: write Fail.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next row.']), chips: ['>', '<', '='],
    learn: '> means more than. >= means more than or equal to. Many real bugs hide exactly on the border number.' },
  { title: 'Paint it red', say: 'The boss wants every loss (below zero) painted red.', grid: [['Month', 'Profit'], ['Jan', 300], ['Feb', -50], ['Mar', 120], ['Apr', -10]], other: [['Month', 'Profit'], ['Jan', -1], ['Feb', 0], ['Mar', 5], ['Apr', 80]],
    code: sub('PaintLosses', ['  Dim i As Long', 'A box to count with.'], ['  For i = 2 To 5', 'Go through rows 2 to 5.'], ['    If Cells(i, 2).Value < 0 Then', 'Is the profit below zero?'], ['      Cells(i, 2).[[Interior]].Color = [[vbRed]]', 'Interior is the background of the cell. vbRed is red.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next row.']), chips: ['Font', 'Red', '"red"'],
    learn: 'Interior.Color is the background, and Font.Color is the text. VBA has names for some colours, like vbRed and vbYellow.' },
  { title: 'Add them up', say: 'Add all the sales and write the sum in B6.', grid: [['Day', 'Sales'], ['Mon', 10], ['Tue', 25], ['Wed', 5], ['Thu', 20], ['Sum', '']], other: [['Day', 'Sales'], ['Mon', 1], ['Tue', 2], ['Wed', 3], ['Thu', 4], ['Sum', '']],
    code: sub('AddSales', ['  Dim i As Long, total As Double', 'Two boxes: one to count, one for the sum. Both start at 0.'], ['  For i = 2 To 5', 'Go through rows 2 to 5.'], ['    total = [[total]] + Cells(i, [[2]]).Value', 'Old total plus this row makes the new total.'], ['  Next i', 'Go to the next row.'], ['  Range("B6").Value = total', 'After the loop, write the sum once.']), chips: ['i', '0', '1'],
    learn: 'total = total + something keeps a running sum. Watch the total box grow each time round the loop.' },
  { title: 'Crash!', say: 'This macro crashes. Run it, read the error, then fix it.', grid: shop, other: [shop[0], ['Rice', 2, 9], ['Eggs', 4, 1], ['Milk', 7, 2], ['Bread', 3, 3]], bug: ['1'],
    code: sub('Crash', ['  Dim i As Long', 'A box to count with.'], ['  For i = [[2]] To 5', 'The rows to go through. What is in the first one?'], ['    Cells(i, 4).Value = Cells(i, 2).Value * Cells(i, 3).Value', 'Price times quantity. Both must be numbers.'], ['  Next i', 'Go to the next row.']), chips: ['0', '1', '3'],
    learn: 'Type mismatch (error 13) is very common. The code tried to multiply the words "Price" and "Qty". Start under the heading.' },
  { title: 'Any size', say: 'The list grows every day. Find the last row by code, not by hand.', grid: [['Name', 'Hours', 'Pay'], ['Ali', 8], ['Bea', 5], ['Chen', 6]], other: [['Name', 'Hours', 'Pay'], ['Ali', 3], ['Bea', 5], ['Chen', 6], ['Dina', 7], ['Eli', 2]], rows: 6,
    code: sub('PayEveryone', ['  Dim i As Long, lastRow As Long', 'Two boxes for whole numbers.'], ['  lastRow = Cells(Rows.Count, 1).End([[xlUp]]).Row', 'Go to the very bottom of column 1, then jump up to the last filled cell.'], ['  For i = 2 To [[lastRow]]', 'Loop to the last row, whatever it is today.'], ['    Cells(i, 3).Value = Cells(i, 2).Value * 10', 'Pay is 10 for each hour.'], ['  Next i', 'Go to the next row.']), chips: ['xlDown', '4', '"lastRow"'],
    learn: 'You will see this lastRow line in almost every real macro. It keeps working when the list gets longer.' },
  { title: 'The big report', say: 'Last job! Find the best seller and write the name in D2.', grid: [['Item', 'Sold', '', 'Best'], ['Coffee', 40], ['Tea', 65], ['Cake', 30], ['Juice', 52]], other: [['Item', 'Sold', '', 'Best'], ['Coffee', 90], ['Tea', 65], ['Cake', 95], ['Juice', 52], ['Pie', 20]], rows: 6,
    code: sub('BestSeller', ['  Dim i As Long, lastRow As Long', 'Boxes for the loop.'], ['  Dim best As Double, winner As String', 'Boxes for the best number so far, and its name.'], ['  lastRow = Cells(Rows.Count, 1).End(xlUp).Row', 'Find the last filled row.'], ['  For i = 2 To lastRow', 'Go through every item.'], ['    If Cells(i, 2).Value [[>]] best Then', 'Did this item beat the best so far?'], ['      best = [[Cells(i, 2).Value]]', 'Yes: remember the new best number.'], ['      winner = [[Cells(i, 1).Value]]', 'And remember its name.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next item.'], ['  Range("D2").Value = winner', 'After the loop, write the winner.']), chips: ['<', 'lastRow'],
    learn: 'You used variables, a loop, an If and lastRow together. That is what most office macros are made of.' },
];
export const GAP = /\[\[(.*?)\]\]/g;
export const answers = (lv) => lv.code.flatMap(([t]) => [...t.matchAll(GAP)].map((m) => m[1]));
export function source(lv, fills = answers(lv)) { let n = 0; return lv.code.map(([t]) => t.replace(GAP, () => fills[n++] ?? '___')).join('\n'); }
export const PLAY = { grid: shop, code: `Sub MyMacro()\n  ' Change anything, then tap Run\n  Dim c As Range\n  For Each c In Range("B2:B5")\n    If c.Value > 5 Then\n      c.Interior.Color = vbYellow\n    End If\n  Next c\n  Range("A7").Value = "Highest"\n  Range("B7").Value = WorksheetFunction.Max(Range("B2:B5"))\nEnd Sub` };
