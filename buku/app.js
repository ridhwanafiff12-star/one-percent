import * as C from './core.js';
import { speak, LANGS } from './words.js';
import * as store from './store.js';

const $ = (id) => document.getElementById(id), app = $('app'), nav = $('nav');
let D = C.empty(), S = {}, drafts = {}, L = speak('en'), t = L.t, today = C.dayOf(new Date());

// ---- safe HTML: every value is made harmless unless it was built with h``
class Safe { constructor(s) { this.s = s; } toString() { return this.s; } }
const esc = (v) => String(v).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const out = (v) => (v instanceof Safe ? v.s : Array.isArray(v) ? v.map(out).join('') : v === null || v === undefined || v === false || v === true ? '' : esc(v));
// nosemgrep: insecure-document-method, insecure-innerhtml - the only place that writes HTML, and out() makes everything safe
const put = (el, x) => { el.innerHTML = out(x); };
const h = (s, ...v) => new Safe(s.reduce((a, x, i) => a + (typeof v[i - 1] === 'boolean' && s[i - 1].endsWith('="') ? v[i - 1] : out(v[i - 1])) + x));

// ---- small pieces
const ICON = { home: 'M4 11l8-7 8 7v9H4zM10 20v-6h4v6', books: 'M4 4h5v16H4zM9 4h5v16H9zM14.5 5l4.500-1 3 15-4.500 1z', journal: 'M4 5h16v15H4zM4 10h16M9 5V3M15 5V3M8 15h5', knowledge: 'M7 3h10v18l-5-4-5 4z', progress: 'M5 20v-7M12 20V4M19 20v-10M3 20h18', gear: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.500v5M9 14.500v5', prev: 'M15 5l-7 7 7 7', next: 'M9 5l7 7-7 7' };
const icon = (n, z = 24) => h`<svg width="${z}" height="${z}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
const turn = (s) => { let n = 7; for (const c of s) n = (n * 31 + c.charCodeAt(0)) % 997; return [-4, 3, -2, 4, 2, -3, 1.5][n % 7]; };
const stamp = (day, boxed) => { const x = L.stamp(day); return h`<span class="st ${boxed ? 'boxed' : ''}" style="--r:${boxed ? -5 : turn(day)}deg">${x.d} ${x.m}${boxed ? ` ${x.y}` : ''}</span>`; };
const stamp2 = (day, flat) => { const x = L.stamp(day); return h`<span class="st2" style="--r:${flat ? 0 : turn(day)}deg"><b>${x.d}</b><i>${x.m}</i></span>`; };
const book = (id) => D.books.find((b) => b.id === id);
const byDay = (a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : b.added - a.added);
const entryFor = (bookId, date) => D.entries.find((e) => e.bookId === bookId && e.date === date);
const reading = () => D.books.filter((b) => b.status === 'reading').map((b) => [D.entries.reduce((m, e) => (e.bookId === b.id && e.date > m ? e.date : m), ''), b]).sort((a, b) => (a[0] < b[0] ? 1 : a[0] > b[0] ? -1 : b[1].added - a[1].added)).map((x) => x[1]);
const urls = new Map(); // pictures already opened
const picUrl = async (id) => { if (!urls.has(id)) { const blob = await store.pic(id); urls.set(id, blob ? URL.createObjectURL(blob) : ''); } return urls.get(id); };
function cover(b, w, tiny = w && w < 80) {
  let k = 0; for (const c of b.title) k = (k * 33 + c.charCodeAt(0)) % 9973; const long = Math.max(...b.title.split(/\s+/).map((x) => x.length)), size = Math.max(9, Math.min(29, 150 / Math.max(5, long), 118 / Math.sqrt(b.title.length)));
  const c = b.cover, src = c?.pic ? h`data-pic="${c.pic}"` : c?.url ? h`src="${c.url}" referrerpolicy="no-referrer"` : null;
  return h`<span class="cov k${k % 8} ${tiny ? 'tiny' : ''}" ${w ? h`style="--w:${w}px"` : ''}><b style="font-size:${size.toFixed(1)}cqw">${b.title}</b><i>${b.author}</i>${src ? h`<img alt="" ${src}>` : ''}</span>`;
}
const field = (name, label, value, attrs = '', wide = true) => h`<label class="f"><span>${label}</span><input class="in" data-f="${name}" value="${value || ''}" ${attrs}></label>`;
const NUMBER = h`type="text" inputmode="numeric" pattern="[0-9]*" maxlength="5" autocomplete="off"`;
const pick = (name, label, value, options, hide) => h`<label class="f"><span ${hide ? h`hidden` : ''}>${label}</span><select class="in" data-f="${name}" aria-label="${label}">${options.map(([v, x]) => h`<option value="${v}" ${v === value ? h`selected` : ''}>${x}</option>`)}</select></label>`;
const question = (name, label, value, hint = '', cls = '') => h`<label class="q ${cls}"><span>${label}</span><textarea data-f="${name}" class="${cls === 'xl' ? 'big' : ''}" placeholder="${hint}">${value}</textarea></label>`;
const bar = (left, href, right) => h`<div class="bar"><a href="${href}">${left}</a>${right || ''}</div>`;
const nothing = (title, text, more) => h`<div class="none"><h2>${title}</h2>${text ? h`<p class="small">${text}</p>` : ''}${more || ''}</div>`;
const topicList = (extra = []) => [...new Set([...C.TOPICS, ...D.books.map((b) => b.topic), ...D.entries.flatMap((e) => e.topics), ...extra])].filter(Boolean);
const mainLine = (e) => C.lesson(e) || t('justRead');
const track = (b) => h`<div class="track"><i style="width:${C.percent(b)}%"></i></div>`;
const pageText = (b) => (b.pages ? t('pageOf', { a: b.page, b: b.pages }) : t('pageAt', { a: b.page }));

// ---- messages and questions
let toastTimer;
function toast(text) { const el = $('toast'); el.textContent = text; el.classList.add('on'); clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove('on'), 4500); }
function dialog(body) { const d = $('ask'); put(d, body); d.showModal(); return new Promise((ok) => { d.onclose = () => { ok(d.returnValue); d.returnValue = ''; }; }); }
const sure = async (text, yes) => (await dialog(h`<form method="dialog"><p>${text}</p><div class="btns"><button class="btn alt" value="">${t('cancel')}</button><button class="btn bad" value="yes">${yes}</button></div></form>`)) === 'yes';

// ---- saving: first on the phone, then on the screen
const channel = 'BroadcastChannel' in self ? new BroadcastChannel('buku') : null;
const WHERE = { books: 'id', entries: 'id', weeks: 'week' };
async function save(changes) {
  try { await store.write(changes); } catch { toast(t('saveFail')); return false; }
  for (const [s, v, key] of changes) {
    if (WHERE[s]) { const k = WHERE[s], id = v === null ? key : v[k], i = D[s].findIndex((x) => x[k] === id); if (v === null) { if (i >= 0) D[s].splice(i, 1); } else if (i >= 0) D[s][i] = v; else D[s].push(v); }
    else if (s === 'kv') { if (key === 'goals') D.goals = v; if (key === 'settings') S = v; if (key === 'drafts') drafts = v; }
  }
  channel?.postMessage('changed'); navigator.storage?.persist?.().catch(() => {}); return true;
}
const keep = (more) => save([['kv', { ...S, ...more }, 'settings']]);
const now = () => Date.now();
let draftTimer;
function keepDraft() { clearTimeout(draftTimer); const w = W; draftTimer = setTimeout(() => { if (w && w === W) flushDraft(); }, 400); }
function flushDraft() { clearTimeout(draftTimer); if (!W?.touched) return; const all = Object.entries({ ...drafts, [W.key]: { ...W.e, at: now() } }).sort((a, b) => b[1].at - a[1].at).slice(0, 20); drafts = Object.fromEntries(all); store.write([['kv', drafts, 'drafts']]).catch(() => {}); }
const withoutDraft = (key) => { const { [key]: _, ...rest } = drafts; return ['kv', rest, 'drafts']; };

// ---- pictures
async function shrink(file, max) {
  const img = await createImageBitmap(file, { imageOrientation: 'from-image' }), k = Math.min(1, max / Math.max(img.width, img.height)), c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(img.width * k)); c.height = Math.max(1, Math.round(img.height * k)); const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(img, 0, 0, c.width, c.height); img.close();
  return new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(new Error('picture'))), 'image/jpeg', 0.82));
}
const choose = (accept, many) => new Promise((ok) => { const f = $('file'); f.accept = accept; f.multiple = !!many; f.value = ''; f.onchange = () => ok([...f.files]); f.oncancel = () => ok([]); f.click(); });
async function addPics(max, many) { const ids = []; for (const file of await choose('image/*', many)) { try { const id = C.newId(); await store.write([['pics', await shrink(file, max), id]]); ids.push(id); } catch { toast(t('errPic')); } } return ids; }

// ---- screens
const V = {};
let homeAt = '';
V.home = () => {
  if (!D.books.length) return h`<main class="welcome"><div class="between"><span class="st" style="--r:-4deg">BUKU</span><div class="chips">${Object.entries(LANGS).map(([k, v]) => h`<button class="chip" data-do="lang" data-v="${k}" aria-pressed="${k === L.lang}">${v}</button>`)}</div></div>
    <div class="paper col" style="padding:26px 20px"><h1 tabindex="-1">${t('hi')}</h1><p>${t('hiText')}</p>${slip()}</div>
    <div class="col"><a class="btn" href="#/add">${t('firstBook')}</a><button class="btn alt" data-do="restore">${t('haveBackup')}</button></div><p class="small">${t('onlyHere')}</p></main>`;
  const list = reading(), i = Math.max(0, list.findIndex((b) => b.id === homeAt)), b = list[i], n = list.length;
  const gear = h`<a class="gear" href="#/settings" aria-label="${t('settings')}">${icon('gear', 26)}</a>`;
  const pages = C.goalNow(D, 'pagesDay', today), days = C.stampDays(D), read = days.has(today);
  const idea = C.knowledge(D).filter((x) => x.mark), one = idea[Math.floor(C.daysBetween('2026-01-01', today) % (idea.length || 1))] ?? idea[0];
  const side = (x, c) => h`<button class="side ${c}" data-do="turn" data-v="${x.id}" aria-label="${t('otherBook', { b: x.title })}">${cover(x)}</button>`;
  const mine = b && entryFor(b.id, today);
  return h`${b ? h`<div class="stage c${b.card}" data-swipe>${gear}${n > 1 ? side(list[(i + 1) % n], 'r') : ''}${n > 2 ? side(list[(i - 1 + n) % n], 'l') : ''}<a class="mid" href="#/book/${b.id}" aria-label="${t('openBook', { b: b.title })}">${cover(b)}</a></div>` : h`<div class="stage c0" style="height:calc(70px + env(safe-area-inset-top))">${gear}</div>`}
  <main style="padding-top:20px">${b ? h`<div class="col"><div class="between" style="align-items:baseline"><h1 tabindex="-1" style="font-size:1.7rem">${b.title}</h1>${b.pages ? h`<b>${C.percent(b)}%</b>` : ''}</div>${b.pages ? track(b) : ''}<p class="small">${pageText(b)}. ${pages ? t('today1', { n: L.count(pages, 'page') }) : read ? '' : t('notToday')}</p></div>` : h`<h1 tabindex="-1">${t('noReading')}</h1><p>${t('noReadingText')}</p>`}
    <section class="paper c${b?.card ?? 0} col"><div class="between mono" style="font-size:1rem"><span>${t('daysRead')}</span><span>${t('inRow', { n: L.count(C.streak(days, today), 'day') })}</span></div>${slip(b)}
    ${b ? h`<a class="btn" href="${mine ? `#/entry/${mine.id}` : `#/write/${b.id}/${today}`}">${mine ? t('openToday') : read ? t('writeAbout') : t('stampToday')}</a>` : h`<a class="btn" href="#/books">${t('myBooks')}</a>`}</section>
    ${one ? h`<section class="col"><h2>${t('remember')}</h2><p style="font-weight:600;line-height:1.55"><span class="hl">${one.t}</span></p><a class="between small" style="min-height:44px" href="${one.entryId ? `#/entry/${one.entryId}` : `#/book/${one.bookId}`}"><span>${t('fromBook', { b: book(one.bookId).title })}</span>${one.date ? stamp(one.date) : ''}</a></section>` : ''}
    ${backupNudge()}</main>`;
};
function slip(b) {
  const days = C.stampDays(D);
  return h`<div class="slip">${Array.from({ length: 8 }, (_, i) => C.addDays(today, i - 7)).map((d) => {
    if (days.has(d)) return h`<a href="#/journal/${d}" aria-label="${L.date(d)}">${stamp2(d)}</a>`;
    if (d === today) return b ? h`<a class="now" href="#/write/${b.id}/${d}" aria-label="${t('stampToday')}"><span>${stamp2(d, true)}</span></a>` : h`<span class="now"><span>${stamp2(d, true)}</span></span>`;
    return h`<span>${L.stamp(d).d}</span>`;
  })}</div>`;
}
function backupNudge() {
  const newer = D.entries.filter((e) => e.updated > (S.backup || 0)).length; if (newer < 5 || (S.backup && now() - S.backup < 7 * 864e5)) return '';
  return h`<section class="none"><p><b>${S.backup ? t('saveBackupNow', { n: L.count(Math.floor((now() - S.backup) / 864e5), 'day') }) : t('noBackupYet')}</b></p><p class="small">${t('backupWhy')}</p><button class="btn alt" data-do="backup">${t('saveBackup')}</button></section>`;
}

// writing: W is the entry being written
let W = null;
V.write = (id, date) => {
  const b = book(id); if (!b) return V.lost(); const d = C.isDay(date) && date <= today ? date : today, key = `${id}|${d}`;
  if (W?.key !== key) {
    const old = entryFor(id, d), kept = drafts[key] && C.cleanEntry(drafts[key]);
    W = { key, old, bookId: id, e: structuredClone(kept ?? old ?? { id: C.newId(), bookId: id, date: d, chapter: '', from: b.page && b.page !== b.pages ? b.page + 1 : 1, to: 0, minutes: 0, main: '', learned: '', thoughts: '', ideas: [], plan: '', planDone: false, quotes: [], pics: [], topics: b.topic ? [b.topic] : [], added: now() }), touched: !!kept, open: new Set(), errors: {} };
    if (old) W.e.id = old.id; if (kept) setTimeout(() => toast(t('draftBack')));
    for (const k of ['ideas', 'quotes']) W.e[k].push({ t: '', mark: true, page: 0 });
  }
  const e = W.e, er = W.errors, filled = (k) => e[k].filter((x) => x.t.trim()).length;
  const fold = (k, title, value, body) => h`<details data-k="${k}" ${W.open.has(k) ? h`open` : ''}><summary>${title}<span class="${value ? '' : 'a'}">${value || t('add')}</span></summary><div class="in-d">${body}</div></details>`;
  const bad = (k) => (er[k] ? h`aria-invalid="true" aria-describedby="err"` : '');
  return h`<main data-form="write">${bar(t('cancel'), W.old ? `#/entry/${W.old.id}` : `#/book/${id}`)}<div class="bk">${cover(b, 42)}<div class="grow"><h1 tabindex="-1" style="font-size:1.06rem;letter-spacing:0;line-height:1.3">${b.title}</h1><span class="small">${L.weekday(d)}, ${L.date(d)}</span></div></div>
    <div class="col"><div class="three">${field('from', t('fromPage'), e.from, h`${NUMBER} ${bad('from')}`)}${field('to', t('toPage'), e.to, h`${NUMBER} ${bad('to')}`)}${field('minutes', t('minutes'), e.minutes, NUMBER)}</div>${Object.keys(er).length ? h`<p class="err" id="err" role="alert">${Object.values(er)[0]}</p>` : ''}</div>
    ${question('learned', d === today ? t('whatLearned') : t('whatLearnedThen'), e.learned, t('ownWords'), 'xl')}
    <div class="adds">
      ${fold('main', t('mainLesson'), e.main, h`<input class="in" data-f="main" maxlength="160" value="${e.main}" placeholder="${t('mainHint')}" aria-label="${t('mainLesson')}">`)}
      ${fold('thoughts', t('thoughts'), e.thoughts && '✓', h`<textarea data-f="thoughts" placeholder="${t('thoughtsHint')}" aria-label="${t('thoughts')}">${e.thoughts}</textarea>`)}
      ${fold('ideas', t('takeaway'), filled('ideas') || '', h`${e.ideas.map((x, i) => h`<div><textarea data-f="ideas.${i}.t" placeholder="${t('takeawayHint')}" aria-label="${t('takeaway')} ${i + 1}">${x.t}</textarea><label class="check"><input type="checkbox" data-f="ideas.${i}.mark" ${x.mark ? h`checked` : ''}><span class="${x.mark ? 'hl' : 'no'}">${t('mark')}</span></label></div>`)}<button class="link" data-do="addTo" data-v="ideas">${t('another')}</button>`)}
      ${fold('plan', t('plan'), e.plan && '✓', h`<textarea data-f="plan" placeholder="${t('planHint')}" aria-label="${t('plan')}">${e.plan}</textarea>`)}
      ${fold('quotes', t('quote'), filled('quotes') || '', h`${e.quotes.map((x, i) => h`<div class="item"><textarea class="grow" data-f="quotes.${i}.t" placeholder="${t('quoteHint')}" aria-label="${t('quote')} ${i + 1}">${x.t}</textarea><input class="in" data-f="quotes.${i}.page" value="${x.page || ''}" placeholder="${t('page')}" aria-label="${t('page')} ${i + 1}" ${NUMBER}></div>`)}<button class="link" data-do="addTo" data-v="quotes">${t('another')}</button>`)}
      ${fold('pics', t('pictures'), e.pics.length || '', h`${pictures(e.pics, true)}<button class="btn alt sm" data-do="pics">${t('addPicture')}</button>`)}
      ${fold('topics', t('topics'), e.topics.map(L.topic).join(', '), h`<div class="chips">${topicList(e.topics).map((k) => h`<button class="chip" data-do="topic" data-v="${k}" aria-pressed="${e.topics.includes(k)}">${L.topic(k)}</button>`)}</div><div class="item"><input class="in grow" id="newTopic" maxlength="40" placeholder="${t('newTopic')}" aria-label="${t('newTopic')}"><button class="btn alt sm" data-do="newTopic">${t('add')}</button></div>`)}
      ${fold('more', `${t('chapter')}, ${t('day').toLowerCase()}`, e.chapter || L.date(d, false), h`<div class="two">${field('chapter', t('chapter'), e.chapter, h`maxlength="80"`)}<label class="f"><span>${t('day')}</span><input class="in" type="date" id="writeDay" max="${today}" value="${d}"></label></div>`)}
    </div>
    <div class="sticky"><button class="go c${b.card}" style="color:var(--navy)" data-do="stamp"><span>${W.old ? t('saveEntry') : t('stampSave')}</span><span class="dash"><span class="dashed" style="display:block;padding:8px 8px 4px;--red:#be1630"><span class="st" style="font-size:1.15rem">${L.stamp(d).d} ${L.stamp(d).m}</span></span></span></button></div></main>`;
};
const pictures = (ids, edit) => (ids.length ? h`<div class="pics">${ids.map((id, i) => h`<figure>${edit ? h`<img data-pic="${id}" alt="${t('picture', { n: i + 1 })}"><button class="x" data-do="dropPic" data-v="${id}" aria-label="${t('remove')}: ${t('picture', { n: i + 1 })}"><span>×</span></button>` : h`<a href="#" data-do="view" data-v="${id}"><img data-pic="${id}" alt="${t('picture', { n: i + 1 })}"></a>`}</figure>`)}</div>` : '');
V.stamped = (id) => {
  const e = D.entries.find((x) => x.id === id), b = e && book(e.bookId); if (!b) return V.lost(); const x = L.stamp(e.date), n = C.streak(C.stampDays(D), today), last = b.pages && b.page >= b.pages && b.status === 'reading';
  return h`<main class="press c${b.card}" style="color:var(--navy);--blue:#1c3fa8;--on:#fff"><div class="slab"><div class="bk">${cover(b, 42)}<div class="grow"><b>${b.title}</b><span class="small">${range(e)}</span></div></div><div class="hit1"><span class="bigst">${x.d} ${x.m} ${x.y}</span></div>${C.lesson(e) ? h`<p class="pen" style="font-size:1.95rem;text-align:center">${C.lesson(e)}</p>` : ''}</div>
    <div class="col"><h1 tabindex="-1">${e.date === today && n > 1 ? t('dayN', { n }) : t('stampedOk')}</h1><p>${last ? t('stampLast') : e.date === today ? t('stampNext') : ''}</p></div><div class="col" style="margin-top:auto">${last ? h`<a class="btn" href="#/finish/${b.id}">${t('finishBook')}</a>` : h`<a class="btn" href="#/journal">${t('seeJournal')}</a>`}<a class="btn alt" href="#/">${t('toHome')}</a></div></main>`;
};
const range = (e) => (C.pagesIn(e) ? t('range', { a: e.from, b: e.to }) : e.to ? t('pageAt', { a: e.to }) : L.date(e.date));

V.entry = (id) => {
  const e = D.entries.find((x) => x.id === id), b = e && book(e.bookId); if (!b) return V.lost(); const all = C.entriesOf(D, b.id), i = all.indexOf(e), part = (title, x) => x && h`<section class="col" style="gap:6px"><h2>${title}</h2>${x}</section>`;
  return h`<main>${bar(b.title, `#/book/${b.id}`, h`<a href="#/write/${b.id}/${e.date}">${t('edit')}</a>`)}<div class="between"><div class="small">${e.chapter ? h`<div>${/^\d/.test(e.chapter) ? `${t('chapter')} ` : ''}${e.chapter}</div>` : ''}${e.to || e.from ? h`<div>${range(e)}</div>` : ''}${e.minutes ? h`<div>${L.time(e.minutes)}</div>` : ''}</div>${stamp(e.date, true)}</div>
    <h1 tabindex="-1">${mainLine(e)}</h1>${e.learned.trim() && e.learned.trim() !== C.lesson(e) ? h`<p class="pre">${e.learned}</p>` : ''}${part(t('thoughts'), e.thoughts.trim() && h`<p class="pre">${e.thoughts}</p>`)}
    ${e.ideas.length ? part(t('takeaway'), h`<ul class="col">${e.ideas.map((x) => h`<li style="font-size:1.25rem;line-height:1.5;font-weight:700"><span class="${x.mark ? 'hl' : ''}">${x.t}</span></li>`)}</ul>`) : ''}
    ${part(t('plan'), e.plan && planBox(e.id, e.plan, e.planDone))}${e.quotes.length ? part(t('quotes'), h`<ul class="col">${e.quotes.map((q) => quoteText(q))}</ul>`) : ''}${e.pics.length ? part(t('pictures'), pictures(e.pics)) : ''}
    ${e.topics.length ? h`<p class="small">${t('topics')}: ${e.topics.map(L.topic).join(', ')}</p>` : ''}
    <div class="between" style="border-top:1px solid var(--line);padding-top:6px">${[all[i - 1], all[i + 1]].map((x) => (x ? h`<a class="link" href="#/entry/${x.id}">${L.date(x.date, false)}</a>` : h`<span></span>`))}</div><button class="link" style="color:var(--err)" data-do="delEntry" data-v="${e.id}">${t('delEntry')}</button></main>`;
};
const planBox = (id, text, on) => h`<label class="check"><input type="checkbox" data-plan="${id}" ${on ? h`checked` : ''}><span>${text}</span></label>`;
const quoteText = (q) => h`<li><p class="pre">“${q.t}”</p>${q.page ? h`<p class="small">${t('pageAt', { a: q.page })}</p>` : ''}</li>`;

// books
const F = { books: { q: '', tab: 'all', sort: 'new' }, journal: { q: '', book: '', topic: '', n: 40 }, know: { q: '', tab: 'all', topic: '', n: 40 }, year: '', month: '' };
const finder = (id, hint, v) => h`<input class="in" type="search" id="${id}" data-find value="${v}" placeholder="${hint}" aria-label="${hint}" autocomplete="off" enterkeyhint="search">`;
const under = (b) => (b.status === 'reading' ? (b.pages ? `${C.percent(b)}%` : t('pageAt', { a: b.page })) : b.status === 'finished' && D.entries.some((e) => e.bookId === b.id) ? L.count(new Set(C.entriesOf(D, b.id).map((e) => e.date)).size, 'stamp') : b.author);
const shelf = (books) => h`<div class="grid">${books.map((b) => h`<a href="#/book/${b.id}" aria-label="${b.title}">${cover(b)}<span>${under(b)}</span></a>`)}</div>`;
V.books = () => {
  const f = F.books, n = (s) => D.books.filter((b) => b.status === s).length;
  return h`<main><div class="between"><h1 tabindex="-1">${t('myBooks')}</h1><a class="btn sm" href="#/add">${t('addBook')}</a></div>${finder('booksQ', t('findBook'), f.q)}
    <div class="tabs" role="tablist">${['all', ...C.STATUS].map((s) => h`<button role="tab" data-do="tab" data-v="books.${s}" aria-selected="${f.tab === s}">${s === 'all' ? t('all') : `${t(`st_${s}`)} ${n(s)}`}</button>`)}</div><div id="list" class="col" style="gap:24px">${V.booksList()}</div></main>`;
};
V.booksList = () => {
  const f = F.books, order = { new: (a, b) => b.added - a.added, title: (a, b) => a.title.localeCompare(b.title), author: (a, b) => a.author.localeCompare(b.author) }[f.sort];
  const got = C.find(D.books.filter((b) => f.tab === 'all' || b.status === f.tab).sort(order), f.q, (b) => `${b.title} ${b.author} ${b.isbn}`, (b) => `${L.topicWords(b.topic)} ${b.publisher}`);
  const sort = D.books.length > 3 ? h`<div class="two"><span class="lab" style="align-self:center">${t('sort')}</span>${pick('sort', t('sort'), f.sort, ['new', 'title', 'author'].map((k) => [k, t(`so_${k}`)]), true)}</div>` : '';
  if (!got.length) return f.q ? nothing(t('noMatch', { q: f.q }), t('noMatchText')) : nothing(t('noBooks'), '', h`<a class="btn alt" href="#/add">${t('addBook')}</a>`);
  return h`${f.q || f.tab !== 'all' ? shelf(got) : C.STATUS.map((s) => [s, got.filter((b) => b.status === s)]).filter((x) => x[1].length).map(([s, x]) => h`<section class="col" style="gap:14px"><h2>${t(`st_${s}`)}</h2>${shelf(x)}</section>`)}${sort}`;
};
let bookTab = 'journal';
V.book = (id) => {
  const b = book(id); if (!b) return V.lost(); const all = C.entriesOf(D, id), sp = C.speed(all), left = C.minutesLeft(b, all), mine = entryFor(id, today), quotes = all.flatMap((e) => e.quotes), end = b.status === 'finished';
  const body = { journal: () => (all.length ? h`<section class="paper c${b.card}" style="margin:0 -8px;padding:14px 12px"><div class="between" style="padding:0 2px 12px"><h2 class="mono" style="letter-spacing:0">${t('whatILearned')}</h2><span class="hole" aria-hidden="true"></span></div><div class="tab"><div class="hd mono"><span>${t('readOn')}</span><span>${L.lang === 'ms' ? 'M/s' : t('page')}</span><span>${t('mainL')}</span></div>${all.map((e) => h`<a href="#/entry/${e.id}"><span>${stamp(e.date)}</span><span>${e.to || ''}</span><span class="pen">${mainLine(e)}</span></a>`)}</div></section>` : nothing(t('noEntries'))),
    quotes: () => (quotes.length ? h`<ul class="col" style="gap:20px">${quotes.map(quoteText)}</ul>` : nothing(t('noQuotes'))),
    details: () => h`<div>${[[t('status'), t(`st_${b.status}`)], [t('topic'), b.topic && L.topic(b.topic)], [t('pages'), b.pages || ''], [t('started'), b.start && L.date(b.start)], [t('finished'), b.finish && L.date(b.finish)], [t('publisher'), b.publisher], [t('isbn'), b.isbn]].filter((x) => x[1]).map(([a, x]) => h`<div class="line"><span>${a}</span><b>${x}</b></div>`)}</div>
      ${['learned', 'belief', 'change'].some((k) => b.after[k]) ? h`<section class="col"><div class="between"><h2>${t('seeAnswers')}</h2><a class="link" href="#/finish/${id}">${t('edit')}</a></div>${['learned', 'belief', 'change'].filter((k) => b.after[k]).map((k) => h`<div><p class="small">${t(`f_${k}`)}</p><p class="pre">${b.after[k]}</p></div>`)}</section>` : ''}
      ${b.review ? h`<section class="col"><h2>${t('review')}</h2><p class="pre">${b.review}</p></section>` : ''}${b.about ? h`<section class="col"><h2>${t('about')}</h2><p class="small pre">${b.about}</p></section>` : ''}
      ${end ? '' : h`<a class="btn alt" href="#/finish/${id}">${t('finishBook')}</a>`}<button class="link" style="color:var(--err)" data-do="delBook" data-v="${id}">${t('delBook')}</button>` }[bookTab]();
  return h`<main>${bar(t('books'), '#/books', h`<a href="#/edit/${id}">${t('edit')}</a>`)}<div class="row" style="align-items:flex-end;gap:18px"><div style="position:relative">${cover(b, 124)}${end ? h`<span class="endst mini">${t('FINISHED')}${b.finish ? h`<br>${L.stamp(b.finish).d} ${L.stamp(b.finish).m} ${L.stamp(b.finish).y}` : ''}</span>` : ''}</div><div class="grow"><h1 tabindex="-1" style="font-size:${b.title.length > 34 ? 1.3 : 1.7}rem">${b.title}</h1><p class="small" style="margin-top:4px">${b.author}</p>${b.topic ? h`<p class="small">${L.topic(b.topic)}</p>` : ''}${b.status === 'want' ? '' : h`<p style="margin:12px 0 8px;font-size:1rem;font-weight:700">${pageText(b)}</p>${b.pages ? track(b) : ''}`}</div></div>
    ${sp && !end ? h`<p class="small">${t('speed', { n: sp })} ${left ? t('timeLeft', { t: L.time(left) }) : ''}</p>` : ''}
    ${end ? '' : b.status === 'reading' ? h`<div class="btns"><a class="btn" href="${mine ? `#/entry/${mine.id}` : `#/write/${id}/${today}`}">${mine ? t('openToday') : t('writeToday')}</a><button class="btn alt" data-do="updatePage" data-v="${id}">${t('updatePage')}</button></div>` : h`<button class="btn" data-do="startBook" data-v="${id}">${t('startReading')}</button>`}
    <div class="tabs" role="tablist">${['journal', 'quotes', 'details'].map((k) => h`<button role="tab" data-do="bookTab" data-v="${k}" aria-selected="${bookTab === k}">${t(k)}</button>`)}</div>${body}</main>`;
};

// add and edit a book
let B = null;
V.add = () => {
  if (B?.mode !== 'add') B = { mode: 'add', q: '', results: null, state: '', b: null, errors: {} };
  if (B.b) return V.bookForm();
  return h`<main>${bar(t('cancel'), D.books.length ? '#/books' : '#/')}<h1 tabindex="-1">${t('addBook')}</h1><form class="col" data-submit="lookup"><input class="in" type="search" id="lookQ" value="${B.q}" placeholder="${t('searchBook')}" aria-label="${t('searchBook')}" autocomplete="off" enterkeyhint="search"><button class="btn">${t('search')}</button><p class="small">${t('searchNote')}</p></form>
    <div id="found" aria-live="polite">${B.state === 'wait' ? h`<p>${t('searching')}</p>` : B.state === 'fail' ? h`<p class="err">${t('searchFail')}</p>` : B.results ? (B.results.length ? B.results.map((r, i) => h`<button class="res" data-do="take" data-v="${i}">${cover(r, 46)}<span class="grow"><b>${r.title}</b><span class="small" style="display:block">${[r.author, r.pages && L.count(r.pages, 'page')].filter(Boolean).join(', ')}</span></span></button>`) : h`<p>${t('searchNone')}</p>`) : ''}</div>
    <button class="btn alt" data-do="typeSelf">${t('typeSelf')}</button></main>`;
};
V.edit = (id) => { const b = book(id); if (!b) return V.lost(); if (B?.mode !== id) B = { mode: id, b: structuredClone(b), errors: {} }; return V.bookForm(); };
V.bookForm = () => {
  const b = B.b, e = B.errors, add = B.mode === 'add', bad = (k) => (e[k] ? h`aria-invalid="true" aria-describedby="err-${k}"` : ''), note = (k) => (e[k] ? h`<p class="err" id="err-${k}" role="alert">${e[k]}</p>` : '');
  return h`<main data-form="book">${bar(t('cancel'), add ? '#/books' : `#/book/${b.id}`)}<h1 tabindex="-1">${add ? t('addBook') : t('editBook')}</h1><div class="row" style="align-items:flex-end;gap:16px"><span id="preview">${cover({ ...b, title: b.title || t('bookTitle') }, 92)}</span><div class="col grow"><button class="btn alt sm" data-do="cover">${t('chooseCover')}</button>${b.cover ? h`<button class="link" data-do="noCover">${t('noCover')}</button>` : ''}</div></div>
    <div class="col">${field('title', t('bookTitle'), b.title, h`maxlength="300" autocomplete="off" ${bad('title')}`)}${note('title')}${field('author', t('author'), b.author, h`maxlength="300" autocomplete="off"`)}
    <div class="two">${pick('status', t('status'), b.status, C.STATUS.map((s) => [s, t(`st_${s}`)]))}${pick('topic', t('topic'), b.topic, [['', t('noTopic')], ...topicList([b.topic]).map((k) => [k, L.topic(k)])])}</div>
    <div class="two">${field('pages', t('pages'), b.pages, NUMBER)}${b.status === 'want' || b.status === 'finished' ? '' : field('page', t('pageNow'), b.page, h`${NUMBER} ${bad('page')}`)}</div>${note('page')}
    ${b.status === 'want' ? '' : h`<div class="two">${field('start', t('started'), b.start, h`type="date" max="${today}"`)}${b.status === 'finished' ? field('finish', t('finished'), b.finish, h`type="date" max="${today}" ${bad('finish')}`) : ''}</div>${note('finish')}`}
    <div class="two">${field('publisher', t('publisher'), b.publisher, h`maxlength="120"`)}${field('isbn', t('isbn'), b.isbn, h`maxlength="20" autocomplete="off"`)}</div></div>
    ${question('review', t('review'), b.review)}<button class="btn" data-do="saveBook">${t('saveBook')}</button></main>`;
};
async function lookup(q) {
  B.q = q.trim(); if (!B.q) return; B.state = 'wait'; B.results = null; render(true); const mine = B, get = async (u) => { const r = await fetch(u, { signal: AbortSignal.timeout(9000), credentials: 'omit', referrerPolicy: 'no-referrer' }); if (!r.ok) throw new Error(String(r.status)); return r.json(); };
  const enc = encodeURIComponent, isbn = B.q.replace(/[\s-]/g, ''), isIsbn = /^(\d{9}[\dXx]|\d{13})$/.test(isbn);
  let found = [], ok = 0;
  try { found = C.fromOpenLibrary(await get(`https://openlibrary.org/search.json?${isIsbn ? `isbn=${isbn}` : `q=${enc(B.q)}`}&limit=12&fields=title,author_name,number_of_pages_median,cover_i,isbn,publisher`)); ok++; } catch { /* try the next one */ }
  if (!found.length) try { found = C.fromGoogle(await get(`https://www.googleapis.com/books/v1/volumes?q=${isIsbn ? `isbn:${isbn}` : enc(B.q)}&maxResults=12`)); ok++; } catch { /* both failed */ }
  if (mine !== B || B.b) return; B.results = found; B.state = ok ? '' : 'fail'; render(true);
}
const blank = () => ({ id: C.newId(), title: '', author: '', pages: 0, page: 0, status: reading().length ? 'want' : 'reading', topic: '', start: '', finish: '', isbn: '', publisher: '', about: '', review: '', card: D.books.length % C.CARDS, cover: null, after: { learned: '', belief: '', change: '' }, added: now() });

// journal
V.journal = (day) => {
  const f = F.journal, wk = C.mondayOf(today), w = D.weeks.find((x) => x.week === wk), one = C.isDay(day) ? day : '';
  if (one) return h`<main>${bar(t('showAll'), '#/journal')}<h1 tabindex="-1">${L.weekday(one)}, ${L.date(one)}</h1><div>${dayRows(D.entries.filter((e) => e.date === one))}</div></main>`;
  const books = D.books.filter((b) => D.entries.some((e) => e.bookId === b.id)), topics = [...new Set(D.entries.flatMap((e) => e.topics))];
  return h`<main><h1 tabindex="-1">${t('diary')}</h1>${D.entries.length ? h`<div class="col">${finder('journalQ', t('searchWrote'), f.q)}<div class="two">${pick('jbook', t('allBooks'), f.book, [['', t('allBooks')], ...books.map((b) => [b.id, b.title])], true)}${pick('jtopic', t('allTopics'), f.topic, [['', t('allTopics')], ...topics.map((k) => [k, L.topic(k)])], true)}</div></div>
    <a class="week" href="#/week/${wk}"><span><b>${t('week')}</b><small>${w ? t('weekDone') : t('weekText')}</small></span>${stamp(C.addDays(wk, 6))}</a><div id="list">${V.journalList()}</div>` : nothing(t('diaryEmpty'), t('diaryEmptyText'), h`<a class="btn" href="#/">${t('home')}</a>`)}</main>`;
};
const dayRows = (entries) => { const days = Map.groupBy ? Map.groupBy(entries, (e) => e.date) : entries.reduce((m, e) => m.set(e.date, [...(m.get(e.date) ?? []), e]), new Map()); return [...days].map(([d, list]) => h`<section class="day"><h2><span style="position:absolute;clip-path:inset(50%)">${L.date(d)}</span><span aria-hidden="true">${stamp(d)}</span></h2><ul>${list.map((e) => { const b = book(e.bookId); return h`<li><a href="#/entry/${e.id}"><span class="grow"><b>${mainLine(e)}</b><span class="small">${b.title}</span></span>${cover(b, 38)}</a></li>`; })}</ul></section>`); };
V.journalList = () => {
  const f = F.journal, words = (e) => [e.main, e.learned, e.thoughts, e.plan, e.chapter, ...e.ideas.map((x) => x.t), ...e.quotes.map((x) => x.t)].join(' ');
  const got = C.find([...D.entries].filter((e) => (!f.book || e.bookId === f.book) && (!f.topic || e.topics.includes(f.topic))).sort(byDay), f.q, words, (e) => `${book(e.bookId).title} ${book(e.bookId).author} ${e.topics.map(L.topicWords).join(' ')}`).sort(byDay);
  if (!got.length) return nothing(f.q ? t('noMatch', { q: f.q }) : t('none'), t('noMatchText'));
  const show = got.slice(0, f.n); while (show.length < got.length && got[show.length].date === show.at(-1).date) show.push(got[show.length]);
  return h`${dayRows(show)}${show.length < got.length ? h`<button class="btn alt" data-do="more" data-v="journal">${t('more')}</button>` : ''}`;
};
let K = null; // the week being written
V.week = (day) => {
  const wk = C.mondayOf(C.isDay(day) && day <= today ? day : today); if (K?.week !== wk) K = { ...(D.weeks.find((x) => x.week === wk) ?? { week: wk, learned: '', idea: '', used: '', next: '' }) };
  const days = Array.from({ length: 7 }, (_, i) => C.addDays(wk, i)), mine = D.entries.filter((e) => e.date >= wk && e.date <= days[6]), read = C.stampDays(D), n = new Set(mine.map((e) => e.date)).size, ideas = [...new Set([...mine.flatMap((e) => (e.ideas.length ? e.ideas.map((x) => x.t) : [C.lesson(e)])), K.idea])].filter(Boolean);
  const later = C.addDays(wk, 7);
  return h`<main data-form="week">${bar(t('journal'), '#/journal')}<h1 tabindex="-1">${t('lookBack')}</h1><div class="col" style="gap:6px"><div class="between"><a class="arrow" href="#/week/${C.addDays(wk, -7)}" aria-label="${t('prevWeek')}">${icon('prev')}</a><b style="text-align:center;line-height:1.3">${L.date(wk, false)} – ${L.date(days[6])}</b>${later <= today ? h`<a class="arrow" href="#/week/${later}" aria-label="${t('nextWeek')}">${icon('next')}</a>` : h`<span class="arrow" aria-disabled="true">${icon('next')}</span>`}</div>
    <div class="wk">${days.map((d) => h`<span>${read.has(d) ? h`<span class="st" style="--r:${turn(d)}deg">${L.stamp(d).d}</span>` : L.stamp(d).d}</span>`)}</div></div><p class="small">${n ? t('weekSum', { a: L.count(n, 'day'), b: L.count(new Set(mine.map((e) => e.bookId)).size, 'book') }) : t('weekNone')}</p>
    ${question('learned', t('w_learned'), K.learned, t('ownWords'))}<fieldset class="col" style="border:0;margin:0;padding:0;gap:4px"><legend style="padding:0 0 6px"><h2>${t('w_idea')}</h2></legend>${ideas.length ? ideas.map((x, i) => h`<label class="check"><input type="radio" name="idea" data-f="idea" value="${x}" ${x === K.idea ? h`checked` : ''}><span class="${x === K.idea ? 'hl' : ''}">${x}</span></label>`) : h`<p class="small">${t('w_ideaNone')}</p>`}</fieldset>
    ${question('used', t('w_used'), K.used, t('w_usedHint'))}${question('next', t('w_next'), K.next, t('w_nextHint'))}<button class="btn" data-do="saveWeek">${t('stampWeek')}</button></main>`;
};
let E = null; // the end of a book
V.finish = (id) => {
  const b = book(id); if (!b) return V.lost(); if (E?.id !== id) E = { id, ...b.after, finish: b.finish || today }; const all = C.entriesOf(D, id), x = L.stamp(C.isDay(E.finish) ? E.finish : today);
  return h`<div class="stage c${b.card}" style="height:calc(330px + env(safe-area-inset-top))"><div class="mid" style="width:170px;margin-left:-85px;bottom:36px">${cover(b)}</div><span class="endst">${t('FINISHED')}<br><span id="endDay">${x.d} ${x.m} ${x.y}</span></span></div><main data-form="finish" style="padding-top:20px">${bar(t('cancel'), `#/book/${id}`)}<div class="col"><h1 tabindex="-1">${t('threeQ')}</h1><p class="small">${[b.start && L.count(Math.max(1, C.daysBetween(b.start, E.finish) + 1), 'day'), L.count(new Set(all.map((e) => e.date)).size, 'stamp')].filter(Boolean).join(', ')}</p></div>
    ${question('learned', t('f_learned'), E.learned, t('ownWords'))}${question('belief', t('f_belief'), E.belief, t('f_beliefHint'))}${question('change', t('f_change'), E.change, t('f_changeHint'))}${field('finish', t('finishDay'), E.finish, h`type="date" max="${today}" min="${b.start}"`)}<button class="btn" data-do="saveFinish">${t('saveKnow')}</button></main>`;
};

// knowledge
V.knowledge = () => {
  const f = F.know, all = C.knowledge(D), counts = new Map(); for (const x of all) if (x.kind !== 'note') for (const k of x.topics) counts.set(k, (counts.get(k) ?? 0) + 1); const topics = [...counts].sort((a, b) => b[1] - a[1]);
  if (!all.length) return h`<main><h1 tabindex="-1">${t('myKnow')}</h1>${nothing(t('knowEmpty'), t('knowEmptyText'))}</main>`;
  return h`<main><h1 tabindex="-1">${t('myKnow')}</h1><div class="col">${finder('knowQ', t('searchKnow'), f.q)}<p class="small">${t('knowHint')}</p></div><div class="tabs" role="tablist">${[['all', 'all'], ['idea', 'ideas'], ['quote', 'quotes'], ['plan', 'toTry']].map(([k, w]) => h`<button role="tab" data-do="tab" data-v="know.${k}" aria-selected="${f.tab === k}">${t(w)}</button>`)}</div>
    ${f.topic ? h`<div class="chips"><button class="chip" aria-pressed="true" data-do="topicOff" aria-label="${t('remove')}: ${L.topic(f.topic)}">${L.topic(f.topic)} ×</button></div>` : ''}<div id="list" class="hits">${V.knowledgeList()}</div>
    ${topics.length ? h`<section class="col"><h2>${t('allMyTopics')}</h2><div class="drawer" style="padding-top:4px">${topics.map(([k, n], i) => h`<button class="c${i % 3}" style="--m:${Math.max(0, 12 - i * 2)}px" data-do="topicOn" data-v="${k}"><span>${L.topic(k)}</span><span>${n}</span></button>`)}</div></section>` : ''}</main>`;
};
V.knowledgeList = () => {
  const f = F.know, got = C.find(C.knowledge(D).filter((x) => (f.tab === 'all' ? x.kind !== 'note' || f.q : x.kind === f.tab) && (!f.topic || x.topics.includes(f.topic))), f.q, (x) => x.t, (x) => `${book(x.bookId).title} ${x.topics.map(L.topicWords).join(' ')}`);
  if (!got.length) return nothing(f.q ? t('noMatch', { q: f.q }) : t('none'), f.q ? t('noMatchText') : t('knowEmptyText'));
  return h`<p class="small">${t('results', { n: got.length })}</p>${got.slice(0, f.n).map((x) => { const b = book(x.bookId), from = h`<span class="small">${t(`k_${x.kind}`)}, ${b.title}${x.page ? `, ${t('pageAt', { a: x.page }).toLowerCase()}` : ''}</span>`, text = x.kind === 'quote' ? `“${x.t}”` : x.t; return x.kind === 'plan' && x.entryId ? h`<div class="hit"><span class="grow">${planBox(x.entryId, x.t, x.done)}<a href="#/entry/${x.entryId}">${from}</a></span>${cover(b, 38)}</div>` : h`<a class="hit" href="${x.entryId ? `#/entry/${x.entryId}` : `#/book/${b.id}`}"><span class="grow"><span class="t"><span class="${x.mark ? 'hl' : ''}">${text.length > 420 ? text.slice(0, 417) + '...' : text}</span></span>${from}</span>${cover(b, 38)}</a>`; })}${got.length > f.n ? h`<button class="btn alt" data-do="more" data-v="know">${t('more')}</button>` : ''}`;
};

// progress
const progressTop = (on) => h`<h1 tabindex="-1">${t('progress')}</h1><div class="tabs">${[['goals', 'goals'], ['numbers', 'numbers']].map(([k, w]) => h`<a href="#/${k}" ${on === k ? h`aria-current="page"` : ''}>${t(w)}</a>`)}</div>`;
V.goals = () => {
  const g = D.goals, y = today.slice(0, 4), done = C.finishedIn(D, y), kinds = Object.keys(C.GOALS), left = kinds.filter((k) => !g[k]), size = Math.min(g.booksYear ?? 0, 50);
  const row = (k) => { const n = C.goalNow(D, k, today), ok = n >= g[k]; return h`<button class="res" style="min-height:66px" data-do="goal" data-v="${k}"><span class="grow"><b>${t(`g_${k}`)}</b><span class="small" style="display:block">${t('soFar', { a: L.num(n), b: L.num(g[k]) })}</span></span>${ok ? h`<span class="st boxed" style="--r:-6deg;font-size:1.06rem;border-width:2.5px;padding:7px 8px 3px">${t('DONE')}</span>` : h`<span style="color:var(--blue);font-weight:600">${t('edit')}</span>`}</button>`; };
  return h`<main>${progressTop('goals')}${g.booksYear ? h`<section class="paper c0" style="margin:0 -8px;padding:16px 12px 14px"><div class="between"><h2>${t('yearCard', { n: g.booksYear, y })}</h2><button class="link" data-do="goal" data-v="booksYear">${t('edit')}</button></div><p style="font-size:.94rem;padding-bottom:12px">${t('soFar', { a: done.length, b: g.booksYear })}. ${t('yearCardText')}</p><div class="year">${Array.from({ length: size }, (_, i) => (done[i] ? h`<a href="#/book/${done[i].id}" aria-label="${done[i].title}">${cover(done[i], 38)}</a>` : h`<span>${i + 1}</span>`))}</div>${Math.max(g.booksYear, done.length) > size ? h`<p style="padding-top:10px;font-size:.94rem">${t('tooMany', { n: Math.max(g.booksYear, done.length) - size })}</p>` : ''}</section>` : ''}
    <div>${kinds.filter((k) => g[k] && k !== 'booksYear').map(row)}</div>${kinds.some((k) => g[k]) ? '' : nothing(t('goalsEmpty'), t('goalsEmptyText'))}${left.length ? h`<button class="btn alt" data-do="goal" data-v="">${t('addGoal')}</button>` : ''}</main>`;
};
V.numbers = () => {
  const ys = C.years(D, today), y = ys.includes(F.year) ? F.year : today.slice(0, 4), n = C.yearNumbers(D, y), m = F.month || today.slice(0, 7), [my, mm] = m.split('-').map(Number), first = `${m}-01`, gap = C.daysBetween(C.mondayOf(first), first), len = new Date(my, mm, 0).getDate(), read = C.stampDays(D), top = Math.max(1, ...n.topics.map((x) => x[1])), at = ys.indexOf(y);
  const step = (what, v, label, ic, ok) => h`<button class="arrow" data-do="${what}" data-v="${v}" aria-label="${label}" ${ok ? '' : h`disabled aria-disabled="true"`}>${icon(ic)}</button>`, near = (k) => { const d = new Date(my, mm - 1 + k, 1); return C.dayOf(d).slice(0, 7); };
  const facts = [[t('pagesRead'), L.num(n.pages)], [t('average'), n.average && L.num(n.average)], [t('daysYear'), n.days], [t('hours'), n.minutes && L.time(n.minutes)], [t('readingNow'), y === today.slice(0, 4) && L.count(reading().length, 'book')], [t('daysRow'), y === today.slice(0, 4) && C.streak(read, today)]].filter((x) => x[1] !== false && x[1] !== '' && x[1] !== 0);
  return h`<main>${progressTop('numbers')}<div class="between">${step('year', ys[at - 1], t('prevYear'), 'prev', at > 0)}<h2 style="font-size:1.6rem;text-align:center">${t('booksIn', { n: L.count(n.finished, 'book'), y })}</h2>${step('year', ys[at + 1], t('nextYear'), 'next', at < ys.length - 1)}</div><div>${facts.map(([a, b]) => h`<div class="line"><span>${a}</span><b>${b}</b></div>`)}</div>
    <section class="paper c0" style="margin:0 -8px;padding:8px 12px 14px"><div class="between">${step('month', near(-1), t('prevMonth'), 'prev', true)}<h2>${L.month(mm - 1)} ${my}</h2>${step('month', near(1), t('nextMonth'), 'next', m < today.slice(0, 7))}</div><div class="cal">${L.dayLetters.map((x) => h`<span class="h">${x}</span>`)}${Array.from({ length: Math.ceil((gap + len) / 7) * 7 }, (_, i) => { const d = i - gap + 1; if (d < 1 || d > len) return h`<span></span>`; const day = `${m}-${String(d).padStart(2, '0')}`; return read.has(day) ? h`<a href="#/journal/${day}" aria-label="${L.date(day)}"><span class="st" style="--r:${turn(day)}deg">${d}</span></a>` : h`<span>${d}</span>`; })}</div><p style="padding:10px 2px 0;font-size:.94rem">${t('redMeans')}</p></section>
    <section class="col" style="gap:14px"><h2>${t('byMonth')}</h2>${n.finished ? h`<div class="months ${Math.max(...n.months) > 6 ? 'many' : ''}">${n.months.map((x, i) => h`<div aria-label="${L.month(i)}: ${L.count(x, 'book')}" role="img">${Array.from({ length: x }, () => h`<i></i>`)}<span>${L.letters[i]}</span></div>`)}</div>` : h`<p class="small">${t('noneYet')}</p>`}</section>
    ${n.topics.length ? h`<section class="col"><h2>${t('byTopic')}</h2><div class="most">${n.topics.slice(0, 8).map(([k, x]) => h`<span>${L.topic(k)}</span><span><i style="width:${(x / top) * 100}%"></i></span><b>${x}</b>`)}</div></section>` : ''}</main>`;
};

// settings
let installer = null;
const standalone = () => matchMedia('(display-mode: standalone)').matches;
V.settings = () => h`<main>${bar(t('home'), '#/')}<h1 tabindex="-1">${t('settings')}</h1><section class="col"><h2>${t('language')}</h2><div class="chips">${Object.entries(LANGS).map(([k, v]) => h`<button class="chip" data-do="lang" data-v="${k}" aria-pressed="${k === L.lang}">${v}</button>`)}</div></section>
  <section class="col"><h2>${t('look')}</h2><div class="chips">${['auto', 'light', 'dark'].map((k) => h`<button class="chip" data-do="theme" data-v="${k}" aria-pressed="${(S.theme ?? 'auto') === k}">${t(k)}</button>`)}</div></section>
  <section class="paper c1 col"><h2>${t('backup')}</h2><p>${t('backupText')}</p><p><b>${S.backup ? t('lastBackup', { d: L.date(C.dayOf(new Date(S.backup))) }) : t('noBackupYet')}</b></p><button class="btn" data-do="backup">${t('saveBackup')}</button><button class="btn alt" data-do="restore">${t('restore')}</button><p style="font-size:.94rem">${t('restoreText')}</p></section>
  ${standalone() ? '' : h`<section class="col"><h2>${t('install')}</h2>${installer ? h`<button class="btn" data-do="install">${t('install')}</button>` : h`<p>${t('installText')}</p>`}</section>`}
  <section class="col"><p class="small">${t('careful')}</p><button class="link" style="color:var(--err)" data-do="wipe">${t('wipe')}</button></section></main>`;
V.lost = () => h`<main><h1 tabindex="-1">${t('lost')}</h1><a class="btn" href="#/">${t('toHome')}</a></main>`;

// ---- moving between screens
const TAB = { home: 'home', settings: 'home', books: 'books', book: 'books', journal: 'journal', entry: 'journal', week: 'journal', knowledge: 'knowledge', goals: 'progress', numbers: 'progress' };
const NAV = [['home', '#/'], ['books', '#/books'], ['journal', '#/journal'], ['knowledge', '#/knowledge'], ['progress', '#/goals']];
const ROUTES = ['write', 'stamped', 'entry', 'books', 'book', 'add', 'edit', 'journal', 'week', 'finish', 'knowledge', 'goals', 'numbers', 'settings'];
const route = () => { const [name, ...args] = location.hash.replace(/^#\/?/, '').split('/').map((x) => { try { return decodeURIComponent(x); } catch { return ''; } }); return { name: !name ? 'home' : ROUTES.includes(name) ? name : 'lost', args }; };
const spots = new Map(); let here = null, moved = true; history.scrollRestoration = 'manual';
function render(stay) {
  const r = route(), fresh = here !== location.hash, active = !fresh && document.activeElement?.dataset?.f, y = scrollY;
  document.documentElement.lang = L.lang; put(app, V[r.name](...r.args));
  nav.hidden = !TAB[r.name] || !D.books.length; document.body.classList.toggle('nonav', nav.hidden);
  nav.setAttribute('aria-label', 'Buku'); put(nav, NAV.map(([k, a]) => h`<a href="${a}" ${TAB[r.name] === k ? h`aria-current="page"` : ''}>${icon(k)}${t(k)}</a>`));
  app.querySelectorAll('img[data-pic]').forEach(async (img) => { const u = await picUrl(img.dataset.pic).catch(() => ''); if (u) img.src = u; else img.remove(); });
  const h1 = app.querySelector('h1'); document.title = h1 && r.name !== 'home' ? `${h1.textContent} - Buku` : 'Buku';
  if (fresh) { here = location.hash; h1?.focus({ preventScroll: true }); scrollTo(0, moved ? 0 : spots.get(here) ?? 0); moved = false; } else { scrollTo(0, y); if (active) app.querySelector(`[data-f="${active}"]`)?.focus({ preventScroll: true }); }
}
const go = (to, replace) => { if (location.hash === to) { render(); return; } moved = true; if (replace) location.replace(to); else location.hash = to; };
addEventListener('hashchange', () => {
  const r = route(); if (r.name !== 'write' && W) { flushDraft(); W = null; } if (!['add', 'edit'].includes(r.name)) B = null; if (r.name !== 'finish') E = null; if (r.name !== 'week') K = null; if (r.name !== 'numbers') { F.month = ''; F.year = ''; }
  if ($('ask').open) $('ask').close(); render(); useUpdate();
});
addEventListener('scroll', () => spots.set(here, scrollY), { passive: true });
addEventListener('click', (e) => { const a = e.target.closest?.('a[href^="#/"]'); if (a && a.getAttribute('href') !== location.hash) moved = true; }, true);
const relist = (name) => { const box = $('list'); if (box) { put(box, V[`${name}List`]()); box.querySelectorAll('img[data-pic]').forEach(async (img) => { const u = await picUrl(img.dataset.pic).catch(() => ''); if (u) img.src = u; else img.remove(); }); } };

// ---- typing
const digits = (v) => Number(v.replace(/\D/g, '').slice(0, 5)) || 0;
const NUM = /(^|\.)(from|to|minutes|page|pages)$/;
function setIn(obj, path, v) { const k = path.split('.'); let o = obj; while (k.length > 1) o = o[k.shift()]; o[k[0]] = v; }
app.addEventListener('input', (e) => {
  const el = e.target, form = el.closest('[data-form]')?.dataset.form, f = el.dataset.f;
  if ('find' in el.dataset) { const name = { booksQ: 'books', journalQ: 'journal', knowQ: 'knowledge' }[el.id], s = name === 'knowledge' ? F.know : F[name]; s.q = el.value; if (s.n) s.n = 40; relist(name); return; }
  if (!f || !form) return; const v = el.type === 'checkbox' ? el.checked : NUM.test(f) ? digits(el.value) : el.value;
  if (el.type !== 'checkbox' && (W ?? B)?.errors && Object.keys((W ?? B).errors).length) { (W ?? B).errors = {}; app.querySelectorAll('.err[role]').forEach((x) => x.remove()); app.querySelectorAll('[aria-invalid]').forEach((x) => x.removeAttribute('aria-invalid')); }
  if (form === 'write' && W) { setIn(W.e, f, v); W.touched = true; keepDraft(); if (el.type === 'checkbox') el.nextElementSibling.className = v ? 'hl' : 'no'; }
  if (form === 'book' && B) { setIn(B.b, f, v); if (f === 'title' || f === 'author') { put($('preview'), cover({ ...B.b, title: B.b.title || t('bookTitle') }, 92)); const i = $('preview').querySelector('[data-pic]'); if (i) picUrl(i.dataset.pic).then((u) => { i.src = u; }); } }
  if (form === 'week' && K) { K[f] = v; if (el.type === 'radio') app.querySelectorAll('[name=idea]').forEach((x) => { x.nextElementSibling.className = x.checked ? 'hl' : ''; }); }
  if (form === 'finish' && E) { E[f] = v; if (f === 'finish' && C.isDay(v)) { const x = L.stamp(v); $('endDay').textContent = `${x.d} ${x.m} ${x.y}`; } }
});
app.addEventListener('change', async (e) => {
  const el = e.target, f = el.dataset.f;
  if (el.dataset.plan) { const x = D.entries.find((q) => q.id === el.dataset.plan); if (x && !(await save([['entries', { ...x, planDone: el.checked, updated: now() }]]))) el.checked = !el.checked; return; }
  if (f === 'jbook') { F.journal.book = el.value; relist('journal'); } if (f === 'jtopic') { F.journal.topic = el.value; relist('journal'); } if (f === 'sort') { F.books.sort = el.value; relist('books'); }
  if (f === 'status' && B) { if (B.b.status === 'finished' && !B.b.finish) B.b.finish = today; if (B.b.status !== 'finished') B.b.finish = ''; render(); }
  if (el.id === 'writeDay' && W && C.isDay(el.value)) { if (el.value > today) { W.errors = { day: t('errDay') }; render(); return; } moveDay(el.value); }
});
function moveDay(d) { // the same words, on another day
  const w = W, id = w.bookId, old = entryFor(id, d); if (old) { flushDraft(); W = null; go(`#/write/${id}/${d}`, true); return; }
  const { [w.key]: _, ...rest } = drafts; drafts = rest; w.key = `${id}|${d}`; w.e.date = d; w.touched = true; flushDraft(); go(`#/write/${id}/${d}`, true);
}
app.addEventListener('toggle', (e) => { const k = e.target.dataset?.k; if (k && W) { W.open[e.target.open ? 'add' : 'delete'](k); if (e.target.open && !e.target.dataset.seen) { e.target.dataset.seen = 1; } } }, true);
app.addEventListener('submit', (e) => { e.preventDefault(); if (e.target.dataset.submit === 'lookup') lookup($('lookQ').value); });
addEventListener('error', (e) => { if (e.target?.tagName === 'IMG' && e.target.closest('.cov')) e.target.remove(); }, true); // no picture: the drawn cover is under it

// ---- tapping
const A = {
  turn: (v) => { homeAt = v; render(); }, lang: async (v) => { useLang(v); await keep({ lang: v }); render(); }, theme: async (v) => { await keep({ theme: v }); useTheme(); render(); },
  tab: (v) => { const [k, x] = v.split('.'); F[k].tab = x; if (F[k].n) F[k].n = 40; render(); }, bookTab: (v) => { bookTab = v; render(); }, more: (v) => { F[v].n += 60; relist(v === 'know' ? 'knowledge' : v); },
  topicOn: (v) => { F.know.topic = v; F.know.q = ''; F.know.tab = 'all'; render(); scrollTo(0, 0); }, topicOff: () => { F.know.topic = ''; render(); }, year: (v) => { F.year = v; F.month = v === today.slice(0, 4) ? '' : `${v}-12`; render(); }, month: (v) => { F.month = v; render(); },
  addTo: (v) => { W.e[v].push({ t: '', mark: true, page: 0 }); render(); app.querySelector(`[data-f="${v}.${W.e[v].length - 1}.t"]`)?.focus(); },
  topic: (v) => { const s = W.e.topics; W.e.topics = s.includes(v) ? s.filter((x) => x !== v) : [...s, v]; W.touched = true; keepDraft(); render(); },
  newTopic: () => { const k = C.topicKey($('newTopic').value); if (!k) return; if (!W.e.topics.includes(k)) W.e.topics.push(k); W.touched = true; keepDraft(); render(); },
  pics: async () => { const w = W, ids = await addPics(1600, true); if (!ids.length || W !== w) return; w.e.pics.push(...ids); w.touched = true; flushDraft(); render(); },
  dropPic: (v) => { W.e.pics = W.e.pics.filter((x) => x !== v); W.touched = true; keepDraft(); render(); },
  view: async (v) => { const u = await picUrl(v); if (u) dialog(h`<form method="dialog"><img src="${u}" alt="${t('pictures')}" style="display:block;max-width:100%;max-height:70dvh;margin:auto"><button class="btn alt">${t('close')}</button></form>`); },
  stamp: async () => {
    const w = W, b = book(w.bookId), e = C.cleanEntry({ ...w.e, updated: now(), added: w.e.added || now() }), er = {}, raw = w.e;
    if (raw.to && raw.from && raw.to < raw.from) er.to = t('errOrder', { a: raw.from }); else if (b.pages && Math.max(raw.to, raw.from && raw.to ? raw.from : 0) > b.pages) er.to = t('errLong', { b: b.pages });
    else if (!e.to && !e.minutes && !C.lesson(e) && !e.plan && !e.pics.length) er.to = t('errEmpty');
    w.errors = er; if (er.to) { render(); app.querySelector('[data-f=to]').focus(); return; }
    if (!e.to) e.from = 0;
    const nb = { ...b, page: C.pageAfter(b, [...D.entries.filter((x) => x.bookId === b.id && x.id !== e.id), e], w.old), updated: now() }; if (nb.status === 'want' || nb.status === 'hold' || nb.status === 'stopped') nb.status = 'reading'; if (!nb.start || nb.start > e.date) nb.start = e.date;
    if (!(await save([['entries', e], ['books', nb], withoutDraft(w.key)]))) return; W = null; homeAt = b.id; if (w.old) { toast(t('saved')); go(`#/entry/${e.id}`, true); } else go(`#/stamped/${e.id}`, true);
  },
  updatePage: async (id) => {
    const b = book(id), old = entryFor(id, today); const yes = await dialog(h`<form method="dialog" id="up"><h2>${t('updatePage')}</h2><p class="small">${pageText(b)}</p><div class="two">${field('to', t('readTo'), '', h`${NUMBER} id="upTo" autofocus`)}${field('min', t('minutes'), '', h`${NUMBER} id="upMin"`)}</div><p class="err" id="upErr" role="alert"></p><div class="btns"><button class="btn alt" value="">${t('cancel')}</button><button class="btn" value="yes" data-check="page" data-v="${id}">${t('save')}</button></div></form>`);
    if (yes !== 'yes') return; const to = digits($('upTo').value), min = digits($('upMin').value), from = old?.from || Math.min(b.page + 1, to);
    const e = C.cleanEntry({ ...(old ?? { id: C.newId(), bookId: id, date: today, topics: b.topic ? [b.topic] : [], added: now() }), from, to, minutes: (old?.minutes ?? 0) + min, updated: now() }), nb = { ...b, page: b.pages ? Math.min(to, b.pages) : to, start: b.start || today, updated: now() };
    if (!(await save([['entries', e], ['books', nb]]))) return; render(); if (nb.pages && nb.page >= nb.pages) go(`#/finish/${id}`); else toast(t('savedPage', { a: to }));
  },
  startBook: async (id) => { const b = book(id); if (await save([['books', { ...b, status: 'reading', start: b.start || today, updated: now() }]])) { homeAt = id; render(); } },
  delEntry: async (id) => { const e = D.entries.find((x) => x.id === id); if (!(await sure(t('delEntryQ', { d: L.date(e.date) }), t('del')))) return; const b = book(e.bookId); if (await save([['entries', null, id], ['books', { ...b, page: C.pageAfter(b, D.entries.filter((x) => x.bookId === b.id && x.id !== id), e), updated: now() }], ...e.pics.map((p) => ['pics', null, p])])) { toast(t('deleted')); go(`#/book/${e.bookId}`, true); } },
  delBook: async (id) => { const b = book(id), all = C.entriesOf(D, id); if (!(await sure(t('delBookQ', { b: b.title, n: L.count(new Set(all.map((e) => e.date)).size, 'stamp') }), t('del')))) return; if (await save([['books', null, id], ...all.flatMap((e) => [['entries', null, e.id], ...e.pics.map((p) => ['pics', null, p])]), ...(b.cover?.pic ? [['pics', null, b.cover.pic]] : [])])) { if (F.journal.book === id) F.journal.book = ''; toast(t('deleted')); go('#/books', true); } },
  take: async (v) => { const r = B.results[v]; B.b = { ...blank(), ...r, cover: r.cover }; render(); scrollTo(0, 0); saveCover(B); }, typeSelf: () => { B.b = { ...blank(), title: /^[\d\s-]+$/.test(B.q) ? '' : B.q }; render(); scrollTo(0, 0); },
  cover: async () => { const m = B, [id] = await addPics(700); if (id && B === m) { m.b.cover = { pic: id }; render(); } }, noCover: () => { B.b.cover = null; render(); },
  saveBook: async () => {
    const m = B, b = C.cleanBook({ ...m.b, updated: now() }), er = {}; if (!b) er.title = t('errTitle'); else { if (b.pages && digits(String(m.b.page)) > b.pages && b.status !== 'finished') er.page = t('errLong', { b: b.pages }); if (b.start && b.finish && b.finish < b.start) er.finish = t('errDates'); if (m.mode === 'add' && D.books.some((x) => x.title.toLowerCase() === b.title.toLowerCase() && x.author.toLowerCase() === b.author.toLowerCase())) er.title = t('have'); }
    m.errors = er; const k = Object.keys(er)[0]; if (k) { render(); app.querySelector(`[data-f=${k}]`)?.focus(); return; }
    if (b.status === 'reading' && !b.start) b.start = today; if (b.status === 'finished' && !b.finish) b.finish = today; const old = book(b.id)?.cover?.pic; if (!(await save([['books', b], ...(old && old !== b.cover?.pic ? [['pics', null, old]] : [])]))) return;
    if (b.status === 'reading') homeAt = b.id; bookTab = 'journal'; go(`#/book/${b.id}`, true);
  },
  saveWeek: async () => { if (await save([['weeks', C.cleanWeek({ ...K, updated: now() })]])) { toast(t('saved')); go('#/journal'); } },
  saveFinish: async () => { const b = book(E.id), day = C.isDay(E.finish) && E.finish <= today ? E.finish : today, start = b.start && b.start <= day ? b.start : ''; if (await save([['books', C.cleanBook({ ...b, status: 'finished', finish: day, start, after: E, updated: now() })]])) { toast(t('saved')); go('#/knowledge', true); } },
  goal: async (k) => {
    const free = Object.keys(C.GOALS).filter((x) => !D.goals[x]), one = k || free[0]; const r = await dialog(h`<form method="dialog"><h2>${k ? t('changeGoal') : t('addGoal')}</h2>${k ? h`<p>${t(`g_${k}`)}</p>` : pick('kind', t('goalFor'), one, free.map((x) => [x, t(`g_${x}`)]))}${field('n', t('howMany'), D.goals[k] ?? C.GOALS[one], h`${NUMBER} id="goalN"`)}<div class="btns">${k ? h`<button class="btn bad" value="del">${t('remove')}</button>` : h`<button class="btn alt" value="" formnovalidate>${t('cancel')}</button>`}<button class="btn" value="yes">${t('save')}</button></div></form>`);
    if (!r) return; const kind = k || $('ask').querySelector('select').value, g = { ...D.goals, [kind]: r === 'del' ? 0 : digits($('goalN').value) }; if (await save([['kv', C.cleanGoals(g), 'goals']])) render();
  },
  backup: async () => { try { const pics = {}; for (const id of await store.picIds()) { const b = await store.pic(id); pics[id] = await new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(b); }); } const a = document.createElement('a'), u = URL.createObjectURL(new Blob([C.packBackup(D, pics, now())], { type: 'application/json' })); a.href = u; a.download = `buku-${today}.json`; a.click(); setTimeout(() => URL.revokeObjectURL(u), 60000); await keep({ backup: now() }); render(); toast(t('backupSaved')); } catch { toast(t('backupFail')); } },
  restore: async () => {
    const [file] = await choose('.json,application/json'); if (!file) return; const got = C.openBackup(await file.text().catch(() => '')); if (!got) { toast(t('badBackup')); return; }
    try { const m = C.merge(D, got.data), pics = await Promise.all(Object.entries(got.pics).map(async ([id, u]) => { const [, type, data] = u.match(/^data:([^;]+);base64,(.*)$/), bin = atob(data); return ['pics', new Blob([Uint8Array.from(bin, (c) => c.charCodeAt(0))], { type }), id]; })); await store.write([...pics, ...m.books.map((x) => ['books', x]), ...m.entries.map((x) => ['entries', x]), ...m.weeks.map((x) => ['weeks', x]), ['kv', m.goals, 'goals']]); D = m; urls.clear(); channel?.postMessage('changed'); toast(t('restored', { a: L.count(D.books.length, 'book'), b: L.count(C.stampDays(D).size, 'stamp') })); go('#/'); render(); } catch { toast(t('backupFail')); }
  },
  install: async () => { const p = installer; installer = null; await p?.prompt(); render(); },
  wipe: async () => { if (!(await sure(t('wipeQ'), t('wipe')))) return; try { await store.wipe(); } catch { toast(t('saveFail')); return; } D = C.empty(); drafts = {}; const { lang, theme } = S; S = {}; await keep({ lang, theme }); toast(t('deleted')); go('#/'); render(); },
};
document.addEventListener('click', (e) => {
  const c = e.target.closest('[data-check=page]'); if (c) { const b = book(c.dataset.v), to = digits($('upTo').value), bad = !to ? t('errEmpty') : b.pages && to > b.pages ? t('errLong', { b: b.pages }) : ''; if (bad) { e.preventDefault(); $('upErr').textContent = bad; $('upTo').focus(); } return; }
  const el = e.target.closest('[data-do]'); if (!el || !Object.hasOwn(A, el.dataset.do)) return; if (el.tagName === 'A') e.preventDefault(); A[el.dataset.do](el.dataset.v);
});
$('ask').addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.tagName === 'INPUT') { e.preventDefault(); $('ask').querySelector('button[value=yes]')?.click(); } }); // "Go" on the keyboard means Save
$('ask').addEventListener('change', (e) => { if (e.target.dataset.f === 'kind') $('goalN').value = C.GOALS[e.target.value]; });
let sx = 0, sy = 0; app.addEventListener('touchstart', (e) => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
app.addEventListener('touchend', (e) => { const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; if (!e.target.closest?.('[data-swipe]') || Math.abs(dx) < 45 || Math.abs(dy) > Math.abs(dx)) return; const list = reading(); if (list.length < 2) return; const i = Math.max(0, list.findIndex((b) => b.id === homeAt)); homeAt = list[(i + (dx < 0 ? 1 : -1) + list.length) % list.length].id; render(); }, { passive: true });
/** Keeps a copy of a found cover on the phone, so it also shows without internet. */
async function saveCover(m) { const u = m.b.cover?.url; if (!u) return; try { const r = await fetch(u, { signal: AbortSignal.timeout(12000), credentials: 'omit', referrerPolicy: 'no-referrer' }), id = C.newId(); if (!r.ok) return; await store.write([['pics', await shrink(await r.blob(), 700), id]]); if (m.b.cover?.url !== u) { await store.write([['pics', null, id]]); return; } m.b.cover = { pic: id }; const saved = book(m.b.id); if (saved?.cover?.url === u) await save([['books', { ...saved, cover: { pic: id } }]]); if (B === m) render(); } catch { /* the address still works online */ } }

// ---- language, look and updates
function useLang(l) { L = speak(l); t = L.t; }
const night = matchMedia('(prefers-color-scheme: dark)');
function useTheme() { const dark = S.theme === 'dark' || ((S.theme ?? 'auto') === 'auto' && night.matches); document.documentElement.dataset.theme = dark ? 'dark' : 'light'; document.querySelector('meta[name=theme-color]').content = dark ? '#10162e' : '#ffffff'; }
night.addEventListener('change', useTheme);
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); installer = e; if (route().name === 'settings') render(); });
const busy = () => W || B || K || E || $('ask').open;
function newDay() { const d = C.dayOf(new Date()); if (d !== today) { today = d; if (!busy()) render(); } }
setInterval(newDay, 60000);
addEventListener('visibilitychange', () => { if (document.hidden) flushDraft(); else newDay(); }); addEventListener('pagehide', flushDraft);
async function tidy() { // pictures nobody uses any more
  const used = new Set([...D.books.map((b) => b.cover?.pic), ...D.entries.flatMap((e) => e.pics), ...Object.values(drafts).flatMap((e) => e.pics ?? [])]); await store.write((await store.picIds()).filter((id) => !used.has(id)).map((id) => ['pics', null, id]));
}
async function reload() { const got = await store.load(); const clean = C.cleanData(got.data); D = clean; S = got.settings; drafts = got.drafts; }
channel?.addEventListener('message', async () => { await reload(); if (!busy()) render(); });
let waiting = null, asked = false;
function useUpdate() { if (waiting && !asked && !busy() && ['home', 'books', 'journal', 'knowledge', 'goals'].includes(route().name)) { asked = true; waiting.postMessage('use'); } }
if ('serviceWorker' in navigator && location.pathname.startsWith('/buku/')) {
  const sw = navigator.serviceWorker, had = !!sw.controller; let again = false;
  sw.addEventListener('controllerchange', () => { if (had && !again) { again = true; location.reload(); } });
  sw.register('sw.js', { updateViaCache: 'none' }).then((reg) => { const ready = (w) => { waiting = w; useUpdate(); }, watch = (w) => w?.addEventListener('statechange', () => { if (w.state === 'installed' && sw.controller) ready(w); }); if (reg.waiting && sw.controller) ready(reg.waiting); watch(reg.installing); reg.addEventListener('updatefound', () => watch(reg.installing)); addEventListener('visibilitychange', () => { if (!document.hidden) reg.update().catch(() => {}); }); }).catch(() => {});
}

// ---- start
useLang(/^(ms|id)\b/.test(navigator.language) ? 'ms' : 'en');
try { await store.open(); await reload(); if (S.lang) useLang(S.lang); useTheme(); render(); tidy().catch(() => {}); } catch { useTheme(); put(app, h`<main><h1>Buku</h1><p>${t('noStore')}</p></main>`); }
