"""Character worlds for the 'who isn't moving' puzzle. Each world draws an original cartoon sprite
(open + blinking) so every video can look different while keeping the same format."""
import math, random
import skia
from characters import random_traits, draw_character, C, shade

AA = dict(AntiAlias=True)
DARK = (28, 22, 26)


def _eyes(c, cx, ey, ex, r, closed, white=True, size=1.0):
    if closed:
        p = skia.Paint(Color=C(DARK), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.09 * size,
                       StrokeCap=skia.Paint.kRound_Cap, **AA)
        for sx in (-1, 1):
            path = skia.Path(); path.moveTo(cx + sx * ex - r * 0.16 * size, ey)
            path.quadTo(cx + sx * ex, ey + r * 0.12 * size, cx + sx * ex + r * 0.16 * size, ey)
            c.drawPath(path, p)
        return
    for sx in (-1, 1):
        if white:
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * ex - r * 0.17 * size, ey - r * 0.21 * size, r * 0.34 * size, r * 0.42 * size),
                       skia.Paint(Color=skia.ColorWHITE, **AA))
        c.drawCircle(cx + sx * ex, ey + r * 0.03 * size, r * 0.12 * size, skia.Paint(Color=C(DARK), **AA))
        c.drawCircle(cx + sx * ex + r * 0.04 * size, ey - r * 0.03 * size, r * 0.04 * size, skia.Paint(Color=skia.ColorWHITE, **AA))


def _smile(c, cx, my, r, kind="smile"):
    p = skia.Paint(Color=C(DARK), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.08,
                   StrokeCap=skia.Paint.kRound_Cap, **AA)
    if kind == "open":
        path = skia.Path(); path.moveTo(cx - r * 0.24, my - r * 0.04)
        path.quadTo(cx, my + r * 0.38, cx + r * 0.24, my - r * 0.04); path.close()
        c.drawPath(path, skia.Paint(Color=C((120, 30, 40)), **AA))
    else:
        path = skia.Path(); path.moveTo(cx - r * 0.2, my); path.quadTo(cx, my + r * 0.18, cx + r * 0.2, my)
        c.drawPath(path, p)


def _shaded_circle(c, cx, cy, r, col):
    p = skia.Paint(**AA)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(cx - r * 0.35, cy - r * 0.45), r * 1.7,
                [C(shade(col, 1.12)), C(col), C(shade(col, 0.82))], [0.0, 0.55, 1.0]))
    c.drawCircle(cx, cy, r, p)


# ---------------- animals ----------------
FURS = {"cat": [(245, 160, 70), (90, 90, 100), (240, 235, 225), (60, 50, 45)],
        "dog": [(200, 150, 100), (240, 220, 190), (120, 80, 50), (60, 50, 45)],
        "bear": [(140, 95, 60), (100, 70, 45), (200, 160, 110)],
        "bunny": [(245, 240, 235), (200, 190, 180), (160, 130, 110)],
        "panda": [(250, 250, 250)], "fox": [(240, 120, 40)], "frog": [(110, 200, 90), (80, 170, 120)]}


def animal_traits(rng):
    kind = rng.choice(list(FURS))
    return dict(kind=kind, fur=rng.choice(FURS[kind]), mouth=rng.choice(["smile", "smile", "open"]),
                bow=(kind != "frog" and rng.random() < 0.2), bowcol=rng.choice([(235, 70, 90), (60, 130, 240), (250, 200, 40)]))


