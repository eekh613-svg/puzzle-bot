"""'One of them isn't moving' short with narrator, captions, suspense and reveal.
Usage: python freeze.py <seed> <out.mp4>
"""
import math, os, random, subprocess, sys, wave
import numpy as np
import skia
from themes import make_world_sprites
import sfx, tts

W, H, FPS, SR = 1080, 1920, 60, 48000
HERE = os.path.dirname(os.path.abspath(__file__))
TF = lambda n: skia.Typeface.MakeFromFile(os.path.join(HERE, "assets/fonts", n))
ANTON = TF("Anton-Regular.ttf")
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

# Visual styles: background, ink (header text), highlight bar, alert colour. One is picked per video.
STYLES = [
    dict(bg=(246, 241, 232), ink=(17, 17, 17), hi=(255, 214, 10), alert=(232, 33, 43)),
    dict(bg=(222, 242, 232), ink=(14, 40, 30), hi=(255, 120, 150), alert=(225, 30, 60)),
    dict(bg=(220, 234, 250), ink=(15, 25, 60), hi=(255, 200, 40), alert=(235, 40, 50)),
    dict(bg=(252, 228, 222), ink=(40, 15, 20), hi=(70, 210, 200), alert=(220, 30, 50)),
    dict(bg=(236, 230, 250), ink=(30, 20, 55), hi=(255, 150, 60), alert=(230, 35, 60)),
    dict(bg=(18, 22, 40), ink=(250, 250, 250), hi=(255, 60, 120), alert=(255, 70, 70)),
    dict(bg=(250, 238, 200), ink=(40, 25, 10), hi=(255, 255, 255), alert=(225, 45, 35)),
]
S = STYLES[0]
col = lambda rgb, a=255: skia.Color(rgb[0], rgb[1], rgb[2], a)
PAPER = col(S["bg"]); INK = col(S["ink"]); YEL = skia.Color(255, 214, 10); HI = col(S["hi"]); RED = col(S["alert"])


def set_style(st):
    global S, PAPER, INK, HI, RED
    S = st; PAPER = col(st["bg"]); INK = col(st["ink"]); HI = col(st["hi"]); RED = col(st["alert"])
GRID_TOP, GRID_BOT = 470, 1450

HOOKS = [
    ("Only one of these {noun} isn't moving.", "Find it in {n} seconds, and you have the eyes of a genius."),
    ("One of these {noun} is frozen.", "Most people can't find it in {n} seconds."),
    ("Everyone here is moving, except one.", "Spot it in {n} seconds, and your brain is faster than most."),
    ("Look closely.", "One of these {noun} is completely still. You have {n} seconds."),
    ("Ninety percent of people miss this one.", "Find the frozen one in {n} seconds."),
    ("This is a test for your eyes.", "One of them stopped moving. {n} seconds, go."),
    ("Quick eye test.", "Can you find the one that isn't moving in {n} seconds?"),
    ("Don't blink.", "One of these {noun} is frozen, and you only get {n} seconds."),
]
HEADLINES = [("ONE OF THEM", "ISN'T MOVING"), ("FIND THE", "FROZEN ONE"), ("WHO'S NOT", "MOVING?"),
             ("SPOT THE", "STILL ONE"), ("ONE IS", "FROZEN"), ("EYE TEST:", "WHO'S FROZEN?")]
VOICES = ["af_heart", "af_bella", "am_michael", "am_fenrir", "bm_george", "bf_emma", "am_puck"]
FAST = 0.55  # spacing of the final fast "3, 2, 1" before the reveal
NUMW = {3: "three", 4: "four", 5: "five"}
COMMENTS = [
    "Did you find it? Before I show you, comment yes or no.",
    "Time's up. Did you spot it? Comment yes or no before I reveal it.",
    "Stop. Did you find it? Write yes or no in the comments.",
    "Time's up! Be honest, did you get it? Comment below.",
    "Did you see it? Tell me in the comments before the answer.",
]
OUTROS = ["Did you get it? Follow for a harder one tomorrow.", "Got it? Follow, the next one is way harder.",
          "How fast did you find it? Comment your time.", "Follow if you got it. Tomorrow's one is harder.",
          "Tag a friend who won't find it."]


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back_out(x, s=1.7): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1


