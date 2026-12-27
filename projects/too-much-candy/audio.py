#!/usr/bin/env python3
"""Original 125 BPM loop (10 bars, 19.2s) plus foley timed to film.js. Usage: python3 audio.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bristo-momo"))
import numpy as np
from kit import *
BEAT = 60 / 125
music, sfx = init(40 * BEAT)
F, Bb, C, Dm, Gm = [60, 65, 69], [58, 62, 65], [60, 64, 67], [57, 62, 65], [58, 62, 67]
ROOT = {id(F): 41, id(Bb): 46, id(C): 36, id(Dm): 38, id(Gm): 43}
PROG = [F, Bb, F, Dm, Gm, F, Bb, F, Bb, C]
MEL = [
    [(0, 77), (.5, 81), (1, 84), (1.5, 81), (2, 77), (2.5, 81), (3, 84), (3.5, 86)],   # yum yum yum
    [(0, 82), (.5, 86), (1, 89), (1.5, 86), (2, 82), (2.5, 86), (3, 89), (3.5, 91)],
    [(0, 89), (.5, 93), (1, 89), (1.5, 93), (2, 89), (2.5, 93)],                       # rush
    [(0, 62), (1, 61), (2, 60), (3, 57)],                                              # ache (low, slow)
    [(0, 74), (1, 77), (2, 79), (3, 82)],                                              # kick, tray
    [(0, 81), (1, 77), (2, 84), (3, 81)],                                              # good food
    [(0, 82), (1, 86), (2, 84), (3, 82)],
    [(0, 84), (.5, 84), (1, 81), (2, 84), (2.5, 86), (3, 89)],                         # dance
    [(0, 86), (.5, 86), (1, 82), (2, 86), (2.5, 89), (3, 91)],
    [(0, 88), (1, 84), (2, 79), (2.5, 82), (3, 84), (3.5, 88)],                        # it's back
]
for b, ch in enumerate(PROG):
    B = lambda x: (b * 4 + int(x) + (.56 if x % 1 else 0)) * BEAT  # light swing
    ache, dance = b == 3, b in (7, 8)
    for x, m in MEL[b]:
        if ache: add(music, marimba(m), B(x), .24); add(music, bass(m - 12, .6), B(x), .2); continue
        add(music, xylo(m), B(x), .17, .15)
        if b < 3 or dance: add(music, glock(m + 12), B(x), .045, .35)
    if b == 2:
        for k in range(12): add(music, xylo([77, 81, 84, 89][k % 4] + k // 4), (8 + k / 4) * BEAT, .07, -.3)
    if ache: 
        for x in (0, 2): add(music, KICK, B(x), .22)
        continue
    for k in range(8): add(music, marimba(ch[[0, 2, 1, 2][k % 4]] + (12 if k in (3, 6) else 0)), B(k / 2), .10, -.35)
    for x, up in ((0, 0), (1, 0), (1.5, 1), (2.5, 1), (3, 0)):
        ns = [n + 12 for n in ch] + [ch[0] + 24]
        for j, n in enumerate(ns[::-1] if up else ns): add(music, pluck(n, .35, .985, 4500), B(x) + j * .011, .045, -.2)
    for x in (1, 3):
        for n in ch: add(music, piano(n), B(x), .05, .1)
    r = ROOT[id(ch)]
    for x, n in ((0, r), (1, r - 5), (2, r), (3, r - 5), (3.5, r)): add(music, bass(n), B(x), .24)
    for x in (0, 1, 2, 3) if dance else (0, 2): add(music, KICK, B(x), .36)
    for x in (1, 3): add(music, SNARE, B(x), .05); add(music, clap(), B(x), .12 if dance else .045, -.25)
    for k in range(8): add(music, SHAKE, B(k / 2), .05 if k % 2 else .025, .5)
    for x in (.5, 2.5): add(music, TAMB, B(x), .03, -.5)

def S(x, t, g, p=0): add(sfx, x, t % 19.2, g, p)
yelp = lambda: sweep(420, 1250, .18, 4)
def gurgle(d, f=95):
    t = tt(d); fr = f * (1 + .45 * np.sin(2 * np.pi * 5.5 * t) * np.sin(2 * np.pi * 1.3 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return fade((np.sin(ph) + .6 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * (.55 + .45 * np.sin(2 * np.pi * 13 * t)), .05, .1)
for k in range(-5, 13):  # each candy leaves the spout, then lands in the mouth
    S(pop(360), k * .24 - .24, .08, .4); S(plop(520 + 40 * (k % 4)), k * .24 + .24, .13)
S(yelp(), .5, .09, -.4); S(yelp(), 2.4, .09, -.4)
S(sweep(300, 1700, .5, 0), 3.05, .06)
for i in range(4): S(boing(260 + 60 * i, .3), 3.4 + i * .48, .16)
for i in range(16): S(xylo(84 + (i % 2) * 4)[:2600] * np.linspace(1, 0, 2600), 3.4 + i * .115, .045, .3 * (-1) ** i)
S(giggle(520, .5, (800, 1500)), 3.5, .16)
S(sweep(900, 140, .5, 1), 5.1, .16); S(gurgle(1.3), 5.45, .3); S(gurgle(.7, 80), 7.0, .2)
S(giggle(200, .5, (450, 800)), 6.1, .26)
for i in range(6): S(plop(260), 6.74 + i * .11, .1, -.4 + i * .15)
S(whoosh(.28), 7.42, .24, .2); S(clap(), 7.68, .4, .4); S(boing(140, .5), 7.68, .28, .4); S(plop(170), 7.68, .4, .4)
for i in range(7): S(pop(500 + 70 * (i * 3 % 7)), 7.76 + i * .06, .08, .5)
S(whoosh(.8, 200, 1200), 7.75, .2, .7); S(plop(240), 8.16, .2, .3)
S(whoosh(.45), 8.45, .16, .6); S(glock(89), 9.0, .08, .5); S(glock(93), 9.08, .08, .5)
for x in (9.6, 10.56, 11.52, 12.48): S(whoosh(.35), x - .46, .16, .3)
for i in range(4): S(plop(300 - 25 * (i % 2)), 9.64 + i * .1, .26)
S(giggle(330, .32, (700, 1150)), 10.14, .2)
for x in (10.56, 11.52, 12.48):
    for n in (0, .18, .35):
        for j in range(4): S(fade(band(noise(.05), 900, 5200) * np.exp(-tt(.05) * 50), .001), x + .03 + n + j * .02, (.42 if x < 12 else .2) * (1 - n) * (1 - j * .15))
    S(glock(88), x + .22, .06, -.2)
for i in range(6): S(plop(190 + 50 * (i % 2)), 13.44 + i * .48, .22, .3 * (-1) ** i)
for i in range(5): S(sweep(520 - 60 * i, 300 - 35 * i, .16, 4), 13.92 + i * .48, .09)  # belly shrinks a notch
S(whoosh(.45), 14.88, .18, .4)
for i, m in enumerate((84, 89, 93, 96, 101)): S(glock(m), 16.34 + i * .08, .09, -.4 + .2 * i)
S(giggle(330, .2, (700, 1150)), 16.45, .16); S(giggle(350, .2, (700, 1150)), 16.7, .16)
for i in range(6): S(plop(260), 16.84 + i * .11, .08, .3 - i * .12)
S(whoosh(.5, 200, 1300), 17.28, .22, .6); S(boing(200, .35), 17.8, .12, .5)
S(yelp(), 18.28, .17, -.4)
write(sys.argv[1], music, sfx)