def draw_animal(c, s, t, closed):
    cx, cy, r = s * 0.5, s * 0.55, s * 0.3
    fur, k = t["fur"], t["kind"]
    fp = skia.Paint(Color=C(fur), **AA)
    inner = skia.Paint(Color=C((250, 170, 180)), **AA)
    if k == "cat" or k == "fox":
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(cx + sx * r * 0.95, cy - r * 0.2); p.lineTo(cx + sx * r * 0.75, cy - r * 1.25)
            p.lineTo(cx + sx * r * 0.2, cy - r * 0.85); p.close(); c.drawPath(p, fp)
            p2 = skia.Path(); p2.moveTo(cx + sx * r * 0.8, cy - r * 0.4); p2.lineTo(cx + sx * r * 0.72, cy - r * 1.0)
            p2.lineTo(cx + sx * r * 0.38, cy - r * 0.78); p2.close(); c.drawPath(p2, inner)
    elif k == "dog":
        for sx in (-1, 1):
            c.save(); c.rotate(sx * 20, cx + sx * r * 0.9, cy - r * 0.5)
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * r * 0.9 - r * 0.28, cy - r * 0.7, r * 0.56, r * 1.1),
                       skia.Paint(Color=C(shade(fur, 0.7)), **AA)); c.restore()
    elif k in ("bear", "panda"):
        for sx in (-1, 1):
            c.drawCircle(cx + sx * r * 0.78, cy - r * 0.78, r * 0.32,
                         skia.Paint(Color=C((30, 30, 34) if k == "panda" else shade(fur, 0.9)), **AA))
    elif k == "bunny":
        for sx in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * r * 0.42 - r * 0.2, cy - r * 1.75, r * 0.4, r * 1.1), fp)
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * r * 0.42 - r * 0.1, cy - r * 1.6, r * 0.2, r * 0.8), inner)
    if k == "frog":
        for sx in (-1, 1):
            _shaded_circle(c, cx + sx * r * 0.5, cy - r * 0.75, r * 0.36, fur)
    _shaded_circle(c, cx, cy, r, fur)
    if k == "fox":
        mz = skia.Path(); mz.moveTo(cx - r * 0.95, cy + r * 0.05); mz.quadTo(cx, cy + r * 1.3, cx + r * 0.95, cy + r * 0.05)
        mz.quadTo(cx, cy + r * 0.35, cx - r * 0.95, cy + r * 0.05); c.drawPath(mz, skia.Paint(Color=C((250, 245, 240)), **AA))
    if k == "panda":
        for sx in (-1, 1):
            c.save(); c.rotate(sx * -25, cx + sx * r * 0.38, cy - r * 0.05)
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * r * 0.38 - r * 0.22, cy - r * 0.3, r * 0.44, r * 0.52),
                       skia.Paint(Color=C((30, 30, 34)), **AA)); c.restore()
    if k in ("dog", "bear", "bunny"):
        c.drawOval(skia.Rect.MakeXYWH(cx - r * 0.42, cy + r * 0.1, r * 0.84, r * 0.6),
                   skia.Paint(Color=C(shade(fur, 1.18) if k != "bunny" else (255, 255, 255)), **AA))
    if k == "frog":
        _eyes(c, cx, cy - r * 0.78, r * 0.5, r, closed, size=1.3)
        _smile(c, cx, cy + r * 0.25, r * 1.6, t["mouth"])
    else:
        _eyes(c, cx, cy - r * 0.08, r * 0.38, r, closed, white=(k != "panda"))
        c.drawOval(skia.Rect.MakeXYWH(cx - r * 0.12, cy + r * 0.16, r * 0.24, r * 0.16), skia.Paint(Color=C(DARK), **AA))
        _smile(c, cx, cy + r * 0.42, r, t["mouth"])
        if k in ("cat", "fox"):
            wp = skia.Paint(Color=C(shade(fur, 0.55)), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.035, **AA)
            for sx in (-1, 1):
                for dy in (-0.05, 0.1):
                    c.drawLine(cx + sx * r * 0.35, cy + r * (0.3 + dy), cx + sx * r * 0.95, cy + r * (0.22 + dy * 2), wp)
    for sx in (-1, 1):
        c.drawCircle(cx + sx * r * 0.62, cy + r * 0.32, r * 0.13, skia.Paint(Color=skia.Color(255, 110, 120, 70), **AA))
    if t["bow"]:
        bp = skia.Paint(Color=C(t["bowcol"]), **AA)
        bx, by = cx + r * 0.6, cy - r * 0.8
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(bx, by); p.lineTo(bx + sx * r * 0.35, by - r * 0.2); p.lineTo(bx + sx * r * 0.35, by + r * 0.2); p.close()
            c.drawPath(p, bp)
        c.drawCircle(bx, by, r * 0.09, bp)


