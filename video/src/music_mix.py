import json, sys, numpy as np, soundfile as sf
from scipy import signal
S = sys.argv[1]; SR = 48000
tl = json.load(open(S + "/build/timeline.json")); scenes = tl["scenes"]
voice, sr = sf.read(S + "/build/voice_deep.wav", dtype="float32"); assert sr == SR
N = len(voice); T = N / SR; t = np.arange(N) / SR
rng = np.random.default_rng(7)

def bq(x, kind, f, q=0.707, gain_db=0):
    # RBJ biquads
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w); al = s / (2 * q)
    if kind == "lp": b = [(1-c)/2, 1-c, (1-c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "hp": b = [(1+c)/2, -(1+c), (1+c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "bp": b = [al, 0, -al]; a = [1+al, -2*c, 1-al]
    elif kind == "ls":
        sq = 2*np.sqrt(A)*al
        b = [A*((A+1)-(A-1)*c+sq), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-sq)]
        a = [(A+1)+(A-1)*c+sq, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-sq]
    return signal.lfilter(b, a, x).astype(np.float32)

def ir(sec, decay, pre=0.02):
    n = int(sec * SR); e = np.exp(-np.arange(n) / SR * decay)
    l = rng.standard_normal(n) * e; r = rng.standard_normal(n) * e
    z = np.zeros(int(pre * SR))
    return [bq(np.concatenate([z, x]).astype(np.float32), "lp", 5000) / np.sqrt(np.sum(x**2)) for x in (l, r)]

def place(buf, x, at):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]

def env_ar(n, att, dec):
    a = np.minimum(np.arange(n) / max(att * SR, 1), 1); return a * np.exp(-np.arange(n) / SR / dec)

# ---- drone (D minor) ----
fade = np.clip(t / 3.0, 0, 1) * np.clip((T - t) / 2.5, 0, 1)
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * t / 9.0)
drone = np.zeros(N, np.float32)
for f, g in [(36.71, .55), (73.42, .5), (73.42 * 1.004, .35), (110.0, .28), (110 * .997, .2), (174.61, .08), (146.83, .12)]:
    ph = 2 * np.pi * f * t + rng.uniform(0, 6.28)
    drone += g * (np.sin(ph) + .3 * np.sin(2 * ph) + .12 * np.sin(3 * ph))
drone = np.tanh(drone * .8)
drone = bq(drone, "lp", 420) * lfo * fade
# eerie high pad, enters after the hook
pad_env = np.clip((t - scenes[1]["start"]) / 6, 0, 1) * np.clip((T - t) / 2.5, 0, 1)
pad = sum(np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / p)) for f, p in [(587.33, 7), (880.0, 11), (698.46, 13)])
pad = (pad * pad_env * 0.06).astype(np.float32)

# ---- heartbeat ----
hb = np.zeros(N, np.float32)
def thump(f0, f1, dur, g):
    n = int(dur * SR); tt = np.arange(n) / SR
    fr = f1 + (f0 - f1) * np.exp(-tt * 18); ph = 2 * np.pi * np.cumsum(fr) / SR
    return (np.sin(ph) * env_ar(n, .004, dur / 4) * g).astype(np.float32)
lub, dub = thump(70, 42, .5, 1.0), thump(64, 40, .45, .7)
beat = 1.25; x = scenes[0]["start"] + 0.3
cage_s = next(s for s in scenes if s["art"] == "cage")["start"]
while x < scenes[-1]["start"] - 0.3:
    g = 0.65 if x < cage_s else 0.95   # heartbeat intensifies near the end
    place(hb, lub * g, x); place(hb, dub * g, x + .3); x += beat if x < cage_s else beat * .8

# ---- impacts / risers / ticks ----
fx = np.zeros(N, np.float32)
def boom(g=1.0):
    n = int(3.2 * SR); tt = np.arange(n) / SR
    fr = 28 + 70 * np.exp(-tt * 3); ph = 2 * np.pi * np.cumsum(fr) / SR
    body = np.sin(ph) * env_ar(n, .003, .9)
    nz = bq(rng.standard_normal(n).astype(np.float32), "lp", 900) * env_ar(n, .002, .12) * .5
    return ((body + nz) * g).astype(np.float32)
def riser(dur=0.9, g=.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    nz = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32); k = 8
    for i in range(k):  # stepped bandpass sweep
        a, b = i * n // k, (i + 1) * n // k
        out[a:b] = bq(nz, "bp", 400 * (2 ** (i * 4 / k)), q=2)[a:b]
    return (out * (tt / dur) ** 2.2 * g).astype(np.float32)
for i, sc in enumerate(scenes):
    if i == 0: place(fx, boom(1.0), 0.15); continue
    place(fx, riser(), sc["start"] - 0.9)
    place(fx, boom(0.8 if sc["head"] is None else 0.95), sc["start"] - 0.02)
hg = next(s for s in scenes if s["art"] == "hourglass")
tick = bq(rng.standard_normal(int(.012 * SR)).astype(np.float32), "hp", 2500) * env_ar(int(.012 * SR), .0005, .003) * 0.5
x = hg["start"] + 0.5
while x < hg["end"] - 0.3: place(fx, tick * (1 if int((x - hg["start"]) * 2) % 2 == 0 else .6), x); x += 0.5

import os; M = os.environ.get("MUTE", "")
music = (drone * 0.5 * ("d" not in M) + pad * ("p" not in M) + hb * 0.55 * ("h" not in M) + fx * 0.7 * ("f" not in M)) * float(sys.argv[2] if len(sys.argv) > 2 else 0.5)
# ---- ducking under the voice ----
venv = np.abs(voice); k = int(.25 * SR)
venv = np.convolve(venv, np.ones(k) / k, mode="same"); venv = np.clip(venv / (np.percentile(venv[venv > 1e-4], 90) + 1e-9), 0, 1)
venv = np.maximum.accumulate(venv[::-1])[::-1] * 0 + venv  # keep simple: smoothed envelope
low = bq(bq(music, "lp", 220), "lp", 220); mid = music - low
music = low * (1 - 0.35 * venv) + mid * (1 - 0.9 * venv)
music_l, music_r = music, music.copy()
# stereo widen pad/drone slightly
music_r = np.roll(music_r, int(.012 * SR))

# ---- voice chain: HP, warmth, light reverb ----
v = bq(voice, "hp", 70); v = bq(v, "ls", 140, gain_db=3); v = bq(v, "lp", 11000)
irl, irr = ir(1.6, 4.0)
wl = signal.fftconvolve(v, irl)[:N]; wr = signal.fftconvolve(v, irr)[:N]
rl, rr = ir(2.4, 2.6)
ml = signal.fftconvolve(fx * 0.7 * float(sys.argv[2] if len(sys.argv) > 2 else 0.5) * 2, rl)[:N]; mr = signal.fftconvolve(fx * 0.7 * float(sys.argv[2] if len(sys.argv) > 2 else 0.5) * 2, rr)[:N]
L = v * 1.0 + wl * .09 + music_l + ml * .12
R = v * 1.0 + wr * .09 + music_r + mr * .12
mix = np.stack([L, R], 1).astype(np.float32)
mix /= np.max(np.abs(mix)) / 0.89
sf.write(S + "/build/mix_pre.wav", mix, SR, subtype="PCM_24")
print("mix", mix.shape[0] / SR, "s")
