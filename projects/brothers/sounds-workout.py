# Writes sounds-workout.json: light real sounds on the 128 bpm grid (feet, breath, rep ticks, cheer). No voice.
import json, os
B = 60 / 128; BAR = 4 * B; E = []
def a(bar, beat, s, g, **k): E.append(dict(t=round(bar * BAR + beat * B, 3), s=s, g=g, **k))
def reps(bar, kind):
    for r in (0, 1):
        a(bar, r * 2 + 1, "tick-1", .32, rate=1 + .12 * r)
        if kind == "jack": a(bar, r * 2 + 1, "steps-1", .5); a(bar, r * 2 + 1.95, "steps-1", .42)
        if kind == "squat": a(bar, r * 2 + .5, "cloth-1", .22)
        if kind == "push": a(bar, r * 2 + .4, "cloth-1", .2)
a(0, 0, "steps-1", .5); a(0, 1, "pop-1", .22); a(0, 1.1, "swish-2", .28)
for i in range(4): a(1, i, "swish-3", .28, rate=1 + .06 * i); a(1, i, "stamp-1", .45)
plan = {2: "squat", 3: "squat", 4: "jack", 5: "jack", 6: "push", 7: "push", 9: "squat", 10: "jack", 11: "push", 13: "squat", 14: "jack"}
for b, k in plan.items(): a(b, 0, "swish-4", .2); reps(b, k)
for b in (8, 12): a(b, 0, "breath-1", .5, at="start", len=1.75)
a(15, 1, "tick-1", .32); a(15, 1.2, "breath-1", .4, at="start", len=2.0); a(15, .5, "creak-1", .15, at="start", len=1.2); a(15, 6.4, "good", .35); a(15, 6.5, "cheer-1", .32, at="start", len=3.4)
a(17, 0, "stamp-1", .5); a(17, 1, "fall-2", .3)
for i in range(5): a(18, i, "pop-1", .2, rate=1 + .08 * i)
for r in range(4): a(18, r * 2 + 1, "steps-1", .35)
json.dump(sorted(E, key=lambda q: q["t"]), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds-workout.json"), "w"), indent=1); print(len(E))