# ---------------- fruits ----------------
FRUITS = {"apple": (230, 55, 50), "orange": (250, 150, 30), "lemon": (250, 220, 50), "lime": (130, 200, 60),
          "peach": (255, 170, 130), "plum": (130, 60, 140), "strawberry": (235, 45, 70), "blueberry": (70, 90, 200)}


def fruit_traits(rng):
    k = rng.choice(list(FRUITS))
    return dict(kind=k, col=FRUITS[k], mouth=rng.choice(["smile", "open"]), tilt=rng.uniform(-12, 12))


def draw_fruit(c, s, t, closed):
    cx, cy, r = s * 0.5, s * 0.56, s * 0.32
    k, col = t["kind"], t["col"]
    c.save(); c.rotate(t["tilt"], cx, cy)
    if k == "strawberry":
        p = skia.Path(); p.moveTo(cx - r, cy - r * 0.45); p.quadTo(cx - r * 1.05, cy + r * 0.6, cx, cy + r * 1.05)
        p.quadTo(cx + r * 1.05, cy + r * 0.6, cx + r, cy - r * 0.45); p.quadTo(cx, cy - r * 0.8, cx - r, cy - r * 0.45)
        sp = skia.Paint(**AA)
        sp.setShader(skia.GradientShader.MakeRadial(skia.Point(cx - r * 0.3, cy - r * 0.3), r * 1.6,
                     [C(shade(col, 1.15)), C(col), C(shade(col, 0.8))], [0, 0.5, 1]))
        c.drawPath(p, sp)
        for i in range(10):
            a, d = i * 2.4, 0.3 + (i % 3) * 0.2
            c.drawOval(skia.Rect.MakeXYWH(cx + math.cos(a) * r * d * 1.3 - r * 0.03, cy + r * 0.15 + math.sin(a) * r * d - r * 0.05,
                                          r * 0.06, r * 0.1), skia.Paint(Color=C((255, 230, 120)), **AA))
        leaf_y = cy - r * 0.6
    elif k == "lemon":
        c.drawOval(skia.Rect.MakeXYWH(cx - r * 1.08, cy - r * 0.85, r * 2.16, r * 1.7), skia.Paint(Color=C(col), **AA))
        c.drawOval(skia.Rect.MakeXYWH(cx - r * 0.6, cy - r * 0.75, r * 0.6, r * 0.3), skia.Paint(Color=skia.Color(255, 255, 255, 70), **AA))
        leaf_y = cy - r * 0.85
    else:
        _shaded_circle(c, cx, cy, r, col)
        leaf_y = cy - r * 0.95
    if k not in ("blueberry",):
        c.drawLine(cx, leaf_y + r * 0.1, cx + r * 0.05, leaf_y - r * 0.28,
                   skia.Paint(Color=C((110, 70, 40)), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.09,
                              StrokeCap=skia.Paint.kRound_Cap, **AA))
        lp = skia.Path(); lp.moveTo(cx + r * 0.05, leaf_y - r * 0.15)
        lp.quadTo(cx + r * 0.45, leaf_y - r * 0.55, cx + r * 0.65, leaf_y - r * 0.2)
        lp.quadTo(cx + r * 0.35, leaf_y + r * 0.02, cx + r * 0.05, leaf_y - r * 0.15)
        c.drawPath(lp, skia.Paint(Color=C((70, 170, 70)), **AA))
    else:
        star = skia.Path()
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = r * (0.28 if i % 2 == 0 else 0.12)
            (star.moveTo if i == 0 else star.lineTo)(cx + math.cos(a) * rr, cy - r * 0.7 + math.sin(a) * rr)
        star.close(); c.drawPath(star, skia.Paint(Color=C(shade(col, 0.6)), **AA))
    _eyes(c, cx, cy + r * 0.05, r * 0.34, r, closed)
    _smile(c, cx, cy + r * 0.45, r, t["mouth"])
    for sx in (-1, 1):
        c.drawCircle(cx + sx * r * 0.6, cy + r * 0.32, r * 0.12, skia.Paint(Color=skia.Color(255, 90, 110, 70), **AA))
    c.restore()


