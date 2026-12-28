// Writes the file list and fingerprints into sw.js.
// Run after changing anything in the app. Phones see a changed sw.js and update themselves.
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const DIR = new URL('../', import.meta.url), SW = new URL('sw.js', DIR);
const sha = (data) => createHash('sha256').update(data).digest('base64');
export function build() {
  const files = ['app.js', 'core.js', 'index.html', 'manifest.webmanifest', 'store.js', 'style.css', 'words.js', ...['fonts', 'icons'].flatMap((d) => readdirSync(new URL(d, DIR)).map((f) => `${d}/${f}`))]
    .filter((f) => !f.endsWith('.txt')).sort();
  const list = files.map((f) => [f, sha(readFileSync(new URL(f, DIR)))]);
  const version = sha(JSON.stringify(list)).replace(/\W/g, '').slice(0, 10);
  const block = `// <files>\nconst VERSION = '${version}';\nconst FILES = {\n${list.map(([f, h]) => `  '${f}': '${h}',\n`).join('')}};\n// </files>`;
  return readFileSync(SW, 'utf8').replace(/\/\/ <files>[\s\S]*\/\/ <\/files>/, () => block);
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { writeFileSync(SW, build()); console.log('sw.js is up to date'); }
