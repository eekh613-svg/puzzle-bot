"""A larger visual vocabulary so every topic gets its own look.
Each scene: fn(c, sc, l, g) where l = time in scene, g = global time. P = the psych module (set by psych.py)."""
import math, random
import numpy as np
import skia
import intro3d

P = None
W, H = 1080, 1920
AA = dict(AntiAlias=True)


def acc(a=255): return skia.Color(*P.THEME["acc"], a)
def white(a=255): return skia.Color(255, 255, 255, a)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x, s=1.6): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1


def line_paint(col, w, blur=0):
    p = skia.Paint(Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                   StrokeJoin=skia.Paint.kRound_Join, **AA)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def glow_line(c, draw, col, w):
    draw(line_paint(col, w * 2.4, w * 1.5)); draw(line_paint(col, w))


def label(c, s, x, y, size=56, col=None, a=1.0, center=True, font=None):
    P.txt(c, s, x, y, size, col or white(), a, center=center, font=font)


def heading(c, sc, l, y=None):
    """Title placement varies per scene (top / bottom / none) so layouts don't repeat."""
    w = sc.get("word")
    if not w: return
    pos = sc.get("title_at", "top")
    yy = y or {"top": 430, "bottom": 1560, "mid": 980}[pos]
    P.title_word(c, w, l, y=yy, size=sc.get("wsize"))
    if sc.get("sub"):
        label(c, sc["sub"], W / 2, yy + 85, 42, white(210), clamp((l - 0.4) / 0.3), font=P.SB)


def source(c, sc, l):
    if sc.get("source"):
        label(c, sc["source"], W / 2, 1880, 26, skia.Color(130, 130, 140), clamp((l - 0.6) / 0.3), font=P.SB)


# ---------------------------------------------------------------- kinetic typography
def slam(c, sc, l, g):
    """One huge word at a time, each enters differently, accent on key words."""
    P.background(c, g, spot=False)
    reds = set(w.lower().strip(".,!?") for w in sc.get("red", []))
    cur = None
    for i, (wd, ts) in enumerate(sc["_wt"]):
        if l >= ts - sc["_start"]: cur = (i, wd, ts)
    if not cur: return
    i, wd, ts = cur
    k = (l - (ts - sc["_start"]))
    clean = wd.strip(".,!?").upper()
    col = acc() if clean.lower() in reds else white()
    f = skia.Font(P.XB, 10); wn = f.measureText(clean)
    size = min(260, (W - 120) / max(wn, 1) * 10)
    mode = i % 4
    c.save()
    c.translate(W / 2, 1000)
    if mode == 0: s = 1.6 - 0.6 * back(k / 0.18); c.scale(s, s)
    elif mode == 1: c.rotate(-8 * (1 - ease(k / 0.2))); c.translate(-300 * (1 - ease(k / 0.18)), 0)
    elif mode == 2: c.translate(0, 220 * (1 - back(k / 0.2)))
    else: s = 0.4 + 0.6 * back(k / 0.2); c.scale(s, s)
    P.txt(c, clean, 0, size * 0.35, size, col, clamp(k / 0.06), center=True, glow=14 if col != white() else 0)
    c.restore()
    # previous word ghosting away
    if i > 0:
        pw = sc["_wt"][i - 1][0].strip(".,!?").upper()
        a = clamp(1 - k / 0.25) * 0.35
        if a > 0: P.txt(c, pw, W / 2, 1000 - 260 - k * 300, 90, white(), a, center=True)


