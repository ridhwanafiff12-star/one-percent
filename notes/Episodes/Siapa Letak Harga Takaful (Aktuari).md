# Siapa Letak Harga Takaful (Aktuari)

Series: [[Home|Money shorts]]

**Files** (`videos/`): actuary_takaful.mp4 (1080x1920, 1:45), actuary_takaful_cover.jpg
**Posting kit:** `videos/actuary_takaful_youtube.md`
**Source:** `video-src/actuary/` (three.js scene, renderer, voice timing, sound)
**Made:** 2026-12-29

## Notes
- Started from the owner's six-scene English document ("How does an actuary work in a takaful company?"). Rewritten in everyday spoken Malay with the question hook ("Pernah tak korang terfikir?"). Seven scenes, 50 shots.
- The owner asked for one extra scene: actuaries also work in banks, pension funds and big companies.
- Look: same 3D cartoon world as [[Rahsia Fast Charging]]. New characters: the actuary (orange tudung, glasses, calculator), eight ordinary people of different ages, a purple "risk" monster and an RM coin. All can be reused.
- The sum in the video (RM500k claims + RM150k costs, ÷ 10,000 people = RM65) is a simplified example, and the voice says the real one is more complicated.
- Captions in Malay, actuary terms in English (MORTALITY RATES, CLAIM EXPERIENCE, EXPECTED CLAIMS, CONTRIBUTION RATE, UNDERPRICING, OVERPRICING).
- Voice: ElevenLabs Liam (free plan: non-commercial use, credit needed).

## Inked version (2026-12-29)
**Files** (`videos/`): actuary_takaful_inked.mp4 (1080x1920, 60 fps, 1:45), actuary_takaful_inked_cover.jpg
**Posting kit:** `videos/actuary_takaful_inked_youtube.md`
**Source:** `video-src/actuary_inked/` (drawings, 2.5D camera engine). Voice, timings and sound come from `video-src/actuary/`.

- The owner sent a reference video and asked for that animation style: hand-drawn ink characters, layered backgrounds with a moving camera, fast zooms to faces, chunky yellow captions. Same script and voice as the 3D version. All characters and shots are original.
- The actuary, the main character and the shophouse were drawn with Canva's image tool. Everything else (four customers, Risk, crowd, props, backgrounds) is drawn in code in `art.js` and can be reused in other episodes.
- Second pass the same day: the owner said the first cut looked like slides. It had 44 hard cuts and characters that were nearly still. Now the characters are puppets (head, eyes, blinks, mouth from the voice, arms), the camera travels between scenes, and it runs at 60 fps. For the next inked episode, start from this engine (`rig.js`, `puppet()` in `art.js`, `TR` in `scene.js`).
- Canva Free has a monthly drawing allowance. It ran out on 29 December and resets on the 1st of each month (UTC).
- Post either this one or the 3D one on each account, not both.
