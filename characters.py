"""Original procedurally drawn bust characters, cached as mipmapped skia images."""
import random
import skia

SKIN = [(255, 224, 196), (241, 194, 160), (224, 172, 128), (198, 134, 94),
        (160, 102, 66), (118, 74, 46), (255, 213, 178), (232, 185, 150)]
HAIR = [(30, 24, 22), (58, 38, 28), (96, 60, 36), (150, 98, 50), (212, 170, 92),
        (230, 210, 170), (120, 120, 128), (170, 50, 40), (40, 40, 70)]
SHIRT = [(255, 92, 72), (255, 184, 0), (60, 190, 120), (40, 140, 255), (150, 90, 255),
         (255, 110, 180), (0, 200, 210), (44, 52, 84), (255, 140, 40), (90, 110, 140)]
HATS = [(230, 60, 60), (40, 120, 230), (250, 200, 30), (40, 170, 110), (240, 240, 240), (30, 30, 36)]
STYLES = ["short", "long", "bun", "curly", "beanie", "bald", "spiky", "side"]


def C(rgb, a=255):
    return skia.Color(rgb[0], rgb[1], rgb[2], a)


def shade(rgb, k):
    return tuple(max(0, min(255, int(c * k))) for c in rgb)


def random_traits(rng: random.Random):
    return dict(
        skin=rng.choice(SKIN), hair=rng.choice(HAIR), shirt=rng.choice(SHIRT),
        hat=rng.choice(HATS), style=rng.choice(STYLES),
        glasses=rng.random() < 0.2, beard=rng.random() < 0.15,
        mouth=rng.choice(["smile", "smile", "open", "flat", "grin"]),
        collar=rng.random() < 0.5,
    )


def _circle(cx, cy, r):
    p = skia.Path()
    p.addCircle(cx, cy, r)
    return p