# ---------------------------------------------------------------- bars
def bars(c, sc, l, g):
    """Vertical comparison bars that grow, highlighted bar in accent."""
    P.background(c, g, spot=False)
    items = sc["bars"]
    n = len(items); bw = min(220, 760 / n); gap = (W - n * bw) / (n + 1)
    base = 1500; maxh = 760; vmax = max(v for _, v, *_ in items)
    for i, it in enumerate(items):
        lab, v = it[0], it[1]; disp = it[2] if len(it) > 2 else str(v)
        hi = i == sc.get("hi", n - 1)
        d = ease((l - 0.25 - i * 0.25) / 0.9)
        h = maxh * v / vmax * d
        x = gap + i * (bw + gap)
        p = skia.Paint(**AA)
        col = acc() if hi else white(70)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, base - h), skia.Point(0, base)], [col, skia.Color(0, 0, 0, 0) if not hi else acc(90)]))
        c.drawRect(skia.Rect.MakeLTRB(x, base - h, x + bw, base), p)
        if hi:
            gp = skia.Paint(Color=acc(120), **AA); gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30))
            c.drawRect(skia.Rect.MakeLTRB(x, base - h, x + bw, base - h + 10), gp)
        label(c, disp, x + bw / 2, base - h - 30, 84 if hi else 64, acc() if hi else white(), clamp(d * 2))
        label(c, lab, x + bw / 2, base + 70, 40, white(200), clamp((l - 0.2) / 0.3), font=P.SB)
    c.drawLine(60, base, W - 60, base, line_paint(white(120), 3))
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- curve / graph
def curve(c, sc, l, g):
    """A line graph that draws itself; optional labelled marks on the curve."""
    P.background(c, g, spot=False)
    pts = sc["points"]
    x0, x1, y0, y1 = 120, W - 100, 1450, 750
    c.drawLine(x0, y0, x1, y0, line_paint(white(110), 3)); c.drawLine(x0, y0, x0, y1 - 40, line_paint(white(110), 3))
    label(c, sc.get("xlabel", ""), (x0 + x1) / 2, y0 + 70, 36, white(170), font=P.SB)
    c.save(); c.rotate(-90, x0 - 50, (y0 + y1) / 2)
    label(c, sc.get("ylabel", ""), x0 - 50, (y0 + y1) / 2, 36, white(170), font=P.SB); c.restore()
    prog = eio((l - 0.2) / 1.8)
    xs = np.linspace(0, 1, 200)
    ys = np.interp(xs, np.linspace(0, 1, len(pts)), pts)
    from scipy.ndimage import gaussian_filter1d
    ys = gaussian_filter1d(ys, 6)
    path = skia.Path(); m = max(2, int(200 * prog))
    for i in range(m):
        X = x0 + xs[i] * (x1 - x0); Y = y0 - ys[i] * (y0 - y1)
        (path.moveTo if i == 0 else path.lineTo)(X, Y)
    glow_line(c, lambda p: c.drawPath(path, p), acc(), 7)
    if m > 1:
        X = x0 + xs[m - 1] * (x1 - x0); Y = y0 - ys[m - 1] * (y0 - y1)
        c.drawCircle(X, Y, 14, skia.Paint(Color=white(), **AA))
    for mk in sc.get("marks", []):
        at, text_ = mk
        if prog >= at:
            i = int(at * 199); X = x0 + xs[i] * (x1 - x0); Y = y0 - ys[i] * (y0 - y1)
            a = clamp((prog - at) / 0.08)
            c.drawLine(X, Y, X, Y - 120, line_paint(white(int(150 * a)), 2))
            label(c, text_, X, Y - 140, 40, white(), a, font=P.SB)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- balance scale
def scale(c, sc, l, g):
    P.background(c, g, spot=True)
    cx, cy = W / 2, 980
    tilt = sc.get("tilt", 12) * eio((l - 0.6) / 1.0) + math.sin(g * 2) * 1.2
    glow_line(c, lambda p: (c.drawLine(cx, cy, cx, 1420, p), c.drawLine(cx - 140, 1420, cx + 140, 1420, p)), white(), 6)
    c.save(); c.rotate(tilt, cx, cy)
    glow_line(c, lambda p: c.drawLine(cx - 360, cy, cx + 360, cy, p), white(), 6)
    c.restore()
    r = math.radians(tilt)
    for side, key in ((-1, "left"), (1, "right")):
        px = cx + side * 360 * math.cos(r); py = cy + side * 360 * math.sin(r)
        glow_line(c, lambda p: (c.drawLine(px, py, px - 110, py + 220, p), c.drawLine(px, py, px + 110, py + 220, p)), white(150), 3)
        bowl = skia.Path(); bowl.addArc(skia.Rect.MakeLTRB(px - 130, py + 150, px + 130, py + 290), 0, 180)
        hot = (tilt > 0) == (side > 0)
        glow_line(c, lambda p: c.drawPath(bowl, p), acc() if hot else white(), 6)
        label(c, sc[key], px, py + 380, 58, acc() if hot else white(), clamp((l - 0.3) / 0.3))
    c.drawCircle(cx, cy, 16, skia.Paint(Color=white(), **AA))
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- split screen
def split(c, sc, l, g):
    P.background(c, g, spot=False)
    k = eio(l / 0.5)
    L, R = sc["left"], sc["right"]
    lp = skia.Paint(Color=white(14)); c.drawRect(skia.Rect.MakeLTRB(0, 0, W / 2 * k, H), lp)
    rp = skia.Paint(Color=acc(30)); c.drawRect(skia.Rect.MakeLTRB(W - W / 2 * k, 0, W, H), rp)
    c.drawLine(W / 2, 300, W / 2, 1650, line_paint(white(int(160 * k)), 3))
    for side, d in ((-1, L), (1, R)):
        x = W / 2 + side * W / 4
        a = clamp((l - 0.3 - (0.5 if side > 0 else 0)) / 0.3)
        label(c, d["title"], x, 640, 52, white(220), a, font=P.SB)
        P.txt(c, d["value"], x, 1060, 150 if len(d["value"]) <= 4 else 100, acc() if side > 0 else white(),
              a, center=True, glow=12 if side > 0 else 0, scale=1 + 0.3 * (1 - back((l - 0.3 - (0.5 if side > 0 else 0)) / 0.3)))
        if d.get("note"): label(c, d["note"], x, 1180, 40, white(190), a, font=P.SB)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- donut / pie
