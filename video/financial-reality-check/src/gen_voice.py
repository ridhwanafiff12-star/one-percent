import json, sys, importlib, numpy as np, soundfile as sf
S, EPM = sys.argv[1], sys.argv[2]
sys.path.insert(0, S + "/frc/src")
ep = importlib.import_module(EPM); from common import speak
from kokoro_onnx import Kokoro
k = Kokoro(S + "/models/kokoro-v1.0.onnx", S + "/models/voices-v1.0.bin")
SR = 24000; VOICE = "am_michael"; SPEED = 0.93
LEAD, GAP_LINE, GAP_SCENE = 0.7, 0.36, 0.75
B = f"{S}/frc/build/{EPM}"
import os; os.makedirs(B, exist_ok=True)
def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    return x[max(idx[0] - int(0.02 * SR), 0):min(idx[-1] + int(0.14 * SR), len(x))]
out = [np.zeros(int(LEAD * SR), np.float32)]; t = LEAD; tl = []
for si, sc in enumerate(ep.SCENES):
    scene = dict(art=sc["art"], label=sc["label"], start=t, lines=[])
    for li, line in enumerate(sc["lines"]):
        s, sr = k.create(speak(line), voice=VOICE, speed=SPEED, lang="en-us")
        s = trim(s.astype(np.float32)); d = len(s) / SR
        scene["lines"].append(dict(text=line, spoken=speak(line), start=t, end=t + d))
        out.append(s); t += d
        gap = GAP_LINE if li < len(sc["lines"]) - 1 else GAP_SCENE
        if line.endswith(","): gap = 0.18
        if line.endswith("?") or line.endswith(":"): gap += 0.25
        n = int(round(gap * SR)); out.append(np.zeros(n, np.float32)); t += n / SR
    if not sc["lines"]:
        n = int(round(sc["hold"] * SR)); out.append(np.zeros(n, np.float32)); t += n / SR
    tl.append(scene)
for i, sc in enumerate(tl): sc["end"] = tl[i + 1]["start"] if i + 1 < len(tl) else t
audio = np.concatenate(out); sf.write(B + "/voice_raw.wav", audio, SR)
json.dump(dict(total=len(audio) / SR, scenes=tl), open(B + "/timeline.json", "w"), indent=1)
print("TOTAL", round(len(audio) / SR, 2))
