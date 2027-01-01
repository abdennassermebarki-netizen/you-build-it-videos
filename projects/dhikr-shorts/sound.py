#!/usr/bin/env python3
"""Soundtrack for the dhikr shorts: quiet hummed voices, a soft frame drum and a falling light on every count. The voice
leads the first three counts, leaves the middle ones to the viewer, and returns for the last. No instruments, no noise beds.
Usage: sound.py <short> out.wav"""
import os, sys, wave
import numpy as np
from scipy.signal import fftconvolve, resample_poly
CFG = {"palm": dict(COUNT=10, T0=1.3, STEP=3.0, DUR=36.5, FALL=.8, LEAD=(1, 2, 3, 10), ROOT=69.30, SEED=3464),
       "jar": dict(COUNT=100, T0=2.5, STEP=1.0, DUR=114.4, FALL=0, LEAD=(*range(1, 11), 33, 34, 35, 66, 67, 68, *range(91, 101)), ROOT=73.42, SEED=2698),
       "rain": dict(COUNT=33, T0=2.7, STEP=1.9, DUR=75, FALL=.7, LEAD=(1, 2, 3, 4, 5, 12, 20, 30, 31, 32, 33), ROOT=69.30, SEED=7110)}[sys.argv[1]]   # keep in sync with the page
