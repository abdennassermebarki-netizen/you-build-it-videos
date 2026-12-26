#!/usr/bin/env python3
"""Original 125 BPM C-major loop (10 bars, 19.2s) plus foley timed to film.js. Usage: python3 audio.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bristo-momo"))
import numpy as np
import kit
from kit import *
BEAT = 60 / 125
music, sfx = init(40 * BEAT)
C, G, A, F, Dm = [60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65], [57, 62, 65]
ROOT = {id(C): 36, id(G): 43, id(A): 45, id(F): 41, id(Dm): 38}
PROG = [C, F, C, G, C, A, F, G, F, G]
MEL = [
    [(0, 72), (.5, 76), (1, 79), (2, 76), (2.5, 79), (3, 84)],            # the snack
    [(0, 81), (1, 77), (1.5, 81), (2, 84), (3, 81)],                      # the plate vanishes
    [(0, 79), (1, 76), (2, 72), (2.5, 74), (3, 76)],                      # look at those hands
    [(0, 74), (.5, 79), (1, 83), (2, 86), (2.5, 83), (3, 79)],            # tap, pump
    [(0, 84), (.5, 84), (1, 79), (1.5, 79), (2, 81), (2.5, 81), (3, 79)], # rub, rub, rub
    [(0, 81), (.5, 81), (1, 76), (1.5, 76), (2, 77), (2.5, 77), (3, 76)],
    [(0, 77), (.5, 81), (1, 84), (1.5, 81), (2, 77), (2.5, 81), (3, 84)],
    [(0, 83), (1, 86), (1.5, 83), (2, 79), (3, 83)],                      # rinse, shine
    [(0, 84), (.5, 81), (1, 84), (2, 88), (3, 84)],                       # crunch
    [(0, 83), (1, 79), (2, 74), (2.5, 77), (3, 83)],                      # bonk, splat, round again
]
for b, ch in enumerate(PROG):
    B = lambda x: (b * 4 + int(x) + (.56 if x % 1 else 0)) * BEAT  # light swing
    rub = 4 <= b <= 6
    for x, m in MEL[b]:
        add(music, xylo(m), B(x), .17, .15)
        if rub: add(music, glock(m + 12), B(x), .05, .35)
    for k in range(8): add(music, marimba(ch[[0, 1, 2, 1][k % 4]] + (12 if k in (2, 6) else 0)), B(k / 2), .11, -.35)
    for x, up in ((0, 0), (1.5, 1), (2, 0), (3, 0), (3.5, 1)):
        ns = [n + 12 for n in ch] + [ch[0] + 24]
        for j, n in enumerate(ns[::-1] if up else ns): add(music, pluck(n, .35, .985, 4500), B(x) + j * .011, .045, -.2)
    for x in (1, 3):
        for n in ch: add(music, piano(n), B(x), .05, .1)
    r = ROOT[id(ch)]
    for x, n in ((0, r), (1, r + 7 if r < 43 else r - 5), (2, r), (3, r + 7 if r < 43 else r - 5), (3.5, r + 12 if r < 40 else r)): add(music, bass(n), B(x), .24)
    for x in (0, 2): add(music, KICK, B(x), .36)
    for x in (1, 3): add(music, SNARE, B(x), .05); add(music, clap(), B(x), .09 if rub else .045, -.25)
    for k in range(8): add(music, SHAKE, B(k / 2), .05 if k % 2 else .025, .5)

def S(x, t, g, p=0): add(sfx, x, t, g, p)
germ = lambda i: giggle(620 + 70 * (i % 3), .08, (900, 2100))
yelp = lambda: sweep(420, 1250, .18, 4)
for i in range(6): S(germ(i), .05 + i * .15, .13, .3 * (-1) ** i)
S(yelp(), .5, .10, .1); S(whoosh(.5, 300, 1800), 1.75, .22, -.4)
for i in range(6): S(plop(260), 1.52 + i * .11, .1, -.1 - i * .05)
S(whoosh(.3), 2.2, .3); S(sweep(500, 1500, .22, 3), 2.22, .09); S(plop(210), 2.4, .34, -.5); S(clap(), 2.4, .12, -.5); S(boing(180, .4), 2.5, .13)
for i in range(3): S(squeak(1000), 2.75 + i * .32, .05, .4)
S(whoosh(.35, 300, 1500), 3.45, .15)
for i in range(6): S(germ(i), 3.9 + i * .13, .15, .4 * (-1) ** i)
S(giggle(300, .42, (700, 1200)), 4.66, .34); S(boing(300, .3), 4.7, .1)
S(sweep(420, 1100, .3, 2), 5.3, .1, .3)
for a, b in ((5.76, 6.8), (13.44, 14.5)): S(squeak(900), a - .02, .1, .4); S(fade(band(noise(b - a), 900, 6000), .04, .12), a, .055); S(squeak(700), b - .1, .07, .4)
for i in range(5): S(plop(420 + 60 * (i % 3)), 5.9 + i * .16, .08, .2 * (-1) ** i)
S(sweep(1100, 400, .4, 1), 6.75, .07, .4)
for x in (7.2, 7.68): S(boing(260, .25), x, .13, .5); S(plop(330), x + .02, .2, .5); S(plop(560), x + .45, .22)
S(whoosh(.4), 8.15, .15, .5)
for i in range(24): S(fade(band(noise(.11), 1800, 5500) * np.sin(np.pi * np.linspace(0, 1, int(.11 * SR))), .01, .02), 7.92 + i * .24, .075, .25 * (-1) ** i)
for k, x in enumerate((8.64, 9.6, 10.56, 11.52, 12.0, 12.48)): S(pop(480 + 80 * k), x, .26, -.4 + .16 * k); S(sweep(700, 1500, .25, 3), x + .06, .06); S(germ(k), x + .1, .1)
for i in range(4): S(whoosh(.45, 400, 1800), 8.75 + i * .96, .1, (-1) ** i * .4)
S(sweep(420, 1100, .3, 2), 12.98, .1, .3)
for i in range(6): S(plop(420 + 60 * (i % 3)), 13.55 + i * .14, .08, .2 * (-1) ** i)
for i, m in enumerate((84, 88, 91, 96, 100)): S(glock(m), 14.62 + i * .09, .09, -.4 + .2 * i)
S(sweep(1100, 400, .4, 1), 14.42, .06, .4); S(whoosh(.4, 300, 1500), 15.86, .16)
for x, g in ((16.32, .5), (16.8, .4)):  # juicy crunch
    for j in range(5): S(fade(band(noise(.05), 900, 5200) * np.exp(-tt(.05) * 50), .001), x + j * .022, g * (1 - j * .15))
    S(plop(300), x + .02, .16)
S(giggle(260, .3, (500, 900)), 17.0, .2)
S(sweep(1300, 600, .42, .3), 17.3, .05, .4); S(boing(170, .45), 17.62, .1, -.4); S(boing(230, .45), 17.76, .26); S(sweep(1200, 380, .4, 1), 17.84, .06)
S(plop(190), 18.24, .4); S(splash(.4), 18.24, .3); S(sweep(380, 1100, .3, 2), 18.36, .09, -.4)
for i in range(6): S(pop(480 + 60 * i), 18.38 + i * .06, .11, -.4 + i * .16)
S(yelp(), 18.3, .16)
for i in range(5): S(germ(i), 18.62 + i * .12, .12, .3 * (-1) ** i)
write(sys.argv[1], music, sfx)
