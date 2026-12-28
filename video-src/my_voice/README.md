# Malay narration in the owner's own voice
`clone.py` reads Malay text in the voice of a short reference recording (ZipVoice, runs offline on CPU).
The recording itself is private and is not in this repo.

Models (GitHub, k2-fsa/sherpa-onnx releases): `tts-models/sherpa-onnx-zipvoice-distill-zh-en-emilia.tar.bz2`, `asr-models/sherpa-onnx-whisper-turbo.tar.bz2`, `speaker-recongition-models/wespeaker_en_voxceleb_resnet34_LM.onnx`.
- Set `ZD` to the distill folder. Use 8 steps, guidance 3. About 15 s per line on 2 threads.
- Words that sound wrong: add them to `SAY` (respelling) or `FIX` (phonemes).
- `score.py` checks the words (Whisper) and how close the voice is. `join.py` puts the lines together.
