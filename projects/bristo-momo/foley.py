"""Places recorded sound effects (sounds/*.wav, all CC0) over a music bed. Tails wrap so loops stay seamless. numpy only."""
import os, wave
import numpy as np
SR = 48000; HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds"); _c = {}
def rd(p):
    with wave.open(p) as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; return x.reshape(-1, w.getnchannels()), w.getframerate()
def clip(n):
    if n not in _c: _c[n] = rd(os.path.join(HERE, n + ".wav"))[0][:, 0]
    return _c[n]
class Foley:
    def __init__(s, dur): s.n = int(round(dur * SR)); s.bus = np.zeros((s.n, 2)); s.log = []
    def play(s, name, t, db=0, pan=0.0, pitch=1.0, dur=None, loop=False):
        """pitch 2 = an octave up (and shorter); dur trims, or fills when loop=True."""
        x = clip(name); m = int(len(x) / pitch); x = np.interp(np.arange(m) * pitch, np.arange(len(x)), x)
        if dur:
            n = int(dur * SR)
            if loop:
                f = 2400; y = np.zeros(n + len(x)); i = 0; e = x.copy(); e[:f] *= np.linspace(0, 1, f); e[-f:] *= np.linspace(1, 0, f)
                while i < n: y[i:i + len(e)] += e; i += len(e) - f
                x = y
            x = x[:n].copy(); r = min(len(x) // 3, 1900); x[-r:] *= np.linspace(1, 0, r)
            if loop: x[:r] *= np.linspace(0, 1, r)
        x = x * 10 ** (db / 20); idx = (int(round(t * SR)) + np.arange(len(x))) % s.n
        np.add.at(s.bus[:, 0], idx, x * np.cos((pan + 1) * np.pi / 4)); np.add.at(s.bus[:, 1], idx, x * np.sin((pan + 1) * np.pi / 4))
        s.log.append((name, round(t, 3), round(len(x) / SR, 3), db))
    def mix(s, music, path, music_db=-7.0, duck=.72):
        """Music dips under each effect, then the sum is gently limited."""
        f = np.fft.rfftfreq(s.n, 1 / SR); s.bus = np.fft.irfft(np.fft.rfft(s.bus, axis=0) / (1 + (f / 9500) ** 4)[:, None], s.n, axis=0)  # soften the top for small ears
        w = int(.12 * SR); e = np.sqrt(np.maximum(0, np.fft.irfft(np.fft.rfft((s.bus ** 2).sum(1)) * np.fft.rfft(np.r_[np.ones(w) / w, np.zeros(s.n - w)]), s.n)))
        g = 1 - duck * np.clip(np.roll(e, -w // 2) / .10, 0, 1); m = music[:s.n] * (.10 / np.sqrt((music ** 2).mean())) * 10 ** (music_db / 20) * g[:, None]
        out = (m + s.bus * 1.25) * 1.9; pk = np.abs(out).max(1); L = 240  # 5 ms look-ahead limiter
        for q in (1, 2, 4, 8, 16, 32, 64, 128): pk = np.maximum(pk, np.maximum(np.roll(pk, q), np.roll(pk, -q)))
        red = np.minimum(1, .76 / np.maximum(pk, 1e-9)); k = np.r_[np.hanning(L) / np.hanning(L).sum(), np.zeros(s.n - L)]
        red = np.roll(np.fft.irfft(np.fft.rfft(red) * np.fft.rfft(k), s.n), -L // 2); out = np.clip(out * red[:, None], -.84, .84)
        with wave.open(path, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype("<i2").tobytes())
        return m
