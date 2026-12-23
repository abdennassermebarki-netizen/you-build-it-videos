"""Every sound is tied to a frame of the film; times come from the same cues film.py uses."""
import json, math, sys
P = "../croc-build/"; VO = .35
W = [dict(w, start=w["start"] + VO, end=w["end"] + VO) for w in json.load(open(P + "words.json"))]
clean = lambda w: "".join(c for c in w.lower() if c.isalpha() or c == "'")
def q(sc, w, n=0): return [x["start"] for x in W if x["scene"] == sc and clean(x["w"]) == w][n]
first = {}; [first.setdefault(w["scene"], w["start"]) for w in W]; cut = {k: v - .12 for k, v in first.items()}; cut["hook"] = 0
E = []; ev = lambda t, s, g=1.: E.append(dict(t=round(t, 3), sfx=s, gain=g))
t = 1.0
while t < cut["hide"] - .1: ev(t, "lap", .55); t += .62                            # zebra drinks in view
h = q("hide", "hide"); ev(h, "splash_big", 1.); ev(h + .35, "submerge", .8); ev(q("hide", "see") - .1, "murk", .6); ev(q("hide", "breathe") - .25, "bubbles_escape", 1.)
ev(q("snorkel", "eyes") - .05, "squelch_slide", 1.); ev(q("snorkel", "nose") - .05, "squelch_slide", .85); ev(q("snorkel", "top") + .42, "surface_pop", 1.); ev(q("snorkel", "snorkel") - .08, "snorkel_breath", 1.)
ev(q("mouth", "opens"), "jaw_creak", .9); ev(q("mouth", "river") - .05, "water_gush", 1.); ev(q("mouth", "throat"), "gulp_big", .9)
ev(cut["flap"], "water_gush", .45); ev(q("flap", "flap") - .05, "flesh_flap", .9); ev(q("flap", "slams") + .06, "door_slam", 1.); ev(q("flap", "slams") + .12, "thump", .7)
z = q("bite", "zebra"); ev(z - .05, "zebra_snort", 1.); ev(z + .84, "hoof_kick", 1.); ev(z + .80, "splash", .5); ev(z + 1.55, "hoof_kick", .8)
ev(q("bite", "strongest") - .05, "muscle_grow", 1.); ev(q("bite", "bite") + .07, "jaw_snap", 1.); ev(q("bite", "animal"), "jaw_creak", .8); ev(q("bite", "crush") + .05, "bone_crunch", 1.); ev(q("bite", "crush") + .52, "bone_crunch", .6)
a, b = q("ask", "wait"), q("ask", "how") - .1
t = a
while t < b: ev(t, "tick", .55); t += .42
ev(q("ask", "breath") - .05, "bubble_single", .9)
t = cut["heart"] - .1; g = .40; ev(cut["heart"], "pop_wet", .7)
while t < cut["teeth"] - .05: ev(max(t, 0), "lub", 1.); ev(t + .16, "dub", .85); t += g; g = min(1.45, g * 1.36)
for w, g in (("all", .02), ("biting", .05)): ev(q("teeth", w) + g, "jaw_snap", .9)
ev(q("teeth", "breaks") + .02, "tooth_crack", 1.); ev(q("teeth", "breaks") + .42, "tooth_tink", .8); ev(q("teeth", "grow") - .05, "tooth_grow", 1.)
t = q("teeth", "fifty") + .02
while t < cut["built"] - .1: ev(t, "tooth_pop", .8); t += .30
bt = q("built", "built") - .25; ev(bt + .12, "scale_rustle", 1.); ev(q("built", "crocodile") + .55, "croc_hiss", .6); ev(q("no", "no"), "thump", .6); ev(q("god", "god"), "thump_big", .9)
E.sort(key=lambda e: e["t"]); json.dump(E, open("events.json", "w"), indent=0); print(len(E), round(W[-1]["end"] + 2.05, 2))
