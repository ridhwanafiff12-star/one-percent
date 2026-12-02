import json, math, re, sys, os, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = sys.argv[1]
sys.path.insert(0, S + "/src")
from script_data import GOLD

W, H, FPS = 1080, 1920, 30
F = S + "/fonts/"
BEBAS = lambda n: ImageFont.truetype(F + "bebas.woff", n)
CIN7 = lambda n: ImageFont.truetype(F + "cinzel700.woff", n)
CIN9 = lambda n: ImageFont.truetype(F + "cinzel900.woff", n)

BONE = (222, 214, 198); RED = (214, 32, 44); GOLDC = (214, 170, 78); STEEL = (196, 198, 208); WHITE = (242, 238, 230)

tl = json.load(open(S + "/build/timeline.json"))
SC = tl["scenes"]; TOTAL = tl["total"]
SC[0]["vstart"] = 0.15
for s in SC[1:]: s["vstart"] = s["start"]
NFR = int(math.ceil(TOTAL * FPS))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- word timing
voice, VSR = sf.read(S + "/build/voice_raw.wav", dtype="float32")

def syll(w):
    return max(1, len(re.findall(r"[aeiouy]+", w.lower())))

def tokens(text):
    raw = text.split()
    out, i = [], 0
    while i < len(raw):
        w = raw[i]; lw = re.sub(r"[^a-z\-']", "", w.lower())
        nxt = re.sub(r"[^a-z]", "", raw[i + 1].lower()) if i + 1 < len(raw) else ""
        if lw == "ninety-nine" and nxt == "percent":
            out.append(["99%", syll("ninety nine percent"), raw[i + 1]]); i += 2; continue
        if lw == "one" and nxt == "percent":
            out.append(["1%", syll("one percent"), raw[i + 1]]); i += 2; continue
        out.append([w, syll(w), w]); i += 1
    return out  # [display, weight, last-spoken-token(for punctuation)]

def silences(a, b):
    x = voice[int(a * VSR):int(b * VSR)]; fr = int(0.01 * VSR)
    n = len(x) // fr; r = np.sqrt(np.mean(x[: n * fr].reshape(n, fr) ** 2, 1))
    q = r < 0.06 * r.max(); runs, st = [], None
    for k, v in enumerate(q):
        if v and st is None: st = k
        if not v and st is not None:
            if k - st >= 9 and st > 3: runs.append((a + st * 0.01, a + k * 0.01))
            st = None
    return runs

def word_times(line):
    toks = tokens(line["text"])
    # phrases split after , or .
    phr, cur = [], []
    for tk in toks:
        cur.append(tk)
        if re.search(r"[,.]$", tk[2]): phr.append(cur); cur = []
    if cur: phr.append(cur)
    a, b = line["start"], line["end"]
    runs = silences(a, b)
    if len(phr) > 1 and len(runs) >= len(phr) - 1:
        runs = sorted(sorted(runs, key=lambda r: r[0] - r[1])[: len(phr) - 1])
        bounds = [a] + [x for r in runs for x in r] + [b]
        spans = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(len(phr))]
    else:
        wsum = [sum(t[1] for t in p) for p in phr]; tot = sum(wsum) + 0.8 * (len(phr) - 1)
        spans, x = [], a
        for k, ws in enumerate(wsum):
            d = (b - a) * ws / tot; spans.append((x, x + d)); x += d + (b - a) * 0.8 / tot
    out = []
    for p, (pa, pb) in zip(phr, spans):
        ws = sum(t[1] + 0.35 for t in p); x = pa
        for t in p:
            d = (pb - pa) * (t[1] + 0.35) / ws
            disp = re.sub(r"[.,!?]", "", t[0]).upper()
            key = re.sub(r"[^a-z0-9%]", "", t[0].lower())
            out.append(dict(w=disp, s=x, e=x + d, gold=(key in GOLD or "%" in key), brk=bool(re.search(r"[,.]$", t[2]))))
            x += d
    return out

CAP = BEBAS(124); CAP_MAXW = 930; CAP_LH = 128

def chunkify(words):
    # split at punctuation, then evenly into groups of <=4 words
    phr, cur = [], []
    for w in words:
        cur.append(w)
        if w.get("brk"): phr.append(cur); cur = []
    if cur: phr.append(cur)
    chunks = []
    for p in phr:
        n = math.ceil(len(p) / 4); base, extra = divmod(len(p), n); k = 0
        for j in range(n):
            m = base + (1 if j < extra else 0); chunks.append(p[k:k + m]); k += m
    return chunks

CHUNKS = []  # (show_from, show_to, words)
all_lines = [(si, ln) for si, s in enumerate(SC) for ln in s["lines"]]
for idx, (si, ln) in enumerate(all_lines):
    ln["words"] = word_times(ln)
    chs = chunkify(ln["words"])
    nxt_start = all_lines[idx + 1][1]["start"] if idx + 1 < len(all_lines) else TOTAL
    for k, ch in enumerate(chs):
        a = ch[0]["s"] - 0.04
        b = chs[k + 1][0]["s"] - 0.04 if k + 1 < len(chs) else min(nxt_start - 0.04, ln["end"] + 0.6)
        if si == len(SC) - 1 and k == len(chs) - 1: b = TOTAL
        CHUNKS.append((a, b, ch))