def donut(c, sc, l, g):
    P.background(c, g, spot=False)
    cx, cy, R = W / 2, 1000, 300
    v = sc["value"] / 100.0; prog = ease((l - 0.2) / 1.3)
    c.drawCircle(cx, cy, R, line_paint(white(35), 70))
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), -90, 360 * v * prog)
    c.drawPath(arc, line_paint(acc(), 70))
    arc2 = skia.Path(); arc2.addArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), -90, 360 * v * prog)
    c.drawPath(arc2, line_paint(acc(90), 90, 30))
    P.txt(c, f"{int(round(sc['value'] * prog))}%", cx, cy + 60, 170, white(), 1, center=True)
    label(c, sc.get("label", ""), cx, cy + 140, 44, acc(), clamp((l - 0.5) / 0.3), font=P.SB)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- particles that form a word
_MASK = {}


def _targets(text, n=900):
    if (text, n) in _MASK: return _MASK[(text, n)]
    f = skia.Font(P.XB, 300); w = f.measureText(text)
    s = skia.Surface(int(w) + 40, 380); cv = s.getCanvas(); cv.clear(skia.ColorTRANSPARENT)
    cv.drawString(text, 20, 300, f, skia.Paint(Color=skia.ColorWHITE, **AA))
    a = s.makeImageSnapshot().toarray()[:, :, 3]
    ys, xs = np.nonzero(a > 128)
    rr = np.random.default_rng(3); idx = rr.choice(len(xs), min(n, len(xs)), replace=False)
    sc = min(1.0, (W - 120) / (w + 40))
    pts = np.stack([(xs[idx] - (w + 40) / 2) * sc + W / 2, (ys[idx] - 190) * sc + 1000], 1)
    _MASK[(text, n)] = pts
    return pts


def particles(c, sc, l, g):
    P.background(c, g, spot=False)
    tgt = _targets(sc["form"])
    rr = np.random.default_rng(9)
    start = np.stack([rr.uniform(-200, W + 200, len(tgt)), rr.uniform(-300, H + 300, len(tgt))], 1)
    k = eio((l - 0.2) / 1.4)
    swirl = (1 - k) * 160
    ang = g * 1.5 + np.arange(len(tgt)) * 0.13
    pos = start * (1 - k) + tgt * k + np.stack([np.cos(ang), np.sin(ang)], 1) * swirl
    pos += np.stack([np.sin(g * 2 + tgt[:, 1] * 0.02), np.cos(g * 2 + tgt[:, 0] * 0.02)], 1) * 2
    p1 = skia.Paint(Color=acc(), **AA); p2 = skia.Paint(Color=white(220), **AA)
    for i, (x, y) in enumerate(pos):
        c.drawCircle(float(x), float(y), 4.2, p1 if i % 3 == 0 else p2)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- timeline
