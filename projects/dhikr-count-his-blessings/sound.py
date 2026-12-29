#!/usr/bin/env python3
"""Clean nasheed-style soundtrack: a real voice says the dhikr on every count (voice/CREDITS.md), over quiet
synthesised humming, soft daf and tasbih beads.
No instruments and no noise beds (no wind, rain or room hiss). Usage: sound.py out.wav"""
import os, sys, wave
import numpy as np
from scipy.signal import fftconvolve, resample_poly
SR, LO, COUNT, T0, STEP, DUR = 48000, 24000, 33, 0.95, 1.2, 48.0      # keep in sync with index.html
N = int(DUR * SR); M = int(DUR * LO); tl = np.arange(M) / LO; rng = np.random.default_rng(1618)
def ss(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
beat = lambda n: T0 + (n - 1) * STEP
D2 = 73.416
hz = lambda semi: D2 * 2 ** (semi / 12)
# (scale step in semitones above D, length in beats); D minor colour opening into F major for the meadow and mosque
LINE = [(0, 2), (3, 1), (5, 1), (7, 2), (5, 1), (3, 1),  (7, 2), (8, 1), (7, 1), (5, 2), (3, 1), (2, 1),
        (3, 2), (7, 1), (8, 1), (10, 2), (8, 1), (7, 1),  (10, 2), (12, 2), (10, 1), (8, 1), (7, 1), (5, 1),  (7, 2), (12, 5)]
BASS = [(0, 8), (0, 4), (-2, 4), (3, 8), (3, 4), (-2, 4), (0, 7)]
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
open_ = lambda t: (("mm", 1 - ss(beat(1) - .1, beat(3), t) * .55 - .45 * ss(beat(17), beat(19), t)), ("oo", .55 * ss(beat(1) - .1, beat(3), t) * (1 - ss(beat(25), beat(27), t))), ("aa", .45 * ss(beat(17), beat(19), t) + .55 * ss(beat(25), beat(27), t)))
hum = lambda t: (("mm", np.ones_like(t)),)
arc = .74 + .10 * ss(beat(9), beat(10), tl) + .08 * ss(beat(17), beat(18), tl) + .14 * ss(beat(25), beat(28), tl)
low = choir(LINE, 1, 6, open_, 5, .55); high = choir(LINE, 2, 5, open_, 9, .85); bass = choir(BASS, 1, 3, hum, 13, .25, .16); fifth = choir([(s + 7, l) for s, l in BASS], 1, 3, hum, 17, .6, .16)
voice = (low * .30 + high * (.05 + .17 * ss(beat(15), beat(19), tl) + .10 * ss(beat(25), beat(27), tl))[:, None] + bass * .20 + fifth * .11) * arc[:, None]
mix = np.stack([resample_poly(voice[:, c], 2, 1)[:N] for c in (0, 1)], 1); dry = np.zeros((N, 2)); t = np.arange(N) / SR
sw = int(T0 * SR) + 2400; u = np.arange(sw) / SR; k = u / u[-1]                                           # a hummed breath rising into the first burst
for f, g in ((hz(12), 1), (hz(19), .6), (hz(24), .4)):
    ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5 * u))) / SR; x = sum(env(f * h, "oo") * h ** -.8 * np.sin(h * ph) for h in range(1, 12)); mix[:sw] += (x * k ** 2 * (1 - ss(.94, 1, k)) * .10 * g)[:, None]