# ---------------------------------------------------------------- static layers
rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.55)) ** 2)
vign = np.clip(1.15 - r, 0, 1) ** 1.6
BG = np.zeros((H, W, 3), np.float32)
BG[..., 0] = 6 + 16 * vign; BG[..., 1] = 5 + 6 * vign; BG[..., 2] = 8 + 9 * vign
glow_bottom = np.exp(-((yy - H * 0.98) / 260) ** 2) * np.exp(-((xx - W / 2) / 520) ** 2)
BG[..., 0] += 40 * glow_bottom; BG[..., 1] += 4 * glow_bottom
VIGN_DARK = (np.clip(1.25 - r * 0.95, 0.25, 1) ** 1.2)[..., None]

def smoke_tex(h, w, seed):
    g = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for oc, amp in [(6, 1), (12, .5), (24, .25), (48, .12)]:
        small = Image.fromarray((g.random((max(2, h * oc // w), oc)) * 255).astype(np.uint8))
        acc += np.asarray(small.resize((w, h), Image.BICUBIC), np.float32) / 255 * amp
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return np.clip((acc - 0.45) * 2.2, 0, 1) ** 1.5

SMOKE1 = smoke_tex(H + 900, W, 11); SMOKE2 = smoke_tex(H + 900, W, 12)
GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
GRAIN = [np.asarray(Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32) - 128 for g in GRAIN]
DUST = rng.random((70, 4))

def background(t):
    f = BG.copy()
    o1 = int((t * 14) % 900); o2 = int((t * 26 + 300) % 900)
    s = SMOKE1[900 - o1: 900 - o1 + H] * 0.55 + SMOKE2[o2: o2 + H] * 0.4
    f[..., 0] += s * 30; f[..., 1] += s * 12; f[..., 2] += s * 14
    return f

# ---------------------------------------------------------------- drawing helpers
SS = 2; A = 760  # art box 760x760 at (160, 500), supersampled
ART_X, ART_Y = (W - A) // 2, 500

class D:
    def __init__(self):
        self.im = Image.new("RGBA", (A * SS, A * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def P(self, pts): return [(x * SS, y * SS) for x, y in pts]
    def line(self, pts, c, w=3): self.d.line(self.P(pts), fill=c, width=int(w * SS), joint="curve")
    def poly(self, pts, fill=None, outline=None, w=3):
        self.d.polygon(self.P(pts), fill=fill)
        if outline: self.line(list(pts) + [pts[0]], outline, w)
    def ell(self, cx, cy, rx, ry, fill=None, outline=None, w=3):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=fill, outline=outline, width=int(w * SS))
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=3, rad=0):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=rad * SS, fill=fill, outline=outline, width=int(w * SS))
    def arc(self, cx, cy, r, a0, a1, c, w=3):
        self.d.arc([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS], a0, a1, fill=c, width=int(w * SS))
    def text(self, cx, cy, s, font, fill, spacing=0):
        f = font.font_variant(size=int(font.size * SS))
        if spacing:
            ws = [f.getlength(ch) for ch in s]; tw = sum(ws) + spacing * SS * (len(s) - 1); x = cx * SS - tw / 2
            for ch, wd in zip(s, ws): self.d.text((x, cy * SS), ch, font=f, fill=fill, anchor="lm"); x += wd + spacing * SS
        else: self.d.text((cx * SS, cy * SS), s, font=f, fill=fill, anchor="mm")
    def out(self): return self.im.resize((A, A), Image.LANCZOS)

def with_alpha(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))

def lt(sc, i):  # line timing relative to scene vstart
    ln = sc["lines"][min(i, len(sc["lines"]) - 1)]; return ln["start"] - sc["vstart"], ln["end"] - sc["vstart"]

# ---------------------------------------------------------------- scene art
def puppet(d, t, ox=0, oy=0, k=1.0, col=BONE, scol=(190, 30, 40, 230), phase=0.0, cut=None):
    T = lambda x, y: (380 + (x - 380) * k + ox, (y) * k + oy)
    a = 0.12 * math.sin(1.3 * t + phase)
    ca, sa = math.cos(a), math.sin(a)
    def bar(dx): return T(380 + dx * ca, 120 + dx * sa)
    L, R, C, KL, KR = bar(-170), bar(170), bar(0), bar(-75), bar(75)
    vt, vb = T(380 - 60 * sa, 120 - 60 * ca), T(380 + 60 * sa, 120 + 60 * ca)
    d.line([L, R], STEEL if k == 1 else col, 9 * k); d.line([vt, vb], STEEL if k == 1 else col, 9 * k)
    sway = 26 * math.sin(1.3 * t + phase - 0.6)
    head = T(380 + sway, 360); neck = T(380 + sway, 410); hip = T(380 + sway * .6, 560)
    hL = T(L[0] / k + 10 - ox / k + 0, 0); hL = (L[0] + 14 * k, T(0, 480 + 28 * math.sin(1.3 * t + phase + 1))[1])
    hR = (R[0] - 14 * k, T(0, 480 - 28 * math.sin(1.3 * t + phase + 1))[1])
    bounce = 14 * math.sin(1.3 * t + phase + 2)
    kneeL = T(380 + sway * .5 - 38, 640 + bounce); kneeR = T(380 + sway * .5 + 38, 640 - bounce)
    footL = (kneeL[0] - 6 * k, kneeL[1] + 95 * k); footR = (kneeR[0] + 6 * k, kneeR[1] + 95 * k)
    strings = [(C, (head[0], head[1] - 42 * k)), (L, hL), (R, hR), (KL, kneeL), (KR, kneeR)]
    for s0, s1 in strings:
        if cut is None: d.line([s0, s1], scol, 1.6 * max(k, .6))
        else:
            e = (s0[0] + (s1[0] - s0[0]) * cut, s0[1] + (s1[1] - s0[1]) * cut); d.line([s0, e], scol, 1.6)
    if cut is not None: return
    w = 11 * k
    sh = (neck[0], neck[1] + 18 * k)
    d.line([sh, hL], col, w); d.line([sh, hR], col, w)
    d.line([neck, hip], col, w * 1.2)
    d.line([hip, kneeL, footL], col, w); d.line([hip, kneeR, footR], col, w)
    d.ell(head[0], head[1], 40 * k, 44 * k, fill=(14, 12, 16, 255), outline=col, w=w * .8)

def art_puppet(sc, t):
    d = D(); t3 = lt(sc, 2)[0]
    a = eo((t - t3) / 0.8)
    if a > 0:  # identical crowd -> predictable
        for i, (ox, oy) in enumerate([(-250, 300), (250, 300), (-130, 380), (130, 380)]):
            dd = D(); puppet(dd, t, ox=ox, oy=oy - 40, k=0.42, col=(150, 140, 130), scol=(150, 30, 40, 200))
            im = dd.im; al = im.getchannel("A").point(lambda v: int(v * a * .75)); im.putalpha(al)
            d.im.alpha_composite(im)
    puppet(d, t)
    return d.out()

def art_onepct(sc, t):
    d = D(); p = eo(t / 1.6)
    d.arc(380, 380, 300, -90, -90 + 360 * p, GOLDC, 4)
    for i in range(60):
        if i / 60 <= p:
            ang = math.radians(i * 6 - 90); r0 = 318 if i % 5 else 306
            d.line([(380 + r0 * math.cos(ang), 380 + r0 * math.sin(ang)), (380 + 336 * math.cos(ang), 380 + 336 * math.sin(ang))], GOLDC, 3 if i % 5 == 0 else 1.6)
    rot = t * 12
    for i in range(24):
        a0 = rot + i * 15; d.arc(380, 380, 262, a0, a0 + 7, with_alpha(RED, .9), 3)
    ta = eo((t - 0.3) / 0.9)
    d.text(380, 395 + 30 * (1 - ta), "1%", CIN9(250), with_alpha(GOLDC, ta))
    return d.out()

def almond(cx, cy, w, h, rot):
    pts = []
    for i in range(41):
        u = i / 40; x = -w / 2 + w * u; y = -h * math.sin(math.pi * u) ** 0.8; pts.append((x, y))
    for i in range(40, -1, -1):
        u = i / 40; x = -w / 2 + w * u; y = h * 0.55 * math.sin(math.pi * u) ** 0.8; pts.append((x, y))
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

def art_mask(sc, t):
    d = D(); bob = 6 * math.sin(t * 1.4)
    # leash appears on the 'leash' line
    ls = lt(sc, 2)[0]; pc = eo((t - ls) / 1.4)
    if pc > 0:
        sag = 70 + 10 * math.sin(t * 2.2)
        p0, p2 = (800, -40), (380, 676 + bob); p1 = ((p0[0] + p2[0]) / 2 + 40, (p0[1] + p2[1]) / 2 + sag)
        n = 30; shown = int(n * pc)
        for i in range(shown):
            u = 1 - i / n
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0]
            y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]
            u2 = u + 0.01; x2 = (1 - u2) ** 2 * p0[0] + 2 * (1 - u2) * u2 * p1[0] + u2 * u2 * p2[0]
            y2 = (1 - u2) ** 2 * p0[1] + 2 * (1 - u2) * u2 * p1[1] + u2 * u2 * p2[1]
            ang = math.atan2(y2 - y, x2 - x)
            if i % 2 == 0: d.poly(almond(x, y, 34, 12, ang), outline=STEEL, w=4)
            else: d.line([(x - 9 * math.cos(ang), y - 9 * math.sin(ang)), (x + 9 * math.cos(ang), y + 9 * math.sin(ang))], STEEL, 6)
        d.ell(380, 690 + bob, 92, 22, outline=RED, w=10)
    # mask
    face = []
    for i in range(120):
        th = 2 * math.pi * i / 120
        rx = 200 * (1 - 0.22 * max(0, math.sin(th)) ** 2); ry = 270
        face.append((380 + rx * math.cos(th), 380 + bob + ry * math.sin(th) * (0.92 if math.sin(th) < 0 else 1)))
    d.poly(face, fill=(22, 20, 24, 255), outline=BONE, w=6)
    d.line([(380, 140 + bob), (372, 200 + bob), (386, 240 + bob), (376, 290 + bob)], with_alpha(BONE, .5), 2.5)
    blink = 1 if (t % 4.2) > 0.12 else 0.2
    for sx in (-1, 1):
        ex, ey = 380 + sx * 88, 350 + bob
        d.arc(ex, ey - 6, 80, 200 if sx < 0 else 270, 270 if sx < 0 else 340, BONE, 4)
        d.poly(almond(ex, ey + 30, 116, 34 * blink, math.radians(-14 * sx)), fill=(0, 0, 0, 255), outline=BONE, w=3)
        g = 0.7 + 0.3 * math.sin(t * 3)
        if blink == 1:
            d.ell(ex + sx * 6, ey + 30, 13, 13, fill=with_alpha(RED, g))
            d.ell(ex + sx * 6, ey + 30, 5, 5, fill=(255, 200, 200, 255))
    smile = [(380 + x, 548 + bob - 0.0042 * x * x - (8 if abs(x) > 90 else 0) * ((abs(x) - 90) / 30 if abs(x) > 90 else 0)) for x in range(-120, 121, 8)]
    d.line(smile, BONE, 4)
    return d.out()

def art_moon(sc, t):
    d = D()
    # stars
    for i in range(34):
        x, y = DUST[i, 0] * 740 + 10, DUST[i, 1] * 330 + 10
        a = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * (1.5 + DUST[i, 2] * 2) + i))
        d.ell(x, y, 2.2, 2.2, fill=with_alpha(WHITE, a * .8))
    d.ell(590, 150, 86, 86, fill=GOLDC); d.ell(625, 125, 80, 80, fill=(0, 0, 0, 0))
    # rising chart
    pts = [(90, 650), (140, 628), (190, 640), (240, 590), (290, 600), (340, 540), (390, 552), (440, 470), (490, 485), (540, 400), (590, 360), (660, 270)]
    p = eio(t / max(sc["end"] - sc["vstart"] - 1.0, 1)) * (len(pts) - 1)
    k = int(p); fr = p - k
    shown = pts[: k + 1] + ([(pts[k][0] + (pts[k + 1][0] - pts[k][0]) * fr, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * fr)] if k + 1 < len(pts) else [])
    for gy in (300, 420, 540, 660): d.line([(70, gy), (690, gy)], with_alpha(WHITE, .08), 1.5)
    if len(shown) > 1:
        area = D(); area.poly(shown + [(shown[-1][0], 680), (90, 680)], fill=with_alpha(GOLDC, .16)); d.im.alpha_composite(area.im)
        d.line(shown, GOLDC, 6)
        for q in shown[:-1]: d.ell(q[0], q[1], 6, 6, fill=GOLDC)
        hx, hy = shown[-1]; pulse = 1 + 0.25 * math.sin(t * 6)
        d.ell(hx, hy, 18 * pulse, 18 * pulse, fill=with_alpha(GOLDC, .35)); d.ell(hx, hy, 9, 9, fill=WHITE)
    # 'You are the asset': a price tag on a faceless figure
    ta = eo((t - lt(sc, 3)[0]) / 0.6)
    if ta > 0:
        tg = D(); cx, cy = 210, 330
        tg.ell(cx, cy - 70, 34, 38, fill=(14, 12, 16, 255), outline=BONE, w=6)
        tg.poly([(cx - 60, cy + 70), (cx - 40, cy - 22), (cx + 40, cy - 22), (cx + 60, cy + 70)], fill=(14, 12, 16, 255), outline=BONE, w=6)
        tg.line([(cx + 30, cy - 10), (cx + 85, cy + 30)], STEEL, 2)
        tg.poly([(cx + 80, cy + 22), (cx + 150, cy + 22), (cx + 150, cy + 66), (cx + 80, cy + 66), (cx + 66, cy + 44)], fill=RED)
        tg.text(cx + 112, cy + 45, "$", BEBAS(40), WHITE)
        im = tg.im; im.putalpha(im.getchannel("A").point(lambda v: int(v * ta))); d.im.alpha_composite(im)
    return d.out()

