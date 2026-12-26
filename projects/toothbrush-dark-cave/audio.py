#!/usr/bin/env python3
"""Original 125 BPM C-major cartoon score plus foley for the toothbrush short, numpy only."""
import json, os, sys, wave
import numpy as np
SHORT = "--short" in sys.argv
CUT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cut-short.json"))) if SHORT else None
SR, DUR = 48000, float(CUT["duration"]) if SHORT else 40.0
N = int(SR * DUR); BEAT = DUR / 48 if SHORT else 60 / 125
rng = np.random.default_rng(7)
music = np.zeros((N, 2)); sfx = np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
tt = lambda d: np.arange(int(SR * d)) / SR
def add(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    if SHORT and i + len(x) > N:  # wrap tails so the loop has no gap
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
C, G, A, F = [60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65]
Dm, E = [57, 62, 65], [59, 64, 68]
PROG = [C, C, F, G, C, A, F, G, F, C, Dm, G, C, A, F, G, F, G, C, G]
ROOT = {id(C): 36, id(G): 43, id(A): 45, id(F): 41, id(Dm): 38, id(E): 40}
# melody: (beat in bar, midi); the first two bars are the recurring motif
MOT = [[(0, 79), (.5, 76), (1, 79), (1.5, 84), (2.5, 83), (3, 81), (3.5, 79)], [(0, 76), (1, 79), (1.5, 76), (2, 72), (3, 74), (3.5, 76)]]
MEL = MOT + [[(0, 77), (.5, 81), (1, 84), (2, 81), (2.5, 77), (3, 81)], [(0, 79), (.5, 74), (1, 79), (2, 83), (3, 79)]] + MOT + \
    [[(0, 77), (1, 81), (1.5, 77), (2, 84), (3, 81), (3.5, 77)], [(0, 74), (.5, 79), (1, 83), (1.5, 86), (2.5, 83), (3, 79)]] + \
    [[(0, 84), (.5, 81), (1, 77), (2, 81), (2.5, 84), (3, 86)], [(0, 88), (1, 84), (1.5, 79), (2, 84), (3, 79)], [(0, 81), (.5, 77), (1, 74), (2, 77), (2.5, 81), (3, 86)], [(0, 83), (.5, 86), (1, 83), (2, 79), (3, 83)]] + \
    MOT + [[(0, 77), (.5, 81), (1, 84), (2, 81), (3, 77)], [(0, 79), (1, 83), (1.5, 86), (2, 83), (3, 79)], [(0, 81), (.5, 84), (1, 81), (2, 77), (3, 84)], [(0, 83), (.5, 79), (1, 83), (2, 86), (3, 83)], MOT[0], [(0, 79), (.5, 81), (1, 83), (1.5, 86), (2, 83), (2.5, 86), (3, 91)]]
assert len(MEL) == len(PROG) == 20
if SHORT:
    keep = [0, 1, 2, 3, 6, 7, 8, 11, 12, 13, 16, 19]
    PROG, MEL = [PROG[k] for k in keep], [MEL[k] for k in keep]
for b, ch in enumerate(PROG):
    B = lambda x: (b * 4 + (int(x) + (.56 if x % 1 else 0))) * BEAT  # light swing
    for x, m in MEL[b]:
        add(music, xylo(m), B(x), .17, .15)
        if b % 4 < 2 or b >= 16: add(music, glock(m + 12), B(x), .055, .35)
    for k in range(8): add(music, marimba(ch[[0, 2, 1, 2][k % 4]] + (12 if k in (3, 7) else 0)), B(k / 2), .11, -.35)
    for x, up in ((0, 0), (1, 0), (1.5, 1), (2.5, 1), (3, 0), (3.5, 1)):
        ns = [n + 12 for n in ch] + [ch[0] + 24]
        for j, n in enumerate(ns[::-1] if up else ns): add(music, pluck(n, .35, .985, 4500), B(x) + j * .011, .045, -.2)
    for x in (1, 3):
        for n in ch: add(music, piano(n), B(x), .05, .1)
    for x in (.5, 1.5, 2.5): add(music, pluck(ch[int(x) % 3], .28, .96, 2500), B(x), .11, .45)
    r = ROOT[id(ch)]
    for x, n in ((0, r), (1, r + 7 if r < 43 else r - 5), (2, r), (3, r + 7 if r < 43 else r - 5), (3.5, r + 12 if r < 40 else r)): add(music, bass(n), B(x), .24)
    for x in (0, 2): add(music, KICK, B(x), .36)
    for x in (1, 3): add(music, SNARE, B(x), .05); add(music, clap(), B(x), .045, -.25)
    for k in range(8): add(music, SHAKE, B(k / 2), .05 if k % 2 else .025, .5)
    for x in (.5, 2.5): add(music, TAMB, B(x), .03, -.5)
    if b % 4 == 3:
        for j, m in enumerate((84, 88, 91, 96)): add(music, glock(m), B(3) + j * .07, .045, -.4 + j * .25)
# button ending: beats 80, 81, 82 (the last one is the high-five)
for beat, g in () if SHORT else ((80, 1), (81, .8), (82, 1.15)):
    ch = G if beat == 81 else C
    for n in ch: add(music, piano(n, .9), beat * BEAT, .08 * g); add(music, pluck(n + 12, .6, .99, 4500), beat * BEAT, .08 * g, -.2); add(music, marimba(n), beat * BEAT, .1 * g, -.3)
    add(music, bass(ROOT[id(ch)], .5), beat * BEAT, .28 * g); add(music, KICK, beat * BEAT, .36 * g); add(music, clap(), beat * BEAT, .06 * g)
    m = {80: 84, 81: 83, 82: 84}[beat]; add(music, xylo(m), beat * BEAT, .2 * g, .15); add(music, glock(m + 12), beat * BEAT, .09 * g, .3)

# ---- sound effects, timed to film.js ----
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
def S(x, t, g, p=0):
    if SHORT:
        o = 0
        for i, (a, b, d) in enumerate(CUT["segments"]):
            if a <= t < b:
                n = int(len(x) * d / (b - a))
                if len(x) > .5 * SR and n < len(x): x = fade(x[:n], .005, .06)
                t = o + (t - a) * d / (b - a); break
            o += d
        else: return
    add(sfx, x, t, g, p)
S(sweep(500, 1100, .14, 5), .12, .16, -.2)
for i in range(20): S(xylo(76 + (i % 2) * 3)[:2400] * np.linspace(1, 0, 2400), .3 + i * .085, .045, -.2)
for i in range(7): S(squeak(1300 + 150 * (i % 2)), 2.32 + i * .185, .08, -.3 - i * .04)
S(pop(600), 3.98, .14, -.5); S(whoosh(.3, 300, 1500), 5.02, .2, -.5)
for i in range(6): S(plop(260), 5.65 + i * .18, .13, -.4 + i * .05)
S(boing(240), 6.65, .13); S(whoosh(.3), 7.1, .22); S(sweep(1200, 380, .28, 2), 7.33, .07); S(boing(200, .5), 7.6, .2); S(boing(270, .3), 7.95, .1)
S(pop(380), 9.0, .15, -.2); S(sweep(230, 520, .75, .5, .5), 9.15, .06, -.1)
for i in range(7): S(sweep(300 + i * 45, 390 + i * 50, .2, 3, .5), 10.1 + i * .26, .05, .1)
S(sweep(900, 180, .1, 6), 12.02, .22); S(whoosh(.3), 12.05, .2)
for i, (h, x) in enumerate([(12.6, 540), (13.2, 690), (13.75, 690), (14.35, 690), (14.9, 400), (15.25, 300), (15.62, 540), (15.98, 780), (16.34, 690), (16.7, 310), (17.02, 540), (17.34, 770), (17.66, 400), (18.1, 540)]):
    S(boing(210 * 2 ** ([0, 4, 7, 12, 4, 7, 0, 9, 7, 4, 12, 7, 4, 0][i] / 12), .32), h, .16, (x - 540) / 400)
for i in range(9): S(giggle(300 + 25 * (i % 3), .09, (450, 1000)), 15.6 + i * .27, .10)
for i in range(4): S(glock(91 + i * 2), 18.2 + i * .2, .03, (-1) ** i * .5)
t = tt(2.6); S(fade(np.sin(2 * np.pi * (55 + 8 * t) * t) * (.6 + .4 * np.sin(2 * np.pi * 11 * t)) * np.linspace(.1, 1, len(t)), .05, .08), 19.4, .16)
S(sweep(260, 640, 2.0, 0, .3), 20.05, .045)
S(whoosh(1.0, 300, 2400), 22.05, .5)
for i in range(15): S(giggle(330 + 60 * np.sin(i * 1.3) - i * 5, .14), 22.12 + i * .178, .30 * (1 - i * .03))
S(sweep(500, 1300, .55, .5), 22.15, .05); S(sweep(1300, 420, .55, .5), 22.75, .05, .4)
S(plop(300), 23.35, .3, .5); S(boing(150, .45), 23.36, .18, .5); S(pop(420), 23.42, .3, .5)
S(splash(1.8), 23.45, .32, .4)
for i in range(16): S(pop(600 + 70 * (i * 5 % 11)), 23.7 + i * .16, .05, .5 - i * .05)
S(plop(520), 25.95, .2); S(squeak(1000), 26.0, .06)
for i, m in enumerate((79, 84, 88)): S(glock(m), 26.8 + i * .09, .06, .3)
S(whoosh(1.9, 350, 1900), 28.1, .35, .2); S(splash(1.0), 30.4, .3)
for i in range(3): S(whoosh(.3), 30.95 + i * .22, .08, -.2 + i * .1); S(plop(380 + 70 * i), 31.55 + i * .22, .25, -.4 + i * .2)
for i in range(24):
    x = 32.0 + i * .1208
    if not 33.4 < x < 33.65: S(fade(band(noise(.09), 2200, 6500) * np.sin(np.pi * np.linspace(0, 1, int(.09 * SR))), .01, .02), x, .07, .3 * np.sin(i))
S(whoosh(.5), 35.0, .22, .1); S(boing(230, .35), 35.56, .15, .3)
S(plop(330), 35.85, .12, -.2)
for i in range(6): S(plop(200 + 60 * (i % 2)), 36.17 + i * .11, .17, (-1) ** i * .4)
S(splash(.32), 36.92, .28, -.2)
for i, m in enumerate((84, 86, 88, 91, 93, 96)): S(glock(m), 37.42 + i * .1, .085, -.4 + .16 * i)
S(glock(88), 38.2, .06, .5); S(glock(91), 38.62, .06, .5)
S(clap(), 39.36, .16, .4); S(pop(520), 39.36, .2, .4); S(plop(480), 39.52, .14, .3)
for i in range(4): S(giggle(420 + 40 * (i % 2), .1), 39.56 + i * .11, .12, .3 if i % 2 else -.1)

if SHORT:
    for i in range(5): S(giggle(620 + 70 * (i % 3), .08, (900, 2100)), .05 + i * .13, .13, .3 * (-1) ** i)
    for k, x in enumerate((32.15, 33.15, 33.8, 34.2, 34.62)): S(pop(520 + 90 * k), x, .2, -.4 + .2 * k); S(sweep(700, 1500, .25, 3), x + .06, .05)
    S(pop(480), 40.08, .26, -.5)
    for i in range(3): S(giggle(640 + 60 * i, .08, (900, 2100)), 40.18 + i * .12, .15, -.5)
    S(sweep(420, 1250, .16, 4), 40.45, .16, .3)
    for i in range(6): S(xylo(76 + (i % 2) * 3)[:2400] * np.linspace(1, 0, 2400), 40.75 + i * .085, .045, .2)
# small room on everything
def room(x, wet):
    n = int(.45 * SR); out = np.empty_like(x)
    for c in (0, 1):
        ir = band(noise(.45), 300, 6000) * np.exp(-tt(.45) * 14); ir /= np.sqrt((ir ** 2).sum()); L = 1 << int(np.ceil(np.log2(N + n)))
        out[:, c] = x[:, c] + wet * np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir, L), L)[:N]
    return out
mix = room(music, .14) + room(sfx, .10) * 0.9
mix = np.tanh(mix * 1.5) / 1.5
if not SHORT: mix[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
mix *= .84 / np.abs(mix).max()
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()))
print("music rms %.1f dB, sfx rms %.1f dB" % (rms(music), rms(sfx)))
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
