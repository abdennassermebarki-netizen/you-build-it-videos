#!/usr/bin/env python3
"""23s germs cut: the music from audio.py with recorded sound effects. Usage: python3 audio_short.py out.wav"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
sys.path.insert(0, os.path.join(D, "..", "bristo-momo"))
from foley import Foley
CUT = json.load(open(os.path.join(D, "cut-short.json")))
sys.argv = ["audio.py", "--short"]; g = {"__file__": os.path.join(D, "audio.py")}
exec(open(g["__file__"]).read().split("# ---- sound effects")[0], g)  # music only
fx = Foley(CUT["duration"])
def P(name, t, *a, **k):  # t is story time in film.js; map it to screen time
    o = 0
    for x, y, d in CUT["segments"]:
        if x <= t < y: return fx.play(name, o + (t - x) * d / (y - x), *a, **k)
        o += d
    raise ValueError(f"{name} at {t} is cut out")
P("giggle", .02, 5, .3, 1.2); P("gasp", .75, -4, -.4, 1.35)                   # germs party, Bristo shakes
P("steps", 5.6, -6, -.3, 1.5, .6); P("whoosh", 7.05, -1); P("boing", 7.55, -2, 0, 1.2, .5)
P("stretch", 9.1, -7, 0, 1.25, .5); P("stretch", 10.3, -6, 0, 1.6, .5)         # tugging the candy
P("pop", 12.02, 4)
for i, (h, x) in enumerate([(12.6, 540), (13.2, 690), (13.75, 690), (14.35, 690), (17.66, 400), (18.12, 540)]): P("boing", h, -2, (x - 540) / 400, 1 + .13 * (i % 4), .36)
P("gurgle", 19.3, -1, 0, .9, 1.0); P("gasp", 21.0, -4, 0, 1.5)
P("giggle_b", 22.12, 8, 0, .92, 1.4); P("whoosh_long", 22.12, 0, .2, .7)       # Momo's big laugh
P("thud", 23.36, 2, .5); P("splat_wet", 23.38, 3, .5); P("bubbles", 23.5, -3, .3, 1, 1.5)
P("whoosh_long", 28.0, -4, .2, .7); P("splash", 30.35, -1)
for i in range(3): P("pop", 31.5 + i * .125, 0, -.3 + .3 * i, 1.1 + .15 * i)
P("brush", 32.0, -1, 0, 1, 2.45, loop=True)                                    # real toothbrush
for k, x in enumerate((32.15, 33.15, 33.8, 34.2, 34.62)): P("pop", x, 3, -.4 + .2 * k, 1 + .1 * k); P("bubble_run", x + .05, -5, -.4 + .2 * k, 1.2)
P("gasp", 33.25, -7, .3, 1.7)
P("whoosh", 35.05, -2, .1); P("boing", 35.6, -4, .3, 1.3, .3)
P("bubbles", 36.1, 1, 0, 1.15, .5); P("splash", 36.92, 1, -.2)                 # swish and spit
P("chime", 37.42, -2, 0, 1, 1.7)
P("slap", 39.36, 2, .4, 1.1); P("giggle_b", 39.5, -6, 0, .85, .4)              # high five
P("pop", 40.08, 2, -.5); P("laugh_baby", 40.15, 3, -.5, 1.25); P("gasp", 40.5, 0, .3, 1.35)
fx.mix(g["music"], OUT)