def timeline(c, sc, l, g):
    P.background(c, g, spot=False)
    ev = sc["events"]; y = 1050
    prog = eio((l - 0.2) / (0.5 * len(ev) + 0.6))
    c.drawLine(80, y, 80 + (W - 160) * prog, y, line_paint(white(160), 4))
    for i, (lab, top) in enumerate(ev):
        at = (i + 0.5) / len(ev)
        if prog < at: continue
        a = clamp((prog - at) / 0.06); x = 80 + (W - 160) * at
        hi = i == len(ev) - 1
        c.drawCircle(x, y, 18 * back(a), skia.Paint(Color=acc() if hi else white(), **AA))
        side = -1 if i % 2 == 0 else 1
        c.drawLine(x, y + side * 30, x, y + side * 110, line_paint(white(int(140 * a)), 2))
        label(c, top, x, y + side * 160 + (40 if side > 0 else 0), 58 if hi else 46, acc() if hi else white(), a)
        label(c, lab, x, y + side * 160 + (95 if side > 0 else 55), 32, white(170), a, font=P.SB)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- jars on shelves
def jars(c, sc, l, g):
    P.background(c, g, spot=False)
    n = sc.get("n", 24); cols = 6 if n > 8 else 3
    rows = math.ceil(n / cols); sw = 140; x0 = (W - cols * sw) / 2
    picked = sc.get("pick", -1)
    for i in range(n):
        r, cc = divmod(i, cols)
        d = back((l - i * 0.03) / 0.3)
        if d <= 0: continue
        x = x0 + cc * sw + sw / 2; y = 760 + r * 190
        hue = (i * 47) % 360
        col = skia.Color4f(*[0.5 + 0.5 * math.cos(math.radians(hue + o)) for o in (0, 120, 240)], 1).toColor()
        c.save(); c.translate(x, y + (1 - d) * 60)
        if i == picked and l > 1.2: c.translate(0, -30 * ease((l - 1.2) / 0.3)); c.scale(1.2, 1.2)
        c.drawRoundRect(skia.Rect.MakeLTRB(-45, -20, 45, 80), 18, 18, skia.Paint(Color=col, **AA))
        c.drawRect(skia.Rect.MakeLTRB(-50, -45, 50, -20), skia.Paint(Color=white(220), **AA))
        c.restore()
        if r < rows: c.drawLine(x0, 760 + r * 190 + 82, x0 + cols * sw, 760 + r * 190 + 82, line_paint(white(60), 3))
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- phone with notifications
def phone(c, sc, l, g):
    P.background(c, g, spot=False)
    cx = W / 2; top, bot = 560, 1560
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - 270, top, cx + 270, bot), 60, 60, line_paint(white(), 8))
    gp = skia.Paint(**AA); gp.setShader(skia.GradientShader.MakeLinear([skia.Point(0, top), skia.Point(0, bot)], [acc(40), skia.Color(0, 0, 0, 0)]))
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - 262, top + 8, cx + 262, bot - 8), 54, 54, gp)
    msgs = sc.get("msgs", ["New message", "3 likes", "Reminder", "Breaking news", "New follower", "Sale ends soon"])
    shown = int(clamp(l / 0.35, 0, len(msgs)))
    for i in range(shown):
        j = shown - 1 - i
        k = ease((l - (shown - 1 - j) * 0.35 - 0.0) / 0.25) if i == 0 else 1
        y = top + 140 + i * 130 - (1 - k) * 80
        if y > bot - 120: break
        c.drawRoundRect(skia.Rect.MakeLTRB(cx - 230, y, cx + 230, y + 105), 24, 24, skia.Paint(Color=white(30), **AA))
        c.drawCircle(cx - 180, y + 52, 24, skia.Paint(Color=acc(), **AA))
        label(c, msgs[j % len(msgs)], cx - 140, y + 66, 36, white(), k, center=False, font=P.SB)
    badge = shown * sc.get("mult", 7)
    c.drawCircle(cx + 250, top + 20, 50, skia.Paint(Color=acc(), **AA))
    label(c, str(badge), cx + 250, top + 38, 46, skia.Color(10, 10, 10))
    heading(c, sc, l, y=sc.get("title_y", 440)); source(c, sc, l)


# ---------------------------------------------------------------- dominoes
def dominoes(c, sc, l, g):
    P.background(c, g, spot=True)
    n = 9; base = 1400
    for i in range(n):
        x = 130 + i * 105
        fall = clamp((l - 0.6 - i * 0.18) / 0.25)
        ang = 75 * eio(fall) if i < n - 1 or sc.get("all_fall", True) else 0
        c.save(); c.rotate(ang, x + 22, base)
        col = acc() if i == n - 1 else white(230)
        c.drawRect(skia.Rect.MakeLTRB(x - 22, base - 200 - i * 12, x + 22, base), skia.Paint(Color=col, **AA))
        c.restore()
    P.floor_line(c)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- climbing stairs
