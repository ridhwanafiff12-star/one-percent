# Episode 02 scene art. Executed inside render_ep.py (uses D, lt, wt, wa, eo, eio, clamp, fonts, colours).
INK = (34, 31, 28, 255); PAPER = (232, 226, 212, 255)

def sparkle(d, cx, cy, r, c):
    d.poly([(cx, cy - r), (cx + r * .22, cy - r * .22), (cx + r, cy), (cx + r * .22, cy + r * .22),
            (cx, cy + r), (cx - r * .22, cy + r * .22), (cx - r, cy), (cx - r * .22, cy - r * .22)], fill=c)

def art_bag(sc, t):
    d = D(); a2 = lt(sc, 1)[0]; g = eo((t - a2) / 0.9)
    if g > 0:
        gl = D(); rise = 150 * g
        for k, (rr, al) in enumerate([(150, .08), (105, .12), (70, .18)]):
            gl.ell(380, 300 - rise, rr * g, rr * g, fill=wa(GOLD, al))
        for k in range(12):
            ang = t * .4 + k * math.pi / 6; r0, r1 = 90 * g, 190 * g
            gl.line([(380 + r0 * math.cos(ang), 300 - rise + r0 * math.sin(ang)), (380 + r1 * math.cos(ang), 300 - rise + r1 * math.sin(ang))], wa(GOLD, .35 * g), 3)
        d.layer(gl, 1)
        sparkle(d, 380, 300 - rise, 56 * g * (1 + .08 * math.sin(t * 4)), wa((255, 236, 180), g))
        d.text(380, 300 - rise - 120, "THE FEELING", PFI(50), wa(GOLD, eo((t - a2 - .4) / .6)))
    d.d.arc([300 * SS, 250 * SS, 460 * SS, 420 * SS], 180, 360, fill=WHITE, width=6 * SS)
    d.poly([(220, 335), (540, 335), (572, 690), (188, 690)], fill=(20, 19, 18, 255), outline=WHITE, w=5)
    d.ell(300, 360, 7, 7, fill=WHITE); d.ell(460, 360, 7, 7, fill=WHITE)
    sw = 6 * math.sin(t * 1.6)
    d.line([(460, 360), (590 + sw, 420)], DIM, 2)
    tag = [(580 + sw, 410), (700 + sw, 410), (700 + sw, 470), (580 + sw, 470), (560 + sw, 440)]
    flip = t >= a2
    d.poly(tag, fill=GOLD if flip else (60, 56, 50, 255)); d.ell(574 + sw, 440, 5, 5, fill=(20, 19, 18, 255))
    d.text(642 + sw, 441, "FEELING" if flip else "PRODUCT", OS6(30), DARK if flip else WHITE)
    return d.out()

def ic_phone(d, x, y):
    d.rect(x - 26, y - 46, x + 26, y + 46, outline=GOLD, w=4, rad=9); d.rect(x - 18, y - 34, x + 18, y + 28, fill=wa(GOLD, .35), rad=3)
    d.ell(x, y + 37, 4, 4, fill=GOLD)
def ic_hanger(d, x, y):
    d.d.arc([(x - 10) * SS, (y - 52) * SS, (x + 10) * SS, (y - 32) * SS], 180, 90, fill=GOLD, width=4 * SS)
    d.line([(x, y - 32), (x, y - 22), (x - 50, y + 20), (x + 50, y + 20), (x, y - 22)], GOLD, 5)
    d.poly([(x - 40, y + 26), (x + 40, y + 26), (x + 34, y + 56), (x - 34, y + 56)], fill=wa(GOLD, .4))
def ic_eye(d, x, y, t):
    pts = [(x - 54 + 108 * u, y - 30 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 20)] + \
          [(x + 54 - 108 * u, y + 30 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 20)]
    d.poly(pts, outline=GOLD, w=4); d.ell(x + 6 * math.sin(t * 2), y, 16, 16, fill=GOLD); d.ell(x + 6 * math.sin(t * 2), y, 6, 6, fill=DARK)