def draw_character(c: skia.Canvas, s: float, t: dict, eyes_closed=False):
    aa = dict(AntiAlias=True)
    cx, hy, r = s * 0.5, s * 0.40, s * 0.235
    skin, hair = t["skin"], t["hair"]
    edge = skia.Paint(Color=C(shade(skin, 0.72)), Style=skia.Paint.kStroke_Style,
                      StrokeWidth=s * 0.012, **aa)

    # back hair (long styles)
    if t["style"] in ("long", "side"):
        c.drawRRect(skia.RRect.MakeRectXY(
            skia.Rect.MakeLTRB(cx - r * 1.18, hy - r * 1.05, cx + r * 1.18, hy + r * 1.35),
            r * 0.9, r * 0.9), skia.Paint(Color=C(shade(hair, 0.85)), **aa))

    # body / shirt
    bw, top = s * 0.74, s * 0.69
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - bw / 2, top, cx + bw / 2, s * 1.3),
                                        s * 0.2, s * 0.2))
    sp = skia.Paint(**aa)
    sp.setShader(skia.GradientShader.MakeLinear(
        [skia.Point(0, top), skia.Point(0, s)], [C(shade(t["shirt"], 1.1)), C(shade(t["shirt"], 0.8))]))
    c.save()
    c.clipRect(skia.Rect.MakeWH(s, s * 0.995))
    c.drawPath(body, sp)
    # neck
    c.drawRect(skia.Rect.MakeLTRB(cx - r * 0.32, hy + r * 0.7, cx + r * 0.32, top + s * 0.03),
               skia.Paint(Color=C(shade(skin, 0.88)), **aa))
    if t["collar"]:
        v = skia.Path()
        v.moveTo(cx - r * 0.5, top)
        v.lineTo(cx, top + s * 0.09)
        v.lineTo(cx + r * 0.5, top)
        v.close()
        c.drawPath(v, skia.Paint(Color=C(shade(skin, 0.88)), **aa))
    c.restore()

    # ears
    for sx in (-1, 1):
        c.drawCircle(cx + sx * r * 0.98, hy + r * 0.08, r * 0.2, skia.Paint(Color=C(shade(skin, 0.93)), **aa))

    # head with soft shading
    hp = skia.Paint(**aa)
    hp.setShader(skia.GradientShader.MakeRadial(
        skia.Point(cx - r * 0.35, hy - r * 0.45), r * 1.6,
        [C(shade(skin, 1.08)), C(skin), C(shade(skin, 0.86))], [0.0, 0.55, 1.0]))
    c.drawCircle(cx, hy, r, hp)
    c.drawCircle(cx, hy, r, edge)

    # hair
    hp2 = skia.Paint(Color=C(hair), **aa)
    st = t["style"]
    if st in ("short", "long", "bun", "side", "spiky"):
        cap = skia.Op(_circle(cx, hy - r * 0.06, r * 1.06),
                      skia.Path.Rect(skia.Rect.MakeLTRB(cx - 2 * r, hy - 2 * r, cx + 2 * r, hy - r * 0.28)),
                      skia.PathOp.kIntersect_PathOp)
        c.drawPath(cap, hp2)
        if st == "side":
            c.drawOval(skia.Rect.MakeLTRB(cx - r * 1.0, hy - r * 0.95, cx + r * 0.2, hy - r * 0.05), hp2)
        if st == "bun":
            c.drawCircle(cx, hy - r * 1.12, r * 0.38, hp2)
        if st == "spiky":
            for i in range(7):
                x = cx - r * 0.9 + i * r * 0.3
                p = skia.Path()
                p.moveTo(x - r * 0.2, hy - r * 0.6)
                p.lineTo(x + r * 0.05, hy - r * 1.35)
                p.lineTo(x + r * 0.3, hy - r * 0.6)
                p.close()
                c.drawPath(p, hp2)
    elif st == "curly":
        for i in range(11):
            a = 3.14159 * (1.0 + i / 10)
            import math
            c.drawCircle(cx + math.cos(a) * r * 0.92, hy - r * 0.15 + math.sin(a) * r * 0.85, r * 0.3, hp2)
    elif st == "beanie":
        hat = t["hat"]
        dome = skia.Op(_circle(cx, hy - r * 0.08, r * 1.08),
                       skia.Path.Rect(skia.Rect.MakeLTRB(cx - 2 * r, hy - 2 * r, cx + 2 * r, hy - r * 0.3)),
                       skia.PathOp.kIntersect_PathOp)
        c.drawPath(dome, skia.Paint(Color=C(hat), **aa))
        c.drawRect(skia.Rect.MakeLTRB(cx - r * 1.1, hy - r * 0.52, cx + r * 1.1, hy - r * 0.22),
                   skia.Paint(Color=C(shade(hat, 0.8)), **aa))
        c.drawCircle(cx, hy - r * 1.18, r * 0.2, skia.Paint(Color=C(shade(hat, 1.15)), **aa))
    elif st == "bald":
        for sx in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * r * 0.95 - r * 0.15, hy - r * 0.35, r * 0.3, r * 0.5), hp2)

    # face
    ey, ex = hy + r * 0.06, r * 0.38
    dark = C((28, 22, 26))
    if eyes_closed:
        lp = skia.Paint(Color=dark, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.09,
                        StrokeCap=skia.Paint.kRound_Cap, **aa)
        for sx in (-1, 1):
            p = skia.Path()
            p.moveTo(cx + sx * ex - r * 0.16, ey)
            p.quadTo(cx + sx * ex, ey + r * 0.12, cx + sx * ex + r * 0.16, ey)
            c.drawPath(p, lp)
    else:
        for sx in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(cx + sx * ex - r * 0.17, ey - r * 0.21, r * 0.34, r * 0.42),
                       skia.Paint(Color=skia.ColorWHITE, **aa))
            c.drawCircle(cx + sx * ex, ey + r * 0.03, r * 0.12, skia.Paint(Color=dark, **aa))
            c.drawCircle(cx + sx * ex + r * 0.04, ey - r * 0.03, r * 0.04, skia.Paint(Color=skia.ColorWHITE, **aa))
    # brows
    bp = skia.Paint(Color=C(shade(hair, 0.9)), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.08,
                    StrokeCap=skia.Paint.kRound_Cap, **aa)
    for sx in (-1, 1):
        c.drawLine(cx + sx * ex - r * 0.15, ey - r * 0.33, cx + sx * ex + r * 0.15, ey - r * 0.36, bp)
    # cheeks
    for sx in (-1, 1):
        c.drawCircle(cx + sx * r * 0.6, hy + r * 0.38, r * 0.14, skia.Paint(Color=skia.Color(255, 110, 110, 60), **aa))
    if t["beard"]:
        bd = skia.Op(_circle(cx, hy + r * 0.1, r * 1.0),
                     skia.Path.Rect(skia.Rect.MakeLTRB(cx - 2 * r, hy + r * 0.35, cx + 2 * r, hy + 2 * r)),
                     skia.PathOp.kIntersect_PathOp)
        hole = skia.Path()
        hole.addOval(skia.Rect.MakeLTRB(cx - r * 0.42, hy + r * 0.3, cx + r * 0.42, hy + r * 0.78))
        bd = skia.Op(bd, hole, skia.PathOp.kDifference_PathOp)
        c.drawPath(bd, skia.Paint(Color=C(hair), **aa))
    # mouth
    my = hy + r * 0.5
    m = t["mouth"]
    mp = skia.Paint(Color=dark, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.08,
                    StrokeCap=skia.Paint.kRound_Cap, **aa)
    if m in ("open", "grin"):
        p = skia.Path()
        p.moveTo(cx - r * 0.28, my - r * 0.05)
        p.quadTo(cx, my + r * (0.42 if m == "open" else 0.3), cx + r * 0.28, my - r * 0.05)
        p.close()
        c.drawPath(p, skia.Paint(Color=C((120, 30, 40)), **aa))
        if m == "grin":
            c.drawRect(skia.Rect.MakeLTRB(cx - r * 0.22, my - r * 0.04, cx + r * 0.22, my + r * 0.05),
                       skia.Paint(Color=skia.ColorWHITE, **aa))
    elif m == "smile":
        p = skia.Path()
        p.moveTo(cx - r * 0.22, my)
        p.quadTo(cx, my + r * 0.2, cx + r * 0.22, my)
        c.drawPath(p, mp)
    else:
        c.drawLine(cx - r * 0.15, my + r * 0.05, cx + r * 0.15, my + r * 0.05, mp)
    if t["glasses"]:
        gp = skia.Paint(Color=C((20, 20, 24)), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.07, **aa)
        for sx in (-1, 1):
            c.drawCircle(cx + sx * ex, ey, r * 0.27, gp)
        c.drawLine(cx - ex + r * 0.27, ey, cx + ex - r * 0.27, ey, gp)


def make_sprites(traits, size):
    out = []
    for closed in (False, True):
        surf = skia.Surface(size, size)
        cv = surf.getCanvas()
        cv.clear(skia.ColorTRANSPARENT)
        draw_character(cv, size, traits, closed)
        out.append(surf.makeImageSnapshot().withDefaultMipmaps())
    return out
