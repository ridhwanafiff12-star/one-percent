# Buku: decisions (approved by the owner, December 2026)

| Question | Decision |
|---|---|
| Kind of app | Installable web app: works offline, updates itself, no app store |
| Data | Only on the phone (IndexedDB). Backup file out and in; the newest copy of each thing wins |
| Languages | English and Malay, switch in Settings |
| Look | Library card and date stamp, mixed with a big cover shelf. Light and dark |
| Main thing | The daily journal: one entry per book per day, each day gets a stamp |

Screens: Home, Write, Stamped, Books, Book, Entry, Journal, Weekly reflection, Finished (3 questions), Knowledge, Progress (Goals, Numbers), Settings.

Safety: all text is escaped when shown (`h` in `app.js`), everything saved or restored goes through the `clean...` functions in `core.js`, a Content Security Policy limits where the page can connect, and no keys are used.

Later: yearly report, AI help with ideas.