def stairs(c, sc, l, g):
    P.background(c, g, spot=False)
    steps = sc.get("steps", ["DAY 1", "DAY 7", "DAY 21", "DAY 40", "DAY 66"])
    n = len(steps); sw, sh = 170, 130; x0 = 110; y0 = 1550
    path = skia.Path(); path.moveTo(x0 - 60, y0)
    for i in range(n):
        path.lineTo(x0 + i * sw, y0 - i * sh); path.lineTo(x0 + (i + 1) * sw, y0 - i * sh)
    glow_line(c, lambda p: c.drawPath(path, p), white(), 5)
    t = clamp((l - 0.3) / (sc["_dur"] - 0.8)) * (n - 1)
    k = int(t); f = t - k
    for i in range(n):
        lab_col = acc() if i <= k else white(140)
        label(c, steps[i], x0 + i * sw + sw / 2, y0 - i * sh + 60, 34, lab_col, 1, font=P.SB)
    fx = x0 + (k + f) * sw + sw / 2
    fy = y0 - (k + (eio(f * 2 - 1) if f > 0.5 else 0)) * sh
    P.figure(c, fx, 220, "walk", g, base=fy)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- giant eye
def eye(c, sc, l, g):
    P.background(c, g, spot=False)
    cx, cy = W / 2, 980
    open_ = eio(l / 0.6) * (0.15 if (g % 3.2) < 0.12 else 1)
    rw, rh = 380, 220 * open_
    lid = skia.Path(); lid.moveTo(cx - rw, cy); lid.quadTo(cx, cy - rh * 2, cx + rw, cy); lid.quadTo(cx, cy + rh * 2, cx - rw, cy)
    c.save(); c.clipPath(lid, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(0, 0, W, H), skia.Paint(Color=white(235)))
    lx = math.sin(g * 1.1) * 120; ly = math.sin(g * 0.7) * 30
    ip = skia.Paint(**AA); ip.setShader(skia.GradientShader.MakeRadial(skia.Point(cx + lx, cy + ly), 150, [acc(), skia.Color(*[int(v * 0.4) for v in P.THEME["acc"]])]))
    c.drawCircle(cx + lx, cy + ly, 150, ip)
    c.drawCircle(cx + lx, cy + ly, 62, skia.Paint(Color=skia.Color(5, 5, 8), **AA))
    c.drawCircle(cx + lx + 40, cy + ly - 40, 22, skia.Paint(Color=white(220), **AA))
    c.restore()
    glow_line(c, lambda p: c.drawPath(lid, p), white(), 6)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- maze
def maze(c, sc, l, g):
    P.background(c, g, spot=False)
    rr = random.Random(sc.get("seed", 4)); N = 9; cell = 100; ox = (W - N * cell) / 2; oy = 560
    # simple recursive-backtracker maze
    walls = {(x, y): [True] * 4 for x in range(N) for y in range(N)}
    seen = {(0, 0)}; stack = [(0, 0)]; order = []
    while stack:
        x, y = stack[-1]
        nb = [(x + dx, y + dy, d) for d, (dx, dy) in enumerate([(0, -1), (1, 0), (0, 1), (-1, 0)])
              if 0 <= x + dx < N and 0 <= y + dy < N and (x + dx, y + dy) not in seen]
        if nb:
            nx, ny, d = rr.choice(nb); walls[(x, y)][d] = False; walls[(nx, ny)][(d + 2) % 4] = False
            seen.add((nx, ny)); stack.append((nx, ny)); order.append((nx, ny))
        else:
            stack.pop()
    wp = line_paint(white(170), 4)
    for (x, y), w4 in walls.items():
        X, Y = ox + x * cell, oy + y * cell
        if w4[0]: c.drawLine(X, Y, X + cell, Y, wp)
        if w4[1]: c.drawLine(X + cell, Y, X + cell, Y + cell, wp)
        if w4[2]: c.drawLine(X, Y + cell, X + cell, Y + cell, wp)
        if w4[3]: c.drawLine(X, Y, X, Y + cell, wp)
    # path search to exit
    from collections import deque
    prev = {(0, 0): None}; q = deque([(0, 0)])
    while q:
        x, y = q.popleft()
        for d, (dx, dy) in enumerate([(0, -1), (1, 0), (0, 1), (-1, 0)]):
            if not walls[(x, y)][d] and (x + dx, y + dy) not in prev:
                prev[(x + dx, y + dy)] = (x, y); q.append((x + dx, y + dy))
    p_ = []; cur = (N - 1, N - 1)
    while cur: p_.append(cur); cur = prev[cur]
    p_ = p_[::-1]; k = int(len(p_) * clamp((l - 0.3) / (sc["_dur"] - 0.6)))
    if k > 1:
        path = skia.Path()
        for i, (x, y) in enumerate(p_[:k]):
            (path.moveTo if i == 0 else path.lineTo)(ox + x * cell + cell / 2, oy + y * cell + cell / 2)
        glow_line(c, lambda p: c.drawPath(path, p), acc(), 8)
    hx, hy = p_[max(0, k - 1)]
    c.drawCircle(ox + hx * cell + cell / 2, oy + hy * cell + cell / 2, 20, skia.Paint(Color=white(), **AA))
    heading(c, sc, l, y=sc.get("title_y", 440)); source(c, sc, l)


