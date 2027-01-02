# Writes sounds-home.json: light real sounds on the 128 bpm grid (feet, breath, rep ticks, cheer). No voice.
import json, os
B = 60 / 128; BAR = 4 * B; E = []
def a(bar, beat, s, g, **k): E.append(dict(t=round(bar * BAR + beat * B, 3), s=s, g=g, **k))
def reps(bar, kind):
    for r in (0, 1):
        a(bar, r * 2 + 1, "tick-1", .32, rate=1 + .12 * r)
        if kind == "jack": a(bar, r * 2 + 1, "steps-1", .5); a(bar, r * 2 + 1.95, "steps-1", .42)
        if kind == "squat": a(bar, r * 2 + .5, "cloth-1", .22)
        if kind == "push": a(bar, r * 2 + .4, "cloth-1", .2)
a(0, 0, "creak-1", .16, at="start", len=.7); a(0, 1.4, "swish-2", .35); a(0, 1.5, "pop-1", .22); a(0, 1.6, "steps-1", .5); a(0, 2.95, "steps-1", .45); a(0, 3.95, "steps-1", .42)
for i in range(4): a(1, i, "swish-3", .28, rate=1 + .06 * i); a(1, i, "stamp-1", .45)
plan = {2: "push", 3: "push", 4: "squat", 5: "squat", 9: "push", 10: "squat", 13: "push", 14: "squat"}
for b, k in plan.items(): a(b, 0, "swish-4", .2); reps(b, k)
for b in (6, 7, 11): a(b, 0, "swish-4", .2); [a(b, i, "tick-1", .26) for i in range(4)]
for b in (8, 12): a(b, 0, "creak-1", .14, at="start", len=.8); a(b, .2, "breath-1", .5, at="start", len=1.65)
for i in range(7): a(15, i, "tick-1", .26, rate=1 + .03 * i)
a(15, 0, "swish-4", .2); a(15, .2, "rattle-1", .14); a(15, 1.4, "rattle-1", .14); a(15, 3.5, "cloth-1", .35); a(15, 3, "breath-1", .3, at="start", len=1.6); a(15, 6.9, "good", .35); a(15, 7, "cheer-1", .32, at="start", len=3.0)
a(17, 0, "stamp-1", .5); [a(17, i + .95, "steps-1", .35) for i in range(3)]; a(18, .5, "fall-2", .55); a(18, .55, "creak-1", .18, at="start", len=1.0)
for i in range(4): a(18, i + 1, "pop-1", .2, rate=1 + .08 * i)
json.dump(sorted(E, key=lambda q: q["t"]), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds-home.json"), "w"), indent=1); print(len(E))