# ---------------- monsters ----------------
MON = [(120, 210, 90), (160, 110, 230), (80, 190, 230), (250, 120, 160), (250, 180, 60), (90, 220, 190)]


def monster_traits(rng):
    return dict(col=rng.choice(MON), eyes=rng.choice([1, 1, 2, 3]), horns=rng.random() < 0.5,
                spots=rng.random() < 0.5, teeth=rng.random() < 0.6, shape=rng.choice(["round", "tall"]))


def draw_monster(c, s, t, closed):
    cx, cy, r = s * 0.5, s * 0.57, s * 0.31
    col = t["col"]
    if t["horns"]:
        for sx in (-1, 1):
            p = skia.Path(); p.moveTo(cx + sx * r * 0.35, cy - r * 0.8); p.quadTo(cx + sx * r * 0.8, cy - r * 1.3, cx + sx * r * 0.62, cy - r * 1.45)
            p.lineTo(cx + sx * r * 0.62, cy - r * 0.7); p.close(); c.drawPath(p, skia.Paint(Color=C(shade(col, 0.6)), **AA))
    if t["shape"] == "tall":
        body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - r * 0.85, cy - r * 1.0, r * 1.7, r * 2.0), r * 0.85, r * 0.85)
        p = skia.Paint(**AA)
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(cx - r * 0.3, cy - r * 0.6), r * 2,
                    [C(shade(col, 1.12)), C(col), C(shade(col, 0.8))], [0, 0.5, 1]))
        c.drawRRect(body, p)
    else:
        _shaded_circle(c, cx, cy, r, col)
    if t["spots"]:
        for (dx, dy, rr) in [(-0.55, -0.4, 0.13), (0.6, 0.1, 0.1), (-0.5, 0.45, 0.08)]:
            c.drawCircle(cx + dx * r, cy + dy * r, rr * r, skia.Paint(Color=C(shade(col, 0.8)), **AA))
    n = t["eyes"]
    xs = [0] if n == 1 else ([-0.3, 0.3] if n == 2 else [-0.42, 0, 0.42])
    for i, x in enumerate(xs):
        er = r * (0.32 if n == 1 else 0.19)
        ey = cy - r * 0.2 - (r * 0.12 if (n == 3 and i == 1) else 0)
        if closed:
            c.drawLine(cx + x * r - er * 0.7, ey, cx + x * r + er * 0.7, ey,
                       skia.Paint(Color=C(DARK), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.08,
                                  StrokeCap=skia.Paint.kRound_Cap, **AA))
        else:
            c.drawCircle(cx + x * r, ey, er, skia.Paint(Color=skia.ColorWHITE, **AA))
            c.drawCircle(cx + x * r, ey + er * 0.1, er * 0.5, skia.Paint(Color=C(DARK), **AA))
            c.drawCircle(cx + x * r + er * 0.2, ey - er * 0.15, er * 0.17, skia.Paint(Color=skia.ColorWHITE, **AA))
    my = cy + r * 0.38
    mp = skia.Path(); mp.moveTo(cx - r * 0.42, my); mp.quadTo(cx, my + r * 0.45, cx + r * 0.42, my); mp.close()
    c.drawPath(mp, skia.Paint(Color=C((70, 20, 40)), **AA))
    if t["teeth"]:
        for sx in (-1, 1):
            tp = skia.Path(); tp.moveTo(cx + sx * r * 0.22, my); tp.lineTo(cx + sx * r * 0.1, my); tp.lineTo(cx + sx * r * 0.16, my + r * 0.13); tp.close()
            c.drawPath(tp, skia.Paint(Color=skia.ColorWHITE, **AA))


