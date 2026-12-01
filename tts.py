"""Free offline narration with Kokoro (Apache-2.0). Returns 48 kHz mono float arrays, silence-trimmed."""
import os
import numpy as np
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
_k = None
VOICE = os.environ.get("NARRATOR", "af_heart")


def _engine():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(HERE, "models/kokoro-v1.0.onnx"), os.path.join(HERE, "models/voices-v1.0.bin"))
    return _k


def say(text, speed=1.05, voice=None):
    s, sr = _engine().create(text, voice=voice or VOICE, speed=speed, lang="en-us")
    s = resample_poly(s.astype(np.float64), 2, 1)  # 24k -> 48k
    thr = 0.01 * np.abs(s).max()
    idx = np.where(np.abs(s) > thr)[0]
    s = s[max(0, idx[0] - 480): idx[-1] + 2400]
    return s / max(1e-6, np.abs(s).max()) * 0.9
