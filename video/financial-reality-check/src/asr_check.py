import json, sys, os, numpy as np, soundfile as sf, sherpa_onnx
S, EPM, WAV = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, S + "/frc/src"); from common import norm
m = os.environ.get("ASR", "small.en"); M = f"{S}/asr/sherpa-onnx-whisper-{m}/{m}-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M + "encoder.onnx", decoder=M + "decoder.onnx", tokens=M + "tokens.txt", language="en", task="transcribe")
x, sr = sf.read(WAV, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
if sr != 16000:
    import subprocess
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", WAV, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32); sr = 16000
tl = json.load(open(f"{S}/frc/build/{EPM}/timeline.json")); bad = 0
for sc in tl["scenes"]:
    for ln in sc["lines"]:
        seg = x[int((ln["start"] - 0.02) * sr):int((ln["end"] + 0.05) * sr)]
        seg = np.concatenate([np.zeros(sr // 4, np.float32), seg, np.zeros(sr // 2, np.float32)])
        st = rec.create_stream(); st.accept_waveform(sr, seg); rec.decode_stream(st); heard = st.result.text.strip()
        ok = norm(heard) == norm(ln["spoken"]); bad += not ok
        print("OK  " if ok else "DIFF", repr(ln["text"]), "->", repr(heard))
print("MISMATCHES:", bad)
