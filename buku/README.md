# Buku

A reading diary for your phone. Read a little, write what you learned, and stamp the day. English and Bahasa Melayu.

- Your notes stay on your phone. There is no account and no server.
- Works without internet and updates itself.
- Save a backup file every week in Settings.
- Only the book search uses the internet: the words you type there go to Open Library, or to Google Books when Open Library finds nothing.

## For developers

No packages to install. `core.js` holds the rules, `words.js` every text, `store.js` the storage on the phone, `app.js` the screens.

- `npm run build` after every change (writes the file fingerprints into `sw.js`, so phones update)
- `npm test` checks the rules, `npm run e2e` uses the app like a person (needs Playwright)

Fonts: Hanken Grotesk, Courier Prime, Nanum Pen Script, Anton and Gloock, all under the SIL Open Font License 1.1.