def outlined(c, s, x, y, size, fill, stroke=INK, sw=None, align="center", scale=1.0, alpha=1.0):
    f = skia.Font(ANTON, size)
    w = f.measureText(s)
    x0 = x - w / 2 if align == "center" else x
    c.save()
    c.translate(x0 + w / 2, y - size * 0.35); c.scale(scale, scale); c.translate(-(x0 + w / 2), -(y - size * 0.35))
    sp = skia.Paint(Color=stroke, AntiAlias=True, Style=skia.Paint.kStroke_Style,
                    StrokeWidth=sw if sw is not None else size * 0.16, StrokeJoin=skia.Paint.kRound_Join)
    sp.setAlphaf(alpha)
    if sp.getStrokeWidth() > 0: c.drawString(s, x0, y, f, sp)
    fp = skia.Paint(Color=fill, AntiAlias=True); fp.setAlphaf(alpha)
    c.drawString(s, x0, y, f, fp)
    c.restore()
    return w


# ---------------- script + audio timeline ----------------
def build_timeline(rng, noun="people"):
    countdown = rng.choice([3, 4, 5])
    hook = [h.format(n=NUMW[countdown], noun=noun) for h in rng.choice(HOOKS)]
    lines = []  # (start, text, audio, caption?)
    t = 0.35
    for ln in hook:
        a = tts.say(ln); lines.append((t, ln, a, True)); t += len(a) / SR + 0.15
    T0 = t + 0.25
    for i, w in enumerate(["Three.", "Two.", "One."]):
        a = tts.say(w, speed=1.0); lines.append((T0 + countdown - 3 + i, w, a, False))
    t = T0 + countdown + 0.1
    ctext = rng.choice(COMMENTS)
    a = tts.say(ctext); lines.append((t, ctext, a, True))
    t += len(a) / SR + 0.35
    a = tts.say("Here it is, in"); lines.append((t, "Here it is, in", a, True)); t += len(a) / SR + 0.1
    C0 = t
    for i, w in enumerate(["Three.", "Two.", "One."]):
        a = tts.say(w, speed=1.35); lines.append((C0 + i * FAST, w, a, False))
    R = C0 + 3 * FAST
    a = tts.say("There it is!"); lines.append((R + 0.35, "There it is!", a, True))
    t = R + 0.35 + len(a) / SR + 0.5
    out = rng.choice(OUTROS)
    a = tts.say(out); lines.append((t, out, a, True))
    end = t + len(a) / SR + 0.9
    return lines, T0, countdown, C0, R, end


def captions_from(lines):
    caps = []
    for st, text, a, show in lines:
        if not show or not text: continue
        words = text.split()
        dur = len(a) / SR
        weights = np.array([len(w) + 2 for w in words], float)
        edges = st + np.concatenate([[0], np.cumsum(weights)]) / weights.sum() * dur
        chunk = []
        for i, w in enumerate(words):
            chunk.append((w, edges[i], edges[i + 1]))
            if len(chunk) == 3 or w[-1] in ".,?!" or i == len(words) - 1:
                caps.append(chunk); chunk = []
    return caps


