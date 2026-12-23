// [[...]] marks a gap and holds its answer. "bug" fills gaps with a wrong start value.
// "other" is a second sheet: the macro must work there too, so typed-in answers don't pass.
import { day } from './vba.js';

const sub = (name, ...lines) => [[`Sub ${name}()`, 'Sub starts a macro and gives it a name.'], ...lines, ['End Sub', 'End Sub is where the macro stops.']];
const HEAD = ['Date', 'Team', 'Amount'];
const SALES = [HEAD, [day(2026, 2, 27), 'North', 120], [day(2026, 3, 2), 'South', 200], [day(2026, 3, 9), 'North', 150], [day(2026, 4, 1), 'South', 60], [day(2026, 3, 20), 'East', 90]];
const MORE = [HEAD, [day(2026, 4, 3), 'East', 35], [day(2026, 3, 30), 'North', 80], [day(2026, 4, 12), 'East', 15], [day(2026, 4, 20), 'North', 70], [day(2026, 3, 1), 'South', 25]];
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

  /* Chapter 2: the monthly report, one piece at a time */
  { title: 'Two sheets', say: 'Reports live on their own sheet. Copy the first sale (C2 in Data) into B1 in Report.', grid: { Data: SALES, Report: [['First sale', '']] }, other: { Data: MORE, Report: [['First sale', '']] },
    code: sub('TwoSheets', ['  Dim data As Worksheet, rep As Worksheet', 'Two variables that will each point to a sheet.'], ['  Set data = Worksheets([["Data"]])', 'From now on, "data" means the Data sheet.'], ['  [[Set]] rep = Worksheets("Report")', 'Sheets and ranges are objects, so they need the word Set.'], ['  rep.Range("B1").Value = data.Range("C2").Value', 'Write the sheet first, then the cell. This copies from Data to Report.']), chips: ['"Report"', 'Let', '"Sheet1"'],
    learn: 'Always say which sheet you mean. Range("B1") alone uses whatever sheet is open, and that causes many real accidents.' },
  { title: 'Clear last month', say: 'Old numbers are still in the report. Empty them, but keep the headings.', grid: { Report: [['Team', 'Sales'], ['North', 900], ['South', 700], ['West', 300]] }, rows: 5,
    code: sub('ClearReport', ['  Dim rep As Worksheet', 'A variable that will point to a sheet.'], ['  Set rep = Worksheets("Report")', '"rep" now means the Report sheet.'], ['  rep.Range([["A2:B10"]]).[[ClearContents]]', 'Empty the cells below the headings. Colours and formats stay.']), chips: ['"A1:B10"', '"B2:B10"', 'Delete'],
    learn: 'Clear old results first, or last month can hide inside this month. Macros cannot be undone with Ctrl + Z, so save a copy before you run one.' },
  { title: 'One month only', say: 'Add up only the sales from the month number in Report B1.', grid: { Data: SALES, Report: [['Month', 3], ['Total', '']] }, other: { Data: MORE, Report: [['Month', 4], ['Total', '']] },
    code: sub('MonthTotal', ['  Dim data As Worksheet, rep As Worksheet', 'Variables for the two sheets.'], ['  Dim i As Long, m As Long, total As Double', 'A counter, the month number, and the sum.'], ['  Set data = Worksheets("Data")', '"data" means the Data sheet.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  m = rep.Range("B1").Value', 'Read the month number that the user typed.'], ['  For i = 2 To 6', 'Go through the sales.'], ['    If [[Month]](data.Cells(i, 1).Value) = [[m]] Then', 'Month(...) takes the month number out of a date.'], ['      total = total + data.Cells(i, 3).Value', 'Right month: add this sale.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next sale.'], ['  rep.Range("B2").Value = total', 'Write the sum in the report.']), chips: ['Day', 'Year', '3'],
    learn: 'Put things that change, like the month, in a cell. Then you never edit the code. If your data covers several years, check Year(...) too.' },
  { title: 'Total by team', say: 'Fill in the total for every team, without writing an inner loop.', grid: { Data: SALES, Report: [['Team', 'Sales'], ['North', ''], ['South', ''], ['East', '']] }, other: { Data: MORE, Report: [['Team', 'Sales'], ['East', ''], ['North', ''], ['South', '']] },
    code: sub('TeamTotals', ['  Dim teams As Range, money As Range', 'Two variables that will point to columns.'], ['  Dim rep As Worksheet, i As Long, team As String', 'The report, a counter, and one team name.'], ['  Set teams = Worksheets("Data").Range("B:B")', 'Column B in Data has the team names.'], ['  Set money = Worksheets("Data").Range("C:C")', 'Column C in Data has the amounts.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  For i = 2 To 4', 'Go through the teams in the report.'], ['    team = rep.Cells(i, 1).Value', 'Remember this team.'], ['    rep.Cells(i, 2).Value = WorksheetFunction.[[SumIf]](teams, [[team]], money)', 'Look for this team in the teams column, and add up the matching money.'], ['  Next i', 'Go to the next team.']), chips: ['Sum', 'CountIf', '"team"'],
    learn: 'If you know an Excel function, you can use it in VBA with WorksheetFunction. SumIf, CountIf and Max save a lot of loops.' },
  { title: 'Copy the rows', say: 'List only the March sales in Report, with no empty rows between them.', grid: { Data: SALES, Report: [['Team', 'Amount']] }, other: { Data: [HEAD, [day(2026, 3, 4), 'East', 45], [day(2026, 4, 2), 'North', 10], [day(2026, 4, 6), 'South', 20], [day(2026, 3, 8), 'North', 65], [day(2026, 3, 30), 'South', 75]], Report: [['Team', 'Amount']] }, rows: 5,
    code: sub('CopyMarch', ['  Dim data As Worksheet, rep As Worksheet', 'Variables for the two sheets.'], ['  Dim i As Long, outRow As Long', 'i reads from Data. outRow is where we write in Report.'], ['  Set data = Worksheets("Data")', '"data" means the Data sheet.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  outRow = 2', 'Start writing under the headings.'], ['  For i = 2 To 6', 'Read every sale.'], ['    If Month(data.Cells(i, 1).Value) = 3 Then', 'Is it from March?'], ['      rep.Cells([[outRow]], 1).Value = data.Cells(i, 2).Value', 'Write the team on the next free row.'], ['      rep.Cells(outRow, 2).Value = data.Cells(i, 3).Value', 'Write the amount next to it.'], ['      outRow = [[outRow + 1]]', 'Move down one row, but only after writing.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next sale.']), chips: ['i', '2', 'i + 1'],
    learn: 'Two counters are the trick: one for reading, one for writing. You will use this pattern for every "copy only some rows" job.' },
  { title: 'Make it neat', say: 'My boss likes bold headings and numbers like 1,270.50.', grid: { Report: [['Team', 'Sales'], ['North', 1270.5], ['South', 2200], ['East', 90]] }, rows: 5,
    code: sub('MakeNeat', ['  With Worksheets("Report")', 'Every line that starts with a dot now belongs to the Report sheet.'], ['    .Range("A1:B1").Font.Bold = [[True]]', 'Make the headings bold.'], ['    .Range("A1:B1").Interior.Color = vbYellow', 'Give the headings a yellow background.'], ['    .Range("B2:B4").NumberFormat = [["#,##0.00"]]', 'Show a comma for thousands, and always two decimals.'], ['    .Columns("A:B").AutoFit', 'Make the columns wide enough.'], ['  [[End With]]', 'Finished talking about the Report sheet.']), chips: ['False', '"0"', 'End If'],
    learn: 'NumberFormat changes how a number looks, not its value. With saves you from writing the sheet name on every line.' },
  { title: 'Best first', say: 'Sort the teams so that the highest sales are on top.', grid: { Report: [['Team', 'Sales'], ['North', 270], ['South', 260], ['East', 410]] }, other: { Report: [['Team', 'Sales'], ['East', 5], ['South', 80], ['North', 30]] }, rows: 5,
    code: sub('BestFirst', ['  Dim rep As Worksheet', 'A variable that will point to a sheet.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  rep.Range("A1:B4").Sort Key1:=rep.Range([["B1"]]), _', 'Sort the whole table by one column. The _ means the line continues below.'], ['    Order1:=[[xlDescending]], Header:=xlYes', 'Biggest first. Header:=xlYes keeps row 1 at the top.']), chips: ['"A1"', 'xlAscending'],
    learn: 'Sort the whole table, not just one column, or names and numbers get mixed up. Names with := let you say which setting you mean.' },
  { title: 'A title with the month', say: 'Write a title like "Sales report March 2026" in A1.', grid: { Data: SALES.slice(0, 1).concat(SALES.slice(2)), Report: [[], ['Team', 'Sales']] }, other: { Data: MORE, Report: [[], ['Team', 'Sales']] },
    code: sub('WriteTitle', ['  Dim d As Date, title As String', 'One box for a date, one for text.'], ['  d = Worksheets("Data").Range("A2").Value', 'Take the first date in the data.'], ['  title = "Sales report " [[&]] Format(d, [["mmmm yyyy"]])', '& joins texts. Format turns a date into words.'], ['  Worksheets("Report").Range("A1").Value = title', 'Write the title.']), chips: ['*', '"mm"', '"dd/mm/yyyy"'],
    learn: 'In Format, m is the month: "mm" gives 03, "mmm" gives Mar, and "mmmm" gives March. Use & to join text.' },
  { title: 'Up or down?', say: 'Show the change from last month. East is new, so watch out for dividing by zero!', grid: { Report: [['Team', 'Last', 'This', 'Change'], ['North', 200, 250], ['South', 400, 300], ['East', 0, 90]] }, other: { Report: [['Team', 'Last', 'This', 'Change'], ['North', 0, 10], ['South', 50, 100], ['East', 80, 60]] },
    code: sub('ShowChange', ['  Dim i As Long, before As Double, after As Double', 'A counter and the two numbers to compare.'], ['  With Worksheets("Report")', 'Lines that start with a dot belong to Report.'], ['    For i = 2 To 4', 'Go through the teams.'], ['      before = .Cells(i, 2).Value', 'Last month.'], ['      after = .Cells(i, 3).Value', 'This month.'], ['      If before [[=]] 0 Then', 'Was there nothing last month?'], ['        .Cells(i, 4).Value = "New"', 'Then a percentage makes no sense.'], ['      Else', 'Otherwise...'], ['        .Cells(i, 4).Value = (after - before) / [[before]]', 'The change, compared with last month.'], ['        .Cells(i, 4).NumberFormat = "0%"', 'Show 0.25 as 25%.'], ['      End If', 'The If ends here.'], ['    Next i', 'Go to the next team.'], ['  End With', 'Finished with Report.']), chips: ['>', 'after', '<>'],
    learn: 'Change = (new - old) / old. Always check that the number you divide by is not zero, because real data will surprise you.' },
  { title: 'One button, whole report', say: 'Join the pieces! Call the small macros in the right order.', grid: { Data: SALES, Report: [['Team', 'Sales'], ['North', 900], ['South', 700], ['East', 55]] }, other: { Data: MORE, Report: [['Team', 'Sales'], ['North', 1], ['South', 2], ['East', 3]] },
    end: 'You built a monthly report', code: [['Sub MonthlyReport()', 'The main macro. It only calls the others, so it reads like a to-do list.'], ['  [[ClearOld]]', 'Run the macro called ClearOld, then come back here.'], ['  [[AddTotals]]', 'Run AddTotals, then come back.'], ['  [[MakeNeat]]', 'Run MakeNeat, then come back.'], ['  MsgBox "The report is ready"', 'Tell the user it is finished.'], ['End Sub', 'The main macro stops here.'], ['', 'An empty line, to make it easier to read.'],
      ['Sub ClearOld()', 'Job 1: remove last month.'], ['  Worksheets("Report").Range("B2:B10").ClearContents', 'Empty the old totals.'], ['End Sub', 'Go back to the main macro.'], ['', 'An empty line.'],
      ['Sub AddTotals()', 'Job 2: add the sales of each team.'], ['  Dim data As Worksheet, rep As Worksheet', 'Variables for the sheets.'], ['  Dim i As Long, r As Long', 'i is a row in Data, r is a row in Report.'], ['  Set data = Worksheets("Data")', '"data" means the Data sheet.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  For i = 2 To 6', 'Go through every sale.'], ['    For r = 2 To 4', 'For each sale, look at every team in the report.'], ['      If rep.Cells(r, 1).Value = data.Cells(i, 2).Value Then', 'Is this the right team?'], ['        rep.Cells(r, 2).Value = rep.Cells(r, 2).Value + data.Cells(i, 3).Value', 'Add the sale to what is already there.'], ['      End If', 'The If ends here.'], ['    Next r', 'Look at the next team.'], ['  Next i', 'Go to the next sale.'], ['End Sub', 'Go back to the main macro.'], ['', 'An empty line.'],
      ['Sub MakeNeat()', 'Job 3: make it look good.'], ['  Worksheets("Report").Range("A1:B1").Font.Bold = True', 'Bold headings.'], ['  Worksheets("Report").Range("B2:B4").NumberFormat = "#,##0.00"', 'Two decimals.'], ['End Sub', 'Go back to the main macro.']], chips: [],
    learn: 'Small macros with clear names are easier to test and fix. The toolbox in the menu has a full monthly report that you can copy and change for work.' },

  /* Chapter 3: habits that make macros safe at work */
  { title: 'Clean the names', say: 'People type names badly, and then totals are wrong. Remove extra spaces and fix the capitals.', grid: { Data: [['Team'], ['  north'], ['SOUTH '], ['East'], [' north ']] }, other: { Data: [['Team'], ['west '], ['  EAST'], ['nOrTh'], ['South']] },
    code: sub('CleanNames', ['  Dim i As Long, who As String', 'A counter and one name.'], ['  For i = 2 To 5', 'Go through the names.'], ['    who = [[Trim]](Cells(i, 1).Value)', 'Trim removes the spaces at the start and the end.'], ['    Cells(i, 1).Value = StrConv(who, [[vbProperCase]])', 'Proper case: a capital letter first, then small letters.'], ['  Next i', 'Go to the next name.']), chips: ['UCase', 'Len', 'vbUpperCase'],
    learn: '"North" and "North " look the same to you, but not to VBA. If a total looks too small, check for hidden spaces first.' },
  { title: 'Delete empty rows', say: 'Remove the empty rows. There is a trick: which way should the loop go?', grid: { Data: [['Name', 'Paid'], ['Ali', 50], ['', ''], ['', ''], ['Bea', 70], ['', ''], ['Chen', 20]] }, other: { Data: [['Name', 'Paid'], ['', ''], ['', ''], ['Dina', 5], ['Eli', 8]] }, rows: 7,
    code: sub('DeleteEmpty', ['  Dim i As Long, lastRow As Long', 'Two boxes for whole numbers.'], ['  lastRow = Cells(Rows.Count, 1).End(xlUp).Row', 'Find the last filled row.'], ['  For i = [[lastRow]] To 2 Step [[-1]]', 'Start at the bottom and go up, one row at a time.'], ['    If Cells(i, 1).Value = "" Then', 'Is the name empty?'], ['      Rows(i).Delete', 'Remove the row. Everything below moves up.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the row above.']), chips: ['1', '2'],
    learn: 'When you delete a row, the rows below move up. Going down would skip one. So always delete from the bottom to the top.' },
  { title: 'Look it up', say: 'Find the price of each item in the Prices sheet.', grid: { Orders: [['Item', 'Qty', 'Price'], ['Tea', 2], ['Cake', 1], ['Coffee', 4]], Prices: [['Item', 'Price'], ['Coffee', 5], ['Tea', 3], ['Cake', 8]] }, other: { Orders: [['Item', 'Qty', 'Price'], ['Cake', 2], ['Coffee', 1], ['Tea', 4]], Prices: [['Item', 'Price'], ['Tea', 4], ['Cake', 9], ['Coffee', 6]] },
    code: sub('FindPrices', ['  Dim list As Range, i As Long, item As String', 'The price list, a counter, and one item.'], ['  Set list = Worksheets("Prices").Range("A:B")', 'The price list: names in A, prices in B.'], ['  With Worksheets("Orders")', 'Lines that start with a dot belong to Orders.'], ['    For i = 2 To 4', 'Go through the orders.'], ['      item = .Cells(i, 1).Value', 'Remember this item.'], ['      .Cells(i, 3).Value = WorksheetFunction.VLookup(item, list, [[2]], [[False]])', 'Find the item in the list, and give back column 2.'], ['    Next i', 'Go to the next order.'], ['  End With', 'Finished with Orders.']), chips: ['1', '3', 'True'],
    learn: 'The last part should almost always be False, which means "exact match". True can give a wrong price without any warning. If the item is missing, VLookup stops with an error.' },
  { title: 'Catch the typo', say: 'Run this first. Option Explicit finds a spelling mistake for you. Then fix it.', grid: { Data: [['Day', 'Sales'], ['Mon', 10], ['Tue', 25], ['Wed', 5], ['Sum', '']] }, other: { Data: [['Day', 'Sales'], ['Mon', 1], ['Tue', 2], ['Wed', 3], ['Sum', '']] }, bug: ['totl'],
    code: [['Option Explicit', 'Write this at the very top. Now every variable must have a Dim.'], ['', 'An empty line.'], ...sub('AddSales', ['  Dim i As Long, total As Double', 'The two variables we use.'], ['  For i = 2 To 4', 'Go through the days.'], ['    total = [[total]] + Cells(i, 2).Value', 'The old total plus this day. Is every name spelled right?'], ['  Next i', 'Go to the next day.'], ['  Range("B5").Value = total', 'Write the sum.'])], chips: ['totl', 'i', 'tottal'],
    learn: 'Without Option Explicit, VBA makes a new empty variable for "totl" and gives a wrong answer without telling you. In Excel, turn on Tools, Options, Require Variable Declaration.' },
  { title: 'Check first', say: 'Some months have no data yet. Stop politely instead of crashing.', grid: { Data: [['Name', 'Mark', '', 'Average'], ['Ana', 80], ['Ben', 60]] }, other: { Data: [['Name', 'Mark', '', 'Average']] },
    code: sub('SafeAverage', ['  Dim i As Long, lastRow As Long, total As Double', 'The variables we need.'], ['  lastRow = Cells(Rows.Count, 1).End(xlUp).Row', 'Find the last filled row.'], ['  If lastRow [[<]] 2 Then', 'Is there nothing under the headings?'], ['    MsgBox "There is no data yet."', 'Tell the user what is wrong.'], ['    [[Exit Sub]]', 'Stop the macro here.'], ['  End If', 'The If ends here.'], ['  For i = 2 To lastRow', 'Go through the marks.'], ['    total = total + Cells(i, 2).Value', 'Keep a running sum.'], ['  Next i', 'Go to the next mark.'], ['  Range("D2").Value = total / (lastRow - 1)', 'Sum divided by the number of people.']), chips: ['>', 'Exit For', 'Next i'],
    learn: 'Check for problems at the top and leave early with Exit Sub. A clear message is much better than an error your co-workers do not understand.' },
  { title: 'Who gets a reminder?', say: 'Over 30 days late is Urgent. Any other late one gets Remind. The rest are OK.', grid: { Bills: [['Bill', 'Days late', 'Action'], ['A1', 45], ['A2', 0], ['A3', 5], ['A4', 20]] }, other: { Bills: [['Bill', 'Days late', 'Action'], ['B1', 30], ['B2', 31], ['B3', 1], ['B4', 0]] },
    code: sub('CheckBills', ['  Dim i As Long', 'A box to count with.'], ['  For i = 2 To 5', 'Go through the bills.'], ['    Select Case Cells(i, 2).Value', 'Look at one value and choose one of the cases.'], ['      Case Is > [[30]]', 'First check: more than 30 days late?'], ['        Cells(i, 3).Value = "Urgent"', 'Then this is urgent.'], ['      Case Is > [[0]]', 'Only checked if the first case was no.'], ['        Cells(i, 3).Value = "Remind"', 'A little late.'], ['      Case Else', 'Everything that is left.'], ['        Cells(i, 3).Value = "OK"', 'Not late.'], ['    End Select', 'Finished choosing.'], ['  Next i', 'Go to the next bill.']), chips: ['7', '1'],
    learn: 'Select Case is tidier than many ElseIf lines. VBA takes the first case that is true, so put the strictest one first.' },
  { title: 'Read a recorded macro', say: 'Excel can record what you click. Which cell will say Total?', grid: [[], [], [], []], ask: ['A1', 'B3', 'C2'], answer: 'B3',
    code: sub('Macro1', ['  Range("A1").Select', 'The person clicked on A1.'], ['  Selection.Font.Bold = True', 'Selection means "whatever is selected now". Here, A1 becomes bold.'], ['  Range("B3").Select', 'Then they clicked on B3.'], ['  Selection.Value = "Total"', 'Now the selection is B3.'], ['  Selection.Font.Bold = True', 'B3 becomes bold too.']),
    end: 'You work like a pro', learn: 'The recorder is a great way to find code you do not know. Then tidy it: Range("B3").Value = "Total" does the same without Select, and is faster.' },

  /* Chapter 4: no pieces, write it yourself */
  { title: 'Bonus list', write: true, say: 'Write Bonus in column C for everyone with sales above 100. Use a loop and an If.', grid: { Data: [['Name', 'Sales', 'Bonus'], ['Ali', 150], ['Bea', 100], ['Chen', 220], ['Dina', 40]] }, other: { Data: [['Name', 'Sales', 'Bonus'], ['Ali', 20], ['Bea', 101], ['Chen', 100], ['Dina', 300]] },
    start: 'Sub BonusList()\n  Dim i As Long\n  \nEnd Sub',
    code: sub('BonusList', ['  Dim i As Long', 'A box to count with.'], ['  For i = 2 To 5', 'Go through the people.'], ['    If Cells(i, 2).Value > 100 Then', 'Above 100, so 100 itself does not count.'], ['      Cells(i, 3).Value = "Bonus"', 'Write it in column C.'], ['    End If', 'The If ends here.'], ['  Next i', 'Go to the next person.']),
    learn: 'You wrote a loop and an If from memory. That is the hardest step for most beginners.' },
  { title: 'From data to report', write: true, say: 'Put the total of all amounts (Data column C) in Report B1. The list can be any length.', grid: { Data: SALES, Report: [['Total', '']] }, other: { Data: MORE.concat([[day(2026, 4, 28), 'East', 11]]), Report: [['Total', '']] },
    start: 'Sub GrandTotal()\n  Dim data As Worksheet\n  Set data = Worksheets("Data")\n  \nEnd Sub',
    code: sub('GrandTotal', ['  Dim data As Worksheet', 'A variable for the sheet.'], ['  Set data = Worksheets("Data")', '"data" means the Data sheet.'], ['  Dim i As Long, lastRow As Long, total As Double', 'The variables we need.'], ['  lastRow = data.Cells(Rows.Count, 1).End(xlUp).Row', 'Find the last filled row in Data.'], ['  For i = 2 To lastRow', 'Go through every sale.'], ['    total = total + data.Cells(i, 3).Value', 'Keep a running sum.'], ['  Next i', 'Go to the next sale.'], ['  Worksheets("Report").Range("B1").Value = total', 'Write the sum in the report.']),
    learn: 'There are many right ways. WorksheetFunction.Sum(data.Range("C:C")) does it in one line.' },
  { title: 'Your monthly report', write: true, say: 'For each team in Report, add only the sales from the month in B1. Write them in column B.', grid: { Data: SALES, Report: [['Month', 3], ['North', ''], ['South', ''], ['East', '']] }, other: { Data: MORE, Report: [['Month', 4], ['East', ''], ['North', ''], ['South', '']] },
    start: 'Sub TeamReport()\n  Dim data As Worksheet, rep As Worksheet\n  Dim i As Long, r As Long, total As Double\n  Set data = Worksheets("Data")\n  Set rep = Worksheets("Report")\n  \nEnd Sub',
    code: sub('TeamReport', ['  Dim data As Worksheet, rep As Worksheet', 'Variables for the sheets.'], ['  Dim i As Long, r As Long, total As Double', 'Two counters and a sum.'], ['  Set data = Worksheets("Data")', '"data" means the Data sheet.'], ['  Set rep = Worksheets("Report")', '"rep" means the Report sheet.'], ['  For r = 2 To 4', 'Go through the teams in the report.'], ['    total = 0', 'Start from zero for every team. This is easy to forget!'], ['    For i = 2 To 6', 'Go through every sale.'], ['      If data.Cells(i, 2).Value = rep.Cells(r, 1).Value Then', 'The right team?'], ['        If Month(data.Cells(i, 1).Value) = rep.Range("B1").Value Then', 'The right month?'], ['          total = total + data.Cells(i, 3).Value', 'Both are right: add it.'], ['        End If', 'The month check ends.'], ['      End If', 'The team check ends.'], ['    Next i', 'Go to the next sale.'], ['    rep.Cells(r, 2).Value = total', 'Write the sum for this team.'], ['  Next r', 'Go to the next team.']),
    end: 'You can build reports', learn: 'You wrote a real monthly report by yourself. Now open the toolbox, copy the full version, and try it on a copy of your own file.' },
];
export const CHAPTERS = [
  { name: 'The basics', from: 0 },
  { name: 'The monthly report', from: 15 },
  { name: 'Skills for work', from: 25 },
  { name: 'Write it yourself', from: 32 },
];
export const GAP = /\[\[(.*?)\]\]/g;
export const answers = (lv) => lv.code.flatMap(([t]) => [...t.matchAll(GAP)].map((m) => m[1]));
export function source(lv, fills = answers(lv)) { let n = 0; return lv.code.map(([t]) => t.replace(GAP, () => fills[n++] ?? '___')).join('\n'); }
export const PLAY = { grid: { Sheet1: shop, Data: SALES, Report: [] }, code: `Sub MyMacro()\n  ' Change anything, then tap Run\n  Dim c As Range\n  For Each c In Range("B2:B5")\n    If c.Value > 5 Then\n      c.Interior.Color = vbYellow\n    End If\n  Next c\n  Range("A7").Value = "Highest"\n  Range("B7").Value = WorksheetFunction.Max(Range("B2:B5"))\nEnd Sub` };