CL = [260, 300, 285, 340, 330, 390, 440, 520, 480, 430, 445, 380, 320, 270, 205]
def art_candles(sc, t):
    d = D()
    for gy in range(160, 641, 80): d.line([(50, gy), (710, gy)], with_alpha(WHITE, .07), 1.5)
    t_buy = lt(sc, 3)[1] - 0.45; t_wait = lt(sc, 4)[1] - 0.45
    for i, c in enumerate(CL):
        if i < 8: ti = 0.3 + (t_buy - 0.3) * i / 7.5
        else: ti = t_buy + 0.25 + (t_wait - t_buy - 0.6) * (i - 8) / 6
        a = eo((t - ti) / 0.25)
        if a <= 0: continue
        o = 230 if i == 0 else CL[i - 1]; x = 75 + i * 43
        down = c > o; col = RED if down else GOLDC
        top, bot = min(o, c), max(o, c); grow = top + (bot - top) * a if down else bot - (bot - top) * a
        d.line([(x, top - 22), (x, bot + 22)], with_alpha(col, a), 2.5)
        d.rect(x - 13, min(top, grow) if down else grow, x + 13, max(top, grow) if down else bot, fill=with_alpha(col, a))
    ba = eo((t - t_buy) / 0.4)
    if ba > 0:
        x, y = 75 + 7 * 43, 560
        d.ell(x, y, 40 * (2 - ba), 40 * (2 - ba), outline=with_alpha(GOLDC, ba), w=4)
        d.poly([(x, y + 48), (x - 18, y + 78), (x + 18, y + 78)], fill=with_alpha(GOLDC, ba))
        d.text(x, y + 118, "BUY", BEBAS(64), with_alpha(GOLDC, ba))
    wa = eo((t - t_wait) / 0.4)
    if wa > 0:
        x, y = 75 + 14 * 43 - 10, 140
        d.text(x - 40, y - 40, "WAIT", BEBAS(64), with_alpha(RED, wa))
        d.ell(x, y + 50, 30 * (2 - wa), 30 * (2 - wa), outline=with_alpha(RED, wa), w=4)
    # panic label during crash
    pa = eo((t - lt(sc, 3)[0]) / 0.3) * (1 - eo((t - t_buy - 0.2) / 0.4))
    if pa > 0: d.text(200, 150, "PANIC", BEBAS(70), with_alpha(RED, pa * (0.6 + 0.4 * math.sin(t * 20))))
    return d.out()

