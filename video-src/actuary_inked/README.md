Actuary Short, inked version (60 fps, characters that really move).

- `art/`: drawings. `parts.py` cuts the arms free and makes the puppet pieces (`*_body`, `*_arm`, `*_calc`, `*_s`).
- `rig.js`: puppet rig for the four big drawings (head turn, gaze, blinks, mouth, arms, legs, breathing).
- `art.js`: everything drawn in code, including `puppet()`, the customers with live faces and jointed arms.
- `scene.js`: acting, 50 shots, travelling camera between them (`TR` = type of each scene change), captions.
- `env.json`: loudness of the voice 60 times a second. It drives the mouths and the gestures.
- `still.sh`, `strip.sh`: contact sheets. `smoothcheck.py`: counts hard cuts and still moments in a finished video.

Shot times in `q.json` are the same as `../actuary/shots.json`, so the sound mix from `../actuary/sound.py` fits unchanged; its whooshes land on the scene changes.
Render: run `npm install` once in `video-src/`, then `node render.mjs full <frames> <k> <n>` (n workers, k = 0..n-1), then encode with ffmpeg at 60 fps.
