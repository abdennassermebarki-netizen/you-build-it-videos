"""Voices only, plus two soft cues that mean something (your turn, the petal). No music, no background effects.  lesson_sound.py lesson01 out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
import lesson
EP, OUT = sys.argv[1:]; T = lesson.load(EP); SR = 48000; N = int(T.DUR * SR); tau = 2 * np.pi; V, X = np.zeros((2, N, 2))
tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(B, x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)] * g; B[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.414; B[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.414
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def pluck(f, d=.6): t = tt(d); return (np.sin(tau * f * t) + .35 * np.sin(tau * 2 * f * t) * np.exp(-9 * t) + .12 * np.sin(tau * 4 * f * t) * np.exp(-20 * t)) * np.exp(-6 * t) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .02)
def rd(p): w = wave.open(p); sr = w.getframerate(); return resample_poly(np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768, SR // 1000, sr // 1000)
def warm(v):
    """a teacher close to the microphone: no rumble, soft body, clear consonants, even loudness, a touch of air"""
    v = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), np.concatenate([v, np.zeros(SR // 5)])); v = v + .42 * bp(v, 150, 420) + .10 * bp(v, 2400, 4600); k = SR // 60; e = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, "same")) + 1e-5; r = e.max() * .30; v = v * np.where(e > r, (r / e) ** .40, 1)
    for d, g in ((.013, .10), (.021, .07), (.034, .045)): n = int(d * SR); v[n:] += g * sosfilt(butter(1, 4500, "low", fs=SR, output="sos"), v[:-n])
    return v
for i, who, s, *_ in T.LINES: v = rd(f"{EP}/voice/{i}.wav"); v = warm(v); v = v * .16 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)); add(V, v, s, 1., dict(nour=0, milo=.12, lila=.2, door=.55)[who])
for a, *_ in getattr(T, "TURNS", None) or [T.TURN]: add(X, pluck(1047, .5), a - .10, .05); add(X, pluck(1319, .6), a, .05)          # your turn
for i, m in enumerate((72, 76, 79, 84)): add(X, pluck(hz(m), .9), T.PETAL + i * .07, .06)        # the petal opens
for *_, r, _ in getattr(T, "GAME", []): r and [add(X, pluck(f, .5), r + d, .05) for f, d in ((1319, 0), (1760, .09))]        # a right answer in the word game
env = np.abs(V).max(1); k = SR // 5; env = np.convolve(env, np.ones(k) / k, "same"); mix = V + X
mix *= np.minimum(1, (T.DUR - np.arange(N) / SR) / .25)[:, None]; print("voice rms", np.sqrt((V[env > .03] ** 2).mean()).round(3), "rest under voice", np.sqrt(((mix - V)[env > .03] ** 2).mean()).round(3)); mix = np.tanh(mix * 1.2); mix *= .9 / np.abs(mix).max()
with wave.open(OUT, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