SR, LO = 48000, 24000; COUNT, T0, STEP, DUR, FALL = (CFG[k] for k in ("COUNT", "T0", "STEP", "DUR", "FALL"))
N = int(DUR * SR); M = int(DUR * LO); tl = np.arange(M) / LO; t = np.arange(N) / SR; rng = np.random.default_rng(CFG["SEED"])
def ss(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
beat = lambda n: T0 + (n - 1) * STEP
D2 = CFG["ROOT"]
hz = lambda semi: D2 * 2 ** (semi / 12)
# one long arch: two notes per count, rising to the sixth count and coming home on the last (major pentatonic)
LINE = [(0, .5), (4, .5), (7, .5), (4, .5), (2, .5), (7, .5), (9, .5), (7, .5), (4, .5), (9, .5), (12, .5), (9, .5), (7, .5), (12, .5), (14, .5), (12, .5), (9, .5), (7, .5), (12, 2.5)]
BASS = [(0, 2), (-3, 2), (5, 2), (-5, 2), (5, 1), (0, 3)]
if sys.argv[1] == "jar":                                                                                  # four-count phrases, lifted after each 33
    P1 = [(0, 2), (7, 2), (5, 1), (3, 1), (5, 2), (3, 2), (8, 2), (7, 4)]; P2 = [(7, 2), (10, 2), (12, 1), (10, 1), (8, 2), (7, 2), (5, 2), (7, 4)]
    LINE = P1 + P2 + [(7, 1)] + [(s + 3, l) for s, l in P1 + P2] + [(10, 1)] + [(s + 5, l) for s, l in P1 + P2] + [(12, 2), (17, 5)]
    BASS = [(0, 8), (3, 8), (-2, 8), (0, 9), (3, 8), (5, 8), (-2, 8), (3, 9), (5, 8), (8, 8), (3, 8), (5, 12)]
if sys.argv[1] == "rain":                                                                                 # a low, longing phrase that opens into the major when the sky clears
    LINE = [(0, 1), (3, 1), (5, 1), (3, 1), (7, 2), (5, 1), (3, 1), (0, 1), (3, 1), (5, 1), (7, 1), (10, 2), (7, 2), (8, 1), (7, 1), (5, 1), (3, 1), (5, 2), (7, 2), (10, 1), (12, 1), (14, 1), (12, 1), (16, 1), (14, 1), (12, 1), (16, 1), (19, 4)]
    BASS = [(0, 4), (3, 4), (-2, 4), (3, 4), (-4, 4), (3, 4), (0, 2), (5, 2), (7, 2), (0, 7)]
def contour(line, octave, glide, seed):
    """Glided pitch in semitones plus a gentle breath-like swell on every note."""
    r = np.random.default_rng(seed); st = np.full(M, float(line[0][0])); am = np.zeros(M); b = 1.0; prev = line[0][0]
    for s, l in line:
        a, e = beat(b) + r.uniform(-.02, .05), beat(b + l); k = ss(a - glide, a + glide, tl); st = st * (1 - k) + s * k
        am = np.maximum(am, ss(a - .10, a + .22, tl) * (1 - ss(e - .16, e + .20, tl)) * (1 - .22 * ss(a + .3, e, tl))); b += l; prev = s
    return st + octave * 12, am
FORM = {"mm": ((280, 70, 1.0), (900, 160, .10), (2200, 260, .05), (3300, 400, .03)), "oo": ((340, 80, 1.0), (820, 130, .34), (2300, 260, .09), (3400, 420, .07), (5200, 700, .03)), "aa": ((680, 110, 1.0), (1150, 140, .62), (2650, 240, .22), (3600, 420, .16), (5600, 800, .07))}
def env(f, v): return sum(g / (1 + ((f - c) / w) ** 2) for c, w, g in FORM[v]) + .012
def choir(line, octave, voices, vowel, seed, spread, glide=.10):
    out = np.zeros((M, 2)); r = np.random.default_rng(seed)
    for v in range(voices):
        st, am = contour(line, octave, glide, seed * 31 + v); vib = np.sin(2 * np.pi * (r.uniform(4.6, 5.5) * tl + r.random())) * r.uniform(.10, .18)
        drift = .05 * np.sin(2 * np.pi * r.uniform(.12, .3) * tl + r.uniform(0, 6)) + r.uniform(-.07, .07); f0 = hz(st + vib * ss(0, .5, am) + drift); ph = 2 * np.pi * np.cumsum(f0) / LO; x = np.zeros(M); top = int(7000 / f0.max())
        mixv = [(k, w) for k, w in vowel(tl)]
        for h in range(1, top + 1):
            fh = f0 * h; a = sum(w * env(fh, k) for k, w in mixv) * h ** -.75; x += a * np.sin(h * ph + r.uniform(0, 6))
        p = r.uniform(-spread, spread); x *= am * r.uniform(.85, 1.1); out[:, 0] += x * np.sqrt((1 - p) / 2); out[:, 1] += x * np.sqrt((1 + p) / 2)
    return out / np.sqrt(np.mean(out[am > .5] ** 2))
hum = lambda t: (("mm", np.ones_like(t)),); B = lambda f: beat(1 + f * (COUNT - 1)); open_ = lambda t: (("mm", 1 - .7 * ss(B(.33), B(.78), t)), ("oo", .45 * ss(B(.33), B(.55), t)), ("aa", .30 * ss(B(.66), B(.88), t)))
low = choir(LINE, 1, 6, open_, 5, .55, .14); high = choir(LINE, 2, 5, open_, 9, .85, .14); bass = choir(BASS, 1, 3, hum, 13, .25, .2); fifth = choir([(s + 7, l) for s, l in BASS], 1, 3, hum, 17, .6, .2)
voice = low * .26 + high * (.04 + .16 * ss(B(.33), B(.78), tl))[:, None] + bass * .24 + fifth * .13
mix = np.stack([resample_poly(voice[:, c], 2, 1)[:N] for c in (0, 1)], 1) * .30; dry = np.zeros((N, 2)); sw = int(T0 * SR) + 2400; u = np.arange(sw) / SR; k = u / u[-1]
for f, g in ((hz(12), 1), (hz(19), .6), (hz(24), .4)):
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5 * u))) / SR; x = sum(env(f * h, "oo") * h ** -.8 * np.sin(h * ph) for h in range(1, 12)); mix[:sw] += (x * k ** 1.4 * (1 - ss(.94, 1, k)) * .06 * g)[:, None]
def put(x, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if 0 <= i < N: x = x[: N - i]; dry[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); dry[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)
def doum(f=82, s=1.0):                                                                                    # frame drum: circular-membrane modes
    u = np.arange(int(.75 * SR)) / SR; b = 1 + .22 * np.exp(-u * 38); return sum(a * np.sin(2 * np.pi * np.cumsum(f * r * b) / SR) * np.exp(-u * d) for r, a, d in ((1, 1, 7.5), (1.593, .42, 13), (2.135, .25, 19), (2.295, .16, 22), (2.917, .16, 30), (5.4, .20, 34), (7.3, .12, 42))) * ss(0, .003, u) * s
def tak(f=310):
    u = np.arange(int(.20 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * r * u + r) * np.exp(-u * d) for r, a, d in ((1, 1, 34), (1.59, .7, 42), (2.14, .5, 52), (2.92, .35, 66), (4.06, .22, 85), (5.6, .12, 110))) * ss(0, .0015, u)
def bead(det):
    u = np.arange(int(.14 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * det * u) * np.exp(-u * q) for f, a, q in ((1180, 1, 80), (2240, .5, 115), (3650, .22, 175))) * ss(0, .0008, u)
def spark(f0):                                                                                           # glassy droplet of light
    u = np.arange(int(.35 * SR)) / SR; return (np.sin(2 * np.pi * f0 * u) + .4 * np.sin(2 * np.pi * f0 * 2.01 * u) * np.exp(-u * 12)) * np.exp(-u * 15) * ss(0, .002, u)
def drop(f0, d=9):
    u = np.arange(int(.7 * SR)) / SR; return np.sin(2 * np.pi * f0 * u) * np.exp(-u * d) * ss(0, .004, u)
if sys.argv[1] == "palm":
    PENTA = [36, 38, 40, 43, 45, 48, 50, 52, 55, 57, 60]
    for n in range(1, COUNT + 1):
        a = beat(n); up = n / COUNT
        for j in range(7): put(spark(hz(60 - j * 2 - (j % 2) + 3)), a - FALL + j * FALL / 7.5, .016 + .006 * j, -.6 + j * .1)        # the light comes down
        put(doum(74), a, .62); put(bead(1.0), a, .20, .15); put(doum(92), a + STEP * .5, .13 + .10 * up)
        for j in range(8): put(drop(hz(PENTA[min(j + n // 4, 10)]), 6.5), a + .10 + j * .105, .040 * (1 - j * .07), -.7 + j * .2)      # the palm goes up
        if n == COUNT:
            for j in range(14): put(drop(hz(PENTA[j % 11] + 12 * (j > 10)), 4), a + 1.2 + j * .16, .030, np.sin(j * 1.7) * .8)
    for b0, base in ((beat(8) + .9, 3000), (beat(8) + 1.7, 3400), (beat(10) + 3.6, 3100)):                                            # morning birds
        for j in range(4): m = int(.075 * SR); w = np.arange(m) / m; put(np.sin(2 * np.pi * np.cumsum(base * (1 + .16 * np.sin(np.pi * w * 2)) * (1 + .03 * j)) / SR) * np.sin(np.pi * w) ** 1.6, b0 + j * .115, .016, .5)
if sys.argv[1] == "jar":
    def tick(f0): u = np.arange(int(.12 * SR)) / SR; return (np.sin(2 * np.pi * f0 * u) + .5 * np.sin(2 * np.pi * f0 * 2.76 * u) * np.exp(-u * 60)) * np.exp(-u * 46) * ss(0, .0008, u)
    scale = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22]
    for j, s in enumerate((29, 36, 41, 45, 48)): put(drop(hz(s), 1.3), .06 + j * .03, .11, (j - 2) * .3)   # opening: the full jar shines
    for j in range(14): put(drop(hz(41 + scale[j % 10] + 12 * (j // 10)), 3.4), .15 + j * .075, .035, np.sin(j * 1.3) * .85)
    for n in range(1, COUNT + 1):
        a = beat(n); up = n / COUNT; sh = 0 if n <= 33 else 3 if n <= 66 else 5
        put(bead(rng.uniform(.97, 1.03)), a - .02, .42, .05); put(bead(1.06), a + .035, .20, -.1); put(doum(78 if n % 4 == 1 else 88), a, .34 if n % 4 == 1 else .17)
        if n > 33: put(tak(350), a + .5, .07, .3)
        if n > 66: put(tak(420), a + .75, .05, -.3)
        for j in range(10):                                                                              # ten pearls: higher and closer together as the jar fills
            put(tick(hz(55 + sh + scale[rng.integers(0, 6 + int(4 * up))])), a + .02 + j * .048 + .70 - .42 * up + rng.uniform(-.006, .006), rng.uniform(.030, .055), rng.uniform(-.6, .6))
        if n == COUNT:                                                                                   # the full jar begins to shine: a rising wave of light
            for j in range(30): put(drop(hz(41 + scale[j % 10] + 12 * (j // 10)) , 3.2), a + .85 + j * .052, .040, np.sin(j * 1.3) * .85)
            for j, s in enumerate((29, 36, 41, 45, 48)): put(drop(hz(s), 1.1), a + 1.7 + j * .03, .11, (j - 2) * .3)
            put(doum(62), a + 1.65, .7)
        if n in (33, 66, 100):
            for j in range(12): put(drop(hz(36 + sh + scale[j % 10] + 12 * (j > 9)), 4.5), a + .05 + j * .10, .050, np.sin(j * 1.7) * .8)
if sys.argv[1] == "rain":                                                                                 # tuned drops instead of a hiss of rain: no noise bed
    def plink(f0): u = np.arange(int(.30 * SR)) / SR; g = f0 * (1 + .10 * (1 - np.exp(-u * 40))); return np.sin(2 * np.pi * np.cumsum(g) / SR) * np.exp(-u * 20) * ss(0, .0015, u)
    minor, major = [0, 3, 5, 7, 10, 12, 15, 17, 19, 22], [0, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    for j in range(16): put(drop(hz(36 + major[j % 10] + 12 * (j > 9)), 3.2), .04 + j * .075, .045, np.sin(j * 1.3) * .8)      # opening: the living valley
    for n in range(1, COUNT + 1):
        a = beat(n); up = n / COUNT; sc = minor if n < 23 else major; wetness = min(1, n / 9) * (1 - .75 * ss(23, 31, n))
        for j in range(4): put(spark(hz(58 - j * 3)), a - FALL + j * .16, .012 + .006 * j, -.3 + j * .2)                          # the drop comes down
        put(doum(74), a, .55); put(bead(1.0), a - .02, .30, .1); put(bead(1.07), a + .04, .14, -.1); put(plink(hz(48 + sc[n % 5])), a, .16); put(doum(90), a + STEP * .5, .10 + .12 * up)
        if n > 11: put(tak(340), a + STEP * .75, .05, .3)
        for j in range(int(2 + 15 * wetness)): put(plink(hz(48 + sc[rng.integers(0, 10)] + 12 * rng.integers(0, 2))), a + rng.uniform(0, STEP), rng.uniform(.012, .034), rng.uniform(-.8, .8))
        if n in (1, 12, 20):                                                                                                     # rain, gardens, rivers
            for j in range(9): put(drop(hz(36 + sc[j]), 4.5), a + .10 + j * .10, .050, -.7 + j * .17)
        if n == COUNT:
            for j in range(26): put(drop(hz(36 + major[j % 10] + 12 * (j // 10)), 3.2), a + .9 + j * .085, .036, np.sin(j * 1.3) * .85)
    for b0, base in ((beat(28) + .9, 3000), (beat(29) + 1.0, 3400), (beat(33) + 3.6, 3100), (beat(33) + 5.8, 3300)):
        for j in range(4): m = int(.075 * SR); w = np.arange(m) / m; put(np.sin(2 * np.pi * np.cumsum(base * (1 + .16 * np.sin(np.pi * w * 2)) * (1 + .03 * j)) / SR) * np.sin(np.pi * w) ** 1.6, b0 + j * .115, .016, .5)
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice", sys.argv[1] + ".wav"), "rb") as f: vo = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
vo = vo / np.sqrt(np.mean(vo[np.abs(vo) > .02] ** 2)); say = np.zeros(N)
for n in CFG["LEAD"]: i = int((beat(n) + .04) * SR); say[i:i + len(vo)] += vo[: N - i]
talk = np.sqrt(np.maximum(fftconvolve(say ** 2, np.ones(9600) / 9600, "same"), 0)); talk = np.clip(talk / talk.max() * 1.6, 0, 1); mix *= (1 - .55 * talk)[:, None]; dry *= (1 - .30 * talk)[:, None] * .62; say *= .22 if sys.argv[1] == "palm" else .20
L = int(2.6 * SR); u = np.arange(L) / SR; wet = np.zeros((N, 2))
for c in (0, 1):
    ir = np.random.default_rng(80 + c).standard_normal(L); F = np.fft.rfft(ir); f = np.fft.rfftfreq(L, 1 / SR); ir = np.fft.irfft(F / (1 + (f / 1500) ** 4) * (f > 160), L) * np.exp(-u * 2.7) * ss(0, .03, u); ir /= np.sqrt((ir ** 2).sum()); wet[:, c] = fftconvolve(mix[:, c] + dry[:, c] * .6 + say * .10, ir)[:N]
out = mix + dry + wet * .30 + say[:, None]
f = np.fft.rfftfreq(N, 1 / SR); tilt = np.interp(np.log(f + 1), np.log(np.array([1, 45, 80, 160, 260, 450, 900, 1800, 3500, 7000, 11000, 16000, 24000]) + 1), [-30, -12, 0, -1, -4, -2, 2, 5, 6.5, 5, 1, -6, -18])
out = np.fft.irfft(np.fft.rfft(out, axis=0) * (10 ** (tilt / 20))[:, None], N, axis=0)                     # brighter master, so it sparkles on phone speakers
out *= (1 - ss(DUR - 1.3, DUR, t))[:, None] * ss(0, .05, t)[:, None]; out = np.tanh(out / np.abs(out).max() * .9); out *= .86 / np.abs(out).max()
with wave.open(sys.argv[2], "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype("<i2").tobytes())
