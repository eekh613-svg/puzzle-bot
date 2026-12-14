"""Code-rendered 3D 'twist' opening: a figure in a tiled grid room inside a metal ring, a glowing orb racing
around the ring, a black-hole zoom and a top-down reveal. Shots cut every ~0.8 s under big one-word captions."""
import math
import numpy as np
import skia

W, H = 1080, 1920
# palette set per video by psych.apply_theme
PAL = dict(sky=(6, 14, 34), floor_hi=(170, 205, 240), floor_lo=(70, 120, 190), wall=(40, 200, 255), orb=(255, 45, 85))
C3 = lambda k, a=255: skia.Color(*PAL[k], a)
AA = dict(AntiAlias=True)


def look_at(cam, target):
    f = np.array(target, float) - np.array(cam, float); f /= np.linalg.norm(f)
    up = np.array([0, 1, 0.0]) if abs(f[1]) < 0.99 else np.array([0, 0, -1.0])
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.array(cam, float), r, u, f


class Cam:
    def __init__(self, pos, target, fov=60):
        self.p, self.r, self.u, self.f = look_at(pos, target)
        self.k = (H / 2) / math.tan(math.radians(fov) / 2)

    def view(self, pts):
        d = np.asarray(pts, float) - self.p
        return np.stack([d @ self.r, d @ self.u, d @ self.f], -1)

    def proj(self, v):
        z = np.maximum(v[..., 2], 1e-3)
        return np.stack([W / 2 + v[..., 0] / z * self.k, H / 2 - v[..., 1] / z * self.k], -1), z


def seg_lines(c, cam, a, b, paint, n=24, near=0.15, width_world=None):
    t = np.linspace(0, 1, n + 1)[:, None]
    pts = np.asarray(a) * (1 - t) + np.asarray(b) * t
    v = cam.view(pts)
    xy, z = cam.proj(v)
    path = skia.Path(); pen = False
    for i in range(len(pts)):
        if v[i, 2] < near: pen = False; continue
        if not pen: path.moveTo(*xy[i]); pen = True
        else: path.lineTo(*xy[i])
    c.drawPath(path, paint)


def poly(c, cam, pts, paint):
    v = cam.view(pts)
    if (v[:, 2] < 0.15).any(): return
    xy, _ = cam.proj(v)
    p = skia.Path(); p.moveTo(*xy[0])
    for q in xy[1:]: p.lineTo(*q)
    p.close(); c.drawPath(p, paint)


ROOM = 9.0


def room(c, cam):
    c.drawColor(C3('sky'))
    # floor
    fp = skia.Paint(**AA)
    fp.setShader(skia.GradientShader.MakeRadial(skia.Point(*cam.proj(cam.view([[0, 0, 0]]))[0][0]), 1400,
                 [C3('floor_hi'), C3('floor_lo')]))
    for i in range(-6, 6):
        for j in range(-6, 6):
            x0, z0 = i * 1.5, j * 1.5
            poly(c, cam, [[x0, 0, z0], [x0 + 1.5, 0, z0], [x0 + 1.5, 0, z0 + 1.5], [x0, 0, z0 + 1.5]], fp)
    gl = skia.Paint(Color=skia.Color(255, 255, 255, 230), Style=skia.Paint.kStroke_Style, StrokeWidth=3, **AA)
    for i in range(-6, 7):
        seg_lines(c, cam, [i * 0.75 * 2, 0, -ROOM], [i * 0.75 * 2, 0, ROOM], gl, 40)
        seg_lines(c, cam, [-ROOM, 0, i * 1.5], [ROOM, 0, i * 1.5], gl, 40)
    # walls: dark with cyan grid
    wl = skia.Paint(Color=C3('wall', 140), Style=skia.Paint.kStroke_Style, StrokeWidth=2, **AA)
    for k in range(0, 9):
        y = k * 0.75
        for (a, b) in [([-ROOM, y, -ROOM], [ROOM, y, -ROOM]), ([-ROOM, y, -ROOM], [-ROOM, y, ROOM]),
                       ([ROOM, y, -ROOM], [ROOM, y, ROOM]), ([-ROOM, y, ROOM], [ROOM, y, ROOM])]:
            seg_lines(c, cam, a, b, wl, 30)
    for i in range(-12, 13):
        x = i * 0.75
        for (a, b) in [([x, 0, -ROOM], [x, 6, -ROOM]), ([-ROOM, 0, x], [-ROOM, 6, x]), ([ROOM, 0, x], [ROOM, 6, x]), ([x, 0, ROOM], [x, 6, ROOM])]:
            seg_lines(c, cam, a, b, wl, 6)


