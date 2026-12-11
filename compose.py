"""Original deep, slowed, emotional chord music (no samples, no copyright).
Usage: python compose.py <seed> <out.wav> [seconds]
"""
import sys, wave
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)

# emotional minor progressions (semitones from root, voiced wide)
PROGS = [
    [[0, 7, 12, 15, 19], [-4, 3, 8, 12, 15], [-9, -2, 3, 7, 10], [-5, 2, 7, 10, 14]],   # i  VI  III  VII
    [[0, 7, 12, 15, 22], [-4, 3, 8, 12, 19], [-7, 0, 5, 8, 12], [-5, 2, 7, 11, 14]],    # i  VI  iv  V
    [[0, 7, 14, 15, 19], [-9, -2, 3, 7, 14], [-4, 3, 8, 12, 15], [-7, 0, 5, 8, 15]],    # i  III VI  iv
]
ROOTS = [38, 40, 41, 43, 45]  # MIDI D2..A2


def hz(m): return 440 * 2 ** ((m - 69) / 12)


def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            ph = rng.uniform(0, 6.28)
            saw = 2 * ((ff * t + ph / 6.28) % 1) - 1
            out += saw * 0.5 + np.sin(2 * np.pi * ff * t + ph) * 0.8
    env = np.minimum(1, t / 1.6) * np.minimum(1, (dur - t) / 1.4)
    return lp(out, 900) * env / len(freqs)


def keys(f, dur):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.6 for h in (1, 2, 3, 4)) * np.exp(-t * 1.3)
    s *= np.minimum(1, t / 0.008)
    return s


def reverb(x, secs=4.5):
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 1.6)
    ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** 0.5 * 40
    return fftconvolve(x, ir)[:len(x)]


def compose(seconds=130):
    bpm = rng.choice([56, 60, 64])
    bar = 4 * 60 / bpm
    prog = PROGS[rng.integers(len(PROGS))]
    root = ROOTS[rng.integers(len(ROOTS))]
    n = int(seconds * SR)
    mix = np.zeros(n + 6 * SR)
    t_all = np.arange(len(mix)) / SR
    k = 0
    while k * bar < seconds:
        ch = prog[k % len(prog)]
        st = int(k * bar * SR)
        p = pad([hz(root + 12 + i) for i in ch[1:]], bar + 1.5)
        mix[st:st + len(p)] += p * 0.55
        sub = np.sin(2 * np.pi * hz(root + ch[0]) * np.arange(int(bar * SR)) / SR) * 0.35
        sub *= np.minimum(1, np.arange(len(sub)) / (0.4 * SR)) * np.minimum(1, (len(sub) - np.arange(len(sub))) / (0.4 * SR))
        mix[st:st + len(sub)] += sub
        if k >= 2:  # soft arpeggio enters after the intro
            notes = [root + 24 + ch[i] for i in (1, 2, 3, 4, 3, 2)]
            for j, m in enumerate(notes):
                if rng.random() < 0.15: continue
                at = st + int(j * bar / 6 * SR)
                kk = keys(hz(m), 3.0) * 0.16
                mix[at:at + len(kk)] += kk[:len(mix) - at]
        k += 1
    wet = reverb(mix)
    out = mix * 0.6 + wet * 0.9
    wob = 1 + 0.004 * np.sin(2 * np.pi * 0.3 * t_all)  # slight tape warmth
    out = lp(out * wob, 6000)[:n]
    noise = lp(rng.standard_normal(n), 3000) * 0.004  # vinyl air
    out += noise
    f = int(2 * SR); out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out / np.abs(out).max() * 0.9


if __name__ == "__main__":
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 130
    a = compose(secs)
    st = np.repeat((a * 32767).astype(np.int16)[:, None], 2, 1)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