def art_dagger(sc, t):
    d = D()
    for i in range(26):  # embers
        ph = (t * (0.15 + DUST[i, 2] * 0.2) + DUST[i, 3]) % 1
        x = 130 + DUST[i, 0] * 500 + 20 * math.sin(t + i); y = 740 - ph * 740
        d.ell(x, y, 2.6, 2.6, fill=with_alpha((240, 90, 50), (1 - ph) * .9))
    blade = [(380, 40), (420, 140), (420, 470), (340, 470), (340, 140)]
    d.poly(blade, fill=(34, 34, 42, 255), outline=STEEL, w=5)
    d.line([(380, 110), (380, 455)], with_alpha(STEEL, .5), 2)
    g = (t * 0.45) % 1.6
    if g < 1:
        y = 60 + g * 400; d.line([(346, y + 30), (414, y - 10)], with_alpha(WHITE, .85 * math.sin(math.pi * g)), 5)
    d.rect(240, 470, 520, 508, fill=(60, 18, 22, 255), outline=GOLDC, w=4, rad=14)
    d.rect(358, 508, 402, 650, fill=(28, 24, 26, 255), outline=GOLDC, w=3, rad=8)
    for yw in range(522, 650, 18): d.line([(360, yw), (400, yw + 10)], with_alpha(GOLDC, .6), 2)
    d.ell(380, 676, 28, 28, fill=RED, outline=GOLDC, w=4)
    # engraved word along blade
    word = Image.new("RGBA", (420 * SS, 80 * SS), (0, 0, 0, 0)); wd = ImageDraw.Draw(word)
    wd.text((210 * SS, 40 * SS), "DEBT", font=CIN9(58 * SS), fill=RED, anchor="mm")
    word = word.rotate(90, expand=True); d.im.alpha_composite(word, (int((380 - 40) * SS), int(110 * SS)))
    im = d.out().rotate(4 * math.sin(t * 0.9), resample=Image.BICUBIC, center=(380, 380))
    return im