RING_R, RING_Y = 1.7, 1.05


def ring(c, cam, t, orb=True, broken=0.0):
    th = np.linspace(0, 2 * math.pi * (1 - broken), 120)
    pts = np.stack([np.cos(th) * RING_R, np.full_like(th, RING_Y), np.sin(th) * RING_R], -1)
    v = cam.view(pts); xy, z = cam.proj(v)
    vis = v[:, 2] > 0.2
    if vis.any():
        w = max(3.0, 0.07 * cam.k / float(np.median(z[vis])))
        path = skia.Path(); pen = False
        for i in range(len(pts)):
            if not vis[i]: pen = False; continue
            (path.lineTo if pen else path.moveTo)(*xy[i]); pen = True
        mk = lambda col, wd: skia.Paint(Color=col, Style=skia.Paint.kStroke_Style, StrokeWidth=wd,
                                        StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join, **AA)
        c.drawPath(path, mk(skia.Color(70, 75, 85), w))
        c.save(); c.translate(0, -w * 0.18); c.drawPath(path, mk(skia.Color(225, 230, 238), w * 0.4)); c.restore()
    post = skia.Paint(Color=skia.Color(40, 44, 52), Style=skia.Paint.kStroke_Style, StrokeWidth=6, **AA)
    for a in np.linspace(0, 2 * math.pi, 6, endpoint=False):
        seg_lines(c, cam, [math.cos(a) * RING_R, 0, math.sin(a) * RING_R], [math.cos(a) * RING_R, RING_Y, math.sin(a) * RING_R], post, 4)
    if orb:
        a = t * 4.0
        p = np.array([[math.cos(a) * RING_R, RING_Y + 0.05, math.sin(a) * RING_R]])
        v = cam.view(p)
        if v[0, 2] > 0.2:
            (x, y), z = cam.proj(v)[0][0], cam.proj(v)[1][0]
            r = 0.13 * cam.k / z
            g = skia.Paint(Color=C3('orb'), **AA)
            g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.9))
            c.drawCircle(x, y, r * 2.2, g)
            c.drawCircle(x, y, r, skia.Paint(Color=skia.Color(255, 220, 230), **AA))


