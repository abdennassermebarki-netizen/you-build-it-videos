"""Shared numpy-only synth for the Bristo & Momo series. Tails wrap, so every score loops without a gap."""
import wave
import numpy as np
SR = 48000; N = SR
rng = np.random.default_rng(7)
def init(dur):
    global N
    N = int(round(SR * dur)); return np.zeros((N, 2)), np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(SR * d)) / SR
def add(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    if i + len(x) > N:  # wrap tails so the loop has no gap
        add(bus, x[N - i:], 0, g, pan)
    x = x[: N - i] * g
    bus[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4); bus[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(x))
noise = lambda d: rng.standard_normal(int(SR * d))
def fade(x, a=.004, r=.01):
    n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def bar(m, d, parts):  # struck bar: (ratio, gain, decay)
    t = tt(d); return fade(sum(g * np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * k) for r, g, k in parts), .002)
glock = lambda m: bar(m, 1.1, [(1, 1, 4.5), (2.76, .35, 9), (5.4, .15, 16)])
xylo = lambda m: bar(m, .4, [(1, 1, 13), (3, .4, 26), (6, .12, 40)])
marimba = lambda m: bar(m, .7, [(1, 1, 8), (4, .22, 22), (9.2, .06, 40)])
def piano(m, d=.6):
    t = tt(d); return fade(sum(np.sin(2 * np.pi * hz(m) * k * (1 + .0004 * k * k) * t) * np.exp(-t * (3 + k * 1.5)) / k ** 1.5 for k in range(1, 7)), .004)
def pluck(m, d, damp, bright):
    p = max(2, int(round(SR / hz(m)))); b = band(rng.standard_normal(p * 4), 50, bright)[:p]; b -= b.mean(); n = int(SR * d); out = np.empty(n)
    for i in range(0, n, p): k = min(p, n - i); out[i:i + k] = b[:k]; b = damp * .5 * (b + np.roll(b, 1))
    return fade(out / (np.abs(out).max() + 1e-9), .001, .03)
def bass(m, d=.3):
    t = tt(d); return fade((np.sin(2 * np.pi * hz(m) * t) + .35 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 7), .005, .04)
t = tt(.25); KICK = fade(np.sin(2 * np.pi * (52 * t + 60 / 28 * (1 - np.exp(-28 * t)))) * np.exp(-t * 16), .002)
SNARE = fade(band(noise(.16), 900, 6000) * np.exp(-tt(.16) * 30) + .4 * np.sin(2 * np.pi * 195 * tt(.16)) * np.exp(-tt(.16) * 30), .001)
SHAKE = fade(band(noise(.06), 5000, 12000) * np.exp(-tt(.06) * 60), .008)
TAMB = fade(band(noise(.14), 6500, 15000) * np.exp(-tt(.14) * 28), .001)
def clap():
    x = np.zeros(int(.18 * SR))
    for o in (0, .011, .021): i = int(o * SR); y = band(noise(.15), 900, 3200) * np.exp(-tt(.15) * 38); x[i:i + len(y)] += y[: len(x) - i]
    return fade(x, .001)
def sweep(f0, f1, d, k=0, h=.2):
    t = tt(d); u = t / d; f = f0 * (f1 / f0) ** u; ph = 2 * np.pi * np.cumsum(f) / SR
    return fade((np.sin(ph) + h * np.sin(2 * ph)) * np.exp(-t * k), .005, .02)
def boing(f, d=.4):
    t = tt(d); fr = f * (1 + .35 * np.exp(-t * 5) * np.sin(2 * np.pi * 15 * t) + .35 * t / d); ph = 2 * np.pi * np.cumsum(fr) / SR
    return fade((np.sin(ph) + .3 * np.sin(2 * ph) + .12 * np.sin(3 * ph)) * np.exp(-t * 7), .003, .03)
pop = lambda f=500: sweep(f, f * 2.4, .06, 12)
def whoosh(d, lo=400, hi=2600): return fade(band(noise(d), lo, hi) * np.sin(np.pi * np.linspace(0, 1, int(SR * d))) ** 2, .01, .02) * .5
squeak = lambda f=1500: sweep(f, f * 1.35, .07, 10)
def plop(f=420): return sweep(f, f * .45, .13, 14)
def splash(d): return fade(band(noise(d), 700, 5000) * np.exp(-tt(d) * 4 / d), .02, .05) * .4
def giggle(f, d=.13, vow=(800, 1250)):  # soft voiced "ha"
    t = tt(d); fr = f * (1.12 - .25 * t / d); ph = np.cumsum(fr) / SR; src = 2 * (ph % 1) - 1 + .25 * rng.standard_normal(len(t))
    x = band(src, vow[0] * .75, vow[0] * 1.25) + .6 * band(src, vow[1] * .85, vow[1] * 1.15) + .3 * band(src, f * .8, f * 1.4)
    return fade(x * np.sin(np.pi * np.linspace(0, 1, len(t))) ** .7, .008, .03)
def room(x, wet):
    n = int(.45 * SR); out = np.empty_like(x)
    for c in (0, 1):
        ir = band(noise(.45), 300, 6000) * np.exp(-tt(.45) * 14); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(N + n)))
        out[:, c] = x[:, c] + wet * np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir, L), L)[:N]
    return out
def write(path, music, sfx):
    mix = room(music, .14) + room(sfx, .10) * .9
    mix = np.tanh(mix * 1.5) / 1.5; mix *= .84 / np.abs(mix).max()
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