def art_hourglass(sc, t):
    d = D(); dur = sc["end"] - sc["vstart"]; p = clamp(t / (dur - 0.3))
    def hw(y): return 16 + 100 * (abs(y - 380) / 262) ** 0.75
    top_lvl = 150 + (370 - 150) * p
    sand_top = [(380 - hw(y), y) for y in np.linspace(top_lvl, 376, 20)] + [(380 + hw(y), y) for y in np.linspace(376, top_lvl, 20)]
    if top_lvl < 372: d.poly(sand_top, fill=GOLDC)
    ph = 40 + 190 * p
    pile = [(380 - hw(y) * min(1, (642 - y) / 30 + 0.2) if y > 642 - ph else 380, y) for y in np.linspace(642, 642 - ph, 24)]
    mound = [(380 - hw(642) + 4, 642)] + [(380 - (hw(642) - 4) * (1 - u) ** 1.3, 642 - ph * u ** 0.9) for u in np.linspace(0, 1, 20)]
    mound += [(760 - x, y) for x, y in reversed(mound)]
    d.poly(mound, fill=GOLDC)
    if p < 0.995:
        d.line([(380, 380), (380, 642 - ph)], GOLDC, 3)
        for i in range(8):
            y = 380 + ((t * 300 + i * 40) % (262 - ph)); d.ell(380 + (i % 2 - .5) * 3, y, 2.5, 2.5, fill=WHITE)
    left = [(380 - hw(y), y) for y in np.linspace(118, 642, 60)]
    right = [(380 + hw(y), y) for y in np.linspace(118, 642, 60)]
    d.line(left, with_alpha(STEEL, .9), 4); d.line(right, with_alpha(STEEL, .9), 4)
    d.rect(205, 84, 555, 118, fill=(40, 14, 18, 255), outline=GOLDC, w=4, rad=10)
    d.rect(205, 642, 555, 676, fill=(40, 14, 18, 255), outline=GOLDC, w=4, rad=10)
    for x in (226, 534): d.line([(x, 118), (x, 642)], GOLDC, 9)
    return d.out()