WHYS = [("NEW PHONE", "THE OLD ONE WORKS FINE"), ("EXPENSIVE CLOTHES", "YOU ALREADY HAVE ENOUGH"), ("SHOWING OFF", "TO LOOK LIKE YOU'RE DOING WELL")]
def art_whys(sc, t):
    d = D(); a1 = lt(sc, 1)[0]
    wa_ = eo(t / .5) * (1 - eo((t - a1) / .4))
    if wa_ > 0: d.text(380, 380, "WHY?", PF9(200), wa(GOLD, wa_))
    ys = [170, 380, 590]
    for i, (title, sub) in enumerate(WHYS):
        a = eo((t - lt(sc, i + 1)[0]) / 0.5)
        if a <= 0: continue
        off = 120 * (1 - a); y = ys[i]; row = D()
        [ic_phone, ic_hanger, lambda dd, x, yy: ic_eye(dd, x, yy, t)][i](row, 95 + off, y)
        row.text(180 + off, y - 22, title, OS6(54), WHITE, anchor="lm")
        row.text(180 + off, y + 30, sub, OS4(32), GOLD, anchor="lm")
        row.text(700 + off, y, "?", PF9(90), wa(GOLD, .9))
        row.line([(50 + off, y + 92), (710 + off, y + 92)], wa(DIM, .5), 2)
        d.layer(row, a)
    return d.out()

HEAD = [(250, 640), (246, 540), (205, 480), (188, 400), (194, 320), (230, 248), (292, 202), (366, 190), (430, 210), (472, 256),
        (494, 318), (498, 360), (526, 414), (504, 428), (510, 460), (498, 482), (504, 508), (484, 524), (474, 566), (430, 576), (424, 640)]
def ic_cart(d, x, y, c):
    d.line([(x - 70, y - 40), (x - 50, y - 40), (x - 30, y + 26), (x + 52, y + 26)], c, 6)
    d.poly([(x - 46, y - 24), (x + 66, y - 24), (x + 54, y + 14), (x - 34, y + 14)], fill=wa(c, .45), outline=c, w=4)
    d.ell(x - 20, y + 44, 10, 10, fill=c); d.ell(x + 42, y + 44, 10, 10, fill=c)
def art_head(sc, t):
    d = D()
    d.poly(HEAD, fill=(20, 19, 18, 255), outline=WHITE, w=5)
    tc = wt(sc, 1, "CONSUMPTION"); glow = eo((t - tc) / .4)
    if glow > 0:
        gl = D(); gl.ell(345, 330, 120 * (0.9 + 0.1 * math.sin(t * 4)), 100, fill=wa(GOLD, .16 * glow)); d.layer(gl, 1)
    ic_cart(d, 345, 320, GOLD)
    for k, (word, label, y) in enumerate([("HAPPINESS", "HAPPINESS", 200), ("STATUS", "STATUS", 330), ("SELF-WORTH", "SELF-WORTH", 460)]):
        a = eo((t - wt(sc, 1, word)) / .4)
        if a <= 0: continue
        x0, y0 = 420, 320; ex = 548
        d.line([(x0, y0), (x0 + (ex - 18 - x0) * a, y0 + (y - y0) * a)], wa(GOLD, .8), 3)
        d.ell(ex - 10, y, 7 * a, 7 * a, fill=GOLD)
        d.text(ex + 6, y, label, OS6(40), wa(WHITE, a), anchor="lm")
    if t < tc:
        d.text(345, 470, "?", PF9(90), wa(GOLD, eo(t / .6) * (1 - eo((t - tc + .3) / .3))))
    return d.out()

