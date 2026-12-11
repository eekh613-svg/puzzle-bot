"""Procedural suspense sound design (48 kHz). No samples, no licences."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(5)


def _t(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(4, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(4, f, "highpass", fs=SR, output="sos"), x)


def tick(accent=False):
    """Wood-block style clock tick."""
    t = _t(0.12)
    body = np.sin(2 * np.pi * (1250 if accent else 950) * t) * np.exp(-t * 70)
    click = bp(rng.standard_normal(len(t)), 2500, 7000) * np.exp(-t * 400)
    s = body * 0.6 + click * 0.5
    if accent:
        s += np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18) * 0.8
    return s


def heartbeat():
    t = _t(0.5)
    def thump(d):
        tt = _t(0.25)
        f = 70 * np.exp(-tt * 10) + 40
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 16)
    out = np.zeros(len(t)); a = thump(0); out[:len(a)] += a
    o = int(0.17 * SR); out[o:o + len(a)] += a[:len(out) - o] * 0.7
    return lp(out, 200)


def riser(d=2.6):
    t = _t(d); k = t / d
    n = rng.standard_normal(len(t))
    sweep = np.zeros(len(t))
    for i, (lo, hi) in enumerate([(200, 600), (600, 1800), (1800, 5000), (5000, 12000)]):
        w = np.clip(1 - np.abs(k * 3 - i), 0, 1)
        sweep += bp(n, lo, hi) * w
    f = 120 + 900 * k ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.12
    return (sweep * 0.5 + tone) * k ** 1.6


def boom():
    t = _t(2.2)
    f = 90 * np.exp(-t * 3) + 32
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8)
    crack = hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 30) * 0.6
    body = lp(rng.standard_normal(len(t)), 400) * np.exp(-t * 6) * 0.8
    return np.tanh((sub + crack + body) * 1.5) * 0.9


def reveal_sting():
    out = np.zeros(int(2.0 * SR))
    for j, f in enumerate([783.99, 1174.66, 1567.98]):
        t = _t(1.8)
        s = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.4 for h in (1, 2, 3)) * np.exp(-t * 3)
        o = int(j * 0.06 * SR); out[o:o + len(s)] += s[:len(out) - o] * 0.25
    return out


def whoosh(d=0.45):
    t = _t(d); k = t / d
    n = rng.standard_normal(len(t))
    s = bp(n, 300, 3000) * (1 - k) + bp(n, 2000, 9000) * k
    return s * np.sin(np.pi * k) ** 2 * 0.7


def drone(d):
    t = _t(d)
    s = np.zeros(len(t))
    for f, a in [(55, .5), (82.4, .3), (110, .25), (130.8, .12), (164.8, .08)]:
        s += a * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 0.07 * t * f / 55))
    air = lp(rng.standard_normal(len(t)), 900) * 0.15
    s = (s + air) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * t))
    return lp(s, 1200) * 0.12


def hit():
    """Punchy cinematic hit that is audible on phone speakers (not just sub-bass)."""
    t = _t(1.2)
    f = 160 * np.exp(-t * 9) + 55
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)
    snap = bp(rng.standard_normal(len(t)), 800, 5000) * np.exp(-t * 45) * 0.8
    tail = lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 7) * 0.35
    return np.tanh((body + snap + tail) * 1.8) * 0.85
