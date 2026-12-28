"""Soundtrack for the test: footsteps, water, babble voices, the pop, a little tune. usage: sound.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
import timing as T
SR = 48000; N = int(T.DUR * SR); mix = np.zeros((N, 2)); rng = np.random.default_rng(3); tau = 2 * np.pi
def add(x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)] * g; mix[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.4; mix[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.4
tt = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def pluck(f, d=.6): t = tt(d); return (np.sin(tau * f * t) + .35 * np.sin(tau * 2 * f * t) * np.exp(-9 * t) + .12 * np.sin(tau * 4 * f * t) * np.exp(-20 * t)) * np.exp(-6 * t) * np.minimum(1, t / .003)
def thud(f=120): t = tt(.14); return np.sin(tau * f * t * (1 - 1.2 * t)) * np.exp(-32 * t) + .25 * bp(rng.standard_normal(len(t)), 500, 2500) * np.exp(-70 * t)
def syll(f, d, bright):                                       # toy voice: buzzy source through two moving formants
    t = tt(d); ph = tau * np.cumsum(f * (1 + .05 * np.sin(np.pi * t / d))) / SR; src = sum(np.sin(k * ph) / k for k in range(1, 16))
    return (bp(src, 450 * bright, 950 * bright) + .5 * bp(src, 1500 * bright, 2500 * bright)) * np.sin(np.pi * t / d) ** .6
# water into soil
t = tt(1.3); w = bp(rng.standard_normal(len(t)), 900, 5000) * (.6 + .4 * np.sin(tau * 11 * t) * np.sin(tau * 3.1 * t)); add(w * np.minimum(1, np.minimum(t / .15, (1.3 - t) / .2)), .45, .05, -.1)
for i in range(22): f = rng.uniform(700, 1500); u = tt(.05); add(np.sin(tau * f * u * (1 + 5 * u)) * np.exp(-60 * u), .6 + i * .055, .07, 0)
# footsteps: land where film.py's leg cycle does
a, b = T.WALK; last = 0
for k in range(int(a * 1000), int(b * 1000)):
    u = (k / 1000 - a) / (b - a); x = T.WALK_X[0] + (T.WALK_X[1] - T.WALK_X[0]) * u * (1.35 - .35 * u); n = int((T.WALK_X[0] - x) / T.STEP + .5)
    if n > last: last = n; add(thud(150 + 12 * (n % 2)), k / 1000, .30, .8 - .5 * u)
for who, s, ps in T.LINES:
    for i, p in enumerate(ps): add(syll((330 if who == "milo" else 262) * p, T.SYL * .95, 1.15 if who == "milo" else 1.), s + i * T.SYL, .16, .35 if who == "milo" else -.35)
# pot rattles, then the burst
t0 = 6.15; d = T.POP - t0; t = tt(d); add(np.sin(tau * np.cumsum(180 + 420 * (t / d) ** 2) / SR) * (t / d) ** 2, t0, .13)
for i in range(9): add(pluck(1900 + 90 * (i % 3), .06), t0 + .1 + i * .042, .05 + .008 * i)
t = tt(.22); add(np.sin(tau * np.cumsum(260 + 900 * np.exp(-30 * (t - .03) ** 2 * 30)) / SR) * np.exp(-16 * t), T.POP, .5); t = tt(.5); add(bp(rng.standard_normal(len(t)), 1500, 8000) * np.exp(-9 * t), T.POP, .10)
for i, m in enumerate((72, 76, 79, 84, 88, 91)): add(pluck(440 * 2 ** ((m - 69) / 12), .9), T.POP + .06 + i * .055, .13, -.5 + i * .2)
for a, d in T.JUMPS: add(thud(105), a + d, .34, 0); [add(syll(f * 1.35, .22, b_), a + .03, .09, p) for f, b_, p in ((330, 1.15, .35), (262, 1., -.35))]
# music: plucked bounce, thin before the pop, full after it
beat = .30; ch = [(48, (64, 67, 72)), (45, (60, 64, 69)), (41, (60, 65, 69)), (43, (62, 67, 71))]; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
for i in range(int(T.DUR / beat)):
    t = i * beat
    if 6.0 < t < T.POP: continue
    r, up = ch[(i // 4) % 4]; full = t >= T.POP; g = .085 if full else .055
    if i % 2 == 0: add(pluck(hz(r + (7 if i % 4 == 2 else 0)), .5), t, g * 1.5)
    add(pluck(hz(up[i % 3]), .4), t, g, .25)
    if full: add(pluck(hz(up[(i * 2) % 3] + 12), .4), t + beat / 2, g * .7, -.3); u = tt(.04); add(bp(rng.standard_normal(len(u)), 5000, 11000) * np.exp(-90 * u), t + beat / 2, .08)
mix *= np.minimum(1, (T.DUR - np.arange(N) / SR) / .5)[:, None]; mix = np.tanh(mix * 1.6); mix *= .9 / np.abs(mix).max()
with wave.open(sys.argv[1], "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
