"""Dark 'psychology fact' explainer shorts: glowing stick figures under a spotlight, kinetic text, narration.
Usage: python psych.py <script.json> <out.mp4>
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import skia
import sfx, tts
import intro3d
import scenes2

W, H, FPS, SR = 1080, 1920, 30, 48000
HERE = os.path.dirname(os.path.abspath(__file__))
TF = lambda n: skia.Typeface.MakeFromFile(os.path.join(HERE, "assets/fonts", n))
XB, SB = TF("Montserrat-ExtraBold.ttf"), TF("Montserrat-SemiBold.ttf")

BG = skia.Color(8, 8, 11)
WHITE = skia.ColorWHITE
RED = skia.Color(255, 45, 85)
GREY = skia.Color(120, 120, 130)
FLOOR = 1420
AA = dict(AntiAlias=True)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x, s=1.6): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1


def glow_paint(color, width, blur, alpha=1.0):
    p = skia.Paint(Color=color, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **AA)
    p.setAlphaf(alpha)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def stroke_glow(c, draw, color=WHITE, width=8, alpha=1.0):
    """draw(paint) twice: soft glow then crisp line."""
    draw(glow_paint(color, width * 2.2, width * 1.6, 0.45 * alpha))
    draw(glow_paint(color, width, 0, alpha))


# ---------------- background ----------------
rng_bg = np.random.default_rng(3)
DUST = [(rng_bg.uniform(0, W), rng_bg.uniform(0, H), rng_bg.uniform(1, 3), rng_bg.uniform(8, 25), rng_bg.uniform(0, 6.28))
        for _ in range(70)]


THEMES = [
    dict(name="crimson", acc=(255, 45, 85), bg=(8, 8, 11), glow=None, style="spot", font="Montserrat-ExtraBold.ttf",
         room=dict(sky=(6, 14, 34), floor_hi=(170, 205, 240), floor_lo=(70, 120, 190), wall=(40, 200, 255), orb=(255, 45, 85))),
    dict(name="cyan", acc=(40, 225, 255), bg=(4, 10, 16), glow=(0, 90, 120), style="grid", font="ArchivoBlack-Regular.ttf",
         room=dict(sky=(4, 8, 14), floor_hi=(40, 60, 80), floor_lo=(10, 20, 30), wall=(40, 225, 255), orb=(40, 225, 255))),
    dict(name="violet", acc=(170, 110, 255), bg=(10, 6, 18), glow=(70, 30, 130), style="aurora", font="Montserrat-ExtraBold.ttf",
         room=dict(sky=(14, 6, 30), floor_hi=(200, 170, 255), floor_lo=(90, 60, 170), wall=(190, 120, 255), orb=(255, 120, 220))),
    dict(name="lime", acc=(170, 255, 60), bg=(6, 9, 6), glow=(40, 80, 20), style="stars", font="Anton-Regular.ttf",
         room=dict(sky=(5, 10, 6), floor_hi=(60, 80, 60), floor_lo=(15, 25, 15), wall=(170, 255, 60), orb=(170, 255, 60))),
    dict(name="gold", acc=(255, 205, 70), bg=(10, 8, 4), glow=(90, 60, 10), style="spot", font="Anton-Regular.ttf",
         room=dict(sky=(14, 10, 4), floor_hi=(235, 215, 170), floor_lo=(140, 110, 60), wall=(255, 205, 70), orb=(255, 240, 180))),
    dict(name="ice", acc=(120, 180, 255), bg=(6, 8, 14), glow=(20, 50, 110), style="aurora", font="ArchivoBlack-Regular.ttf",
         room=dict(sky=(8, 12, 24), floor_hi=(225, 235, 250), floor_lo=(120, 150, 200), wall=(150, 200, 255), orb=(120, 180, 255))),
    dict(name="rose", acc=(255, 90, 160), bg=(12, 6, 10), glow=(110, 20, 60), style="grid", font="Montserrat-ExtraBold.ttf",
         room=dict(sky=(20, 6, 16), floor_hi=(250, 200, 225), floor_lo=(160, 80, 130), wall=(255, 90, 160), orb=(255, 90, 160))),
]
THEME = THEMES[0]


def apply_theme(seed):
    global THEME, RED, BG, XB
    THEME = random.Random(seed * 31 + 7).choice(THEMES)
    RED = skia.Color(*THEME["acc"]); BG = skia.Color(*THEME["bg"])
    XB = TF(THEME["font"])
    intro3d.PAL.update(THEME["room"])
    return THEME["name"]


def background(c, g, spot=True, tint=None):
    c.drawColor(BG)
    st = THEME["style"]
    if THEME.get("glow"):
        gp = skia.Paint()
        gx = W / 2 + math.sin(g * 0.3) * 250
        gp.setShader(skia.GradientShader.MakeRadial(skia.Point(gx, 700), 1100, [skia.Color(*THEME["glow"], 110), skia.Color(0, 0, 0, 0)]))
        c.drawRect(skia.Rect.MakeWH(W, H), gp)
    if st == "grid":
        gp = skia.Paint(Color=skia.Color(*THEME["acc"], 45), Style=skia.Paint.kStroke_Style, StrokeWidth=2, AntiAlias=True)
        hz = 1150
        for k in range(-12, 13):
            c.drawLine(W / 2 + k * 40, hz, W / 2 + k * 260, H, gp)
        for k in range(14):
            y = hz + (H - hz) * ((k + (g * 0.6) % 1) / 14) ** 2
            c.drawLine(0, y, W, y, gp)
        spot = False
    elif st == "aurora":
        for k in range(3):
            ap = skia.Paint(AntiAlias=True)
            cy = 400 + k * 260 + math.sin(g * 0.5 + k) * 80
            ap.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2 + math.cos(g * 0.4 + k * 2) * 300, cy), 520,
                         [skia.Color(*THEME["acc"], 38), skia.Color(0, 0, 0, 0)]))
            c.drawRect(skia.Rect.MakeWH(W, H), ap)
    elif st == "stars":
        rr = random.Random(5)
        for k in range(140):
            x, y = rr.uniform(0, W), rr.uniform(0, H)
            tw = 0.5 + 0.5 * math.sin(g * rr.uniform(1, 4) + k)
            c.drawCircle(x, y, rr.uniform(0.8, 2.4), skia.Paint(Color=skia.Color(255, 255, 255, int(40 + 150 * tw)), AntiAlias=True))
    if tint is not None:
        p = skia.Paint()
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, 1150), 900, [tint, skia.Color(0, 0, 0, 0)]))
        c.drawRect(skia.Rect.MakeWH(W, H), p)
    if spot:
        cone = skia.Path()
        cone.moveTo(W / 2 - 90, 0); cone.lineTo(W / 2 + 90, 0); cone.lineTo(W / 2 + 380, FLOOR); cone.lineTo(W / 2 - 380, FLOOR); cone.close()
        p = skia.Paint(**AA)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, FLOOR)],
                    [skia.Color(255, 255, 255, int(30 + 8 * math.sin(g * 9) * (math.sin(g * 1.3) > 0.85))), skia.Color(255, 255, 255, 12)]))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
        c.drawPath(cone, p)
        pool = skia.Paint(**AA)
        pool.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, FLOOR), 420, [skia.Color(255, 255, 255, 40), skia.Color(255, 255, 255, 0)]))
        c.save(); c.scale(1, 0.18); c.drawCircle(W / 2, FLOOR / 0.18, 420, pool); c.restore()
    for i, (x, y, r, sp, ph) in enumerate(DUST):
        yy = (y - g * sp * 2.2) % H
        col = skia.Color(*THEME["acc"], 90) if i % 5 == 0 else skia.Color(255, 255, 255, 55)
        c.drawCircle(x + math.sin(g * 0.8 + ph) * 22, yy, r * (1.4 if i % 5 == 0 else 1), skia.Paint(Color=col, **AA))


def floor_line(c, a=1.0):
    stroke_glow(c, lambda p: c.drawLine(0, FLOOR, W, FLOOR, p), WHITE, 5, a)


# ---------------- stick figure ----------------
def figure(c, x, h, pose, t, color=WHITE, alpha=1.0, base=FLOOR, face=1, width=None):
    w = width or h * 0.055
    hr = h * 0.105
    lw = 0
    if pose == "walk":
        s = math.sin(t * 7); lw = s
        hip = (x, base - h * 0.47); sh = (x + face * h * 0.03, base - h * 0.78)
        legs = [(hip, (x + s * h * 0.2, base)), (hip, (x - s * h * 0.2, base))]
        arms = [(sh, (sh[0] - s * h * 0.16, sh[1] + h * 0.27)), (sh, (sh[0] + s * h * 0.16, sh[1] + h * 0.27))]
        head = (sh[0] + face * h * 0.02, sh[1] - hr * 1.25)
    elif pose == "slump":
        hip = (x, base - h * 0.45); sh = (x + face * h * 0.12, base - h * 0.68)
        legs = [(hip, (x - h * 0.06, base)), (hip, (x + h * 0.06, base))]
        arms = [(sh, (sh[0] + face * h * 0.06, sh[1] + h * 0.3)), (sh, (sh[0] + face * h * 0.1, sh[1] + h * 0.29))]
        head = (sh[0] + face * h * 0.1, sh[1] + hr * 0.2)
    elif pose == "sit":
        seat = base - h * 0.28
        hip = (x, seat); sh = (x - face * h * 0.02, seat - h * 0.33)
        knee = (x + face * h * 0.2, seat)
        legs = [(hip, knee), (knee, (knee[0] + face * h * 0.02, base))]
        arms = [(sh, (sh[0] + face * h * 0.12, sh[1] + h * 0.24)), (sh, (sh[0] + face * h * 0.08, sh[1] + h * 0.26))]
        head = (sh[0], sh[1] - hr * 1.25)
    elif pose == "reach":
        hip = (x, base - h * 0.47); sh = (x, base - h * 0.78)
        legs = [(hip, (x - h * 0.08, base)), (hip, (x + h * 0.08, base))]
        arms = [(sh, (sh[0] + face * h * 0.3, sh[1] - h * 0.02)), (sh, (sh[0] - face * h * 0.06, sh[1] + h * 0.28))]
        head = (sh[0], sh[1] - hr * 1.25)
    elif pose == "cheer":
        hip = (x, base - h * 0.47); sh = (x, base - h * 0.78)
        b = math.sin(t * 8) * h * 0.02
        legs = [(hip, (x - h * 0.1, base)), (hip, (x + h * 0.1, base))]
        arms = [(sh, (sh[0] - h * 0.18, sh[1] - h * 0.25 + b)), (sh, (sh[0] + h * 0.18, sh[1] - h * 0.25 - b))]
        head = (sh[0], sh[1] - hr * 1.25)
    else:  # stand (idle breathing)
        br = math.sin(t * 2) * h * 0.006
        hip = (x, base - h * 0.47); sh = (x, base - h * 0.78 + br)
        legs = [(hip, (x - h * 0.06, base)), (hip, (x + h * 0.06, base))]
        arms = [(sh, (sh[0] - h * 0.07, sh[1] + h * 0.3)), (sh, (sh[0] + h * 0.07, sh[1] + h * 0.3))]
        head = (sh[0], sh[1] - hr * 1.25)

    def draw(p):
        path = skia.Path()
        path.moveTo(*sh); path.lineTo(*hip)
        for a, b in legs + arms:
            path.moveTo(*a); path.lineTo(*b)
        c.drawPath(path, p)
        fp = skia.Paint(Color=color, **AA); fp.setAlphaf(p.getAlphaf())
        if p.getMaskFilter(): fp.setMaskFilter(p.getMaskFilter())
        c.drawCircle(head[0], head[1], hr, fp)
    stroke_glow(c, draw, color, w, alpha)


# ---------------- props (white line art) ----------------
def prop(c, kind, x, t, a=1.0, label=None):
    def L(fn, col=WHITE, wd=6): stroke_glow(c, fn, col, wd, a)
    if kind == "desk":
        L(lambda p: (c.drawLine(x - 130, FLOOR - 120, x + 130, FLOOR - 120, p), c.drawLine(x - 110, FLOOR - 120, x - 110, FLOOR, p),
                     c.drawLine(x + 110, FLOOR - 120, x + 110, FLOOR, p)))
        L(lambda p: (c.drawRect(skia.Rect.MakeLTRB(x - 70, FLOOR - 165, x, FLOOR - 125), p),
                     c.drawRect(skia.Rect.MakeLTRB(x, FLOOR - 165, x + 70, FLOOR - 125), p)), wd=5)
    elif kind == "door":
        L(lambda p: c.drawRect(skia.Rect.MakeLTRB(x - 75, FLOOR - 300, x + 75, FLOOR), p))
        L(lambda p: c.drawCircle(x + 50, FLOOR - 150, 5, p), wd=4)
    elif kind == "couch":
        L(lambda p: (c.drawRoundRect(skia.Rect.MakeLTRB(x - 150, FLOOR - 120, x + 150, FLOOR - 20), 18, 18, p),
                     c.drawRoundRect(skia.Rect.MakeLTRB(x - 170, FLOOR - 170, x - 120, FLOOR - 20), 18, 18, p),
                     c.drawRoundRect(skia.Rect.MakeLTRB(x + 120, FLOOR - 170, x + 170, FLOOR - 20), 18, 18, p)))
    elif kind == "clock":
        cy = 860
        L(lambda p: c.drawCircle(x, cy, 110, p))
        ang = t * 2.5
        L(lambda p: (c.drawLine(x, cy, x + math.sin(ang) * 85, cy - math.cos(ang) * 85, p),
                     c.drawLine(x, cy, x + math.sin(ang / 12) * 55, cy - math.cos(ang / 12) * 55, p)), RED, 6)
    elif kind == "phone":
        L(lambda p: c.drawRoundRect(skia.Rect.MakeLTRB(x - 55, 760, x + 55, 960), 18, 18, p))
        glowp = skia.Paint(Color=skia.Color(*THEME['acc'], int(90 + 60 * math.sin(t * 6))), **AA)
        glowp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)); glowp.setAlphaf(a * glowp.getAlphaf())
        c.drawRoundRect(skia.Rect.MakeLTRB(x - 40, 780, x + 40, 940), 10, 10, glowp)
    elif kind == "calendar":
        L(lambda p: c.drawRect(skia.Rect.MakeLTRB(x - 85, 770, x + 85, 940), p))
        rp = skia.Paint(Color=RED, **AA); rp.setAlphaf(a)
        c.drawRect(skia.Rect.MakeLTRB(x - 85, 770, x + 85, 820), rp)
        txt(c, label or "MON", x, 905, 64, RED, a, center=True)
    elif kind == "start":
        for i in range(8):
            col = WHITE if i % 2 == 0 else skia.Color(40, 40, 44)
            sp = skia.Paint(Color=col, **AA); sp.setAlphaf(a)
            c.drawRect(skia.Rect.MakeXYWH(x - 100 + i * 25, FLOOR + 6, 25, 14), sp)
        txt(c, label or "START", x, FLOOR - 18, 34, WHITE, a, center=True, font=SB)
    elif kind == "stairs":
        L(lambda p: c.drawPath(_stairs(x), p))
    elif kind == "bed":
        L(lambda p: (c.drawLine(x - 170, FLOOR - 70, x + 170, FLOOR - 70, p), c.drawLine(x - 170, FLOOR - 170, x - 170, FLOOR, p),
                     c.drawLine(x + 170, FLOOR - 110, x + 170, FLOOR, p), c.drawRoundRect(skia.Rect.MakeLTRB(x - 160, FLOOR - 110, x - 70, FLOOR - 75), 14, 14, p)))


def _stairs(x):
    p = skia.Path(); p.moveTo(x - 200, FLOOR)
    for i in range(5):
        p.lineTo(x - 200 + i * 80, FLOOR - (i + 1) * 60); p.lineTo(x - 120 + i * 80, FLOOR - (i + 1) * 60)
    return p


# ---------------- text ----------------
def txt(c, s, x, y, size, color=WHITE, a=1.0, center=False, font=None, glow=0, scale=1.0):
    f = skia.Font(font or XB, size)
    w = f.measureText(s)
    x0 = x - w / 2 if center else x
    c.save()
    if scale != 1.0:
        c.translate(x0 + w / 2, y - size * 0.35); c.scale(scale, scale); c.translate(-(x0 + w / 2), -(y - size * 0.35))
    if glow:
        gp = skia.Paint(Color=color, **AA); gp.setAlphaf(0.55 * a)
        gp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, glow))
        c.drawString(s, x0, y, f, gp)
    p = skia.Paint(Color=color, **AA); p.setAlphaf(a)
    c.drawString(s, x0, y, f, p)
    c.restore()
    return w


def scribble_ring(c, cx, cy, rx, ry, prog, a=1.0, seed=1):
    r = random.Random(seed)
    pts = []
    n = 60
    for i in range(int(n * 1.15 * prog) + 1):
        th = -2.2 + i / n * 6.283
        k = 1 + 0.06 * math.sin(i * 0.7 + r.random())
        pts.append((cx + math.cos(th) * rx * k, cy + math.sin(th) * ry * k))
    if len(pts) < 2: return
    path = skia.Path(); path.moveTo(*pts[0])
    for p in pts[1:]: path.lineTo(*p)
    stroke_glow(c, lambda p: c.drawPath(path, p), RED, 4, a * 0.9)


def title_word(c, word, local, y=560, seed=1, size=None):
    if not word: return
    word = word.rstrip(".")
    size = size or (130 if len(word) <= 8 else 100 if len(word) <= 12 else 78)
    k = back(local / 0.3)
    a = clamp(local / 0.12)
    jit = (1 - clamp(local / 0.25)) * 14
    f = skia.Font(XB, size); w = f.measureText(word)
    if jit > 0.5:
        txt(c, word, W / 2 - jit, y, size, skia.Color(255, 0, 80), a * 0.6, center=True, scale=1 + 0.25 * (1 - k))
        txt(c, word, W / 2 + jit, y, size, skia.Color(0, 220, 255), a * 0.5, center=True, scale=1 + 0.25 * (1 - k))
    txt(c, word, W / 2, y, size, WHITE, a, center=True, glow=10, scale=1 + 0.25 * (1 - k))
    if False:
        scribble_ring(c, W / 2, y - size * 0.36, min(w * 0.36, 190), size * 0.95, ease((local - 0.2) / 0.5), 1.0, seed)


# ---------------- scenes ----------------
def word_times(text, start, dur):
    words = text.split()
    wts = np.array([len(x) + 2 for x in words], float)
    edges = start + np.concatenate([[0], np.cumsum(wts)]) / wts.sum() * dur
    return list(zip(words, edges[:-1]))


def scene_text(c, sc, l, g):
    background(c, g, spot=False)
    lines, y = [], 640
    size = sc.get("size", 84)
    f = skia.Font(XB, size)
    reds = set(w.lower() for w in sc.get("red", []))
    x0, x = 70, 70
    for wd, ts in sc["_wt"]:
        if l < ts - sc["_start"]: break
        ww = f.measureText(wd + " ")
        if x + f.measureText(wd) > W - 60: x = x0; y += size * 1.12
        col = RED if wd.lower().strip(".,!?") in reds or wd.lower() in reds else WHITE
        pop = clamp((l - (ts - sc["_start"])) / 0.12)
        fl = math.sin(g * 2.4 + y * 0.02) * 6
        txt(c, wd, x, y + (1 - pop) * 18 + fl, size, col, pop, glow=int(8 + 8 * math.sin(g * 5)) if col == RED else 0,
            scale=1.0)
        x += ww


def scene_stage(c, sc, l, g):
    background(c, g)
    floor_line(c)
    pose, propk = sc.get("pose", "stand"), sc.get("prop")
    fx = sc.get("fx", W / 2 - 90 if propk else W / 2)
    target = fx
    if pose == "walk":
        fx = sc.get("fx", W / 2 - 250) + l * sc.get("speed", 90)
    elif pose != "sit" and l < 0.9:
        fx = target - 330 * (1 - ease(l / 0.9)); pose = "walk"   # walk into the light
    elif pose == "stand":
        pose = ["stand", "reach"][int(l / 1.2) % 2] if sc.get("lively", True) else pose
    px = sc.get("px", W / 2 + 160)
    if propk == "couch" and pose == "sit": px = fx + 10
    if propk:
        c.save(); c.translate(0, math.sin(g * 2.2) * 6)
        prop(c, propk, px, g, clamp(l / 0.3) * (0.85 + 0.15 * math.sin(g * 5)), sc.get("label")); c.restore()
    figure(c, fx, 300, pose, g, alpha=clamp(l / 0.2), face=sc.get("face", 1))
    if sc.get("ghost"):  # second, red figure (e.g. the "future you")
        figure(c, sc.get("gx", W / 2 + 230), 300, sc.get("gpose", "stand"), g + 1, RED, 0.85 * clamp((l - 0.4) / 0.4), face=-1)
    title_word(c, sc.get("word"), l, seed=hash(sc.get("word", "")) % 97)
    if sc.get("sub"):
        txt(c, sc["sub"], W / 2, 690, 44, skia.Color(220, 220, 225), clamp((l - 0.5) / 0.3), center=True, font=SB)


SPRITES = {}


def crowd_sprite(color_key):
    if color_key in SPRITES: return SPRITES[color_key]
    s = skia.Surface(120, 230); c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    figure(c, 60, 190, "stand", 0, RED if color_key == "red" else WHITE, base=215)
    SPRITES[color_key] = s.makeImageSnapshot()
    return SPRITES[color_key]


def scene_crowd(c, sc, l, g):
    background(c, g, spot=False)
    cols, rows = 5, 4
    n_red = sc.get("red_n", 0)
    reveal = l > sc.get("red_at", 1.2)
    order = random.Random(7).sample(range(cols * rows), cols * rows)
    redset = set(order[:n_red])
    for i in range(cols * rows):
        r, cc = divmod(i, cols)
        d = clamp((l - i * 0.03) / 0.25)
        img = crowd_sprite("red" if (reveal and i in redset) else "white")
        x = 110 + cc * 215 + math.sin(g * 1.7 + i) * 8; y = 900 + r * 240 - abs(math.sin(g * 3 + i * 0.7)) * 14
        p = skia.Paint(); p.setAlphaf(d)
        c.drawImageRect(img, skia.Rect.MakeXYWH(x - 50, y - 100 + (1 - d) * 30, 100, 192), skia.SamplingOptions(skia.FilterMode.kLinear), p)
    title_word(c, sc.get("word"), l, y=520, seed=5, size=sc.get("wsize", 92))
    if sc.get("sub"):
        txt(c, sc["sub"], W / 2, 640, 46, skia.Color(220, 220, 225), clamp((l - 0.5) / 0.3), center=True, font=SB)
    if sc.get("source"):
        txt(c, sc["source"], W / 2, 1880, 26, GREY, clamp((l - 0.6) / 0.3), center=True, font=SB)


def scene_number(c, sc, l, g):
    tint = skia.Color(*[int(v * 0.5) for v in THEME['acc']], 110) if sc.get("red") else None
    background(c, g, spot=False, tint=tint)
    cx, cy, R = W / 2, 1060, 300
    prog = ease(l / 1.2)
    track = skia.Paint(Color=skia.Color(255, 255, 255, 40), Style=skia.Paint.kStroke_Style, StrokeWidth=16, **AA)
    c.drawCircle(cx, cy, R, track)
    pulse = 1 + 0.03 * math.sin(g * 6)
    Rp = R * pulse
    arc = skia.Path(); arc.addArc(skia.Rect.MakeLTRB(cx - Rp, cy - Rp, cx + Rp, cy + Rp), -90 + g * 25, 359.9 * prog * sc.get("fill", 1.0))
    stroke_glow(c, lambda p: c.drawPath(arc, p), RED if sc.get("red") else WHITE, 16, 1)
    for k in range(10):
        a = g * 1.4 + k * 0.628
        c.drawCircle(cx + math.cos(a) * (R + 60), cy + math.sin(a) * (R + 60), 4 + 2 * math.sin(g * 4 + k),
                     skia.Paint(Color=skia.Color(*THEME['acc'], 150), **AA))
    val = sc["value"]
    shown = val if isinstance(val, str) else f"{int(round(val * prog)):,}"
    txt(c, shown, cx, cy + 75, 210 if len(shown) <= 3 else 160, WHITE, clamp(l / 0.2), center=True, glow=14)
    if sc.get("unit"):
        txt(c, sc["unit"], cx, cy + 165, 56, RED, clamp((l - 0.3) / 0.3), center=True, glow=8)
    title_word(c, sc.get("word"), l, y=520, seed=11, size=sc.get("wsize", 92))
    if sc.get("sub"):
        txt(c, sc["sub"], W / 2, 640, 46, skia.Color(220, 220, 225), clamp((l - 0.5) / 0.3), center=True, font=SB)
    if sc.get("source"):
        txt(c, sc["source"], W / 2, 1880, 26, GREY, clamp((l - 0.6) / 0.3), center=True, font=SB)


def scene_intro(c, sc, l, g):
    scenes2.INTROS[sc.get("intro", "ring")](c, l, g)
    cur = None
    for wd, ts in sc["_wt"]:
        if l >= ts - sc["_start"]: cur = (wd, ts)
    if cur:
        wd, ts = cur
        reds = set(w.lower() for w in sc.get("red", []))
        clean = wd.strip(".,!?")
        col = RED if clean.lower() in reds else WHITE
        pop = back((l - (ts - sc["_start"])) / 0.15)
        f = skia.Font(XB, 120)
        sh = skia.Paint(Color=skia.Color(0, 0, 0, 170), **AA); sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        w = f.measureText(clean)
        c.drawString(clean, W / 2 - w / 2 + 4, 1250 + 6, f, sh)
        txt(c, clean, W / 2, 1250, 120, col, 1, center=True, scale=1.25 - 0.25 * pop)


SCENES = {"intro": scene_intro, "text": scene_text, "stage": scene_stage, "crowd": scene_crowd, "number": scene_number}


# ---------------- build ----------------
def stage_reverb(a, wet=0.38):
    from scipy.signal import fftconvolve
    n = int(1.9 * SR)
    rr = np.random.default_rng(1)
    ir = rr.standard_normal(n) * np.exp(-np.arange(n) / SR * 3.2)
    ir[:int(0.02 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum()) * 2.2
    tail = fftconvolve(np.concatenate([a, np.zeros(n)]), ir)[:len(a) + n]
    out = np.concatenate([a, np.zeros(n)]) * (1 - wet * 0.4) + tail * wet
    return out / max(1e-6, np.abs(out).max()) * 0.9


def build(script):
    t = 0.25
    if script.get("voice"): tts.VOICE = script["voice"]
    est = 0.0
    for sc in script["scenes"]:
        a = tts.say(sc["say"], speed=script.get("speed", 1.0), voice=sc.get("voice"))
        sc["_dry"] = len(a) / SR
        if sc.get("reverb"): a = stage_reverb(a)
        sc["_raw"] = a
        est += sc["_dry"] + sc.get("pause", 0.45)
    script["_music"] = pick_music(script.get("_seed", 0), est + 3)
    beats = script["_music"]["beats"] if script.get("_music") else []
    for sc in script["scenes"]:
        a = sc.pop("_raw")
        if beats:
            nb = [b for b in beats if b >= t - 0.05]
            if nb and nb[0] - t < 0.5: t = nb[0]   # land each scene on the beat
        sc["_audio"], sc["_start"] = a, t
        dur = sc["_dry"]
        sc["_wt"] = word_times(sc.get("text", sc["say"]), t, dur)
        sc["_dur"] = dur + sc.get("pause", 0.45)
        t += sc["_dur"]
    return t + 0.6


def pick_music(seed, length):
    """Choose a track and a start point (on a beat) where the music builds toward the end of the video."""
    d = os.path.join(HERE, "assets/music")
    files = sorted(f for f in os.listdir(d) if f.endswith((".mp3", ".wav", ".m4a"))) if os.path.isdir(d) else []
    if not files: return None
    r = random.Random(seed)
    f = r.choice(files)
    meta_p = os.path.join(d, os.path.splitext(f)[0] + ".json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {"beats": [], "energy": [], "energy_hz": 2}
    e, hz = np.array(meta["energy"] or [0.0]), meta.get("energy_hz", 2)
    cands = []
    for b in meta["beats"][::4]:
        i0, i1 = int(b * hz), int((b + length) * hz)
        if i1 >= len(e): break
        seg = e[i0:i1]; k = max(1, len(seg) // 4)
        cands.append((seg[-k:].mean() - seg[:k].mean() + 0.3 * seg.mean(), b))
    cands.sort(reverse=True)
    # pick among the best few sections that are far apart, so every video uses a different part of the song
    picks = []
    for sc_, b in cands:
        if all(abs(b - p) > 12 for p in picks): picks.append(b)
        if len(picks) == 6: break
    best = r.choice(picks) if picks else 0.0
    beats = [b - best for b in meta["beats"] if b >= best]
    return dict(file=os.path.join(d, f), start=best, beats=beats, credit=meta.get("credit", ""))


def load_music(n, seed, pick=None):
    if not pick: return None
    f = pick["file"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
    start = int(pick["start"] * SR)
    a = a[start:start + n]
    if len(a) < n: a = np.tile(a, n // max(1, len(a)) + 1)[:n]
    fi = int(1.0 * SR); a[:fi] *= np.linspace(0, 1, fi)
    return a / max(1e-6, np.abs(a).max()) * 0.32


def mix(path, script, end):
    n = int(end * SR) + SR
    vox = np.zeros(n); fx = np.zeros(n)
    def put(buf, s, at, gn=1.0):
        i = int(at * SR); e = min(n, i + len(s))
        if i < n: buf[i:e] += s[:e - i] * gn
    for i, sc in enumerate(script["scenes"]):
        put(vox, sc["_audio"], sc["_start"])
    music = load_music(n, script.get("_seed", 0), script.get("_music"))
    if music is None:
        music = sfx.drone(end + 1)[:n] * 1.4
    env = np.convolve(np.abs(vox), np.ones(4800) / 4800, mode="same")
    m = music * (1 - 0.5 * np.clip(env / 0.05, 0, 1)) + fx * 0.8 + vox
    k = int(end * SR); f = int(0.6 * SR); m[k - f:k] *= np.linspace(1, 0, f); m = m[:k]
    m = np.tanh(m * 1.1) / np.tanh(1.1); m *= 0.9 / max(1e-6, np.abs(m).max())
    st = np.repeat((m * 32767).astype(np.int16)[:, None], 2, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())


def main():
    script = json.load(open(sys.argv[1])); out = sys.argv[2]
    scenes2.P = sys.modules[__name__]
    SCENES.update(scenes2.SCENES)
    script["_seed"] = int(os.environ.get("SEED", "0") or 0)
    print("theme:", apply_theme(script["_seed"]))
    end = build(script)
    wav = out + ".wav"; mix(wav, script, end)
    surf = skia.Surface(W, H); c = surf.getCanvas()
    prev = os.environ.get("PREVIEW")
    frames = [int(float(x) * FPS) for x in prev.split(",")] if prev else range(int(end * FPS))
    ff = None
    if not prev:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                               "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-shortest",
                               "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    scenes = script["scenes"]
    for fi in frames:
        g = fi / FPS
        cur = scenes[0]
        for sc in scenes:
            if g >= sc["_start"] - 0.15: cur = sc
        l = g - cur["_start"]
        c.save()
        zoom = 1 + 0.04 * ease_io(l / max(cur["_dur"], 0.1))
        c.translate(W / 2, H / 2); c.scale(zoom, zoom); c.translate(-W / 2, -H / 2)
        SCENES[cur["type"]](c, cur, max(l, 0), g)
        c.restore()
        fade = clamp((cur["_start"] + cur["_dur"] - g) / 0.15) * clamp((g - cur["_start"] + 0.15) / 0.15)
        if fade < 1:
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(0, 0, 0, int(255 * (1 - fade)))))
        if prev:
            surf.makeImageSnapshot().save(f"/home/claude/pp_{fi:05d}.png"); continue
        ff.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    if ff: ff.stdin.close(); ff.wait()
    os.remove(wav)


if __name__ == "__main__":
    main()