def mix_audio(path, lines, T0, N, C0, R, end):
    n = int(end * SR) + SR
    music = np.zeros(n); fx = np.zeros(n); vox = np.zeros(n)
    def put(buf, s, at, g=1.0):
        i = int(at * SR); e = min(n, i + len(s))
        if i < n: buf[i:e] += s[:e - i] * g
    for st, _, a, _ in lines: put(vox, a, st)
    d = sfx.drone(end + 1); music[:len(d)] += d[:n]
    put(fx, sfx.boom(), 0.0, 0.45); put(fx, sfx.whoosh(0.4), 0.0, 0.5)
    for k in range(N * 2):
        put(fx, sfx.tick(accent=(k % 2 == 0)), T0 + k * 0.5, 0.45 if k % 2 == 0 else 0.25)
    for k in range(N):
        put(fx, sfx.heartbeat(), T0 + k + 0.25, 0.75)
    tens = sfx.riser(N + 0.2); put(fx, tens, T0, 0.3)
    music[int((T0 + N) * SR):int((T0 + N + 0.5) * SR)] *= np.linspace(0.1, 1, int(0.5 * SR))
    put(fx, sfx.whoosh(0.5), T0 + N - 0.1, 0.6)
    tt = T0 + N + 0.6
    while tt < C0 - 0.3:
        put(fx, sfx.heartbeat(), tt, 0.5); tt += 0.8
    rs = sfx.riser(R - C0 + 0.6); put(fx, rs, R - len(rs) / SR, 0.55)
    put(fx, sfx.boom(), R, 0.9); put(fx, sfx.whoosh(0.35), R - 0.05, 0.5); put(fx, sfx.reveal_sting(), R + 0.12, 0.7)
    # duck music under voice
    env = np.convolve(np.abs(vox), np.ones(4800) / 4800, mode="same")
    duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
    mixd = music * duck * 1.0 + fx * 0.8 + vox * 1.0
    f = int(0.5 * SR); mixd[int(end * SR) - f:int(end * SR)] *= np.linspace(1, 0, f); mixd[int(end * SR):] = 0
    mixd = np.tanh(mixd * 1.2) / np.tanh(1.2)
    mixd = mixd[:int(end * SR)] * 0.9 / max(1e-6, np.abs(mixd).max())
    st = np.repeat((mixd * 32767).astype(np.int16)[:, None], 2, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())


# ---------------- visuals ----------------
class Grid:
    def __init__(self, rng, cols, rows, amp, world="people"):
        self.cols, self.rows = cols, rows
        self.cell = min((W - 60) / cols, (GRID_BOT - GRID_TOP) / rows)
        self.ox = (W - self.cell * cols) / 2
        self.oy = GRID_TOP + ((GRID_BOT - GRID_TOP) - self.cell * rows) / 2
        n = cols * rows
        cands = [i for i in range(n) if 0 < i % cols < cols - 1 and 1 < i // cols < rows - 1]
        self.target = rng.choice(cands)
        size = int(self.cell * 2.4)
        pool = [make_world_sprites(world, rng, size) for _ in range(min(n, 60))]
        modes = rng.choice([["bob", "sway", "nod"], ["bob"], ["sway"], ["nod", "bob"], ["dance"], ["jitter", "bob"]])
        self.ch = [dict(spr=rng.choice(pool), ph=rng.random() * 6.28, f=rng.uniform(1.4, 2.4),
                        amp=amp * rng.uniform(0.8, 1.25), rot=rng.uniform(2.5, 6),
                        mode=rng.choice(modes),
                        blinks=[rng.uniform(0, 40) for _ in range(14)]) for _ in range(n)]

    def pos(self, i):
        return self.ox + (i % self.cols + 0.5) * self.cell, self.oy + (i // self.cols + 0.5) * self.cell

    def draw_one(self, c, i, g, frozen):
        ch, (x, y) = self.ch[i], self.pos(i)
        s = self.cell * 1.0
        dy = rot = 0.0; sq = 1.0; closed = False
        if not frozen:
            w = 6.283 * ch["f"] * g + ch["ph"]
            if ch["mode"] == "bob": dy = -abs(math.sin(w)) * ch["amp"] * s; sq = 1 + 0.05 * math.cos(2 * w)
            elif ch["mode"] == "sway": rot = math.sin(w) * ch["rot"] * 1.4; dy = -abs(math.sin(w)) * ch["amp"] * s * 0.4
            elif ch["mode"] == "dance": rot = math.sin(w) * ch["rot"] * 1.8; dy = -abs(math.sin(2 * w)) * ch["amp"] * s * 0.7; sq = 1 + 0.06 * math.cos(4 * w)
            elif ch["mode"] == "jitter": rot = math.sin(w * 3.1) * ch["rot"] * 0.5; dy = math.sin(w * 2.7) * ch["amp"] * s * 0.35
            else: rot = math.sin(w * 1.3) * ch["rot"] * 0.6; dy = math.sin(w * 2) * ch["amp"] * s * 0.5
            closed = any(0 <= g - b < 0.11 for b in ch["blinks"])
        c.save()
        c.translate(x, y + s / 2 + dy); c.rotate(rot); c.scale(1 / sq, sq)
        c.drawImageRect(ch["spr"][1 if closed else 0], skia.Rect.MakeXYWH(-s / 2, -s, s, s), SAMPLING)
        c.restore()

    def draw(self, c, g, rev):
        tx, ty = self.pos(self.target)
        z = ease_io(rev / 0.7) if rev > 0 else 0.0
        zoom = 1 + 1.3 * z
        cx, cy = W / 2, (GRID_TOP + GRID_BOT) / 2
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, GRID_TOP - 10, W, GRID_BOT + 10))
        c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-(cx + (tx - cx) * z), -(cy + (ty - cy) * z))
        for i in range(len(self.ch)):
            if i != self.target: self.draw_one(c, i, g, False)
        if rev > 0:
            c.drawRect(skia.Rect.MakeLTRB(-W, -H, 2 * W, 2 * H), skia.Paint(Color=col(S["bg"], int(200 * z))))
        self.draw_one(c, self.target, g, True)
        if rev > 0.5:
            k = back_out((rev - 0.5) / 0.35)
            half = self.cell * (0.52 + 1.2 * (1 - k))
            L = half * 0.42
            p = skia.Paint(Color=RED, Style=skia.Paint.kStroke_Style, StrokeWidth=11 / zoom,
                           StrokeJoin=skia.Paint.kMiter_Join, AntiAlias=True)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = tx + sx * half, ty + sy * half
                    pth = skia.Path(); pth.moveTo(x - sx * L, y); pth.lineTo(x, y); pth.lineTo(x, y - sy * L)
                    c.drawPath(pth, p)
        c.restore()


