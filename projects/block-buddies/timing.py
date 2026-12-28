"""One clock for picture and sound. All times in seconds."""
DUR, FPS = 10.0, 24
WALK = (1.3, 3.2)             # Milo enters
STEP = 0.38                   # metres per footfall
WALK_X = (4.0, 0.85)
CUTS = [0, 3.5, 6.1, 6.95]    # wide, two-shot, pot close-up, wide
POP = 6.62                    # the flower bursts out
JUMPS = [(7.05, .5), (7.65, .5), (8.25, .5)]
# babble lines: (speaker, start, pitch multipliers per syllable)
LINES = [("milo", 3.75, [1, 1.12, .95, 1.1, 1.38]), ("nour", 4.95, [1.15, 1.0, .9, .78])]
SYL = .17
# one-word captions: (word, first syllable index, highlighted)
WORDS = {"milo": [("IS", 0, 0), ("IT", 1, 0), ("GROWING", 2, 1), ("YET?", 4, 0)], "nour": [("NO.", 0, 1), ("NOT", 1, 0), ("AT", 2, 0), ("ALL.", 3, 0)]}
def mouth(who, t):
    import math
    for w, s, p in LINES:
        if w == who and s <= t < s + SYL * len(p): return abs(math.sin(math.pi * (t - s) / SYL)) ** .7
    return 0.
