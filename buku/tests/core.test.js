import test from 'node:test';
import assert from 'node:assert/strict';
import * as C from '../core.js';

const book = (o = {}) => C.cleanBook({ id: 'a', title: 'Atomic Habits', author: 'James Clear', pages: 320, page: 118, status: 'reading', topic: 'productivity', ...o });
const entry = (date, o = {}) => C.cleanEntry({ id: 'e' + date + (o.bookId ?? ''), bookId: 'a', date, ...o });
const data = (books, entries = [], more = {}) => ({ ...C.empty(), books, entries, ...more });

test('days: real dates only, over months, years and summer time', () => {
  assert.equal(C.addDays('2026-12-31', 1), '2027-01-01'); assert.equal(C.addDays('2028-03-01', -1), '2028-02-29');
  assert.equal(C.mondayOf('2027-01-03'), '2026-12-28'); assert.equal(C.mondayOf('2026-12-28'), '2026-12-28');
  assert.equal(C.daysBetween('2026-12-20', '2027-01-19'), 30);
  for (const bad of ['2026-02-30', '2026-13-01', '', null, 'x', '2026-1-1']) assert.equal(C.isDay(bad), false, String(bad));
  assert.equal(C.dayOf(new Date(2026, 0, 5, 23, 59)), '2026-01-05', 'the phone\'s own day, not UTC');
});
test('streak: yesterday still counts until you read today', () => {
  const days = (a) => new Set(a);
  assert.equal(C.streak(days(['2026-12-30', '2026-12-31']), '2027-01-01'), 2);
  assert.equal(C.streak(days(['2026-12-30', '2026-12-31', '2027-01-01']), '2027-01-01'), 3);
  assert.equal(C.streak(days(['2026-12-30']), '2027-01-01'), 0); assert.equal(C.streak(days([]), '2027-01-01'), 0);
});
test('progress, speed and time left', () => {
  const e = [entry('2026-12-29', { from: 45, to: 68, minutes: 30 }), entry('2026-12-30', { from: 69, to: 92, minutes: 28 }), entry('2026-12-31', { from: 93, to: 118, minutes: 35 }), entry('2027-01-01', { from: 119, to: 145, minutes: 32 })];
  assert.equal(C.speed(e), 48); assert.equal(C.percent(book({ page: 145 })), 45); assert.equal(C.minutesLeft(book({ page: 145 }), e), 219);
  assert.equal(C.pagesIn(e[0]), 24); assert.equal(C.pagesIn(entry('2026-12-29', { to: 9 })), 0);
  assert.equal(C.pageAfter(book(), e), 145); assert.equal(C.pageAfter(book({ page: 200 }), e), 200); assert.equal(C.pageAfter(book(), [entry('2027-01-02', { from: 1, to: 999 })]), 320);
  assert.equal(C.percent(book({ pages: 0 })), 0); assert.equal(C.speed([]), 0); assert.equal(C.percent(book({ page: 319 })), 99, 'never 100 before the end');
});
test('correcting or deleting a day also corrects the page of the book', () => {
  const first = entry('2026-12-30', { from: 100, to: 118 }), wrong = entry('2026-12-31', { from: 119, to: 300 }), right = { ...wrong, to: 130 };
  assert.equal(C.pageAfter(book({ page: 300 }), [first, right], wrong), 130); assert.equal(C.pageAfter(book({ page: 300 }), [first], wrong), 118); assert.equal(C.pageAfter(book({ page: 300 }), [], wrong), 118, 'back to where you started');
  assert.equal(C.pageAfter(book({ page: 310 }), [first, right], wrong), 310, 'a page typed by hand stays'); assert.equal(C.pageAfter(book({ page: 320, status: 'finished' }), [], entry('2026-12-31', { from: 300, to: 320 })), 320);
});
test('the main lesson falls back to the first sentence', () => {
  assert.equal(C.lesson(entry('2026-12-29', { main: 'Mine' })), 'Mine');
  assert.equal(C.lesson(entry('2026-12-29', { learned: 'Start with who you are. Then act.' })), 'Start with who you are.');
  assert.equal(C.lesson(entry('2026-12-29')), ''); assert.ok(C.lesson(entry('2026-12-29', { learned: 'word '.repeat(60) })).length <= 110);
});
test('cleaning keeps good values and drops bad ones', () => {
  assert.equal(C.cleanBook({ title: '  ' }), null); assert.equal(C.cleanBook(null), null);
  const b = C.cleanBook({ id: '../x"', title: ' A \n B ', pages: '-4', page: 9, status: 'evil', cover: { url: 'javascript:alert(1)' }, card: 99 });
  assert.match(b.id, /^[\w-]+$/); assert.deepEqual([b.title, b.pages, b.status, b.cover, b.card], ['A B', 0, 'want', null, 2]);
  assert.equal(C.cleanBook({ title: 'x', cover: { url: 'http://books.google.com/a.jpg' } }).cover.url, 'https://books.google.com/a.jpg');
  assert.equal(C.cleanEntry({ bookId: 'a', date: '2026-02-31' }), null); assert.equal(C.cleanEntry({ bookId: 'a"', date: '2026-02-01' }), null);
  const e = entry('2026-02-01', { from: 50, to: 40, minutes: 99999, ideas: [{ t: ' ' }, { t: 'x', mark: 1 }, null], topics: ['Psychology', 'psychology', 'My own'], pics: ['ok', 'b"d'] });
  assert.deepEqual([e.to, e.minutes, e.ideas, e.topics, e.pics], [50, 1440, [{ t: 'x', mark: true }], ['psychology', 'My own'], ['ok']]);
  assert.equal(C.cleanBook({ title: 'x', pages: 100, page: 3, status: 'finished' }).page, 100);
  assert.deepEqual(C.cleanGoals({ booksYear: '20', evil: 4, pagesDay: 0 }), { booksYear: 20 });
});
test('year numbers and goals', () => {
  const d = data([book({ id: 'a', page: 145 }), book({ id: 'b', title: 'B', status: 'finished', pages: 200, finish: '2026-05-02', topic: 'psychology' }), book({ id: 'c', title: 'C', status: 'finished', pages: 100, finish: '2027-01-01', topic: 'psychology' })],
    [entry('2026-12-31', { from: 93, to: 118, minutes: 35 }), entry('2027-01-01', { from: 119, to: 145, minutes: 32 }), entry('2026-05-01', { bookId: 'b', from: 1, to: 50, minutes: 60 })]);
  const y = C.yearNumbers(d, 2026);
  assert.deepEqual([y.finished, y.pages, y.average, y.days, y.minutes, y.months[4], y.topics], [1, 26 + 50 + 150, 200, 2, 95, 1, [['psychology', 1]]]);
  assert.deepEqual(['booksYear', 'booksMonth', 'pagesDay', 'minutesDay'].map((k) => C.goalNow(d, k, '2027-01-01')), [1, 1, 27, 32]);
  assert.deepEqual(C.years(d, '2027-01-01'), ['2026', '2027']);
});
test('knowledge: collects everything and answers a question', () => {
  const d = data([book(), book({ id: 't', title: 'Thinking, Fast and Slow', topic: 'psychology', status: 'finished', finish: '2026-11-01', after: { learned: 'My first answer is often wrong', belief: '', change: 'Wait before I decide' } })],
    [entry('2026-12-29', { ideas: [{ t: 'Habits follow identity', mark: true }], quotes: [{ t: 'Every action is a vote', page: 38 }], plan: 'Say I am a reader', topics: ['psychology'] })]);
  const k = C.knowledge(d); assert.deepEqual(k.map((x) => x.kind), ['idea', 'quote', 'plan', 'idea', 'plan']);
  const ask = (q) => C.find(k, q, (x) => x.t, (x) => x.topics.join(' ')).map((x) => x.t);
  assert.equal(ask('What have I learned about psychology?').length, 5); assert.deepEqual(ask('identity'), ['Habits follow identity']);
  assert.equal(ask('votes')[0], 'Every action is a vote'); assert.deepEqual(ask('zebra'), []); assert.equal(ask('  ').length, 5);
  assert.equal(C.score('café', 'CAFE'), 3); assert.deepEqual(C.words('apa yang saya belajar tentang wang'), ['wang']); assert.deepEqual(C.words('what'), ['what']);
});
test('backup: there and back, newest wins, nothing strange gets in', () => {
  const mine = data([book({ updated: 5 })], [entry('2026-12-29', { learned: 'new', updated: 9 })], { goals: { pagesDay: 10 } });
  const back = data([book({ updated: 7, title: 'Newer title' }), book({ id: 'z', title: 'Z' })], [entry('2026-12-29', { learned: 'old', updated: 3 }), entry('2026-12-30', { updated: 3 })], { goals: { pagesDay: 99, booksYear: 20 } });
  const opened = C.openBackup(C.packBackup(back, { p1: 'data:image/jpeg;base64,AAAA', p2: 'data:text/html;base64,AAAA', 'x"y': 'data:image/png;base64,AAAA' }, 1));
  assert.deepEqual(opened.data, C.cleanData(back)); assert.deepEqual(Object.keys(opened.pics), ['p1']);
  const m = C.merge(mine, opened.data);
  assert.deepEqual([m.books.length, m.books[0].title, m.entries.length, m.entries[0].learned, m.goals], [2, 'Newer title', 2, 'new', { pagesDay: 10, booksYear: 20 }]);
  for (const bad of ['', '{}', 'null', '[]', '{"app":"other","data":{}}', '{"app":"buku"}']) assert.equal(C.openBackup(bad), null, bad);
  assert.deepEqual(C.cleanData({ books: [{ id: 'q', title: 'Q' }], entries: [{ id: 'e', bookId: 'lost', date: '2026-01-01' }] }).entries, []);
});
test('book search answers become one shape', () => {
  assert.deepEqual(C.fromOpenLibrary({ docs: [{ title: 'Atomic Habits', author_name: ['James Clear'], number_of_pages_median: 320, cover_i: 12539702, isbn: ['9780735211292'] }, {}] })[0], { title: 'Atomic Habits', author: 'James Clear', pages: 320, isbn: '9780735211292', publisher: '', cover: { url: 'https://covers.openlibrary.org/b/id/12539702-L.jpg' } });
  assert.equal(C.fromGoogle({ items: [{ volumeInfo: { title: 'A', subtitle: 'B', imageLinks: { thumbnail: 'http://books.google.com/x' } } }, {}] })[0].cover.url, 'https://books.google.com/x');
  assert.deepEqual([C.fromGoogle(null), C.fromOpenLibrary({ docs: 'x' })], [[], []]);
});