def art_cage(sc, t):
    d = D(); cx, R, yb, yt, ys = 380, 230, 640, 110, 300
    nl = lt(sc, 1)[0]; red = eo((t - nl) / 0.5)
    bc = tuple(int(GOLDC[i] + (RED[i] - GOLDC[i]) * red * (0.6 + 0.4 * math.sin(t * 5))) for i in range(3))
    # figure inside, on a couch, phone glowing
    d.rect(250, 520, 510, 600, fill=(48, 16, 22, 255), rad=26)
    d.rect(250, 470, 290, 600, fill=(48, 16, 22, 255), rad=18); d.rect(470, 470, 510, 600, fill=(48, 16, 22, 255), rad=18)
    d.ell(380, 392, 34, 38, fill=(14, 12, 16, 255), outline=BONE, w=5)
    d.poly([(330, 540), (342, 440), (418, 440), (430, 540)], fill=(14, 12, 16, 255), outline=BONE, w=5)
    gl = 0.6 + 0.4 * math.sin(t * 7) * math.sin(t * 3.1)
    d.ell(380, 470, 55, 40, fill=with_alpha((120, 160, 255), .12 * gl))
    d.rect(366, 456, 394, 484, fill=with_alpha((200, 220, 255), .9 * gl), rad=4)
    # bars
    for i in range(13):
        th = math.pi * i / 12; x = cx - R * math.cos(th)
        pts = [(x, yb), (x, ys)] + [(cx + (x - cx) * math.cos(u * math.pi / 2), ys - (ys - yt) * math.sin(u * math.pi / 2)) for u in np.linspace(0, 1, 18)]
        d.line(pts, bc, 6)
    for y, ry in ((ys, 26), (470, 26), (yb, 34)):
        d.arc(cx, y, R, 0, 180, bc, 7) if False else d.d.arc([(cx - R) * SS, (y - ry) * SS, (cx + R) * SS, (y + ry) * SS], 0, 180, fill=bc, width=7 * SS)
    d.ell(cx, yt - 24, 24, 24, outline=bc, w=7)
    # padlock: shackle snaps shut on 'never escape'
    sh = 18 * (1 - red)
    d.d.arc([(cx - 22) * SS, (560 - 30 - sh) * SS, (cx + 22) * SS, (560 + 14 - sh) * SS], 180, 360, fill=bc, width=7 * SS)
    d.rect(cx - 32, 556, cx + 32, 604, fill=bc, rad=8); d.ell(cx, 578, 6, 6, fill=(10, 8, 10, 255))
    return d.out()

def art_crown(sc, t):
    d = D(); bob = 8 * math.sin(t * 1.5)
    rays = D(); rot = t * 8
    for i in range(18):
        a = math.radians(rot + i * 20)
        p0 = (380, 330); p1 = (380 + 520 * math.cos(a - .05), 330 + 520 * math.sin(a - .05)); p2 = (380 + 520 * math.cos(a + .05), 330 + 520 * math.sin(a + .05))
        rays.poly([p0, p1, p2], fill=with_alpha(GOLDC, .10))
    d.im.alpha_composite(rays.im)
    ga = eo((t - lt(sc, 1)[0]) / 0.8)
    if ga > 0:  # chessboard floor: owning the game
        fl = D()
        for i in range(-6, 7):
            fl.line([(380 + i * 20, 560), (380 + i * 130, 760)], with_alpha(GOLDC, .45 * ga), 2)
        for k, y in enumerate([560, 580, 606, 640, 690, 760]): fl.line([(0, y), (760, y)], with_alpha(GOLDC, .45 * ga), 2)
        d.im.alpha_composite(fl.im)
    pts = [(170, 470), (150, 250), (220, 360), (265, 200), (320, 360), (380, 150), (440, 360), (495, 200), (540, 360), (610, 250), (590, 470)]
    pts = [(x, y + bob) for x, y in pts]
    d.poly(pts, fill=GOLDC, outline=(246, 220, 150), w=5)
    for x, y in [(150, 250), (265, 200), (380, 150), (495, 200), (610, 250)]: d.ell(x, y + bob - 4, 17, 17, fill=(246, 220, 150))
    d.rect(165, 440 + bob, 595, 505 + bob, fill=(150, 112, 40, 255), outline=(246, 220, 150), w=4, rad=6)
    for i, x in enumerate((230, 305, 380, 455, 530)):
        d.ell(x, 472 + bob, 17 if i != 2 else 22, 17 if i != 2 else 22, fill=RED if i % 2 == 0 else (30, 10, 14, 255), outline=(246, 220, 150), w=3)
    g = (t * 0.5) % 1.4
    if g < 1: d.line([(170 + g * 440, 260 + bob), (130 + g * 440, 500 + bob)], with_alpha(WHITE, .5 * math.sin(math.pi * g)), 10)
    return d.out()

