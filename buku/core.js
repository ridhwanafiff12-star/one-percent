// The rules of the app: days, stamps, progress, search and backups. No screen code here.

// ---- days are always text like '2026-12-29', in the phone's own time
const pad = (n) => String(n).padStart(2, '0');
export const dayOf = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export const isDay = (s) => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s) && dayOf(toDate(s)) === s;
export function toDate(s) { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d, 12); }
export function addDays(s, n) { const d = toDate(s); d.setDate(d.getDate() + n); return dayOf(d); }
export const mondayOf = (s) => addDays(s, -((toDate(s).getDay() + 6) % 7));
export const daysBetween = (a, b) => Math.round((toDate(b) - toDate(a)) / 864e5);

export const STATUS = ['reading', 'want', 'finished', 'hold', 'stopped'];
export const TOPICS = ['psychology', 'productivity', 'finance', 'behaviour', 'philosophy', 'science', 'leadership', 'business', 'history', 'religion', 'health', 'biography', 'fiction'];
export const GOALS = { booksYear: 12, booksMonth: 1, pagesDay: 10, minutesDay: 20 };
export const CARDS = 3;

// ---- cleaning: everything that comes from a form, a search or a backup file goes through here
const text = (v, max = 20000) => (typeof v === 'string' ? v.replace(/\r\n?/g, '\n').slice(0, max) : typeof v === 'number' ? String(v) : '');
const line = (v, max = 300) => text(v, max).replace(/\s+/g, ' ').trim();
const whole = (v, max = 100000) => { const n = Math.floor(Number(v)); return Number.isFinite(n) && n > 0 ? Math.min(n, max) : 0; };
const list = (v, max = 200) => (Array.isArray(v) ? v.slice(0, max) : []);
const ID = { test: (v) => typeof v === 'string' && /^[\w-]{1,60}$/.test(v) };
const stamp = (v) => (Number.isFinite(v) && v > 0 ? v : 0);
const uniq = (a) => [...new Set(a)];
export const newId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 9);
export const httpsUrl = (v) => { try { const u = new URL(String(v).replace(/^http:/, 'https:')); return u.protocol === 'https:' ? u.href.slice(0, 1000) : ''; } catch { return ''; } };
export const topicKey = (v) => { const s = line(v, 40); return TOPICS.find((k) => k === s.toLowerCase()) ?? s; };

export function cleanBook(b) {
  const title = line(b?.title); if (!title) return null;
  const pages = whole(b.pages, 20000), status = STATUS.includes(b.status) ? b.status : 'want', page = Math.min(whole(b.page, 20000), pages || 20000);
  const a = b.after ?? {}, c = b.cover ?? {};
  return {
    id: ID.test(b.id) ? b.id : newId(), title, author: line(b.author), pages, page: status === 'finished' && pages ? pages : page, status, topic: topicKey(b.topic),
    start: isDay(b.start) ? b.start : '', finish: isDay(b.finish) ? b.finish : '', isbn: line(b.isbn, 20), publisher: line(b.publisher, 120), about: text(b.about, 4000), review: text(b.review),
    card: whole(b.card, CARDS - 1), cover: ID.test(c.pic) ? { pic: c.pic } : httpsUrl(c.url) ? { url: httpsUrl(c.url) } : null,
    after: { learned: text(a.learned), belief: text(a.belief), change: text(a.change) }, added: stamp(b.added), updated: stamp(b.updated),
  };
}
export function cleanEntry(e) {
  if (!ID.test(e?.bookId) || !isDay(e.date)) return null;
  const from = whole(e.from, 20000), to = whole(e.to, 20000);
  return {
    id: ID.test(e.id) ? e.id : newId(), bookId: e.bookId, date: e.date, chapter: line(e.chapter, 80), from, to: to && from ? Math.max(from, to) : to, minutes: whole(e.minutes, 1440),
    main: line(e.main, 160), learned: text(e.learned), thoughts: text(e.thoughts),
    ideas: list(e.ideas).map((x) => ({ t: line(x?.t, 1000), mark: !!x?.mark })).filter((x) => x.t),
    plan: line(e.plan, 1000), planDone: !!e.planDone, quotes: list(e.quotes).map((x) => ({ t: text(x?.t, 4000).trim(), page: whole(x?.page, 20000) })).filter((x) => x.t),
    pics: uniq(list(e.pics, 20).filter((x) => ID.test(x))), topics: uniq(list(e.topics, 20).map(topicKey).filter(Boolean)), added: stamp(e.added), updated: stamp(e.updated),
  };
}
export function cleanWeek(w) { return isDay(w?.week) ? { week: mondayOf(w.week), learned: text(w.learned), idea: line(w.idea, 1000), used: text(w.used), next: text(w.next), updated: stamp(w.updated) } : null; }
export function cleanGoals(g) { const out = {}; for (const k of Object.keys(GOALS)) if (whole(g?.[k], 9999)) out[k] = whole(g[k], k.startsWith('books') ? 500 : 1440); return out; }
export function cleanData(d) {
  const once = (items, key) => [...new Map(items.filter(Boolean).map((x) => [x[key], x])).values()];
  const books = once(list(d?.books, 5000).map(cleanBook), 'id'), have = new Set(books.map((b) => b.id));
  return { books, entries: once(list(d?.entries, 50000).map(cleanEntry), 'id').filter((e) => have.has(e.bookId)), weeks: once(list(d?.weeks, 5000).map(cleanWeek), 'week'), goals: cleanGoals(d?.goals) };
}
export const empty = () => ({ books: [], entries: [], weeks: [], goals: {} });

