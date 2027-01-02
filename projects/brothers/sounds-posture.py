# Writes sounds-posture.json: light real sounds on the 128 bpm grid (feet, breath, rep ticks, cheer). No voice.
import json, os
B = 60 / 128; BAR = 4 * B; E = []
def a(bar, beat, s, g, **k): E.append(dict(t=round(bar * BAR + beat * B, 3), s=s, g=g, **k))
def reps(bar, kind):
    for r in (0, 1):
        a(bar, r * 2 + 1, "tick-1", .32, rate=1 + .12 * r)
        if kind == "jack": a(bar, r * 2 + 1, "steps-1", .5); a(bar, r * 2 + 1.95, "steps-1", .42)
        if kind == "squat": a(bar, r * 2 + .5, "cloth-1", .22)
        if kind == "push": a(bar, r * 2 + .4, "cloth-1", .2)
a(0, 0, "pop-1", .22); a(0, 1, "tick-1", .2); a(0, 2, "tick-1", .2); a(0, 1.7, "swish-3", .3); a(0, 3.9, "steps-1", .4)
a(1, 0, "stamp-1", .4); a(1, .95, "swish-2", .4); a(1, 1.1, "good", .35); a(1, 1.85, "rattle-1", .35); a(1, 2, "pop-1", .22)
def slow(bar): a(bar, .3, "cloth-1", .22); a(bar, 2, "tick-1", .34, rate=1.12)
for b in (2, 3, 12): a(b, 0, "swish-4", .2); reps(b, "chin")
for b in (4, 5, 6, 7, 8, 9, 13, 14, 15): a(b, 0, "swish-4", .2); slow(b)
for b in (10, 11, 16): a(b, 0, "swish-4", .2); [a(b, i, "tick-1", .26) for i in range(4)]
a(10, .3, "breath-1", .4, at="start", len=1.6); a(16, .3, "breath-1", .4, at="start", len=1.6)
a(17, 0, "good", .35); a(17, 0, "cheer-1", .32, at="start", len=2.6); [a(17, i + .95, "steps-1", .35) for i in range(3)]
for i in range(6): a(18, (i + 1) * .5, "pop-1", .18, rate=1 + .07 * i)
a(19, 1.9, "swish-3", .25); a(19, 2.3, "pop-1", .22)
json.dump(sorted(E, key=lambda q: q["t"]), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds-posture.json"), "w"), indent=1); print(len(E))