def art_cta(sc, t):
    d = D()
    cut = 0.45 + 0.08 * math.sin(t * 2)
    puppet(d, t, oy=-40, cut=cut)
    a1 = eo((t - 0.2) / 0.7); a2 = eo((t - 0.6) / 0.7)
    d.text(380, 330 - 20 * (1 - a1), "THINK LIKE", CIN7(58), with_alpha(WHITE, a1), spacing=10)
    d.text(380, 445 - 20 * (1 - a2), "THE 1%", CIN9(150), with_alpha(GOLDC, a2))
    a3 = eo((t - 0.1) / 0.5); pul = 1 + 0.045 * math.sin(t * 5)
    if a3 > 0:
        w2, h2 = 190 * pul, 52 * pul
        d.rect(380 - w2, 612 - h2, 380 + w2, 612 + h2, fill=with_alpha(RED, a3), rad=int(h2))
        d.text(380, 614, "FOLLOW", BEBAS(76), with_alpha(WHITE, a3))
    return d.out()

ARTS = dict(puppet=art_puppet, onepct=art_onepct, mask=art_mask, moon=art_moon, candles=art_candles,
            dagger=art_dagger, hourglass=art_hourglass, cage=art_cage, crown=art_crown, cta=art_cta)

# ---------------------------------------------------------------- overlay text
def spaced(draw, cx, cy, s, font, fill, sp):
    ws = [font.getlength(c) for c in s]; tw = sum(ws) + sp * (len(s) - 1); x = cx - tw / 2
    for c, wd in zip(s, ws): draw.text((x, cy), c, font=font, fill=fill, anchor="lm"); x += wd + sp

HDR = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); hd = ImageDraw.Draw(HDR)
spaced(hd, W / 2, 45, "THE 1% PLAYBOOK", CIN7(34), (150, 132, 96, 255), 9)
hd.line([(170, 45), (250, 45)], fill=(120, 30, 36, 255), width=2); hd.line([(830, 45), (910, 45)], fill=(120, 30, 36, 255), width=2)

HEAD_CACHE = {}
def heading(sc, t):
    if not sc["head"]: return None, 0
    if sc["head"] not in HEAD_CACHE:
        im = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        spaced(dr, W / 2, 62, sc["head"], CIN9(104), WHITE + (255,), 10)
        spaced(dr, W / 2, 162, sc["sub"], CIN7(44), GOLDC + (255,), 7)
        HEAD_CACHE[sc["head"]] = im
    return HEAD_CACHE[sc["head"]], t

WORD_CACHE = {}
def word_img(w, col):
    k = (w, col)
    if k not in WORD_CACHE:
        wd = int(CAP.getlength(w)) + 24; im = Image.new("RGBA", (wd, 170), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12, 85), w, font=CAP, fill=col + (255,), anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0, 255))
        WORD_CACHE[k] = im
    return WORD_CACHE[k]

def captions(frame, t):
    for a, b, ch in CHUNKS:
        if not (a <= t < b): continue
        # layout
        lines, cur, ln = [], [], 0; sp = CAP.getlength(" ")
        for w in ch:
            wd = CAP.getlength(w["w"])
            if cur and ln + sp + wd > CAP_MAXW: lines.append((cur, ln)); cur, ln = [], 0
            ln += (sp if cur else 0) + wd; cur.append(w)
        lines.append((cur, ln))
        y0 = 1440 - (len(lines) - 1) * CAP_LH / 2
        fade_out = clamp((b - t) / 0.12) if b < TOTAL else 1
        for li, (ws, lw) in enumerate(lines):
            x = W / 2 - lw / 2; y = y0 + li * CAP_LH
            for w in ws:
                wd = CAP.getlength(w["w"])
                if t >= w["s"]:
                    active = t < w["e"]
                    col = GOLDC if w["gold"] else (RED if active else WHITE)
                    im = word_img(w["w"], col)
                    pp = eo((t - w["s"]) / 0.14); sc_ = 1.1 - 0.1 * pp
                    if sc_ != 1: im = im.resize((max(1, int(im.width * sc_)), max(1, int(im.height * sc_))), Image.BILINEAR)
                    al = pp * fade_out
                    if al < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
                    frame.alpha_composite(im, (int(x + wd / 2 - im.width / 2), int(y - im.height / 2)))
                else:
                    im = word_img(w["w"], WHITE).copy(); al = 0.22 * fade_out * clamp((t - a) / 0.12)
                    im.putalpha(im.getchannel("A").point(lambda v: int(v * al)))
                    frame.alpha_composite(im, (int(x + wd / 2 - im.width / 2), int(y - im.height / 2)))
                x += wd + sp
        break

