#!/usr/bin/env python3
"""Instrument-free soundtrack: tasbih click + soft landing per count, over whale calls and bubbles ->
sea and gulls -> waterfalls and songbirds -> high wind -> still night. Usage: sound.py out.wav"""
import sys, wave
import numpy as np
SR, COUNT, T0, STEP, HOP, DUR = 48000, 33, 0.95, 1.2, 0.74, 45.4   # keep in sync with index.html
FIRST = [0, 8, 15, 21, 27]                                         # first count of each world
N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(1744); mix = np.zeros((N, 2))
def ss(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def band(lo, hi, n=N, slope=0.0):
    f = np.fft.rfftfreq(n, 1 / SR); s = np.fft.rfft(rng.standard_normal(n))
    s *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)) * np.maximum(f, 20) ** slope
    x = np.fft.irfft(s, n); return x / (np.std(x) + 1e-9)
def put(x, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i < 0 or i >= N: return
    x = x[: N - i]; mix[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); mix[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)
beat = lambda n: T0 + (n - 1) * STEP
cut = [0.0] + [beat(k) - HOP / 2 for k in FIRST[1:]] + [DUR + 9]   # veil moments
def gate(w, f=.35): return (ss(cut[w] - f, cut[w] + f, t) if w else 1.0) * (1 - ss(cut[w + 1] - f, cut[w + 1] + f, t))
for ch in (0, 1):
    sw = .7 + .3 * np.sin(2 * np.pi * t * .23 + ch)
    mix[:, ch] += band(60, 330, slope=-.3) * .060 * gate(0)
    mix[:, ch] += (band(250, 1800, slope=-.35) * .040 + band(1800, 6000, slope=-.3) * .013) * sw * gate(1)
    mix[:, ch] += (band(500, 5200, slope=-.3) * .034) * gate(2)
    mix[:, ch] += band(140, 900, slope=-.4) * (.6 + .4 * np.sin(2 * np.pi * t * .17 + ch * 2)) * .052 * gate(3)
    mix[:, ch] += (band(80, 380, slope=-.4) * .026 + band(5200, 9500) * .0035 * (.5 + .5 * np.sin(2 * np.pi * t * .4 + ch * 2))) * gate(4)
def whale(at, g, pan, base=170):
    m = int(2.3 * SR); u = np.arange(m) / m
    f = base * (1 + .55 * np.sin(np.pi * u) ** 2 + .5 * ss(.6, 1, u)) * (1 + .012 * np.sin(2 * np.pi * 5 * u * 2.3)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + .42 * np.sin(2 * ph) + .16 * np.sin(3 * ph)) * np.sin(np.pi * u) ** 1.1
    for d, a in ((0, 1), (.31, .38), (.67, .2)): put(x, at + d, g * a, pan * (1 - 2 * (d > .5)))
whale(.02, .30, .3); whale(4.6, .16, -.6, 210); whale(beat(33) + 1.0, .24, .1, 150)
for at in rng.uniform(0, cut[1], 90):                              # bubbles
    m = int(.06 * SR); u = np.arange(m) / SR; f = rng.uniform(380, 1200); put(np.sin(2 * np.pi * (f * u + f * 4 * u * u)) * np.exp(-u * 65), at, .034, rng.uniform(-.8, .8))
for at in rng.uniform(cut[1] + .4, cut[2] - .8, 7):                # gulls
    for j in range(3):
        m = int(.24 * SR); u = np.arange(m) / m; ph = 2 * np.pi * np.cumsum(1250 * (1 + .35 * np.sin(np.pi * u ** .7))) / SR; put((np.sin(ph) + .5 * np.sin(2 * ph)) * np.sin(np.pi * u), at + j * .29, .012, .5)
for at in rng.uniform(cut[2], cut[3] - .4, 20):                    # songbirds
    pan, base = rng.uniform(-.9, .9), rng.uniform(2600, 4300)
    for j in range(rng.integers(2, 6)):
        m = int(rng.uniform(.05, .1) * SR); u = np.arange(m) / m; f = base * (1 + rng.uniform(-.1, .12)) * (1 + .16 * np.sin(np.pi * u * 2)); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.5, at + j * .12, .024, pan)
for k in range(1, 5):                                              # rush through each veil
    m = int(1.1 * SR); u = np.arange(m) / m; put(band(300, 4200, m, -.25) * np.sin(np.pi * u) ** 2, cut[k] - .55, .13)
for n in range(1, COUNT + 1):
    at = beat(n); w = sum(n >= k for k in FIRST[1:])
    m = int(.3 * SR); u = np.arange(m) / SR; f = [70, 84, 76, 62, 96][w]
    put(np.sin(2 * np.pi * (f * u + 3 * (1 - np.exp(-u * 30)))) * np.exp(-u * 16) * ss(0, .004, u), at, .34)
    if w == 1: m2 = int(.3 * SR); v = np.arange(m2) / SR; put(band(900, 6500, m2) * np.exp(-v * 16) * ss(0, .01, v), at, .050)
    m = int(.16 * SR); u = np.arange(m) / SR; det = rng.uniform(.97, 1.03)
    for d, g in ((0, 1), (.034, .5)):
        k = sum(a * np.sin(2 * np.pi * q * det * u) * np.exp(-u * e) for q, a, e in ((1180, 1, 75), (2240, .55, 110), (3650, .3, 170))); put(k + band(1500, 6000, m) * np.exp(-u * 480) * .35, at + d, .19 * g, .12)
    m = int(.42 * SR); u = np.arange(m) / SR; f0 = 380 + 11 * n
    drop = np.sin(2 * np.pi * (f0 * u + f0 * .42 * np.minimum(u, .06) / .06 * u)) * np.exp(-u * 15) * ss(0, .003, u); put(drop, at + .05, .085 + .06 * (n in FIRST or n == 33), -.15); put(drop, at + .22, .03, .5)
    if n < COUNT: m = int(HOP * SR); u = np.arange(m) / m; put(band(350, 1600, m, -.2) * np.sin(np.pi * u) ** 2.4, at + STEP - HOP, .020)
mix *= (ss(0, .06, t) * (1 - ss(DUR - 1.0, DUR, t)))[:, None]
mix = np.tanh(mix * 1.6); mix *= .84 / np.abs(mix).max()
with wave.open(sys.argv[1], "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
