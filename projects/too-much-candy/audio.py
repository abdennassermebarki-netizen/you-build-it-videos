#!/usr/bin/env python3
"""Original 125 BPM loop (10 bars, 19.2s) plus recorded sound effects timed to film.js. Usage: python3 audio.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bristo-momo"))
import numpy as np
from foley import Foley
from kit import *
BEAT = 60 / 125
music, _ = init(40 * BEAT)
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

# ---- recorded sound effects, timed to film.js ----
fx = Foley(40 * BEAT); P = fx.play
for k in range(-3, 13, 2):                                                     # candy rattles out, pops into the mouth
    P("pop", (k * .24 + .24) % 19.2, -3, -.1, 1.1 + .1 * (k % 3))
for t in (18.0, 18.72, .1, 1.06, 2.02): P("rattle", t, -5, .6, 1.1)
P("gasp", .4, -4, -.5, 1.35); P("gasp", 2.3, -5, -.5, 1.45)
P("giggle_b", 3.38, 8, 0, 1.1, 1.4)                                            # sugar rush
for i in range(4): P("boing", 3.36 + i * .48, -9, -.1, 1 + .16 * i, .4)
P("gurgle", 5.4, 3, 0, .8, 1.9)                                                # tummy ache
P("gasp_big", 5.62, -4, -.5, 1.4)
P("steps", 6.74, -5, -.1, 1.5, .62); P("whoosh", 7.45, 0, .3)
P("clang", 7.68, 4, .4, .9); P("thud", 7.68, 2, .4); P("rattle", 7.74, 0, .5)  # the kick
P("wheels", 7.8, -3, .7, 1.1, .8); P("thud", 8.16, -4, .3, 1.3)
P("whoosh_long", 8.5, -4, .5, .8); P("chime_b", 9.0, -8, .5, 1.2, .6)
for x in (9.14, 10.1, 11.06, 12.02): P("whoosh", x, -4, .3, 1.1)
P("gulp", 9.58, 4, 0, 1.25, .62); P("burp", 10.2, 0, 0, 1.15)                  # water, tiny burp
P("crunch", 10.56, 9); P("bites", 10.6, 4); P("bites", 11.52, 8); P("crunch", 11.55, 7, 0, 1.1); P("splat_wet", 12.48, -4, 0, .9)
P("boing", 12.6, -6, 0, 1.5, .3)
for i in range(6): P("thud", 13.44 + i * .48, 0, .25 * (-1) ** i, 1.1)         # dance stomps
P("whoosh_long", 14.95, -3, .4); P("toy_squeak", 15.45, -8, .4, 1.3, .6)
P("chime", 16.32, -2, 0, 1, 1.4); P("giggle_b", 16.5, -5, 0, .85, .8)
P("wheels", 17.28, -3, .7, 1.1, .6); P("squeak", 17.84, -4, .5)
P("gasp", 18.28, 0, -.5, 1.35)
fx.mix(music, sys.argv[1])
