# Why Smart People Watch Stupid Videos

Series: [[Home|Psychology shorts]]

**Deleted 2026-12-28:** the owner asked to delete both videos (English and BM), their covers and posting kits. Only the script and source code remain.

**Files** (`videos/`): little_stupid.mp4 (1080x1920, 2:40, git-ignored if large), little_stupid_cover.jpg
**Posting kit:** `videos/little_stupid_youtube.md`
**Source:** `video-src/little_stupid_cyber/` (final cyberpunk version), `video-src/little_stupid/` (script, voice, and the first desert version)
**Made:** 2026-12-23

## Notes
- Script by the channel owner, spoken word for word. Six scenes, 36 shots.
- Look: cyberpunk anime in Blender 3D. Neon city at night, rain, wet streets, flat cel shading, ink outlines, glowing signs. The last scene turns to a warm sunrise.
- The first version was a slow desert film look. The owner didn't like it and asked for cyberpunk anime.
- Hero: original anime office worker with spiky dark hair, glowing earpieces, a dark jacket with cyan strips and a red tie. Drawn faces: tired, open, shocked, dizzy, smiling. No characters or designs from any game or film.
- Characters move on twos (12 poses a second) and the camera moves on ones, like real anime.
- Visual jokes: giant thumbs-up on "Congratulations", four neon crates landing on the hero (information, emotions, problems, decisions), a 1% battery skyscraper, a building-size cat boxing a cucumber, an office chair racing downhill, a belly flop at the end.
- Voice: 55% Liam + 45% Onyx, speed 1.0.
- Music: original dark synthwave at 90 BPM in D minor, turning to D major on the last line.
- Render tricks: no soft lights, so frames have no grain and need no denoiser. Hide everything except lights from diffuse rays, or neon makes speckles. Bake the cloud noise once. Draw ink lines, stars and rain after rendering.

## BM version
- **Files:** little_stupid_bm.mp4 (2:51, git-ignored), little_stupid_bm_cover.jpg. **Kit:** `videos/little_stupid_bm_youtube.md`
- Script: `video-src/little_stupid/script_bm.txt`. Voice: ElevenLabs Liam. BM captions, signs and end card.
- Render with `LS_BM=1` and `LS_VOICE=<path to voice_bm.json>` set.