# ---------------------------------------------------------------- frame
def scene_at(t):
    cur = SC[0]
    for s in SC:
        if t >= s["vstart"]: cur = s
    return cur

def render(i):
    t = i / FPS
    f = background(t)
    sc = scene_at(t); lt_ = t - sc["vstart"]; si = SC.index(sc)
    send = SC[si + 1]["vstart"] if si + 1 < len(SC) else TOTAL + 1
    frame = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA")
    # dust
    dd = ImageDraw.Draw(frame)
    for k in range(70):
        ph = (t * (0.01 + DUST[k, 2] * 0.02) + DUST[k, 3]) % 1
        x = DUST[k, 0] * W + 30 * math.sin(t * 0.5 + k); y = H - ph * H
        a = int(110 * math.sin(math.pi * ph) * (0.4 + DUST[k, 1] * 0.6))
        dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(214, 170, 110, a))
    shake = 0.0 if t < 0.15 else max(0, 1 - lt_ / 0.35)
    g = np.random.default_rng(i)
    sx, sy = (g.uniform(-10, 10) * shake, g.uniform(-10, 10) * shake)
    # art
    if t >= SC[0]["vstart"]:
        a_in = eo(lt_ / 0.45); a_out = clamp((send - t) / 0.3) if si + 1 < len(SC) else 1
        art = ARTS[sc["art"]](sc, lt_)
        zoom = (0.92 + 0.08 * a_in) * (1 + 0.035 * clamp(lt_ / 8))
        if abs(zoom - 1) > 1e-3: art = art.resize((int(A * zoom), int(A * zoom)), Image.BICUBIC)
        al = a_in * a_out
        glow = art.filter(ImageFilter.GaussianBlur(16)); glow.putalpha(glow.getchannel("A").point(lambda v: int(min(255, v * 1.3) * al)))
        if al < 1: art.putalpha(art.getchannel("A").point(lambda v: int(v * al)))
        px, py = int(W / 2 - art.width / 2 + sx), int(ART_Y + A / 2 - art.height / 2 + sy)
        frame.alpha_composite(glow, (px, py)); frame.alpha_composite(art, (px, py))
        him, _ = heading(sc, lt_)
        if him is not None:
            ha = eo(lt_ / 0.5) * a_out; im = him.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * ha)))
            frame.alpha_composite(im, (int(sx), int(300 - 30 * (1 - eo(lt_ / 0.5)) + sy)))
            bw = int(260 * eo((lt_ - 0.2) / 0.6))
            if bw > 0: ImageDraw.Draw(frame).rectangle([W / 2 - bw, 412 + sy, W / 2 + bw, 416 + sy], fill=(RED[0], RED[1], RED[2], int(255 * a_out)))
        ha = eo(t / 1.0); hdr = HDR.copy(); hdr.putalpha(hdr.getchannel("A").point(lambda v: int(v * ha)))
        frame.alpha_composite(hdr, (0, 175))
    captions(frame, t)
    out = np.asarray(frame.convert("RGB"), np.float32)
    out *= VIGN_DARK * 0.35 + 0.65
    # scene-start glitch + red flash
    if t >= SC[0]["vstart"] and lt_ < 0.2:
        k = 1 - lt_ / 0.2; off = int(16 * k)
        if off:
            out[..., 0] = np.roll(out[..., 0], off, 1); out[..., 2] = np.roll(out[..., 2], -off, 1)
            for _ in range(4):
                y = g.integers(0, H - 80); h = g.integers(10, 70); out[y:y + h] = np.roll(out[y:y + h], int(g.integers(-40, 40) * k), 1)
        out[..., 0] += 55 * k ** 2; out[..., 1] += 10 * k ** 2; out[..., 2] += 12 * k ** 2
    out += GRAIN[i % 6][..., None] * 0.28
    fade = clamp((TOTAL - t) / 0.7) * clamp(t / 0.15 + (1 if t >= 0.15 else 0))
    if t < 0.15: fade = 0
    out *= fade
    return np.clip(out, 0, 255).astype(np.uint8)

def worker(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS), path], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(render(i).tobytes())
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "full"
    if mode == "stills":
        for tt in sys.argv[3:]:
            Image.fromarray(render(int(float(tt) * FPS))).save(f"{S}/build/still_{float(tt):06.2f}.png")
        sys.exit()
    if mode == "timing":
        for a, b, ch in CHUNKS: print(f"{a:6.2f}-{b:6.2f}", " ".join(f"{w['w']}@{w['s']:.2f}" for w in ch))
        sys.exit()
    from multiprocessing import Pool
    n = 4; step = math.ceil(NFR / n)
    jobs = [(k * step, min(NFR, (k + 1) * step), f"{S}/build/seg{k}.mp4") for k in range(n)]
    with Pool(n) as pool: segs = pool.map(worker, jobs)
    open(S + "/build/segs.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
    print("frames", NFR)
