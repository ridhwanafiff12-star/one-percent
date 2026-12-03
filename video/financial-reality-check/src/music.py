import json, sys, numpy as np, soundfile as sf
from scipy import signal
S, EPM = sys.argv[1], sys.argv[2]; B = f"{S}/frc/build/{EPM}"; SR = 48000
tl = json.load(open(B + "/timeline.json")); scenes = tl["scenes"]
voice, sr = sf.read(B + "/voice.wav", dtype="float32"); assert sr == SR
N = len(voice); T = N / SR; t = np.arange(N) / SR; rng = np.random.default_rng(5)
def bq(x, kind, f, q=0.707, gain_db=0):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w); al = s / (2 * q)
    if kind == "lp": b = [(1-c)/2, 1-c, (1-c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "hp": b = [(1+c)/2, -(1+c), (1+c)/2]; a = [1+al, -2*c, 1-al]
    elif kind == "bp": b = [al, 0, -al]; a = [1+al, -2*c, 1-al]
    elif kind == "ls":
        sq = 2*np.sqrt(A)*al
        b = [A*((A+1)-(A-1)*c+sq), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-sq)]; a = [(A+1)+(A-1)*c+sq, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-sq]
    return signal.lfilter(b, a, x).astype(np.float32)
def ir(sec, decay, pre=0.02):
    n = int(sec * SR); e = np.exp(-np.arange(n) / SR * decay); z = np.zeros(int(pre * SR))
    return [bq(np.concatenate([z, rng.standard_normal(n) * e]).astype(np.float32), "lp", 6000) / np.sqrt(np.sum(e**2)) for _ in (0, 1)]
def place(buf, x, at):
    i = int(at * SR)
    if 0 <= i < len(buf): j = min(len(buf), i + len(x)); buf[i:j] += x[: j - i]
def env_ar(n, att, dec): return np.minimum(np.arange(n) / max(att * SR, 1), 1) * np.exp(-np.arange(n) / SR / dec)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# chords (midi): Am, F, C, G ; 4.8s each
CH = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]; CL = 4.8
pad = np.zeros(N, np.float32); fade = np.clip(t / 2.5, 0, 1) * np.clip((T - t) / 3.0, 0, 1)
for ci in range(int(T / CL) + 2):
    st = ci * CL - 0.6; n = int((CL + 1.8) * SR); tt = np.arange(n) / SR
    e = np.clip(tt / 1.2, 0, 1) * np.clip((CL + 1.8 - tt) / 1.4, 0, 1)
    seg = np.zeros(n, np.float32)
    for k, m in enumerate(CH[ci % 4]):
        for det in (-0.003, 0.003):
            ph = 2 * np.pi * hz(m) * (1 + det) * tt
            seg += (0.5 if k == 0 else 0.22) * (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph))
    place(pad, (seg * e).astype(np.float32), st)
pad = bq(pad, "lp", 1400) * fade * 0.16
# sparse piano-like notes
pno = np.zeros(N, np.float32); arp = [0, 2, 3, 2, 1, 3]
def note(m, g):
    n = int(2.2 * SR); tt = np.arange(n) / SR; f = hz(m)
    x = sum(a * np.sin(2 * np.pi * f * h * tt) * np.exp(-tt * (2.2 + h)) for h, a in [(1, 1), (2, .45), (3, .2), (4, .1)])
    return (x * env_ar(n, .004, 5) * g).astype(np.float32)
x = 1.2; i = 0
while x < T - 3:
    ch = CH[int(x / CL) % 4]; m = ch[1 + arp[i % 6] % 3] + 12
    place(pno, note(m, 0.12 if i % 3 else 0.17), x); x += 1.2; i += 1
# soft pulse
pul = np.zeros(N, np.float32)
def thump(g):
    n = int(.45 * SR); tt = np.arange(n) / SR; fr = 40 + 30 * np.exp(-tt * 20)
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_ar(n, .004, .12) * g).astype(np.float32)
x = 2.4
while x < scenes[-1]["start"]: place(pul, thump(0.5), x); x += 1.2
# transitions + ticks
fx = np.zeros(N, np.float32)
def boom(g):
    n = int(2.5 * SR); tt = np.arange(n) / SR; fr = 30 + 50 * np.exp(-tt * 3)
    return ((np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_ar(n, .003, .7) + bq(rng.standard_normal(n).astype(np.float32), "lp", 700) * env_ar(n, .002, .08) * .4) * g).astype(np.float32)
def swell(dur, g):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (bq(rng.standard_normal(n).astype(np.float32), "bp", 1800, q=.8) * (tt / dur) ** 2.5 * g).astype(np.float32)
prev = None
for k, sc in enumerate(scenes):
    if k == 0: place(fx, boom(.8), 0.1); prev = sc["label"]; continue
    big = sc["label"] != prev; prev = sc["label"]
    place(fx, swell(0.8, .22 if big else .1), sc["start"] - 0.8)
    if big: place(fx, boom(.75 if sc["art"] != "endcard" else 1.0), sc["start"] - 0.02)
tick = bq(rng.standard_normal(int(.01 * SR)).astype(np.float32), "hp", 3000) * env_ar(int(.01 * SR), .0005, .003) * .35
for bal in [s for s in scenes if s["art"] in ("balance", "statement")]:
    x = bal["start"] + .25
    while x < bal["end"] - .2: place(fx, tick, x); x += .25
music = pad + pno + pul * .6 + fx * .55
# ducking (mid band harder)
venv = np.abs(voice); kk = int(.25 * SR); venv = np.convolve(venv, np.ones(kk) / kk, mode="same")
venv = np.clip(venv / (np.percentile(venv[venv > 1e-4], 90) + 1e-9), 0, 1)
low = bq(bq(music, "lp", 220), "lp", 220); mid = music - low
music = low * (1 - .3 * venv) + mid * (1 - .75 * venv)
v = bq(voice, "hp", 70); v = bq(v, "ls", 150, gain_db=2.5); v = bq(v, "lp", 11500)
irl, irr = ir(1.3, 4.5); wl = signal.fftconvolve(v, irl)[:N]; wr = signal.fftconvolve(v, irr)[:N]
ml, mr = [signal.fftconvolve(music, r)[:N] for r in ir(2.2, 2.8)]
L = v + wl * .07 + music + ml * .18; R = v + wr * .07 + np.roll(music, int(.01 * SR)) + mr * .18
mix = np.stack([L, R], 1).astype(np.float32); mix /= np.max(np.abs(mix)) / 0.89
sf.write(B + "/mix_pre.wav", mix, SR, subtype="PCM_24"); print("ok", round(T, 2))
