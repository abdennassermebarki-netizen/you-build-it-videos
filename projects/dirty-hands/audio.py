#!/usr/bin/env python3
"""Original 125 BPM C-major loop (10 bars, 19.2s) plus recorded sound effects timed to film.js. Usage: python3 audio.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bristo-momo"))
import numpy as np
from foley import Foley
import kit
from kit import *
BEAT = 60 / 125
music, _ = init(40 * BEAT)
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

# ---- recorded sound effects, timed to film.js ----
fx = Foley(40 * BEAT); P = fx.play
P("giggle", .02, 5, -.3, 1.2); P("laugh_baby", .8, 1, .4, 1.25)              # germs
P("gasp", 1.42, -2, .1, 1.35)                                                  # Bristo spots the grab
P("steps", 1.52, -6, -.1, 1.5, .55)
P("stretch", 2.16, -7, 0, 1.6, .3); P("whoosh", 2.2, 0, .1)                    # plate yanked
P("slap", 2.4, 3, -.5, .85); P("splat", 2.41, 2, -.5)                          # muddy hand on the table
P("toy_squeak", 2.9, -7, .4, 1.15, .7)                                         # Bristo tells Momo off
P("whoosh_long", 3.5, -4, -.2, .8)
P("giggle", 3.88, 4, -.3, 1.2); P("gasp_big", 4.64, 7, 0, .82)                # germs seen, Momo gasps
P("boing", 5.3, -3, .4, 1.3, .45)
P("squeak", 5.72, -5, .5, .8); P("tap", 5.76, -5, 0, 1, 1.05)                  # tap on, off
P("splash_small", 5.95, -3); P("squeak", 6.68, -7, .5, .7); P("whoosh", 6.95, -4, .5)
P("boing", 7.2, -2, .5, 1.6, .3); P("splat_wet", 7.62, -2, .1, 1.3)            # two pumps of soap
P("boing", 7.68, -2, .5, 1.8, .3); P("splat_wet", 8.10, -2, 0, 1.4)
P("lather", 7.95, 9, 0, 1, 5.3, loop=True)                                    # rubbing
for k, x in enumerate((8.64, 9.6, 10.56, 11.52, 12.0, 12.48)):                 # germs caught in bubbles
    P("pop", x, 3, -.5 + .2 * k, 1 + .09 * k); P("bubble_run", x + .06, -5, -.5 + .2 * k, 1.2)
P("gasp", 9.72, -7, -.3, 1.7); P("gasp", 11.64, -7, .3, 1.8)
P("boing", 13.0, -4, .4, 1.3, .4)
P("squeak", 13.4, -5, .5, .8); P("tap", 13.44, -4, 0, 1, 1.05); P("splash", 13.6, -3); P("squeak", 14.38, -7, .5, .7)
P("chime", 14.62, -2, 0, 1, 1.5)                                               # clean
P("whoosh_long", 15.9, -5, -.2, .8)
P("crunch", 16.32, 9); P("bites", 16.36, 4); P("crunch", 16.8, 8, 0, .94); P("bites", 16.86, 3)             # watermelon
P("giggle_b", 17.02, -6, 0, .85, .6)
P("boing_low", 17.76, 3, 0, .9); P("thud", 17.76, 0)                           # ball on the head
P("splat", 18.24, 4, 0, .9); P("slap", 18.24, 0, 0, .8)                        # ball in the hands
P("gasp", 18.36, -1, .1, 1.35); P("laugh_baby", 18.55, 2, -.2, 1.25)
fx.mix(music, sys.argv[1])