def man(c, cam, t, pose="stand"):
    h = 1.78
    sway = math.sin(t * 2) * 0.03
    J = dict(head=[0, h - 0.11, 0], neck=[0, h - 0.24, 0], hip=[0, 0.95, 0],
             lsh=[-0.2, h - 0.3, 0], rsh=[0.2, h - 0.3, 0], lha=[-0.28, 0.95, 0.05], rha=[0.28 + sway, 0.95, 0.05],
             lft=[-0.13, 0, 0.02], rft=[0.13, 0, 0.02], lkn=[-0.11, 0.5, 0.06], rkn=[0.11, 0.5, 0.06])
    if pose == "aim":
        J["rha"] = [0.15, h - 0.35, 0.65]; J["lha"] = [0.05, h - 0.4, 0.55]
    body = skia.Paint(Color=skia.Color(70, 85, 120), Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, **AA)
    shirt = skia.Paint(Color=skia.Color(95, 120, 165), Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap, **AA)

    def limb(a, b, paint, thick):
        v = cam.view([J[a], J[b]])
        if (v[:, 2] < 0.2).any(): return
        xy, z = cam.proj(v)
        paint.setStrokeWidth(max(3, thick * cam.k / z.mean()))
        c.drawLine(*xy[0], *xy[1], paint)
    for a, b in [("hip", "lkn"), ("lkn", "lft"), ("hip", "rkn"), ("rkn", "rft")]: limb(a, b, body, 0.14)
    limb("neck", "hip", shirt, 0.34)
    for a, b in [("lsh", "lha"), ("rsh", "rha")]: limb(a, b, shirt, 0.11)
    v = cam.view([J["head"]])
    if v[0, 2] > 0.2:
        xy, z = cam.proj(v)
        r = 0.12 * cam.k / z[0]
        hp = skia.Paint(**AA)
        hp.setShader(skia.GradientShader.MakeRadial(skia.Point(xy[0][0] - r * 0.3, xy[0][1] - r * 0.3), r * 1.4,
                     [skia.Color(235, 200, 170), skia.Color(150, 105, 80)]))
        c.drawCircle(*xy[0], r, hp)
        c.drawArc(skia.Rect.MakeXYWH(xy[0][0] - r, xy[0][1] - r * 1.05, 2 * r, 1.4 * r), 180, 180, True,
                  skia.Paint(Color=skia.Color(50, 35, 28), **AA))


def vortex(c, l):
    c.drawColor(skia.Color(20, 22, 28))
    cx, cy = W / 2, H / 2
    zoom = 1 + l * 1.6
    for i in range(26, 0, -1):
        r = i * 55 * zoom
        shade = int(30 + 200 * (1 - i / 26) ** 0.6)
        p = skia.Paint(Color=skia.Color(shade, shade, shade + 8), **AA)
        c.drawCircle(cx + math.sin(l * 3 + i) * 6, cy + math.cos(l * 3 + i) * 6, r, p)
    for k in range(40):
        a = k / 40 * 6.283 + l * 2.5
        p = skia.Paint(Color=skia.Color(255, 255, 255, 40), Style=skia.Paint.kStroke_Style, StrokeWidth=4, **AA)
        path = skia.Path(); path.moveTo(cx + math.cos(a) * 120 * zoom, cy + math.sin(a) * 120 * zoom)
        for s in range(1, 12):
            rr = (120 + s * 70) * zoom; aa = a + s * 0.18
            path.lineTo(cx + math.cos(aa) * rr, cy + math.sin(aa) * rr)
        c.drawPath(path, p)
    core = skia.Paint(**AA)
    core.setShader(skia.GradientShader.MakeRadial(skia.Point(cx, cy), 150 * zoom, [skia.ColorBLACK, skia.ColorBLACK, skia.Color(0, 0, 0, 0)], [0, 0.6, 1]))
    c.drawCircle(cx, cy, 150 * zoom, core)
    # orb streak flying into it
    sx = cx + 520 * (1 - l) ** 2; sy = cy - 60 * (1 - l)
    g = skia.Paint(Color=C3('orb'), **AA); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
    c.drawCircle(sx, sy, 40 * (1 - l * 0.6), g)


def shot(c, l, t):
    """l = time since intro start. Cuts every 0.8 s through 4 camera setups."""
    k = int(l / 0.8) % 4
    s = l % 0.8
    if k == 0:
        a = 0.9 + l * 0.45
        cam = Cam([math.cos(a) * 5.2, 2.3, math.sin(a) * 5.2], [0, 1.0, 0], 55)
        room(c, cam); ring(c, cam, t); man(c, cam, t)
    elif k == 1:
        cam = Cam([RING_R + 0.9 - s * 0.6, RING_Y + 0.25, 0.9], [RING_R * 0.6, RING_Y, -1.2], 50)
        room(c, cam); ring(c, cam, t); man(c, cam, t, "aim")
    elif k == 2:
        vortex(c, s / 0.8)
    else:
        cam = Cam([0.3, 6.5 - s * 1.2, 0.35], [0, 0, 0], 60)
        room(c, cam); ring(c, cam, t, broken=0.08); man(c, cam, t)
    return k
