Actuary Short, inked version. `art.js` = drawings made in code, `art/` = cut-out drawings, `scene.js` = 2.5D camera, 50 shots and captions, `layers.py` = closed eyes.
Shot times in `q.json` are the same as `../actuary/shots.json`, so the sound mix from `../actuary/sound.py` fits this version unchanged.
Render: `FC_NM=<node_modules> node render.mjs full <frames> <k> <n>` (n workers, k = 0..n-1), then encode with ffmpeg at 30 fps.