def put(x, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if 0 <= i < N: x = x[: N - i]; dry[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); dry[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)
def doum(f=82, s=1.0):                                                                                    # frame drum: circular-membrane modes
    u = np.arange(int(.75 * SR)) / SR; b = 1 + .22 * np.exp(-u * 38); return sum(a * np.sin(2 * np.pi * np.cumsum(f * r * b) / SR) * np.exp(-u * d) for r, a, d in ((1, 1, 7.5), (1.593, .42, 13), (2.135, .25, 19), (2.295, .16, 22), (2.917, .16, 30), (5.4, .20, 34), (7.3, .12, 42))) * ss(0, .003, u) * s
def tak(f=310):
    u = np.arange(int(.20 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * r * u + r) * np.exp(-u * d) for r, a, d in ((1, 1, 34), (1.59, .7, 42), (2.14, .5, 52), (2.92, .35, 66), (4.06, .22, 85), (5.6, .12, 110))) * ss(0, .0015, u)
def bead(det):
    u = np.arange(int(.14 * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * det * u) * np.exp(-u * q) for f, a, q in ((1180, 1, 80), (2240, .5, 115), (3650, .22, 175))) * ss(0, .0008, u)
def whoosh(k=1.0):                                                                                       # one short pass of air per jump, silent in between
    m = int(.60 * SR); u = np.arange(m) / m; x = np.random.default_rng(int(k * 10)).standard_normal(m); F = np.fft.rfft(x); f = np.fft.rfftfreq(m, 1 / SR); out = np.zeros(m)
    for c, a, b in ((500, 0, .5), (1100, .2, .75), (2300, .4, .95), (4200, .55, 1.0)): y = np.fft.irfft(F * np.exp(-(np.log((f + 1) / c) / .45) ** 2), m); out += y / np.sqrt(np.mean(y ** 2)) * np.sin(np.pi * np.clip((u - a) / (b - a), 0, 1)) ** 2 * (900 / (c + 400))
    return out * ss(0, .3, u) * (1 - ss(.86, 1, u)) * k
def spark(f0):                                                                                           # glassy droplet of light
    u = np.arange(int(.35 * SR)) / SR; return (np.sin(2 * np.pi * f0 * u) + .4 * np.sin(2 * np.pi * f0 * 2.01 * u) * np.exp(-u * 12)) * np.exp(-u * 15) * ss(0, .002, u)
def drop(f0, d=9):
    u = np.arange(int(.7 * SR)) / SR; return np.sin(2 * np.pi * f0 * u) * np.exp(-u * d) * ss(0, .004, u)
air = np.zeros((N, 2)); MEL = []; [MEL.extend([s] * int(l)) for s, l in LINE]
for n in range(1, COUNT + 1):
    at = beat(n); big = n in (1, 9, 17, 25, 33)
    put(doum(76 if big else 84), at, .62 if big else .48); det = rng.uniform(.98, 1.02); put(bead(det), at, .34, .15); put(bead(det * 1.03), at + .036, .15, .2)
    w = 0 if n < 9 else 1 if n < 17 else 2 if n < 25 else 3                                                # the rhythm fills out world by world
    if 1 < n < COUNT:
        gap = n in (8, 16, 24, 32)                                                                       # a held breath before each new world
        for frac, g, lvl in ((.5, .16, 0), (.25, .07, 1), (.75, .10, 1), (.375, .05, 3), (.625, .06, 2), (.875, .06, 3)):
            if w >= lvl and not (gap and frac > .4): put(tak(330 if frac == .5 else 390), at + STEP * frac + rng.uniform(-.006, .006), g, -.3 if frac < .6 else .35)
        if w >= 2 and not gap: put(doum(98), at + STEP * .75, .20)
    if n in (8, 16, 24): i = int((at + STEP - .66) * SR); x = whoosh(1.0) * .05; air[i:i + len(x)] += x[:, None]           # only when a new world opens
    for q in range(7 if big else 4): put(spark(hz(MEL[n - 1] + rng.choice([48, 55, 60, 67]))), at + .05 + q * .055, .055 * (1 - q * .09), rng.uniform(-.8, .8))
    for j, s in enumerate((24, 31) if not big else (24, 31, 36)): put(drop(hz(MEL[n - 1] + s) if s != 31 else hz(MEL[n - 1] + 24) * 1.5), at + .03 + j * .07, .040 if not big else .058, (-.5, .5, 0)[j])   # the blessing appears
for i in range(16): put(drop(hz(rng.choice([39, 43, 46, 48, 51])), 16), beat(17) + .1 + i * .083 + rng.uniform(0, .03), .020, rng.uniform(-.8, .8))   # raindrops, tonal
for at0, base in ((beat(21) + .05, 3100), (beat(21) + .75, 3500), (beat(23) + .5, 2900)):                                                             # one bird, clearly
    for j in range(4): m = int(.075 * SR); u = np.arange(m) / m; put(np.sin(2 * np.pi * np.cumsum(base * (1 + .16 * np.sin(np.pi * u * 2)) * (1 + .03 * j)) / SR) * np.sin(np.pi * u) ** 1.6, at0 + j * .115, .022, .5)
dry *= (1 + .55 * ss(beat(16), beat(17), t) + .75 * ss(beat(24), beat(25), t))[:, None]; since = np.mod(t - T0, STEP); mix *= ((.42 - .05 * ss(beat(16), beat(17), t) - .09 * ss(beat(24), beat(26), t)) * (1 - .42 * np.exp(-since * 6) * ss(0, .01, since) * (t > T0) * (t < beat(COUNT) + STEP)))[:, None]   # voices make room for each count
VO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice"); say = np.zeros(N)                    # the real voice, on every count
def clip(name):
    with wave.open(os.path.join(VO, name + ".wav"), "rb") as f: x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768
    return x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2))
