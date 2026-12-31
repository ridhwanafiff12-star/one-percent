# QR Code Short (BM, cinematic 3D, 60 fps)

One continuous camera move through a real QR code made of 3D blocks (three.js in headless Chromium).

- `script_bm.txt`: approved script. `voice.py`: tightens the narration and writes `voice.json` (word times) and `voice.wav`.
- `qr.py`: makes the real codes and finds damage the hero code survives (`qr.json`).
- `glyphs.py`, `hand.py`: 3D letters and the sculpted hand (`glyphs.json`, `hand.bin`).
- `scene.js`: the world, the camera points (`ck(...)`, timed to spoken words), captions, lens blur and glow. `cover(t, zoom, shift)` draws the cover.
- `sound.py`: original score and effects, using instruments from `../fast_charging/sound.py`.
- Checks: `sheet.sh` (contact sheets), `pathcheck.py` (camera smoothness), `scancheck.py` (does the damaged code scan from the picture).

```
(cd .. && npm install)                       # once: three.js and fonts
export NODE_PATH=$(npm root -g)
node render.mjs still <out> 1.2,30.5        # test pictures
node render.mjs full <out> <k> <n>          # frames, worker k of n (resumable)
node render.mjs path <out>                  # camera path for pathcheck.py
```