# ---------------------------------------------------------------- hourglass
def hourglass(c, sc, l, g):
    P.background(c, g, spot=True)
    cx, cy = W / 2, 1000; hw, hh = 230, 340
    glass = skia.Path(); glass.moveTo(cx - hw, cy - hh); glass.lineTo(cx + hw, cy - hh); glass.lineTo(cx + 18, cy)
    glass.lineTo(cx + hw, cy + hh); glass.lineTo(cx - hw, cy + hh); glass.lineTo(cx - 18, cy); glass.close()
    k = clamp(l / max(sc["_dur"], 0.1))
    c.save(); c.clipPath(glass, doAntiAlias=True)
    sp = skia.Paint(Color=acc(), **AA)
    c.drawRect(skia.Rect.MakeLTRB(0, cy - hh + (hh - 30) * k, W, cy), sp)
    pile = skia.Path(); top = cy + hh - hh * 0.8 * k
    pile.moveTo(cx - hw, cy + hh); pile.lineTo(cx, top); pile.lineTo(cx + hw, cy + hh); pile.close()
    c.drawPath(pile, sp)
    rr = random.Random(int(g * 30))
    for _ in range(25):
        c.drawCircle(cx + rr.uniform(-4, 4), rr.uniform(cy, top), 3, sp)
    c.restore()
    glow_line(c, lambda p: c.drawPath(glass, p), white(), 6)
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- spinning wheel
def wheel(c, sc, l, g):
    P.background(c, g, spot=False)
    cx, cy, R = W / 2, 1030, 360
    vals = sc.get("values", ["10", "65", "10", "65", "10", "65", "10", "65"])
    n = len(vals); land = sc.get("land", 1)
    spin = (1 - ease(l / 2.2)) * 1440 + (-(land + 0.5) * 360 / n)
    c.save(); c.rotate(spin, cx, cy)
    for i in range(n):
        a0 = i * 360 / n
        wedge = skia.Path(); wedge.moveTo(cx, cy); wedge.arcTo(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), a0 - 90, 360 / n, False); wedge.close()
        c.drawPath(wedge, skia.Paint(Color=acc(200) if i % 2 else white(40), **AA))
        c.save(); c.rotate(a0 + 180 / n, cx, cy)
        label(c, vals[i], cx, cy - R + 90, 60, white())
        c.restore()
    c.restore()
    c.drawCircle(cx, cy, R, line_paint(white(), 6))
    tri = skia.Path(); tri.moveTo(cx - 30, cy - R - 60); tri.lineTo(cx + 30, cy - R - 60); tri.lineTo(cx, cy - R + 10); tri.close()
    c.drawPath(tri, skia.Paint(Color=white(), **AA))
    heading(c, sc, l, y=sc.get("title_y", 440)); source(c, sc, l)


