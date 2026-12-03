import json, math, re, sys, os, subprocess, importlib
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S, EPM = sys.argv[1], sys.argv[2]
sys.path.insert(0, S + "/frc/src")
EP = importlib.import_module(EPM); from common import speak_token
B = f"{S}/frc/build/{EPM}"
W, H, FPS = 1080, 1920, 30
F = S + "/fonts/"
def FT(name, n): return ImageFont.truetype(F + name + ".woff", int(n))
PF9 = lambda n: FT("playfair900", n); PF7 = lambda n: FT("playfair700", n); PFI = lambda n: FT("playfair400i", n)
OS6 = lambda n: FT("oswald600", n); OS4 = lambda n: FT("oswald400", n)

WHITE = (240, 236, 228); GOLD = (214, 176, 88); DIM = (128, 120, 106); NEG = (200, 78, 64); DARK = (18, 17, 16)

tl = json.load(open(B + "/timeline.json")); SC = tl["scenes"]; TOTAL = tl["total"]
SC[0]["vstart"] = 0.1
for s in SC[1:]: s["vstart"] = s["start"]
NFR = int(math.ceil(TOTAL * FPS))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def wa(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))

# ------------------------------------------------------------ word timing
voice, VSR = sf.read(B + "/voice_raw.wav", dtype="float32")
def syll(w): return max(1, len(re.findall(r"[aeiouy]+", w.lower())))
def silences(a, b):
    x = voice[int(a * VSR):int(b * VSR)]; fr = int(0.01 * VSR); n = len(x) // fr
    r = np.sqrt(np.mean(x[: n * fr].reshape(n, fr) ** 2, 1)); q = r < 0.06 * r.max(); runs, st = [], None
    for k, v in enumerate(q):
        if v and st is None: st = k
        if not v and st is not None:
            if k - st >= 4 and st > 3: runs.append((a + st * 0.01, a + k * 0.01))
            st = None
    return runs
def word_times(line):
    toks = [[w, syll(speak_token(w))] for w in line["text"].split()]
    phr, cur = [], []
    for tk in toks:
        cur.append(tk)
        if re.search(r"[,.:?]$", tk[0]) and not re.search(r"\d,\d", tk[0][-4:]): phr.append(cur); cur = []
    if cur: phr.append(cur)
    a, b = line["start"], line["end"] - 0.08
    runs = silences(a, b)
    ws = [sum(t[1] + 0.35 for t in p) for p in phr]; tot = sum(ws); spans, x = [], a
    cum = np.cumsum(ws)[:-1] / tot * (b - a) + a  # expected phrase boundaries
    import itertools
    nb = len(cum); cuts = [(e, e) for e in cum]
    if nb and len(runs) >= nb:
        best, bc = None, 1e9
        for combo in itertools.combinations(runs, nb):  # ordered, distinct
            spans_ok = all(combo[k + 1][0] - combo[k][1] > 0.2 for k in range(nb - 1)) and combo[0][0] - a > 0.2 and b - combo[-1][1] > 0.2
            if not spans_ok: continue
            c = sum(abs((r[0] + r[1]) / 2 - e) - 0.8 * (r[1] - r[0]) for r, e in zip(combo, cum))
            if c < bc: best, bc = combo, c
        if best is not None: cuts = list(best)
    bounds = [a] + [x for r in cuts for x in r] + [b]
    spans = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(len(phr))]
    out = []
    for p, (pa, pb) in zip(phr, spans):
        ws = sum(t[1] + 0.35 for t in p); x = pa
        for t in p:
            d = (pb - pa) * (t[1] + 0.35) / ws
            disp = re.sub(r"[.,!?:]+$", "", t[0]).upper()
            key = re.sub(r"[^a-z0-9]", "", t[0].lower())
            out.append(dict(w=disp, s=x, e=x + d, gold=key in EP.GOLD, brk=bool(re.search(r"[,.:?]$", t[0]))))
            x += d
    return out

