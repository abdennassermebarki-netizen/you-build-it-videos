"""Voices + effects + quiet music for one lesson: lesson_sound.py lesson01 out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
import lesson
EP, OUT = sys.argv[1:]; T = lesson.load(EP); SR = 48000; N = int(T.DUR * SR); rng = np.random.default_rng(5); tau = 2 * np.pi; V, X, MU = np.zeros((3, N, 2))
tt = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(B, x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)] * g; B[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.414; B[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.414
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def pluck(f, d=.6): t = tt(d); return (np.sin(tau * f * t) + .35 * np.sin(tau * 2 * f * t) * np.exp(-9 * t) + .12 * np.sin(tau * 4 * f * t) * np.exp(-20 * t)) * np.exp(-6 * t) * np.minimum(1, t / .003) * np.minimum(1, (d - t) / .02)
def thud(f): t = tt(.14); return np.sin(tau * f * t * (1 - 1.2 * t)) * np.exp(-32 * t) + .25 * bp(rng.standard_normal(len(t)), 500, 2500) * np.exp(-70 * t)
def whoosh(d=.28, a=600, b=3500): t = tt(d); return bp(rng.standard_normal(len(t)), a, b) * np.sin(np.pi * t / d) ** 2
def rd(p): w = wave.open(p); sr = w.getframerate(); return resample_poly(np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768, SR // 1000, sr // 1000)
def warm(v):
    """a teacher close to the microphone: no rumble, soft body, clear consonants, even loudness, a touch of air"""
    v = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), np.concatenate([v, np.zeros(SR // 5)])); v = v + .22 * bp(v, 160, 380) + .18 * bp(v, 2600, 5200); k = SR // 60; e = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, "same")) + 1e-5; r = e.max() * .30; v = v * np.where(e > r, (r / e) ** .40, 1)
    for d, g in ((.013, .10), (.021, .07), (.034, .045)): n = int(d * SR); v[n:] += g * sosfilt(butter(1, 4500, "low", fs=SR, output="sos"), v[:-n])
    return v
for i, who, s, *_ in T.LINES: v = rd(f"{EP}/voice/{i}.wav"); v = warm(v); v = v * .16 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2)); add(V, v, s, 1., dict(nour=0, milo=.12)[who])
for w in T.WAVES: [add(X, whoosh(.2, 900, 4000), w + .1 + .21 * i, .10, -.3 + .6 * (i % 2)) for i in range(4)]
for _, a, d in T.JUMPS: add(X, whoosh(.2), a, .10); add(X, thud(105), a + d, .28)
for c, n in T.CUTS[1:]: add(X, whoosh(.14, 500, 2500), c - .07, .02)
for c in T.WHIP: add(X, whoosh(.30, 700, 6000), c - .16, .20)
for t0, a in T.PUNCH: add(X, thud(90), t0, 1.6 * a)
for t0, _, _ in T.MARKS: [add(X, pluck(f, .25), t0 + .1 * i, .07) for i, f in enumerate((587, 698, 880))]
a, b = T.TURN; add(X, pluck(1319, .5), a - 1.05, .13); add(X, pluck(1760, .5), a - .95, .13)
for i in range(3): add(X, pluck(880, .12), a + i * (b - a) / 3, .09)
add(X, pluck(1568, .6), b + .02, .12); add(X, pluck(2093, .6), b + .12, .12)
P = T.PETAL; t = tt(.6); add(X, np.sin(tau * np.cumsum(200 + 480 * (t / .6) ** 2) / SR) * (t / .6) ** 2 * np.minimum(1, (.6 - t) / .02), P - .88, .10); t = tt(.2); add(X, np.sin(tau * np.cumsum(300 + 900 * t / .2) / SR) * np.exp(-14 * t), P - .28, .35)
for i, m in enumerate((72, 76, 79, 84, 88, 91)): add(X, pluck(hz(m), .9), P + i * .055, .12, -.5 + i * .2)
for tr, who in ((t0, w) for w in ("nour", "milo") for t0, d, ch in T.BODY[w] if d > 1 and "x" in ch): [add(X, thud(150 + 12 * (k % 2)), tr + .12 + k * .2, .22, .4) for k in range(5)]     # footsteps
t = tt(.5); add(X, np.sin(tau * np.cumsum(420 - 330 * t / .5) / SR) * np.sin(np.pi * t / .5), T.CARD - .45, .09)       # "uh-oh"
add(X, pluck(1047, .6), T.CARD + .75, .10); add(X, pluck(1568, .7), T.CARD + .87, .10)
beat = .30; ch = [(48, (64, 67, 72)), (45, (60, 64, 69)), (41, (60, 65, 69)), (43, (62, 67, 71))]
for i in range(int(T.DUR / beat)):
    t = i * beat
    if a - .1 < t < b or T.CARD - 2 < t < T.CARD - .1: continue                    # leave the viewer room to speak; hold the breath before the card
    r, up = ch[(i // 4) % 4]
    if i % 2 == 0: add(MU, pluck(hz(r + (7 if i % 4 == 2 else 0)), .5), t, .075)
    add(MU, pluck(hz(up[i % 3]), .4), t, .045, .25)
    if t > P: add(MU, pluck(hz(up[(i * 2) % 3] + 12), .4), t + beat / 2, .03, -.3)
env = np.abs(V).max(1); k = SR // 5; env = np.convolve(env, np.ones(k) / k, "same"); duck = 1 - .6 * np.clip(env / .06, 0, 1); mix = V * 1.0 + X * .8 + MU * duck[:, None]
mix *= np.minimum(1, (T.DUR - np.arange(N) / SR) / .25)[:, None]; print("voice rms", np.sqrt((V[env > .03] ** 2).mean()).round(3), "rest under voice", np.sqrt(((mix - V)[env > .03] ** 2).mean()).round(3)); mix = np.tanh(mix * 1.3); mix *= .9 / np.abs(mix).max()
with wave.open(OUT, "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
