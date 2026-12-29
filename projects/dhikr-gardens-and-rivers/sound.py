#!/usr/bin/env python3
"""Instrument-free soundtrack: wooden tasbih click + stone step + rising water drop per count,
over wind -> rain -> river -> birdsong. Usage: sound.py out.wav"""
import sys, wave
import numpy as np
SR, COUNT, T0, STEP, HOP = 48000, 33, 1.5, 1.35, 0.80   # keep in sync with index.html
LAST = T0 + (COUNT - 1) * STEP; DUR = LAST + 7.0
N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(71)
mix = np.zeros((N, 2))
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
c = (t - T0) / STEP + 1                                     # running count
# ambience beds, decorrelated L/R
for ch in (0, 1):
    gust = .65 + .35 * np.sin(2 * np.pi * t * .11 + ch) * np.sin(2 * np.pi * t * .047)
    mix[:, ch] += band(90, 420, slope=-.4) * gust * .050 * (1 - .75 * ss(12, 20, c))
    r = ss(5, 8, c) * (1 - ss(14.5, 18.5, c))
    mix[:, ch] += (band(900, 7500, slope=-.25) * .046 + band(200, 900) * .016) * r
    w = ss(8, 14, c); lap = .8 + .2 * np.sin(2 * np.pi * t * .37 + ch * 2)
    mix[:, ch] += (band(300, 1500, slope=-.35) * .026 + band(1500, 4200, slope=-.3) * .010) * w * lap
# distant thunder under counts 7 and 10
for n, d in ((7, .55), (10, .7)):
    m = int(3.2 * SR); u = np.arange(m) / SR; put(band(28, 130, m, -.6) * np.exp(-u * 1.3) * ss(0, .12, u), beat(n) + d, .13)
# river bubbles + birds
for at in np.sort(rng.uniform(beat(11), DUR - .4, 150)):
    m = int(.07 * SR); u = np.arange(m) / SR; f = rng.uniform(420, 1100)
    put(np.sin(2 * np.pi * (f * u + f * 3.2 * u * u)) * np.exp(-u * 60), at, .022, rng.uniform(-.8, .8))
for at in np.sort(rng.uniform(beat(18), DUR - 1.2, 26)):
    pan, base = rng.uniform(-.9, .9), rng.uniform(2600, 4200)
    for j in range(rng.integers(2, 6)):
        m = int(rng.uniform(.05, .10) * SR); u = np.arange(m) / m; f = base * (1 + rng.uniform(-.1, .12)) * (1 + .16 * np.sin(np.pi * u * rng.choice([1, 2])))
        put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u) ** 1.5, at + j * .125, .020, pan)
# one gesture per count
for n in range(1, COUNT + 1):
    at = beat(n)
    m = int(.30 * SR); u = np.arange(m) / SR
    step = np.sin(2 * np.pi * (78 * u + 9 * (1 - np.exp(-u * 30)) / 3)) * np.exp(-u * 17)
    put(step * ss(0, .004, u), at, .34)
    m = int(.16 * SR); u = np.arange(m) / SR; det = rng.uniform(.97, 1.03)     # two beads touching
    for d, g in ((0, 1), (.034, .5)):
        k = sum(a * np.sin(2 * np.pi * f * det * u) * np.exp(-u * q) for f, a, q in ((1180, 1, 75), (2240, .55, 110), (3650, .3, 170)))
        put(k + band(1500, 6000, m) * np.exp(-u * 480) * .35, at + d, .17 * g, .12)
    m = int(.42 * SR); u = np.arange(m) / SR; f0 = 380 + 11 * n                   # water drop climbs with the count
    drop = np.sin(2 * np.pi * (f0 * u + f0 * .42 * np.minimum(u, .06) / .06 * u)) * np.exp(-u * 15) * ss(0, .003, u)
    put(drop, at + .05, .085 + .07 * (n in (11, 22, 33)), -.15); put(drop, at + .22, .03, .5)
    if n < COUNT:                                                                 # air under the leap
        m = int(HOP * SR); u = np.arange(m) / m; put(band(350, 1600, m, -.2) * np.sin(np.pi * u) ** 2.4, at + STEP - HOP, .020)
mix *= (ss(0, .4, t) * (1 - ss(DUR - 1.1, DUR, t)))[:, None]
mix = np.tanh(mix * 1.6) ; mix *= .84 / np.abs(mix).max()
with wave.open(sys.argv[1], "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