GRAIN = None
def paper(c):
    global GRAIN
    c.drawColor(PAPER)
    if GRAIN is None:
        n = np.random.default_rng(1).integers(0, 255, (512, 512), dtype=np.uint8)
        GRAIN = skia.Image.fromarray(np.dstack([n, n, n, np.full_like(n, 10)]), colorType=skia.ColorType.kRGBA_8888_ColorType)
    p = skia.Paint(); p.setShader(GRAIN.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions()))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


HEAD = HEADLINES[0]


def header(c, g):
    k = back_out(g / 0.35); s = 1 + 0.25 * (1 - k); a = clamp(g / 0.1)
    c.save(); c.translate(W / 2, 300); c.scale(s, s); c.translate(-W / 2, -300)
    f = skia.Font(ANTON, 132)
    t1, t2 = HEAD
    outlined(c, t1, W / 2, 250, 132, INK, sw=0, alpha=a)
    w2 = f.measureText(t2)
    c.save(); c.rotate(-2, W / 2, 330)
    hp = skia.Paint(Color=HI); hp.setAlphaf(a)
    c.drawRect(skia.Rect.MakeXYWH(W / 2 - w2 / 2 - 26, 278, w2 + 52, 140), hp)
    c.restore()
    outlined(c, t2, W / 2, 395, 132, INK, sw=0, alpha=a)
    c.restore()


def draw_caption(c, caps, g):
    for chunk in caps:
        if chunk[0][1] <= g < chunk[-1][2] + 0.08:
            words = [w.upper().strip(",") for w, _, _ in chunk]
            size = 112
            f = skia.Font(ANTON, size)
            space = f.measureText(" ")
            widths = [f.measureText(w) for w in words]
            total = sum(widths) + space * (len(words) - 1)
            if total > W - 100:
                size = int(size * (W - 100) / total); f = skia.Font(ANTON, size)
                widths = [f.measureText(w) for w in words]; space = f.measureText(" ")
                total = sum(widths) + space * (len(words) - 1)
            k = back_out((g - chunk[0][1]) / 0.18)
            x = W / 2 - total / 2
            for (w, ws, we), word, wd in zip(chunk, words, widths):
                active = ws <= g
                outlined(c, word, x, 1640, size, YEL if (ws <= g < we + 0.05) else skia.ColorWHITE,
                         align="left", scale=1 + 0.12 * (1 - k), sw=size * 0.17)
                x += wd + space
            return