# ---------------------------------------------------------------- network
def network(c, sc, l, g):
    P.background(c, g, spot=False)
    rr = np.random.default_rng(sc.get("seed", 2)); n = 26
    pts = np.stack([rr.uniform(120, W - 120, n), rr.uniform(620, 1500, n)], 1)
    pts += np.stack([np.sin(g + np.arange(n)), np.cos(g * 0.8 + np.arange(n))], 1) * 10
    k = clamp((l - 0.2) / 1.2)
    src = 0
    for i in range(n):
        for j in range(i + 1, n):
            d = np.linalg.norm(pts[i] - pts[j])
            if d < 260 and (i + j) % 3 != 0:
                a = int(90 * k)
                c.drawLine(*pts[i], *pts[j], line_paint(white(a), 2))
    spread = clamp((l - 1.0) / 1.5) * 900
    for i in range(n):
        d = np.linalg.norm(pts[i] - pts[src])
        lit = d < spread and sc.get("spread", True)
        r = 16 if i else 26
        c.drawCircle(*pts[i], r * back(k), skia.Paint(Color=acc() if lit or i == src else white(), **AA))
        if lit:
            gp = skia.Paint(Color=acc(120), **AA); gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
            c.drawCircle(*pts[i], r * 1.8, gp)
    heading(c, sc, l, y=sc.get("title_y", 440)); source(c, sc, l)


# ---------------------------------------------------------------- tokens dropping into two jars
def tokens(c, sc, l, g):
    P.background(c, g, spot=True)
    jars_ = [(W / 2 - 240, sc.get("left", 1), sc.get("llabel", "BAD")), (W / 2 + 240, sc.get("right", 5), sc.get("rlabel", "GOOD"))]
    for j, (x, n, lab) in enumerate(jars_):
        glow_line(c, lambda p: (c.drawLine(x - 150, 900, x - 150, 1420, p), c.drawLine(x + 150, 900, x + 150, 1420, p),
                                c.drawLine(x - 150, 1420, x + 150, 1420, p)), white(), 5)
        for i in range(n):
            t0 = 0.4 + i * 0.35 + j * 0.2
            k = clamp((l - t0) / 0.45)
            if k <= 0: continue
            y = 500 + (1400 - 60 - (i % 4) * 0 - (i // 2) * 95 - 500) * (k * k)
            xx = x - 55 + (i % 2) * 110
            c.drawCircle(xx, y, 44, skia.Paint(Color=acc() if j else white(200), **AA))
        label(c, lab, x, 1500, 46, acc() if j else white(), clamp((l - 0.2) / 0.3), font=P.SB)
        label(c, str(n), x, 860, 90, acc() if j else white(), clamp((l - 0.2) / 0.3))
    heading(c, sc, l, y=sc.get("title_y", 440)); source(c, sc, l)


# ---------------------------------------------------------------- thermometer (cold water etc.)
def thermo(c, sc, l, g):
    P.background(c, g, spot=False)
    cx = W / 2; top, bot = 640, 1400
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - 50, top, cx + 50, bot), 50, 50, line_paint(white(), 6))
    c.drawCircle(cx, bot + 40, 90, line_paint(white(), 6))
    lvl = sc.get("from", 0.3) + (sc.get("to", 0.8) - sc.get("from", 0.3)) * eio((l - 0.3) / 1.6)
    c.drawCircle(cx, bot + 40, 72, skia.Paint(Color=acc(), **AA))
    c.drawRoundRect(skia.Rect.MakeLTRB(cx - 30, bot - (bot - top) * lvl, cx + 30, bot + 20), 30, 30, skia.Paint(Color=acc(), **AA))
    for i in range(6):
        y = top + 60 + i * 120
        c.drawLine(cx + 70, y, cx + 120, y, line_paint(white(150), 3))
    heading(c, sc, l); source(c, sc, l)


# ---------------------------------------------------------------- 3D intros
def _cam(pos, tgt, fov=60): return intro3d.Cam(pos, tgt, fov)


def intro_tunnel(c, l, g):
    """Fly through a tunnel of glowing rings."""
    c.drawColor(skia.Color(*P.THEME["bg"]))
    z_cam = l * 9
    cam = _cam([math.sin(l) * 0.3, math.cos(l * 0.8) * 0.3, z_cam], [0, 0, z_cam + 5], 70)
    for k in range(30):
        z = math.floor(z_cam) + k * 1.2
        th = np.linspace(0, 2 * math.pi, 64)
        r = 3.0
        pts = np.stack([np.cos(th + z * 0.2) * r, np.sin(th + z * 0.2) * r, np.full_like(th, z)], -1)
        v = cam.view(pts)
        if (v[:, 2] < 0.3).any(): continue
        xy, zz = cam.proj(v)
        path = skia.Path(); path.moveTo(*xy[0])
        for q in xy[1:]: path.lineTo(*q)
        path.close()
        a = int(255 * clamp(1 - zz.mean() / 34))
        col = acc(a) if k % 4 == 0 else white(int(a * 0.5))
        c.drawPath(path, line_paint(col, max(2, 30 / zz.mean())))