CAP = OS6(98); CAP_MAXW = 940; CAP_LH = 120; CAP_Y = 1400
def chunkify(words):
    phr, cur = [], []
    for w in words:
        cur.append(w)
        if w["brk"]: phr.append(cur); cur = []
    if cur: phr.append(cur)
    chunks = []
    for p in phr:
        n = math.ceil(len(p) / 4); base, extra = divmod(len(p), n); k = 0
        for j in range(n): m = base + (1 if j < extra else 0); chunks.append(p[k:k + m]); k += m
    return chunks
CHUNKS = []
all_lines = [(si, ln) for si, s in enumerate(SC) for ln in s["lines"]]
for idx, (si, ln) in enumerate(all_lines):
    ln["words"] = word_times(ln); chs = chunkify(ln["words"])
    nxt = all_lines[idx + 1][1]["start"] if idx + 1 < len(all_lines) else TOTAL
    for k, ch in enumerate(chs):
        a = ch[0]["s"] - 0.04
        b = chs[k + 1][0]["s"] - 0.04 if k + 1 < len(chs) else min(nxt - 0.04, ln["end"] + 0.6)
        CHUNKS.append((a, b, ch))

# ------------------------------------------------------------ background
rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.55)) ** 2)
vign = np.clip(1.15 - r, 0, 1) ** 1.6
BG = np.zeros((H, W, 3), np.float32); BG[..., 0] = 7 + 13 * vign; BG[..., 1] = 7 + 11 * vign; BG[..., 2] = 8 + 9 * vign
gb = np.exp(-((yy - H * 1.0) / 300) ** 2) * np.exp(-((xx - W / 2) / 560) ** 2)
BG[..., 0] += 26 * gb; BG[..., 1] += 19 * gb; BG[..., 2] += 8 * gb
VD = (np.clip(1.25 - r * 0.95, 0.25, 1) ** 1.2)[..., None]
def smoke_tex(h, w, seed):
    g = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for oc, amp in [(6, 1), (12, .5), (24, .25), (48, .12)]:
        sm = Image.fromarray((g.random((max(2, h * oc // w), oc)) * 255).astype(np.uint8))
        acc += np.asarray(sm.resize((w, h), Image.BICUBIC), np.float32) / 255 * amp
    acc = (acc - acc.min()) / (acc.max() - acc.min()); return np.clip((acc - 0.45) * 2.2, 0, 1) ** 1.5
SM1 = smoke_tex(H + 900, W, 21); SM2 = smoke_tex(H + 900, W, 22)
GRAIN = [np.asarray(Image.fromarray(((rng.normal(0, 1, (H // 2, W // 2)) * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.NEAREST), np.float32)[..., None] - 128 for _ in range(6)]
DUST = rng.random((70, 4))
def background(t):
    f = BG.copy(); o1 = int((t * 12) % 900); o2 = int((t * 22 + 300) % 900)
    s = SM1[900 - o1: 900 - o1 + H] * 0.5 + SM2[o2: o2 + H] * 0.35
    f[..., 0] += s * 18; f[..., 1] += s * 16; f[..., 2] += s * 14
    return f

# ------------------------------------------------------------ drawing
SS = 2; A = 760; ART_Y = 390
class D:
    def __init__(self): self.im = Image.new("RGBA", (A * SS, A * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def P(self, pts): return [(x * SS, y * SS) for x, y in pts]
    def line(self, pts, c, w=3): self.d.line(self.P(pts), fill=c, width=max(1, int(w * SS)), joint="curve")
    def poly(self, pts, fill=None, outline=None, w=3):
        self.d.polygon(self.P(pts), fill=fill)
        if outline: self.line(list(pts) + [pts[0], pts[1]], outline, w)
    def ell(self, cx, cy, rx, ry, fill=None, outline=None, w=3):
        if rx <= 0 or ry <= 0: return
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=fill, outline=outline, width=int(w * SS))
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=3, rad=0):
        if x1 - x0 < 0.5 or y1 - y0 < 0.5: return
        rad = min(rad, (x1 - x0) / 2, (y1 - y0) / 2)
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=rad * SS, fill=fill, outline=outline, width=int(w * SS) if outline else 0)
    def text(self, x, y, s, font, fill, anchor="mm", spacing=0):
        f = font.font_variant(size=int(font.size * SS))
        if spacing:
            ws = [f.getlength(c) for c in s]; tw = sum(ws) + spacing * SS * (len(s) - 1)
            x0 = x * SS - (tw / 2 if anchor[0] == "m" else (tw if anchor[0] == "r" else 0))
            for c, wd in zip(s, ws): self.d.text((x0, y * SS), c, font=f, fill=fill, anchor="l" + anchor[1]); x0 += wd + spacing * SS
        else: self.d.text((x * SS, y * SS), s, font=f, fill=fill, anchor=anchor)
    def layer(self, other, a):
        im = other.im
        if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp(a))))
        self.im.alpha_composite(im)
    def out(self): return self.im.resize((A, A), Image.LANCZOS)
def lt(sc, i):
    ln = sc["lines"][min(i, len(sc["lines"]) - 1)]; return ln["start"] - sc["vstart"], ln["end"] - sc["vstart"]
def rot(pts, cx, cy, a):
    c, s = math.cos(a), math.sin(a); return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]
def money(v): return f"{int(round(v)):,}"

# ------------------------------------------------------------ scenes
def art_desk(sc, t):
    d = D(); fl = 0.88 + 0.12 * math.sin(t * 7) * math.sin(t * 2.3)
    cone = D(); cone.poly([(440, 282), (522, 294), (640, 562), (210, 562)], fill=wa(GOLD, .17 * fl)); d.layer(cone, 1)
    d.ell(300, 562, 210, 10, fill=wa(GOLD, .22 * fl))
    d.rect(80, 560, 700, 582, fill=(34, 29, 24, 255), outline=wa(GOLD, .7), w=3, rad=4)
    for x in (110, 670): d.line([(x, 582), (x, 740)], wa(GOLD, .5), 6)
    d.line([(600, 558), (630, 360), (520, 262)], DIM, 7); d.ell(600, 556, 40, 8, fill=DIM)
    d.poly([(462, 228), (548, 246), (524, 296), (438, 280)], fill=(26, 24, 22, 255), outline=GOLD, w=4)
    d.ell(480, 288, 10, 6, fill=wa((255, 236, 180), fl))
    for i, (x, y, a) in enumerate([(400, 548, -.08), (450, 551, .12), (360, 552, .2)]):
        d.poly(rot([(x - 40, y - 7), (x + 40, y - 7), (x + 40, y + 7), (x - 40, y + 7)], x, y, a), fill=(205, 198, 184, 255))
    d.rect(500, 528, 556, 556, fill=(40, 38, 36, 255), outline=DIM, w=2, rad=4)
    for i in range(3):
        for j in range(2): d.rect(507 + i * 16, 537 + j * 9, 515 + i * 16, 542 + j * 9, fill=DIM)
    d.poly([(196, 560), (214, 470), (282, 442), (318, 442), (370, 470), (382, 560)], fill=(14, 13, 12, 255), outline=WHITE, w=4)
    d.ell(300, 400 + 3 * math.sin(t * .9), 40, 44, fill=(14, 13, 12, 255), outline=WHITE, w=4)
    d.line([(350, 500), (400, 540)], WHITE, 7)
    return d.out()

EXP = [45, 12, 89, 23, 150, 60, 35, 18, 240, 9, 74, 31, 120, 55, 16, 99, 38, 210, 27, 66]
def art_balance(sc, t):
    d = D(); a1, e1 = lt(sc, 0); a2, e2 = lt(sc, 1); end = e2 + 0.6
    if t < a1 + 0.3: v = 0
    elif t < e1: v = 3000 * eio((t - a1 - 0.3) / (e1 - a1 - 0.3))
    elif t < a2: v = 3000
    else: v = 3000 * (1 - clamp((t - a2) / (end - a2)) ** 1.4)
    d.text(380, 150, "BALANCE", OS4(40), wa(DIM, 1), spacing=10)
    col = NEG if (v < 700 and t > a2) else WHITE
    d.text(380, 300, money(v), PF9(170), col)
    d.text(380 - 270, 238, "RM", OS6(54), GOLD, anchor="lm")
    day = 1 + 29 * clamp((t - a1) / (end - a1))
    d.rect(100, 470, 660, 482, fill=wa(DIM, .35), rad=6); d.rect(100, 470, 100 + 560 * (day - 1) / 29 + 1, 482, fill=GOLD, rad=6)
    d.text(100, 530, f"DAY {int(day)}", OS6(40), WHITE, anchor="lm"); d.text(660, 530, "DAY 30", OS4(40), DIM, anchor="rm")
    sa = eo((t - a1 - 0.3) / .4) * (1 - eo((t - a2) / .4))
    if sa > 0: d.text(380, 640, "+RM3,000  SALARY", OS6(50), wa(GOLD, sa))
    if t > a2:
        k0 = int((t - a2) / 0.32)
        for k in range(max(0, k0 - 5), k0 + 1):
            age = t - a2 - k * 0.32
            if age < 0 or a2 + k * 0.32 > end: continue
            x = 150 + (k * 137) % 460; y = 730 - age * 75; al = clamp(1 - age / 1.5)
            if al > 0: d.text(x, y, f"-RM{EXP[k % len(EXP)]}", OS6(44), wa(NEG, al))
    return d.out()

def ic_bolt(d, x, y): d.poly([(x + 8, y - 52), (x - 30, y + 8), (x - 2, y + 8), (x - 16, y + 54), (x + 32, y - 12), (x + 4, y - 12), (x + 22, y - 52)], fill=GOLD)
def ic_cloud(d, x, y, t):
    for cx, cy, rr in [(x - 22, y - 6, 24), (x + 4, y - 20, 30), (x + 30, y - 4, 22)]: d.ell(cx, cy, rr, rr, fill=GOLD)
    d.rect(x - 46, y - 6, x + 52, y + 16, fill=GOLD, rad=10)
    for i in range(4):
        ph = (t * 1.6 + i * .25) % 1; xx_ = x - 30 + i * 22; yy_ = y + 24 + ph * 34
        d.line([(xx_, yy_), (xx_ - 5, yy_ + 12)], wa(WHITE, 1 - ph), 3)
def ic_friends(d, x, y):
    for dx, s in [(-34, .8), (34, .8), (0, 1)]:
        d.ell(x + dx, y - 22 * s, 16 * s, 16 * s, fill=GOLD if s == 1 else DIM)
        d.d.chord([(x + dx - 30 * s) * SS, (y + 2) * SS, (x + dx + 30 * s) * SS, (y + 62 * s) * SS], 180, 360, fill=GOLD if s == 1 else DIM)
ROWS = [("STRESS", 150), ("BAD DAY", 89), ("FRIENDS", 450)]
def art_triggers(sc, t):
    d = D(); ys = [170, 370, 570]
    for i, (lab, amt) in enumerate(ROWS):
        a = eo((t - lt(sc, i)[0]) / 0.5)
        if a <= 0: continue
        off = 120 * (1 - a); y = ys[i]; row = D()
        [ic_bolt, lambda dd, x, yy: ic_cloud(dd, x, yy, t), ic_friends][i](row, 110 + off, y)
        row.text(200 + off, y, lab, OS6(66), WHITE, anchor="lm")
        row.text(690 + off, y, f"-RM{amt}", OS6(60), NEG, anchor="rm")
        row.line([(60 + off, y + 90), (700 + off, y + 90)], wa(DIM, .5), 2)
        d.layer(row, a)
    ta = eo((t - lt(sc, 2)[1] + 0.2) / 0.5)
    if ta > 0: d.text(690, 720, f"TOTAL  -RM{sum(r[1] for r in ROWS)}", OS6(48), wa(NEG, ta), anchor="rm")
    return d.out()

def art_question(sc, t):
    d = D()
    for i in range(10):
        sp = 70 + DUST[i, 2] * 60; y = ((t * sp + DUST[i, 3] * 900) % 900) - 120; x = 60 + DUST[i, 0] * 640
        a = t * (0.6 + DUST[i, 1]) + i; rc = D()
        pts = rot([(x - 34, y - 46), (x + 34, y - 46), (x + 34, y + 46), (x - 34, y + 46)], x, y, a)
        rc.poly(pts, fill=(200, 194, 180, 255))
        for k in range(4):
            yy_ = y - 30 + k * 16; rc.line(rot([(x - 24, yy_), (x + (24 if k < 3 else 4), yy_)], x, y, a), (120, 114, 104, 255), 3)
        d.layer(rc, .28)
    s = 1 + 0.025 * math.sin(t * 2.2)
    d.text(380, 360, "?", PF9(430 * s), GOLD)
    ba = eo((t - lt(sc, 1)[0]) / .5)
    if ba > 0:
        d.text(380, 690, "BALANCE:  RM0.00", OS6(52), wa(NEG, ba * (0.75 + 0.25 * math.sin(t * 8))))
    return d.out()

def art_bars(sc, t):
    d = D(); base = 640
    bars = [(150, 310, 230, "RM3,000", lt(sc, 1)[0]), (450, 610, 440, "RM6,000", lt(sc, 2)[0])]
    d.line([(70, base), (690, base)], wa(DIM, .8), 3)
    d.text(380, 70, "INCOME  vs  SPENDING", OS4(38), DIM, spacing=6)
    for x0, x1, h, lab, ts in bars:
        top = base - h; ap = eo(t / .6)
        d.rect(x0, top, x1, base, outline=wa(GOLD, ap), w=4, rad=6)
        f = eio((t - ts) / 1.6)
        if f > 0: d.rect(x0 + 6, base - (h - 6) * f, x1 - 6, base - 2, fill=wa(NEG, .85), rad=4)
        d.text((x0 + x1) / 2, base + 50, lab, OS6(52), wa(WHITE, ap))
        if f >= 1:
            a = eo((t - ts - 1.6) / .4); d.text((x0 + x1) / 2, top - 36, "100% SPENT", OS6(38), wa(NEG, a))
    return d.out()

def inc_y(x):
    for xs, y in [(250, 560), (410, 460), (570, 340), (9999, 220)]:
        if x < xs: return y
def art_inflation(sc, t):
    d = D(); a0, e0 = lt(sc, 0); p = eio((t - a0 + 0.2) / (e0 - a0 + 0.6))
    d.line([(90, 140), (90, 640), (690, 640)], wa(DIM, .9), 3)
    d.line([(110, 110), (150, 110)], GOLD, 6); d.text(162, 110, "INCOME", OS4(34), GOLD, anchor="lm")
    d.line([(330, 110), (370, 110)], WHITE, 4); d.text(382, 110, "EXPENSES", OS4(34), WHITE, anchor="lm")
    xe = 90 + 600 * p
    if p > 0:
        xs = np.arange(90, xe, 3)
        iy = [inc_y(x) for x in xs]
        ey = np.array([inc_y(max(90, x - 45)) for x in xs], np.float32) + 16
        ey = np.convolve(np.pad(ey, 12, mode="edge"), np.ones(25) / 25, mode="valid")
        pts_i, pts_e = list(zip(xs, iy)), list(zip(xs, ey))
        if len(pts_i) > 1:
            gap = D(); gap.poly(pts_i + pts_e[::-1], fill=wa(GOLD, .14)); d.layer(gap, 1)
            d.line(pts_e, WHITE, 4); d.line(pts_i, GOLD, 6)
    la = eo((t - lt(sc, 1)[0]) / .5)
    if la > 0: d.text(380, 712, "LIFESTYLE INFLATION", PF7(50), wa(GOLD, la))
    ga = eo((t - lt(sc, 3)[0]) / .4)
    if ga > 0:
        pu = 0.7 + 0.3 * math.sin(t * 6)
        d.line([(660, 200), (676, 200), (676, 262), (660, 262)], wa(NEG, ga), 4)
        d.text(560, 168, "SAVINGS: RM0", OS6(36), wa(NEG, ga * pu))
    return d.out()

def art_scale(sc, t):
    d = D(); t2 = lt(sc, 1)[0]
    ang = math.radians(-10 + 22 * eio((t - t2) / 1.2))
    px, py = 380, 200; L = 270
    d.line([(380, 200), (380, 600)], GOLD, 9); d.poly([(300, 640), (460, 640), (420, 600), (340, 600)], fill=GOLD)
    lx, ly = px - L * math.cos(ang), py - L * math.sin(ang); rx, ry = px + L * math.cos(ang), py + L * math.sin(ang)
    d.line([(lx, ly), (rx, ry)], GOLD, 8); d.ell(px, py, 14, 14, fill=WHITE)
    for (x, y), lab, c in [((lx, ly), "LOOK RICH", NEG), ((rx, ry), "BE SECURE", GOLD)]:
        d.line([(x, y), (x - 70, y + 150)], wa(DIM, 1), 2); d.line([(x, y), (x + 70, y + 150)], wa(DIM, 1), 2)
        d.d.chord([(x - 95) * SS, (y + 110) * SS, (x + 95) * SS, (y + 190) * SS], 0, 180, fill=c)
        d.text(x, y + 225, lab, OS6(44), c)
    ca = eo((t - lt(sc, 2)[0]) / .5)
    if ca > 0:
        c2 = D(); c2.text(345, 720, "CAN PAY", OS6(46), WHITE, anchor="rm"); c2.text(415, 720, "CAN AFFORD", OS6(46), GOLD, anchor="lm")
        c2.line([(363, 711), (397, 711)], NEG, 5); c2.line([(363, 729), (397, 729)], NEG, 5); c2.line([(371, 746), (389, 694)], NEG, 5)
        d.layer(c2, ca)
    return d.out()

def art_jar(sc, t):
    d = D(); a2, e2 = lt(sc, 1); a3, e3 = lt(sc, 2)
    sealed = t >= a3
    if t < a2: lvl = 30
    elif t < a3: lvl = 30 + 30 * clamp((t - a2) / (a3 - a2))
    else: lvl = 60 + 250 * eio((t - a3) / (e3 - a3 + 0.8))
    x0, x1, yb = 240, 520, 660
    fill = D(); fill.rect(x0 + 8, yb - lvl, x1 - 8, yb - 8, fill=wa(GOLD, .9), rad=30)
    for yl in range(int(yb - 20), int(yb - lvl), -16): fill.line([(x0 + 14, yl), (x1 - 14, yl)], (150, 118, 50, 255), 2)
    d.layer(fill, 1)
    if t > a2 - 0.2:  # coins pouring in
        for k in range(14):
            ph = (t * 1.1 + k / 14) % 1; y = -30 + ph * (yb - lvl + 30); x = 380 + 60 * math.sin(k * 2.1)
            d.ell(x, y, 16, 8, fill=GOLD, outline=(150, 118, 50, 255), w=2)
    if t > a2 and not sealed:  # leak
        for k in range(8):
            ph = (t * 1.3 + k / 8) % 1; x = 524 + ph * 120; y = 610 + ph * ph * 160
            d.ell(x, y, 13, 7, fill=wa(GOLD, 1 - ph))
        d.text(640, 560, "LEAKS", OS6(40), wa(NEG, .9))
    d.rect(x0, 250, x1, yb, outline=wa(WHITE, .85), w=5, rad=48)
    d.rect(280, 214, 480, 252, outline=wa(WHITE, .85), w=5, rad=10)
    ck = [(520, 585), (506, 600), (522, 612), (508, 628)]
    if sealed:
        g = eo((t - a3) / .4); d.line(ck, wa(GOLD, 1), 9 * (1 + .3 * (1 - g))); d.ell(514, 606, 22 * g, 22 * g, outline=wa(GOLD, g), w=3)
        d.text(380, 720, "DISCIPLINE", PF7(54), wa(GOLD, g))
    else: d.line(ck, NEG, 4)
    sa = eo((t - a2) / .4)
    if sa > 0: d.text(130, 300, "SALARY", OS6(42), wa(GOLD, sa * (1 - eo((t - a3) / .4) * .6)), spacing=8)
    return d.out()

def art_endcard(sc, t):
    d = D(); a = [eo((t - k) / .6) for k in (0.1, 0.5, 1.0, 1.4, 1.8)]
    d.text(380, 220 + 20 * (1 - a[0]), "MONEY IS", PF9(104), wa(WHITE, a[0]))
    d.text(380, 340 + 20 * (1 - a[1]), "PSYCHOLOGY.", PF9(96), wa(GOLD, a[1]))
    w_ = 160 * a[2]; d.line([(380 - w_, 430), (380 + w_, 430)], GOLD, 3)
    d.text(380, 488, "UNDERSTAND THE GAME.", OS4(42), wa(WHITE, a[2]), spacing=8)
    pul = 1 + 0.04 * math.sin(t * 5); w2, h2 = 175 * pul, 48 * pul
    if a[3] > 0:
        d.rect(380 - w2, 610 - h2, 380 + w2, 610 + h2, fill=wa(GOLD, a[3]), rad=int(h2))
        d.text(380, 612, "FOLLOW", OS6(64), wa(DARK, a[3]), spacing=6)
    d.text(380, 716, "Financial reality. Human behaviour. No sugarcoating.", PFI(30), wa(DIM, a[4]))
    return d.out()

def wt(sc, li, word):  # start time (relative to scene) of the first matching spoken word in line li
    for w in sc["lines"][li]["words"]:
        if w["w"] == word: return w["s"] - sc["vstart"]
    raise KeyError(word)
_af = f"{S}/frc/src/{EPM}_arts.py"
if os.path.exists(_af): exec(open(_af).read())
ARTS = {k[4:]: v for k, v in globals().items() if k.startswith("art_")}

# ------------------------------------------------------------ overlays
def spaced(dr, cx, cy, s, font, fill, sp):
    ws = [font.getlength(c) for c in s]; tw = sum(ws) + sp * (len(s) - 1); x = cx - tw / 2
    for c, wd in zip(s, ws): dr.text((x, cy), c, font=font, fill=fill, anchor="lm"); x += wd + sp
    return cx - tw / 2, cx + tw / 2
HDR = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); hd = ImageDraw.Draw(HDR)
x0, x1 = spaced(hd, W / 2 - 50, 45, "FINANCIAL REALITY CHECK", OS4(32), DIM + (255,), 8)
hd.rounded_rectangle([x1 + 18, 26, x1 + 118, 64], radius=6, outline=GOLD + (255,), width=2)
spaced(hd, x1 + 68, 45, EP.EP, OS6(26), GOLD + (255,), 3)
LBL = {}
def label_img(s):
    if s not in LBL:
        im = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); f = PFI(52)
        tw = f.getlength(s); dr.text((W / 2, 45), s, font=f, fill=GOLD + (255,), anchor="mm")
        for sgn in (-1, 1):
            xa = W / 2 + sgn * (tw / 2 + 24); dr.line([(xa, 48), (xa + sgn * 70, 48)], fill=GOLD + (160,), width=2)
        LBL[s] = im
    return LBL[s]
WC = {}
def word_img(w, col):
    k = (w, col)
    if k not in WC:
        wd = int(CAP.getlength(w)) + 24; im = Image.new("RGBA", (wd, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((12, 80), w, font=CAP, fill=col + (255,), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0, 255)); WC[k] = im
    return WC[k]
def faded(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * clamp(a)))); return im
def captions(frame, t):
    for a, b, ch in CHUNKS:
        if not (a <= t < b): continue
        lines, cur, ln = [], [], 0; sp = CAP.getlength(" ")
        for w in ch:
            wd = CAP.getlength(w["w"])
            if cur and ln + sp + wd > CAP_MAXW: lines.append((cur, ln)); cur, ln = [], 0
            ln += (sp if cur else 0) + wd; cur.append(w)
        lines.append((cur, ln)); y0 = CAP_Y - (len(lines) - 1) * CAP_LH / 2; fo = clamp((b - t) / 0.12)
        for li, (ws, lw) in enumerate(lines):
            x = W / 2 - lw / 2; y = y0 + li * CAP_LH
            for w in ws:
                wd = CAP.getlength(w["w"])
                if t >= w["s"]:
                    col = GOLD if (w["gold"] or t < w["e"]) else WHITE; im = word_img(w["w"], col)
                    pp = eo((t - w["s"]) / 0.14); s_ = 1.08 - 0.08 * pp
                    if s_ != 1: im = im.resize((max(1, int(im.width * s_)), max(1, int(im.height * s_))), Image.BILINEAR)
                    im = faded(im, (0.3 + 0.7 * pp) * fo)
                else: im = faded(word_img(w["w"], WHITE), 0.2 * fo * clamp((t - a) / .12))
                frame.alpha_composite(im, (int(x + wd / 2 - im.width / 2), int(y - im.height / 2))); x += wd + sp
        break

def render(i):
    t = i / FPS; f = background(t)
    sc = SC[0]
    for s in SC:
        if t >= s["vstart"]: sc = s
    si = SC.index(sc); lt_ = t - sc["vstart"]; send = SC[si + 1]["vstart"] if si + 1 < len(SC) else TOTAL + 1
    big = si == 0 or sc["label"] != SC[si - 1]["label"]
    frame = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert("RGBA"); dd = ImageDraw.Draw(frame)
    for k in range(70):
        ph = (t * (0.01 + DUST[k, 2] * 0.02) + DUST[k, 3]) % 1
        x = DUST[k, 0] * W + 30 * math.sin(t * 0.5 + k); y = H - ph * H; a = int(100 * math.sin(math.pi * ph) * (0.4 + DUST[k, 1] * 0.6))
        dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(214, 180, 110, a))
    g = np.random.default_rng(i); sh = max(0, 1 - lt_ / 0.3) if big and t > 0.1 else 0
    sx, sy = g.uniform(-6, 6) * sh, g.uniform(-6, 6) * sh
    if t >= SC[0]["vstart"]:
        a_in = eo(lt_ / 0.45); a_out = clamp((send - t) / 0.3) if si + 1 < len(SC) else 1
        art = ARTS[sc["art"]](sc, lt_)
        zoom = (0.94 + 0.06 * a_in) * (1 + 0.03 * clamp(lt_ / 8))
        if abs(zoom - 1) > 1e-3: art = art.resize((int(A * zoom), int(A * zoom)), Image.BICUBIC)
        al = a_in * a_out
        glow = art.filter(ImageFilter.GaussianBlur(14)); glow.putalpha(glow.getchannel("A").point(lambda v: int(min(255, v * 0.9) * al)))
        art = faded(art, al)
        px, py = int(W / 2 - art.width / 2 + sx), int(ART_Y + A / 2 - art.height / 2 + sy)
        frame.alpha_composite(glow, (px, py)); frame.alpha_composite(art, (px, py))
        if sc["label"]:
            nxt_same = si + 1 < len(SC) and SC[si + 1]["label"] == sc["label"]
            prev_same = si > 0 and SC[si - 1]["label"] == sc["label"]
            la = (1 if prev_same else eo(lt_ / 0.5)) * (1 if nxt_same else clamp((send - t) / 0.3))
            frame.alpha_composite(faded(label_img(sc["label"]), la), (0, 270))
        frame.alpha_composite(faded(HDR, eo(t / 1.0)), (0, 165))
    captions(frame, t)
    out = np.asarray(frame.convert("RGB"), np.float32); out *= VD * 0.35 + 0.65
    if big and t > 0.1 and lt_ < 0.25:
        k = 1 - lt_ / 0.25; out[..., 0] += 40 * k * k; out[..., 1] += 32 * k * k; out[..., 2] += 18 * k * k
    out += GRAIN[i % 6] * 0.2
    fade = 0 if t < 0.1 else clamp((t - 0.1) / 0.3) * clamp((TOTAL - t) / 0.8)
    return np.clip(out * fade, 0, 255).astype(np.uint8)

def worker(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-tune", "grain", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(a, b): p.stdin.write(render(i).tobytes())
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    mode = sys.argv[3] if len(sys.argv) > 3 else "full"
    if mode == "stills":
        for tt in sys.argv[4:]: Image.fromarray(render(int(float(tt) * FPS))).save(f"{B}/still_{float(tt):06.2f}.png")
        sys.exit()
    if mode == "timing":
        for a, b, ch in CHUNKS: print(f"{a:6.2f}-{b:6.2f}", " ".join(f"{w['w']}@{w['s']:.2f}" for w in ch))
        for s in SC: print(s["art"], round(s["vstart"], 2), round(s["end"], 2))
        sys.exit()
    from multiprocessing import Pool
    n = 4; step = math.ceil(NFR / n); jobs = [(k * step, min(NFR, (k + 1) * step), f"{B}/seg{k}.mp4") for k in range(n)]
    with Pool(n) as pool: segs = pool.map(worker, jobs)
    open(B + "/segs.txt", "w").write("".join(f"file '{s}'\n" for s in segs)); print("frames", NFR)