# ---------------- robots ----------------
METAL = [(180, 190, 205), (120, 200, 230), (240, 190, 70), (230, 110, 90), (150, 220, 160)]


def robot_traits(rng):
    return dict(col=rng.choice(METAL), screen=rng.choice([(40, 230, 200), (255, 220, 60), (120, 200, 255), (255, 110, 160)]),
                antenna=rng.choice(["ball", "zig", "two"]), mouth=rng.choice(["grill", "smile"]))


def draw_robot(c, s, t, closed):
    cx, cy = s * 0.5, s * 0.58
    w, h = s * 0.62, s * 0.5
    col, scr = t["col"], t["screen"]
    ap = skia.Paint(Color=C(shade(col, 0.7)), Style=skia.Paint.kStroke_Style, StrokeWidth=s * 0.025, **AA)
    top = cy - h / 2
    if t["antenna"] == "two":
        for sx in (-1, 1):
            c.drawLine(cx + sx * w * 0.25, top, cx + sx * w * 0.35, top - s * 0.12, ap)
            c.drawCircle(cx + sx * w * 0.35, top - s * 0.12, s * 0.03, skia.Paint(Color=C(scr), **AA))
    else:
        c.drawLine(cx, top, cx, top - s * 0.12, ap)
        c.drawCircle(cx, top - s * 0.13, s * 0.04, skia.Paint(Color=C((235, 70, 70)), **AA))
    for sx in (-1, 1):
        c.drawRect(skia.Rect.MakeXYWH(cx + sx * (w / 2 + s * 0.02) - s * 0.03, cy - s * 0.06, s * 0.06, s * 0.12),
                   skia.Paint(Color=C(shade(col, 0.7)), **AA))
    bp = skia.Paint(**AA)
    bp.setShader(skia.GradientShader.MakeLinear([skia.Point(0, top), skia.Point(0, top + h)],
                 [C(shade(col, 1.15)), C(shade(col, 0.85))]))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, top, w, h), s * 0.07, s * 0.07), bp)
    sw, sh = w * 0.78, h * 0.62
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - sw / 2, top + h * 0.14, sw, sh), s * 0.04, s * 0.04),
                skia.Paint(Color=C((25, 30, 45)), **AA))
    ey = top + h * 0.38
    gp = skia.Paint(Color=C(scr), **AA)
    for sx in (-1, 1):
        if closed:
            c.drawRect(skia.Rect.MakeXYWH(cx + sx * w * 0.2 - s * 0.05, ey, s * 0.1, s * 0.018), gp)
        else:
            c.drawCircle(cx + sx * w * 0.2, ey, s * 0.05, gp)
    my = top + h * 0.62
    if t["mouth"] == "grill":
        for i in range(4):
            c.drawRect(skia.Rect.MakeXYWH(cx - w * 0.2 + i * w * 0.11, my, w * 0.06, s * 0.035), gp)
    else:
        pth = skia.Path(); pth.moveTo(cx - w * 0.16, my); pth.quadTo(cx, my + s * 0.07, cx + w * 0.16, my)
        c.drawPath(pth, skia.Paint(Color=C(scr), Style=skia.Paint.kStroke_Style, StrokeWidth=s * 0.02,
                                   StrokeCap=skia.Paint.kRound_Cap, **AA))


# ---------------- registry ----------------
WORLDS = {
    "people": (random_traits, draw_character, "people"),
    "animals": (animal_traits, draw_animal, "animals"),
    "fruits": (fruit_traits, draw_fruit, "fruits"),
    "monsters": (monster_traits, draw_monster, "monsters"),
    "robots": (robot_traits, draw_robot, "robots"),
}


def make_world_sprites(world, rng, size):
    traits_fn, draw_fn, _ = WORLDS[world]
    t = traits_fn(rng)
    out = []
    for closed in (False, True):
        surf = skia.Surface(size, size)
        cv = surf.getCanvas(); cv.clear(skia.ColorTRANSPARENT)
        draw_fn(cv, size, t, closed)
        out.append(surf.makeImageSnapshot().withDefaultMipmaps())
    return out
