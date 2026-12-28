"""One clock for picture and sound. All times in seconds."""
import math
DUR, FPS = 12.0, 24
WALK = (1.75, 3.3)            # Milo enters
STEP = 0.38                   # metres per footfall
WALK_X = (4.0, 0.85)
# (start, shot): every beat gets a face
CUTS = [(0, "wide"), (.75, "nourCU"), (1.8, "wide2"), (3.45, "miloCU"), (4.75, "nourCU2"), (5.95, "pot"), (7.2, "shock"), (8.15, "party"), (10.0, "end")]
POP = 6.75                    # the flower bursts out
JUMPS = [(8.25, .5), (8.85, .5), (9.45, .5)]
END = 9.95
# babble lines: (speaker, start, pitch multipliers per syllable)
LINES = [("milo", 3.6, [1, 1.12, .95, 1.1, 1.38]), ("nour", 4.95, [1.15, 1.0, .9, .78])]
SYL = .19
# mouth shape per syllable: open, width, round
VIS = {"milo": [(.034, .075, 0), (.030, .070, 0), (.060, .046, 1), (.034, .082, 0), (.066, .070, .2)], "nour": [(.060, .044, 1), (.066, .058, .4), (.070, .078, 0), (.058, .048, .9)]}
# one-word captions: (word, first syllable index, highlighted)
WORDS = {"milo": [("IS", 0, 0), ("IT", 1, 0), ("GROWING", 2, 1), ("YET?", 4, 0)], "nour": [("NO.", 0, 1), ("NOT", 1, 0), ("AT", 2, 0), ("ALL.", 3, 0)]}
def syllable(who, t):
    """(viseme, strength) while speaking, else None"""
    for w, s, p in LINES:
        if w == who and s <= t < s + SYL * len(p): i = int((t - s) / SYL); return VIS[who][i], math.sin(math.pi * ((t - s) / SYL - i)) ** .6
def mouth(who, t): v = syllable(who, t); return v[1] if v else 0.
# performance: time, expression, changes. Each one snaps in over about four frames with a small overshoot.
ACT = {
 "nour": [(0, "focus", dict(gx=.3, gz=-.6)), (.95, "worried", dict(gx=.3, gz=-.7)), (1.45, "sad", dict(gx=.3, gz=-.8, tremble=.6)), (2.15, "neutral", dict(gx=.8, brow=.03)), (2.45, "grin", dict(gx=.7)), (3.3, "happy", dict(gx=.6)),
          (4.75, "worried", dict(gx=.5, sweat=0)), (5.0, "sad", dict(gx=.2, gz=-.6, tremble=.5)), (5.7, "cry", {}), (6.05, "focus", dict(gx=.55, gz=-.9)), (6.35, "curious", dict(gx=.55, gz=-.9)), (6.55, "dread", dict(gx=.55, gz=-.8)), (6.78, "shock", dict(gx=.45, gz=.1)), (7.68, "awe", dict(gx=.4, gz=.1)), (8.2, "laugh", {}), (10.0, "awe", {}), (10.65, "wink", {}), (11.4, "laugh", {})],
 "milo": [(0, "happy", dict(gx=-.4)), (1.95, "grin", dict(gx=-.5)), (3.25, "happy", dict(gx=-.6)), (3.5, "curious", dict(gx=-.6, gz=-.5)), (4.6, "worried", dict(gx=-.6, sweat=0)), (5.4, "sad", dict(gx=-.6, well=.6)), (6.0, "focus", dict(gx=-.55, gz=-.9)), (6.35, "smug", dict(gx=-.5, gz=-.8)), (6.55, "worried", dict(gx=-.55, gz=-.8)), (6.78, "shock", dict(gx=-.45, gz=.1)), (7.80, "awe", dict(gx=-.4, gz=.1)), (8.2, "laugh", {}), (10.0, "grin", {}), (10.85, "wink", {}), (11.5, "laugh", {})]}