one, two, last = clip("alhamdulillah-1"), clip("alhamdulillah-2"), clip("blessings-cannot-be-counted")
for n in range(1, COUNT + 1):
    x = last if n == COUNT else one if n % 2 else two; i = int((beat(n) - .03) * SR); x = x * (1 if n in (1, 9, 17, 25, 33) else rng.uniform(.88, .97)); say[i:i + len(x)] += x
crowd = np.zeros((N, 2)); cr = np.random.default_rng(99)
for n in range(5, COUNT):
    people = 2 if n < 9 else 3 if n < 17 else 5 if n < 25 else 7
    for v in range(people):
        x = one if n % 2 else two; rate = [.95, 1.05, .98, 1.03, .93, 1.07, 1.01][v] * cr.uniform(.995, 1.005); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
        i = int((beat(n) + -.03 + cr.uniform(.004, .032)) * SR); q = cr.uniform(-.9, .9); g = .42 / np.sqrt(people) * (.55 + .15 * (n >= 9) + .15 * (n >= 17) + .15 * (n >= 25))
        crowd[i:i + len(x), 0] += x[: N - i] * g * np.sqrt((1 - q) / 2); crowd[i:i + len(x), 1] += x[: N - i] * g * np.sqrt((1 + q) / 2)
crowd *= .19
talk = np.sqrt(np.convolve(say ** 2, np.ones(4800) / 4800, "same")); mix *= (.46 * (1 - .5 * np.clip(talk, 0, 1)))[:, None]; dry *= (.56 - .20 * ss(beat(24), beat(26), t))[:, None]; mix *= (1 - .35 * ss(beat(24), beat(26), t) * (1 - ss(beat(COUNT) + 2.5, beat(COUNT) + 4, t)))[:, None]; say *= .20 * (1 + .30 * ss(beat(16), beat(18), t))
L = int(2.6 * SR); u = np.arange(L) / SR; wet = np.zeros((N, 2))                                              # a mosque-like hall
for c in (0, 1):
    ir = np.random.default_rng(80 + c).standard_normal(L); F = np.fft.rfft(ir); f = np.fft.rfftfreq(L, 1 / SR); ir = np.fft.irfft(F / (1 + (f / 1500) ** 4) * (f > 160), L) * np.exp(-u * 2.7) * ss(0, .03, u); ir /= np.sqrt((ir ** 2).sum()); wet[:, c] = fftconvolve(mix[:, c] + dry[:, c] * .55 + say * .55 + crowd[:, c] * .7, ir)[:N]
out = mix + dry + wet * .36 + say[:, None] + crowd + air; 
f = np.fft.rfftfreq(N, 1 / SR); tilt = np.interp(np.log(f + 1), np.log(np.array([1, 45, 80, 160, 260, 450, 900, 1800, 3500, 7000, 11000, 16000, 24000]) + 1), [-30, -12, 0, -1, -4, -2, 2, 5, 6.5, 5, 1, -6, -18])
out = np.fft.irfft(np.fft.rfft(out, axis=0) * (10 ** (tilt / 20))[:, None], N, axis=0)                     # brighter master, so it sparkles on phone speakers
out *= (1 - ss(DUR - 1.3, DUR, t))[:, None] * ss(0, .05, t)[:, None]; out = np.tanh(out / np.abs(out).max() * .9); out *= .86 / np.abs(out).max()
with wave.open(sys.argv[1], "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype("<i2").tobytes())