// ---- pages and progress
export const pagesIn = (e) => (e.from && e.to ? e.to - e.from + 1 : 0);
export const percent = (b) => (b.pages ? Math.min(100, Math.floor((b.page / b.pages) * 100)) : 0);
export const entriesOf = (d, bookId) => d.entries.filter((e) => e.bookId === bookId).sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : a.added - b.added));
export function speed(entries) { const t = entries.filter((e) => e.minutes && pagesIn(e)); const min = t.reduce((n, e) => n + e.minutes, 0), pg = t.reduce((n, e) => n + pagesIn(e), 0); return min ? Math.round((pg / min) * 60) : 0; }
export function minutesLeft(b, entries) { const s = speed(entries); return s && b.pages > b.page ? Math.round(((b.pages - b.page) / s) * 60) : 0; }
/** The page a book is on, after one of its entries changed (old = that entry before). A page typed by hand further on is kept. */
export function pageAfter(b, entries, old) {
  if (b.status === 'finished') return b.page;
  const from = old?.to && old.to === b.page ? Math.max(0, old.from - 1) : b.page, p = Math.max(from, ...entries.map((e) => e.to));
  return b.pages ? Math.min(p, b.pages) : p;
}
export const lesson = (e) => { if (e.main) return e.main; const s = [e.learned, ...e.ideas.map((i) => i.t), e.thoughts, ...e.quotes.map((q) => q.t)].find((t) => t.trim())?.trim() ?? ''; const first = s.split(/(?<=[.!?])\s|\n/)[0]; return first.length > 110 ? first.slice(0, 107).replace(/\s+\S*$/, '') + '...' : first; };

// ---- stamps
export const stampDays = (d) => new Set(d.entries.map((e) => e.date));
/** Days in a row, up to today. Before you read today, yesterday still counts. */
export function streak(days, today) { let n = 0, at = days.has(today) ? today : addDays(today, -1); while (days.has(at)) { n++; at = addDays(at, -1); } return n; }

// ---- goals and numbers
export const finishedIn = (d, prefix) => d.books.filter((b) => b.status === 'finished' && b.finish.startsWith(prefix)).sort((a, b) => (a.finish < b.finish ? -1 : 1));
export function goalNow(d, kind, today) {
  if (kind === 'booksYear') return finishedIn(d, today.slice(0, 4)).length;
  if (kind === 'booksMonth') return finishedIn(d, today.slice(0, 7)).length;
  return d.entries.filter((e) => e.date === today).reduce((n, e) => n + (kind === 'pagesDay' ? pagesIn(e) : e.minutes), 0);
}
export function yearNumbers(d, year) {
  const y = String(year), done = finishedIn(d, y), mine = d.entries.filter((e) => e.date.startsWith(y));
  let pages = mine.reduce((n, e) => n + pagesIn(e), 0);
  for (const b of done) pages += Math.max(0, b.pages - entriesOf(d, b.id).reduce((n, e) => n + pagesIn(e), 0)); // read without writing it down
  const sized = done.filter((b) => b.pages), topics = new Map();
  for (const b of done) if (b.topic) topics.set(b.topic, (topics.get(b.topic) ?? 0) + 1);
  return {
    finished: done.length, pages, average: sized.length ? Math.round(sized.reduce((n, b) => n + b.pages, 0) / sized.length) : 0, days: new Set(mine.map((e) => e.date)).size, minutes: mine.reduce((n, e) => n + e.minutes, 0),
    months: Array.from({ length: 12 }, (_, i) => done.filter((b) => Number(b.finish.slice(5, 7)) === i + 1).length), topics: [...topics].sort((a, b) => b[1] - a[1]),
  };
}
export const years = (d, today) => uniq([today, ...d.entries.map((e) => e.date), ...d.books.map((b) => b.finish)].filter(Boolean).map((s) => s.slice(0, 4))).sort();