def intro_city(c, l, g):
    """Low flight over a night city of glowing towers."""
    c.drawColor(skia.Color(*P.THEME["bg"]))
    rr = random.Random(7)
    cam = _cam([0, 3.2 - l * 0.6, -6 + l * 6], [0, 1.5, 6 + l * 6], 65)
    boxes = []
    for i in range(-5, 6):
        for j in range(0, 18):
            if abs(i) < 1: continue
            h = rr.uniform(1, 6); boxes.append((i * 1.6, j * 1.8, h, rr.random()))
    boxes.sort(key=lambda b: -(b[1] - cam.p[2]))
    for x, z, h, r in boxes:
        corners = [[x - .5, 0, z - .5], [x + .5, 0, z - .5], [x + .5, h, z - .5], [x - .5, h, z - .5],
                   [x - .5, 0, z + .5], [x + .5, 0, z + .5], [x + .5, h, z + .5], [x - .5, h, z + .5]]
        v = cam.view(corners)
        if (v[:, 2] < 0.3).any(): continue
        xy, zz = cam.proj(v)
        face = skia.Path(); face.moveTo(*xy[0]); face.lineTo(*xy[1]); face.lineTo(*xy[2]); face.lineTo(*xy[3]); face.close()
        c.drawPath(face, skia.Paint(Color=skia.Color(14, 16, 24), **AA))
        topf = skia.Path(); topf.moveTo(*xy[3]); topf.lineTo(*xy[2]); topf.lineTo(*xy[6]); topf.lineTo(*xy[7]); topf.close()
        c.drawPath(topf, skia.Paint(Color=acc(160) if r > 0.8 else skia.Color(30, 32, 44), **AA))
        c.drawPath(face, line_paint(acc(int(120 * (r > 0.5))) if r > 0.5 else white(40), 2))
        for wy in np.arange(0.5, h, 0.6):
            if (int(wy * 10) + int(x)) % 3: continue
            p = cam.view([[x, wy, z - .5]])
            if p[0, 2] > 0.3:
                (px, py), _ = cam.proj(p)[0][0], 0
                c.drawRect(skia.Rect.MakeXYWH(px - 3, py - 3, 6, 6), skia.Paint(Color=white(180)))


def intro_cubes(c, l, g):
    """A field of floating cubes; one glows in the accent colour."""
    c.drawColor(skia.Color(*P.THEME["bg"]))
    a = l * 0.5
    cam = _cam([math.sin(a) * 9, 2 + math.sin(l) * 0.5, math.cos(a) * 9], [0, 0, 0], 55)
    rr = random.Random(3)
    cubes = [(rr.uniform(-5, 5), rr.uniform(-3, 3), rr.uniform(-5, 5), rr.uniform(0.3, 0.8)) for _ in range(40)]
    cubes.sort(key=lambda q: -np.linalg.norm(np.array(q[:3]) - cam.p))
    for i, (x, y, z, s) in enumerate(cubes):
        y2 = y + math.sin(g * 1.5 + i) * 0.2
        rot = g * 0.8 + i
        cs = []
        for dx in (-s, s):
            for dy in (-s, s):
                for dz in (-s, s):
                    rx = dx * math.cos(rot) - dz * math.sin(rot); rz = dx * math.sin(rot) + dz * math.cos(rot)
                    cs.append([x + rx, y2 + dy, z + rz])
        v = cam.view(cs)
        if (v[:, 2] < 0.3).any(): continue
        xy, zz = cam.proj(v)
        hot = i == 7
        for a_, b_ in [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]:
            c.drawLine(*xy[a_], *xy[b_], line_paint(acc() if hot else white(int(200 / (1 + zz.mean() / 8))), 3 if hot else 2))


INTROS = {"tunnel": intro_tunnel, "city": intro_city, "cubes": intro_cubes, "ring": lambda c, l, g: intro3d.shot(c, l, g)}

SCENES = {"slam": slam, "bars": bars, "curve": curve, "scale": scale, "split": split, "donut": donut,
          "particles": particles, "timeline": timeline, "jars": jars, "phone": phone, "dominoes": dominoes,
          "stairs": stairs, "eye": eye, "maze": maze, "hourglass": hourglass, "wheel": wheel,
          "network": network, "tokens": tokens, "thermo": thermo}
