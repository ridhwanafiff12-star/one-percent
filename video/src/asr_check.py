import json, re, sys, numpy as np, soundfile as sf, sherpa_onnx
S = sys.argv[1]; import os; _m = os.environ.get("ASR", "base.en"); M = S + f"/asr/sherpa-onnx-whisper-{_m}/{_m}-"
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M+"encoder.onnx", decoder=M+"decoder.onnx", tokens=M+"tokens.txt", language="en", task="transcribe")
import sys as _s; x, sr = sf.read(S + "/build/" + (_s.argv[2] if len(_s.argv)>2 else "voice_deep.wav"), dtype="float32")
tl = json.load(open(S + "/build/timeline.json"))
x = x.mean(1) if x.ndim > 1 else x
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("99", "ninety nine").replace("1%", "one percent").replace("%"," percent").replace("1","one").replace("2","two").replace("3","three").replace("4","four").replace("5","five")).split()
bad = 0
for sc in tl["scenes"]:
    for ln in sc["lines"]:
        seg = x[int((ln["start"]-0.02)*sr):int((ln["end"]+0.05)*sr)]
        seg = np.concatenate([np.zeros(sr//4,np.float32), seg, np.zeros(sr//2,np.float32)])
        st = rec.create_stream(); st.accept_waveform(sr, seg); rec.decode_stream(st)
        heard = st.result.text.strip()
        ok = norm(heard) == norm(ln["text"]); bad += not ok
        print("OK  " if ok else "DIFF", repr(ln["text"]), "->", repr(heard))
print("MISMATCHES:", bad)