// ---- knowledge: every idea, quote, plan and lesson in one list
export function knowledge(d) {
  const out = [], book = new Map(d.books.map((b) => [b.id, b]));
  const put = (kind, t, b, e, more = {}) => { if (t.trim()) out.push({ kind, t: t.trim(), bookId: b.id, entryId: e?.id ?? '', date: e?.date ?? b.finish, topics: uniq([...(e?.topics ?? []), b.topic].filter(Boolean)), ...more }); };
  for (const e of [...d.entries].sort((a, b) => (a.date < b.date ? 1 : -1))) {
    const b = book.get(e.bookId); if (!b) continue;
    e.ideas.forEach((x) => put('idea', x.t, b, e, { mark: x.mark, page: e.to }));
    e.quotes.forEach((x) => put('quote', x.t, b, e, { page: x.page }));
    put('plan', e.plan, b, e, { done: e.planDone });
    put('note', e.main, b, e); put('note', e.learned, b, e); put('note', e.thoughts, b, e);
  }
  for (const b of d.books) { put('idea', b.after.learned, b); put('idea', b.after.belief, b); put('plan', b.after.change, b); put('note', b.review, b); }
  return out;
}
const STOP = new Set('a an the of and or in on to is are was were be have has had i my me we our you your it its this that what which who how why when did do does about from with for all learn learned know tell show saya aku yang dan atau di ke dari pada apa itu ini ada telah sudah tentang mana siapa bagaimana kenapa bila untuk dengan semua belajar pelajari tahu dalam adalah ialah'.split(' '));
const plain = (s) => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
export const words = (q) => { const all = plain(q).split(/[^\p{L}\p{N}]+/u).filter(Boolean), good = all.filter((w) => !STOP.has(w)); return uniq(good.length ? good : all); };
const has = (hay, w) => hay.includes(w) || (w.length > 4 && w.endsWith('s') && hay.includes(w.slice(0, -1)));
/** Scores 0 when nothing fits. Words in the text count more than words in the title or topic. */
export function score(query, main, around = '') { const m = plain(main), a = plain(around); let n = 0; for (const w of words(query)) n += has(m, w) ? 3 : has(a, w) ? 1 : 0; return n; }
export function find(items, query, main, around) {
  if (!words(query).length) return items;
  return items.map((x, i) => [score(query, main(x), around(x)), i, x]).filter((x) => x[0]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).map((x) => x[2]);
}

// ---- backups
export const packBackup = (data, pics, now) => JSON.stringify({ app: 'buku', v: 1, saved: now, data, pics });
export function openBackup(raw) {
  let j; try { j = JSON.parse(raw); } catch { return null; }
  if (j?.app !== 'buku' || !j.data || typeof j.data !== 'object') return null;
  const pics = {}; for (const [k, v] of Object.entries(j.pics ?? {})) if (ID.test(k) && typeof v === 'string' && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(v)) pics[k] = v;
  return { data: cleanData(j.data), pics };
}
/** Puts a backup into what is on the phone. The newest copy of each thing wins and nothing newer is lost. */
export function merge(mine, theirs) {
  const by = (a, b, key) => { const m = new Map(a.map((x) => [x[key], x])); for (const x of b) if (!m.has(x[key]) || x.updated > m.get(x[key]).updated) m.set(x[key], x); return [...m.values()]; };
  return cleanData({ books: by(mine.books, theirs.books, 'id'), entries: by(mine.entries, theirs.entries, 'id'), weeks: by(mine.weeks, theirs.weeks, 'week'), goals: { ...theirs.goals, ...mine.goals } });
}

// ---- book search answers, in one shape
export function fromOpenLibrary(j) {
  return list(j?.docs, 20).map((x) => ({ title: line(x.title), author: line(list(x.author_name)[0]), pages: whole(x.number_of_pages_median, 20000), isbn: line(list(x.isbn)[0], 20), publisher: line(list(x.publisher)[0], 120), cover: whole(x.cover_i, 1e12) ? { url: `https://covers.openlibrary.org/b/id/${whole(x.cover_i, 1e12)}-L.jpg` } : null })).filter((x) => x.title);
}
export function fromGoogle(j) {
  return list(j?.items, 20).map(({ volumeInfo: x = {} }) => ({ title: line([x.title, x.subtitle].filter(Boolean).join(': ')), author: line(list(x.authors)[0]), pages: whole(x.pageCount, 20000), isbn: line(list(x.industryIdentifiers).at(-1)?.identifier, 20), publisher: line(x.publisher, 120), about: text(x.description, 4000), cover: httpsUrl(x.imageLinks?.thumbnail) ? { url: httpsUrl(x.imageLinks.thumbnail) } : null })).filter((x) => x.title);
}