// Ready-made macros. Every one is run by the tests on the free play sheets.
export const TOOLS = [
  { name: 'Full monthly report', about: 'Adds up column C for each team in column B, for one month. Put any date from that month in Report B1, or leave it empty to use the first date in Data. Change the names at the top to match your file.', code: `Option Explicit

Sub MonthlyReport()
  ' Change these names to match your file
  Const DATA_SHEET As String = "Data"
  Const REPORT_SHEET As String = "Report"
  Dim data As Worksheet, rep As Worksheet
  Dim i As Long, r As Long, lastRow As Long
  Dim firstDay As Date, nextMonth As Date

  Set data = Worksheets(DATA_SHEET)
  Set rep = Worksheets(REPORT_SHEET)
  lastRow = data.Cells(Rows.Count, 1).End(xlUp).Row
  If lastRow < 2 Then
    MsgBox "There is no data yet."
    Exit Sub
  End If

  ' Which month?
  If rep.Range("B1").Value = "" Then
    rep.Range("B1").Value = data.Range("A2").Value
  End If
  firstDay = DateSerial(Year(rep.Range("B1").Value), Month(rep.Range("B1").Value), 1)
  nextMonth = DateSerial(Year(firstDay), Month(firstDay) + 1, 1)

  ' Clear the old report and write the headings
  rep.Range("A3:B200").ClearContents
  rep.Range("A3:B200").Font.Bold = False
  rep.Range("A1").Value = "Month"
  rep.Range("B1").NumberFormat = "mmm yyyy"
  rep.Range("A3").Value = "Team"
  rep.Range("B3").Value = "Total"

  ' Add every sale of this month to its team
  For i = 2 To lastRow
    If data.Cells(i, 1).Value >= firstDay And data.Cells(i, 1).Value < nextMonth Then
      r = 4
      Do While rep.Cells(r, 1).Value <> "" And rep.Cells(r, 1).Value <> data.Cells(i, 2).Value
        r = r + 1
      Loop
      rep.Cells(r, 1).Value = data.Cells(i, 2).Value
      rep.Cells(r, 2).Value = rep.Cells(r, 2).Value + data.Cells(i, 3).Value
    End If
  Next i

  ' Sort, add a total and make it neat
  lastRow = rep.Cells(Rows.Count, 1).End(xlUp).Row
  If lastRow = 3 Then
    MsgBox "No sales in " & Format(firstDay, "mmmm yyyy")
    Exit Sub
  End If
  rep.Range("A3:B" & lastRow).Sort Key1:=rep.Range("B3"), Order1:=xlDescending, Header:=xlYes
  rep.Cells(lastRow + 1, 1).Value = "Total"
  rep.Cells(lastRow + 1, 2).Value = WorksheetFunction.Sum(rep.Range("B4:B" & lastRow))
  rep.Range("A3:B3").Font.Bold = True
  rep.Range("A" & lastRow + 1 & ":B" & lastRow + 1).Font.Bold = True
  rep.Range("B4:B" & lastRow + 1).NumberFormat = "#,##0.00"
  rep.Columns("A:B").AutoFit
  MsgBox "The report for " & Format(firstDay, "mmmm yyyy") & " is ready."
End Sub` },
  { name: 'Go through every row', about: 'The pattern behind most macros. Put your own work in the middle.', code: `Sub EveryRow()
  Dim ws As Worksheet, i As Long, lastRow As Long
  Set ws = Worksheets("Data")
  lastRow = ws.Cells(Rows.Count, 1).End(xlUp).Row
  For i = 2 To lastRow
    ' Your work for each row goes here
    ws.Cells(i, 4).Value = ws.Cells(i, 3).Value * 2
  Next i
End Sub` },
  { name: 'Clean up names', about: 'Removes extra spaces and fixes capital letters in one column.', code: `Sub CleanNames()
  Dim ws As Worksheet, i As Long, lastRow As Long
  Set ws = Worksheets("Data")
  lastRow = ws.Cells(Rows.Count, 2).End(xlUp).Row
  For i = 2 To lastRow
    ws.Cells(i, 2).Value = StrConv(Trim(ws.Cells(i, 2).Value), vbProperCase)
  Next i
End Sub` },
  { name: 'Delete empty rows', about: 'Goes from the bottom up, so no row is skipped. It asks first, because this cannot be undone.', code: `Sub DeleteEmptyRows()
  Dim ws As Worksheet, i As Long, lastRow As Long
  Set ws = Worksheets("Data")
  If MsgBox("Delete the empty rows?", vbYesNo) = vbNo Then Exit Sub
  lastRow = ws.Cells(Rows.Count, 1).End(xlUp).Row
  For i = lastRow To 2 Step -1
    If ws.Cells(i, 1).Value = "" Then ws.Rows(i).Delete
  Next i
End Sub` },
  { name: 'Mark repeated entries', about: 'Paints a cell yellow when the same text is in the column more than once.', code: `Sub MarkRepeats()
  Dim ws As Worksheet, i As Long, lastRow As Long
  Set ws = Worksheets("Data")
  lastRow = ws.Cells(Rows.Count, 2).End(xlUp).Row
  For i = 2 To lastRow
    If WorksheetFunction.CountIf(ws.Range("B2:B" & lastRow), ws.Cells(i, 2).Value) > 1 Then
      ws.Cells(i, 2).Interior.Color = vbYellow
    End If
  Next i
End Sub` },
  { name: 'Make a slow macro faster', about: 'Stops the screen from redrawing while the macro works. Always switch it on again.', code: `Sub FastMacro()
  Dim i As Long
  Application.ScreenUpdating = False
  For i = 1 To 20
    Worksheets("Report").Cells(i, 5).Value = i * i
  Next i
  Application.ScreenUpdating = True
End Sub` },
];
export const HABITS = [
  'Save a copy of the file first. Ctrl + Z does not undo a macro.',
  'Try it on a small file with 5 rows, and check the answer by hand.',
  'Save the file as .xlsm. A normal .xlsx file loses your macros.',
  'Use F8 to go line by line when something is wrong.',
  'Write Option Explicit at the top of every module.',
  'Only turn on macros in files you trust, and follow your company’s rules.',
];
// Handy pieces for typing on a phone.
export const SNIPS = ['  ', 'For i = 2 To ', 'Next i', 'If ', ' Then', 'End If', 'Cells(i, ', ').Value', ' = ', 'total', 'data.', 'rep.', '"', '(', ')', ' > ', ' + '];