def draw_number(c, n, g_in, red):
    k = back_out(g_in / 0.22)
    outlined(c, str(n), W / 2, 1700, 230, RED if red else INK, stroke=PAPER if S["bg"][0] < 100 else skia.ColorWHITE, sw=18, scale=1.35 - 0.35 * k)


def main():
    seed = int(sys.argv[1]); out = sys.argv[2]
    rng = random.Random(seed)
    global HEAD
    world = rng.choice(["people", "animals", "fruits", "monsters", "robots"])
    set_style(rng.choice(STYLES))
    HEAD = rng.choice(HEADLINES)
    tts.VOICE = rng.choice(VOICES)
    level = rng.choice([(5, 6, 0.08), (6, 7, 0.075), (7, 9, 0.07), (8, 10, 0.06), (8, 11, 0.055), (9, 12, 0.05)])
    grid = Grid(rng, *level, world=world)
    lines, T0, N, C0, R, end = build_timeline(rng, noun=world)
    print("variant:", world, S["bg"], HEAD, tts.VOICE, level[:2])
    caps = captions_from(lines)
    import json; json.dump({"countdown": N, "world": world}, open(out + ".json", "w"))
    wav = out + ".wav"
    mix_audio(wav, lines, T0, N, C0, R, end)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
                           "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    surf = skia.Surface(W, H); c = surf.getCanvas()
    prev = os.environ.get("PREVIEW")
    frames = [int(float(x) * FPS) for x in prev.split(",")] if prev else range(int(end * FPS))
    if prev: print("T0", T0, "C0", C0, "R", R, "end", end)
    for fi in frames:
        g = fi / FPS
        paper(c)
        c.save()
        push, sx, sy = 1.0, 0.0, 0.0
        if T0 <= g < T0 + N:
            p = (g - T0) / N; push = 1 + 0.07 * ease_io(p)
            ph = (g - T0) % 1.0; amp = 7 * max(0, 1 - ph / 0.18) * (0.5 + p)
            sx, sy = amp * math.sin(g * 91), amp * math.cos(g * 77)
        elif C0 <= g < R:
            ph = ((g - C0) % FAST); amp = 6 * max(0, 1 - ph / 0.15); sx, sy = amp * math.sin(g * 91), amp * math.cos(g * 77)
            push = 1.07 + 0.05 * ease_io((g - C0) / (R - C0))
        elif T0 + N <= g < C0:
            push = 1.07
        elif g >= R:
            push = 1.07 + 0.05 * (1 - ease_io((g - R) / 0.4))
        gy = (GRID_TOP + GRID_BOT) / 2
        c.translate(W / 2 + sx, gy + sy); c.scale(push, push); c.translate(-W / 2, -gy)
        grid.draw(c, g, g - R)
        c.restore()
        if T0 <= g < T0 + N or C0 <= g < R:
            per = 1.0 if g < T0 + N else FAST
            base = T0 if g < T0 + N else C0
            pulse = max(0, 1 - ((g - base) % per) / 0.45)
            vp = skia.Paint()
            vp.setShader(skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), H * 0.62,
                         [skia.Color(232, 33, 43, 0), skia.Color(232, 33, 43, int(120 * pulse))], [0.6, 1.0]))
            c.drawRect(skia.Rect.MakeWH(W, H), vp)
        header(c, g)
        if T0 <= g < T0 + N:
            k = int(g - T0); draw_number(c, N - k, g - T0 - k, N - k <= 3)
        elif C0 <= g < R:
            k = min(2, int((g - C0) / FAST)); draw_number(c, 3 - k, g - C0 - k * FAST, True)
        else:
            draw_caption(c, caps, g)
        if prev:
            surf.makeImageSnapshot().save(f"/home/claude/pv_{fi:05d}.png"); continue
        ff.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType).tobytes())
    ff.stdin.close(); ff.wait(); os.remove(wav)


if __name__ == "__main__":
    main()