ITEMS = [("FEEL SUCCESSFUL", "RM899"), ("FEEL ACCEPTED", "RM350"), ("ESCAPE INSECURITY", "RM1,200")]
def art_receipt(sc, t):
    d = D(); x0, x1 = 120, 640
    shown = [eo((t - lt(sc, k)[0] - .5) / .45) for k in range(3)]
    tot = eo((t - lt(sc, 2)[1] + .1) / .5)
    n = sum(1 for s_ in shown if s_ > 0)
    target = 170 + 78 * n + (150 if tot > 0 else 0); length = target
    yb = 100 + length
    zig = [(x0, 100), (x1, 100), (x1, yb)] + [(x1 - k * 20, yb + (12 if k % 2 else 0)) for k in range(1, int((x1 - x0) / 20))] + [(x0, yb)]
    d.poly(zig, fill=PAPER)
    d.rect(96, 76, 664, 104, fill=(30, 28, 26, 255), outline=GOLD, w=3, rad=8)
    d.text(380, 150, "RECEIPT", OS6(40), INK, spacing=10)
    d.line([(x0 + 25, 192), (x1 - 25, 192)], (150, 144, 132, 255), 2)
    for k, (lab, price) in enumerate(ITEMS):
        a = shown[k]
        if a <= 0: continue
        y = 240 + k * 78
        d.text(x0 + 25, y, lab, OS6(34), wa(INK[:3], a), anchor="lm"); d.text(x1 - 25, y, price, OS6(34), wa(INK[:3], a), anchor="rm")
    if tot > 0:
        y = 240 + 3 * 78 - 20
        for xx_ in range(x0 + 25, x1 - 25, 18): d.line([(xx_, y), (xx_ + 9, y)], (150, 144, 132, 255), 2)
        d.text(x0 + 25, y + 45, "TOTAL", OS6(42), wa(INK[:3], tot), anchor="lm"); d.text(x1 - 25, y + 45, "RM2,449", OS6(42), wa(INK[:3], tot), anchor="rm")
        d.text(380, y + 108, "ITEMS ACTUALLY NEEDED: 0", OS6(34), wa(NEG, tot))
    return d.out()

BUYS = [140, 300, 430, 540, 630]
def feel(x):
    v = 0.0
    for xb in BUYS:
        if x >= xb: v = max(v, math.exp(-(x - xb) / 45))
    return 470 - 300 * v
def art_cycle(sc, t):
    d = D(); end = lt(sc, 2)[1]; p = eio((t - 0.2) / (end - 0.2))
    d.line([(80, 130), (80, 560), (700, 560)], wa(DIM, .9), 3)
    d.text(96, 128, "FEELING", OS4(34), GOLD, anchor="lm"); d.text(700, 595, "TIME", OS4(30), DIM, anchor="rm")
    xe = 80 + 620 * p
    if xe > 82:
        pts = [(x, feel(x)) for x in np.arange(80, xe, 2.5)]
        if len(pts) > 1: d.line(pts, GOLD, 5)
        d.ell(pts[-1][0], pts[-1][1], 8, 8, fill=WHITE)
    for xb in BUYS:
        if xe >= xb:
            a = eo((xe - xb) / 30); bx, by = xb, 618
            d.rect(bx - 16, by - 14, bx + 16, by + 18, fill=wa(GOLD, a), rad=3)
            d.d.arc([(bx - 9) * SS, (by - 26) * SS, (bx + 9) * SS, (by - 6) * SS], 180, 360, fill=wa(GOLD, a), width=3 * SS)
    fa = eo((t - lt(sc, 1)[0]) / .5)
    if fa > 0: d.text(225, 522, "FADES", OS6(34), wa(NEG, fa))
    la = eo((t - lt(sc, 2)[0] - .3) / .5)
    if la > 0: d.text(380, 712, "BUY.   HIGH.   FADE.   REPEAT.", OS6(44), wa(WHITE, la))
    return d.out()

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
def art_statement(sc, t):
    d = D(); ti = wt(sc, 0, "INSECURITY"); tm = wt(sc, 0, "MONTHLY")
    d.rect(80, 110, 680, 700, fill=(22, 21, 20, 255), outline=wa(DIM, .9), w=3, rad=14)
    d.text(380, 160, "BANK STATEMENT", OS4(36), DIM, spacing=8)
    d.line([(110, 198), (650, 198)], wa(DIM, .6), 2)
    for k, m in enumerate(MONTHS):
        a = eo((t - ti - k * .3) / .35)
        if a <= 0: continue
        y = 245 + k * 62
        d.text(115, y, m, OS4(36), wa(DIM, a), anchor="lm"); d.text(215, y, "INSECURITY", OS6(40), wa(WHITE, a), anchor="lm")
        d.text(645, y, "-RM450", OS6(40), wa(NEG, a), anchor="rm")
    sa = eo((t - tm) / .25)
    if sa > 0:
        st = D(); sc_ = 1.4 - .4 * sa
        st.rect(380 - 170 * sc_, 636 - 40 * sc_, 380 + 170 * sc_, 636 + 40 * sc_, outline=wa(NEG, sa), w=6, rad=10)
        st.text(380, 638, "RECURRING", OS6(58 * sc_), wa(NEG, sa), spacing=6)
        im = st.im.rotate(6, center=(380 * SS, 636 * SS), resample=Image.BICUBIC); d.im.alpha_composite(im)
    if t < 2.2:  # ironic confetti on "congratulations"
        for k in range(46):
            vx = (DUST[k, 0] - .5) * 520; vy = -260 - DUST[k, 1] * 300; tt = t
            x = 380 + vx * tt; y = 120 + vy * tt + 420 * tt * tt
            c = [GOLD, WHITE, NEG][k % 3]; a = clamp(1 - t / 2.2)
            d.poly(rot([(x - 7, y - 4), (x + 7, y - 4), (x + 7, y + 4), (x - 7, y + 4)], x, y, t * 6 + k), fill=wa(c, a))
    return d.out()

