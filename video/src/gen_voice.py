import json, sys, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[1] + "/src")
from script_data import SCENES
from kokoro_onnx import Kokoro
S = sys.argv[1]
k = Kokoro(S + "/models/kokoro-v1.0.onnx", S + "/models/voices-v1.0.bin")
SR = 24000
LEAD, GAP_LINE, GAP_SCENE, TAIL = 1.0, 0.42, 0.9, 2.8

def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    a, b = max(idx[0] - int(0.02 * SR), 0), min(idx[-1] + int(0.06 * SR), len(x))
    return x[a:b]

out = [np.zeros(int(LEAD * SR), np.float32)]
t = LEAD
timeline = []
for si, sc in enumerate(SCENES):
    scene = dict(art=sc["art"], head=sc["head"], sub=sc["sub"], start=t, lines=[])
    for li, line in enumerate(sc["lines"]):
        s, sr = k.create(line, voice="am_michael", speed=0.86, lang="en-us")
        assert sr == SR
        s = trim(s.astype(np.float32))
        d = len(s) / SR
        scene["lines"].append(dict(text=line, start=t, end=t + d))
        out.append(s); t += d
        gap = (0.6 if line.startswith("Rule ") else GAP_LINE) if li < len(sc["lines"]) - 1 else (GAP_SCENE if si < len(SCENES) - 1 else TAIL)
        out.append(np.zeros(int(round(gap * SR)), np.float32)); t += int(round(gap * SR)) / SR
        sf.write(f"{S}/build/line_{si:02d}_{li}.wav", s, SR)
        print(f"{line!r}: {d:.2f}s")
    timeline.append(scene)
for i, sc in enumerate(timeline):
    sc["end"] = timeline[i + 1]["start"] if i + 1 < len(timeline) else t
audio = np.concatenate(out)
sf.write(S + "/build/voice_raw.wav", audio, SR)
json.dump(dict(total=len(audio) / SR, scenes=timeline), open(S + "/build/timeline.json", "w"), indent=1)
print("TOTAL", len(audio) / SR)
