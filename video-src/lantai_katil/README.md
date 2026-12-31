# Lantai vs Katil Short (BM, cinematic 3D, 60 fps)

One continuous camera move through a bedroom and a sleeping body (three.js in headless Chromium).

- `script_bm.txt`: approved script. `voice.py`: tightens the narration and writes `voice.json` (word times) and `voice.wav`.
- `body.py`: sculpts the sleeper, clothes and bones (`body.bin`). `body.py sit`: the same person sitting up (`sit.bin`). `cloth.py`: blanket wrinkles (`cloth.json`).
- `scene.js`: the world, live mattress / pillow / blanket (they follow the body in every frame), X-ray sweep, muscles, pressure map, camera points (`ck(...)`, timed to spoken words), split screen, captions. `cover(0|1)` draws the cover.
- `sound.py`: original score and effects, using instruments from `../fast_charging/sound.py`.
- Checks: `sheet.sh` (contact sheets), `pathcheck.py` (camera smoothness).

```
(cd .. && npm install)                       # once: three.js and fonts
export NODE_PATH=$(npm root -g)
node render.mjs still <out> 1.2,30.5        # test pictures
node render.mjs full <out> <k> <n>          # frames, worker k of n (resumable)
node render.mjs path <out>                  # camera path for pathcheck.py
```