def art_checkout(sc, t):
    d = D()
    d.rect(100, 110, 380, 650, fill=(18, 17, 16, 255), outline=WHITE, w=5, rad=36)
    d.rect(200, 128, 280, 138, fill=wa(DIM, .8), rad=5)
    d.rect(135, 170, 345, 340, fill=(40, 37, 33, 255), rad=10)
    sparkle(d, 240, 255, 46 * (1 + .06 * math.sin(t * 3)), GOLD)
    d.text(240, 385, "RM1,299", PF7(48), WHITE)
    d.rect(135, 430, 345, 500, fill=GOLD, rad=14); d.text(240, 466, "BUY NOW", OS6(40), DARK, spacing=3)
    p = eo(t / 1.6); cx = 330 - 70 * p + 2 * math.sin(t * 9) * p; cy = 600 - 100 * p
    d.poly([(cx, cy), (cx, cy + 52), (cx + 13, cy + 40), (cx + 24, cy + 62), (cx + 33, cy + 57), (cx + 22, cy + 36), (cx + 40, cy + 36)], fill=WHITE, outline=DARK, w=2)
    ha = eo((t - lt(sc, 0)[1] + .2) / .5)
    if ha > 0: d.text(410, 250, "ASK YOURSELF:", OS4(34), wa(GOLD, ha), anchor="lm", spacing=4)
    for k, (lab, c) in enumerate([("I NEED THIS", GOLD), ("TO FEEL BETTER", NEG)]):
        a = eo((t - lt(sc, k + 1)[0]) / .45)
        if a <= 0: continue
        y = 330 + k * 110; ch = D()
        ch.rect(410, y - 22, 454, y + 22, outline=c, w=4, rad=6)
        ch.text(470, y, lab, OS6(40), WHITE, anchor="lm")
        q = eo((t - lt(sc, k + 1)[1] + .3) / .3)
        if q > 0: ch.text(432, y + 2, "?", OS6(36), wa(c, q))
        d.layer(ch, a)
    return d.out()

def art_two(sc, t):
    d = D(); tm = wt(sc, 0, "MONEY"); t2 = wt(sc, 0, "TWO")
    a0 = eo(t / .5)
    ic_cloud(d, 380, 140, t); d.text(380, 240, "EMOTIONAL PROBLEM", OS6(42), wa(WHITE, a0))
    am = eo((t - tm) / .45)
    if am > 0:
        d.text(380, 318, "+", PF7(70), wa(GOLD, am))
        d.ell(380, 410, 48 * am, 48 * am, fill=GOLD); d.text(380, 412, "RM", OS6(40), wa(DARK, am))
        d.text(380, 490, "SPEND TO FIX IT", OS4(34), wa(GOLD, am), spacing=4)
    if t > tm:
        n = "2" if t >= t2 else "1"; flash = eo((t - t2) / .3) if t >= t2 else 1
        sc_ = 1.25 - .25 * flash if t >= t2 else 1
        d.line([(250, 548), (510, 548)], wa(DIM, .7), 3)
        d.text(330, 630, n, PF9(150 * sc_), GOLD if n == "2" else WHITE)
        d.text(410, 640, "PROBLEMS" if n == "2" else "PROBLEM", OS6(54), WHITE, anchor="lm")
        if t >= t2: d.text(380, 730, "EMOTIONAL + FINANCIAL", OS6(36), wa(NEG, eo((t - t2 - .3) / .5)), spacing=3)
    return d.out()
