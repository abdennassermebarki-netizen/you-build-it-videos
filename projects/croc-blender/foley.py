"""Foley for the camel short: every action gets its own synthesized sound.
No music, no whooshes, no ambience bed. Voice on top, one fixed gain to about
-14 LUFS, then a peak limiter under -1 dBTP-ish. Usage:
  python3 foley.py events.json voice.wav duration out.wav
"""
import json, sys
import numpy as np, soundfile as sf
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def env(d, a=.005, r=None, shape=4.):
    t = t_(d); r = d if r is None else r
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-shape * t / r)
    return e
def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], "bandpass", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def lp(x, f, order=2):
    sos = signal.butter(order, f, "lowpass", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def hp(x, f, order=2):
    sos = signal.butter(order, f, "highpass", fs=SR, output="sos"); return signal.sosfilt(sos, x)
def noise(d): return rng.standard_normal(int(d * SR))
def sweep(f0, f1, d, curve=1.):
    t = t_(d); f = f0 + (f1 - f0) * (t / d) ** curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR)
def norm(x, peak=1.): m = np.max(np.abs(x)) or 1; return x / m * peak
def grains(d, rate, dur=.004, lo=1500, hi=7000, decay=None):
    """sparse little clicks: sand, grit, crackle"""
    n = int(d * SR); out = np.zeros(n)
    k = int(rate * d)
    for _ in range(k):
        p = rng.integers(0, max(1, n - int(dur * SR)))
        g = noise(dur) * np.exp(-np.linspace(0, 6, int(dur * SR)))
        out[p:p + len(g)] += g * rng.uniform(.3, 1)
    out = bp(out, lo, hi)
    if decay: out *= np.exp(-t_(d) * decay)[:n]
    return out

def thump(big=False):
    d = .9 if big else .45
    t = t_(d); f = (55 if big else 75) * (1 + .6 * np.exp(-t * 18))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .002, d * .45)
    x += .25 * lp(noise(d), 900) * env(d, .001, .05)
    return norm(x)
def stretch():  # muscles and bones stretching: rubbery creaks rising
    d = 1.1; t = t_(d)
    f = 90 + 260 * (t / d) ** 1.3
    stick = (np.sin(2 * np.pi * np.cumsum(f * .35) / SR) > .6).astype(float)
    x = bp(stick * noise(d), 400, 2200) * .6 + .5 * sweep(110, 330, d) * (1 + .4 * np.sin(2 * np.pi * 23 * t))
    x = lp(x, 3000) * np.minimum(1, t / .08) * (1 - (t / d) ** 6)
    return norm(x)
def sizzle(d=1.6, soft=False):
    t = t_(d)
    x = hp(noise(d), 3000) * .25 + grains(d, 900 if not soft else 300, .003, 2500, 9000)
    x *= np.minimum(1, t / .15) * (1 - (t / d) ** 2)
    return norm(x, .6 if soft else 1)
def sand_sink():
    d = .7; t = t_(d)
    x = grains(d, 1600, .006, 300, 3500) * np.exp(-t * 5) + .6 * lp(noise(d), 500) * env(d, .01, .3)
    x += .5 * np.sin(2 * np.pi * np.cumsum(90 - 40 * t / d) / SR) * env(d, .005, .2)
    return norm(x)
def sand_pull():
    d = .6; t = t_(d)
    x = grains(d, 1100, .005, 600, 5000) * np.sin(np.pi * t / d) ** .7
    return norm(x, .8)
def step_sand():
    d = .3; t = t_(d)
    x = grains(d, 1300, .005, 500, 4500) * np.exp(-t * 14) + .7 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22)
    return norm(x)
def leather(d=.9):
    t = t_(d); x = np.zeros(len(t))
    pos, rate = 0, 28
    while pos < len(t) - 400:
        g = np.exp(-np.arange(400) / 40) * rng.uniform(.4, 1)
        x[pos:pos + 400] += g
        rate = 22 + 30 * np.sin(np.pi * pos / len(t))
        pos += int(SR / rate * rng.uniform(.7, 1.3))
    b, a = signal.iirpeak(620, 6, fs=SR); x = signal.lfilter(b, a, x)
    b, a = signal.iirpeak(1450, 8, fs=SR); x = x + .5 * signal.lfilter(b, a, x)
    x *= np.sin(np.pi * t / d) ** .5
    return norm(x)
def stomach():
    d = 1.1; t = t_(d)
    f = 70 + 25 * np.sin(2 * np.pi * 1.8 * t) + 15 * np.sin(2 * np.pi * 5.3 * t)
    saw = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR)
    x = lp(saw, 380) * (1 + .6 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.pi * t / d)
    x += .3 * lp(noise(d), 300) * np.sin(np.pi * t / d)
    return norm(x)
def squish_grow():
    d = 1.2; t = t_(d); x = np.zeros(len(t))
    for k in range(14):  # wet blobs, rising
        p = int((k / 14) * (d - .15) * SR); dd = .12
        f0 = 180 + k * 30
        b = np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 2.2, int(dd * SR))) / SR) * env(dd, .004, .08)
        x[p:p + len(b)] += b * rng.uniform(.5, 1)
    x += .35 * bp(noise(d), 300, 1800) * np.sin(np.pi * t / d) * (1 + np.sin(2 * np.pi * 9 * t))
    return norm(lp(x, 4000))
def jelly():
    d = 1.0; t = t_(d)
    f = 150 * (1 + .25 * np.sin(2 * np.pi * 8 * t) * np.exp(-t * 3))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2) * (1 + .5 * np.sin(2 * np.pi * 8 * t))
    return norm(x)
def sand_wind():
    d = 8.0; t = t_(d)
    gust = .55 + .45 * np.sin(2 * np.pi * .37 * t) * np.sin(2 * np.pi * .21 * t + 1)
    x = bp(noise(d), 250, 1300) * gust * .6 + grains(d, 2600, .003, 2500, 9000) * (.4 + .6 * gust)
    x *= np.minimum(1, t / .6) * np.minimum(1, (d - t) / 1.5)
    return norm(x)
def grit(): d = .5; return norm(grains(d, 700, .003, 2500, 10000) * np.exp(-t_(d) * 5))
def brush():
    d = .6; t = t_(d)
    x = grains(d, 2400, .002, 4000, 11000) * np.sin(np.pi * t / d) + .2 * hp(noise(d), 6000) * np.sin(np.pi * t / d)
    return norm(x, .8)
def door_slam():
    d = .35; t = t_(d)
    x = lp(noise(d), 2500) * np.exp(-t * 40) + .9 * np.sin(2 * np.pi * 165 * t) * np.exp(-t * 18) + .5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 30)
    x[:60] += np.linspace(1, 0, 60)                     # the latch click
    return norm(x)
def splash():
    d = .8; t = t_(d)
    x = bp(noise(d), 600, 6000) * np.exp(-t * 6) * np.minimum(1, t / .01)
    for k in range(8):
        p = int(rng.uniform(.05, .6) * SR); dd = .05; f0 = rng.uniform(700, 1400)
        b = np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.8, int(dd * SR))) / SR) * env(dd, .002, .03)
        x[p:p + len(b)] += .4 * b
    return norm(x)
def gulp():
    d = .32; t = t_(d)
    f = 260 * np.exp(-t * 5) + 110
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .01, .14)
    x = lp(x + .3 * lp(noise(d), 600) * env(d, .005, .08), 1200)
    p = int(.18 * SR); bb = np.sin(2 * np.pi * np.cumsum(np.linspace(500, 900, int(.04 * SR))) / SR) * env(.04, .002, .02)
    x[p:p + len(bb)] += .3 * bb
    return norm(x)
def heartbeat():
    d = 1.8; x = np.zeros(int(d * SR))
    for k, (off, g) in enumerate([(0, 1), (.22, .7), (.85, 1), (1.07, .7)]):
        b = thump() * g; p = int(off * SR); x[p:p + len(b)] += b[:len(x) - p]
    return norm(lp(x, 400))
def bubble_deep():
    d = 1.6; t = t_(d)
    x = lp(noise(d), 220) * (.6 + .4 * np.sin(2 * np.pi * 1.1 * t)) * np.sin(np.pi * t / d)
    for k in range(10):
        p = int(rng.uniform(0, d - .1) * SR); dd = .08; f0 = rng.uniform(140, 320)
        b = np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 1.6, int(dd * SR))) / SR) * env(dd, .004, .05)
        x[p:p + len(b)] += .5 * b
    return norm(x)
def balloon():
    d = 1.3; t = t_(d)
    f = 420 + 380 * (t / d) ** 1.2 + 25 * np.sin(2 * np.pi * 31 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .7 * (np.sin(2 * np.pi * 47 * t) > .3))
    x = bp(x, 300, 4000) * np.minimum(1, t / .1) * (1 - (t / d) ** 4)
    return norm(x, .8)
def pop_wet():
    d = .5; t = t_(d)
    x = bp(noise(d), 800, 7000) * np.exp(-t * 60) + .8 * np.sin(2 * np.pi * np.cumsum(140 + 300 * np.exp(-t * 30)) / SR) * np.exp(-t * 14)
    return norm(x)
def skin_sweep():
    d = 1.6; t = t_(d)
    rustle = np.abs(lp(noise(d), 18)); rustle /= rustle.max()
    x = bp(noise(d), 1500, 6500) * rustle * np.sin(np.pi * t / d) ** .6 + .6 * leather(d)
    return norm(x)

# ---------- crocodile sounds ----------
def blip(f0, f1, dd, g=1.):
    return g * np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, int(dd * SR))) / SR) * env(dd, .002, dd * .6)
def lap():          # zebra tongue lapping water
    d = .25; t = t_(d)
    x = bp(noise(d), 900, 5000) * np.exp(-t * 30) * .5; b0 = blip(500, 1100, .05); x[:len(b0)] += b0
    p = int(.07 * SR); b = blip(700, 1400, .04, .6); x[p:p + len(b)] += b
    return norm(x)
def splash_big():
    d = 1.4; t = t_(d)
    x = lp(noise(d), 300) * np.exp(-t * 4) * 1.2 + bp(noise(d), 700, 7000) * np.exp(-t * 3.5) * np.minimum(1, t / .015)
    for k in range(16):
        p = int(rng.uniform(.1, 1.1) * SR); b = blip(rng.uniform(600, 1300), rng.uniform(1500, 2600), .05, .35); x[p:p + len(b)] += b[:len(x) - p]
    return norm(x)
def submerge():     # muffled gurgle going under
    d = 1.4; t = t_(d)
    x = lp(noise(d), 260) * np.sin(np.pi * t / d) * (.6 + .4 * np.sin(2 * np.pi * 3 * t))
    for k in range(12):
        p = int(rng.uniform(0, d - .1) * SR); b = blip(rng.uniform(150, 300), rng.uniform(350, 600), .07, .5); x[p:p + len(b)] += b
    return norm(x)
def murk():         # deep underwater hum
    d = 1.4; t = t_(d)
    return norm(lp(noise(d), 120) * np.sin(np.pi * t / d) + .4 * np.sin(2 * np.pi * 55 * t) * np.sin(np.pi * t / d), .8)
def bubbles_escape():
    d = 1.2; x = np.zeros(int(d * SR))
    for k in range(22):
        p = int((k / 22) ** 1.3 * (d - .1) * SR); f0 = rng.uniform(250, 700); b = blip(f0, f0 * 2.2, .05, rng.uniform(.4, 1))
        x[p:p + len(b)] += b
    return norm(x)
def bubble_single():
    x = blip(300, 900, .09); y = .6 * blip(400, 1100, .08); p = np.zeros(int(.3 * SR)); p[:len(x)] += x; o = int(.12 * SR); p[o:o + len(y)] += y; return norm(p)
def squelch_slide():  # eyes/nose sliding up the head
    d = .55; t = t_(d)
    f = 180 + 500 * (t / d) ** 1.5
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .6 * np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * t / d)
    x = bp(x + .5 * bp(noise(d), 400, 2000) * np.sin(np.pi * t / d), 150, 3000)
    x[-int(.05 * SR):] += blip(600, 1400, .05, .8)
    return norm(x)
def surface_pop():
    b = blip(200, 700, .08); return norm(b + .5 * (bp(noise(.15), 1000, 6000) * np.exp(-t_(.15) * 30))[:len(b)])
def snorkel_breath():  # air sucked in through the nostrils, then out
    d = 1.3; t = t_(d)
    a = np.sin(np.pi * np.clip(t / .55, 0, 1)) ** 2; b = np.sin(np.pi * np.clip((t - .65) / .6, 0, 1)) ** 2
    return norm(bp(noise(d), 600, 3500) * a + .8 * bp(noise(d), 300, 2000) * b)
def jaw_creak():
    d = .7; t = t_(d)
    pulses = (np.sin(2 * np.pi * (40 + 30 * t) * t) > .7).astype(float)
    x = bp(noise(d) * pulses + .5 * np.sin(2 * np.pi * np.cumsum(120 + 80 * t) / SR) * pulses, 120, 2500) * np.sin(np.pi * t / d) ** .5
    return norm(x)
def water_gush():
    d = 1.6; t = t_(d)
    x = lp(noise(d), 900) * np.minimum(1, t / .15) * np.exp(-t * .8) + .5 * bp(noise(d), 1500, 5000) * np.minimum(1, t / .1) * np.exp(-t * 1.5)
    for k in range(14):
        p = int(rng.uniform(.1, 1.3) * SR); b = blip(rng.uniform(200, 450), rng.uniform(500, 900), .06, .4); x[p:p + len(b)] += b
    return norm(x)
def gulp_big():
    g = gulp(); return norm(lp(np.concatenate([g, .7 * g]), 900))
def flesh_flap():
    d = .3; t = t_(d)
    return norm(lp(noise(d), 900) * np.exp(-t * 25) + .6 * np.sin(2 * np.pi * 120 * t) * np.exp(-t * 20))
def zebra_snort():
    d = .6; t = t_(d)
    x = bp(noise(d), 400, 2500) * (np.exp(-t * 6) * np.minimum(1, t / .02)) * (1 + .8 * np.sin(2 * np.pi * 28 * t))
    return norm(x)
def hoof_kick():
    d = .35; t = t_(d)
    x = .8 * np.sin(2 * np.pi * 90 * t) * np.exp(-t * 22) + lp(noise(d), 1500) * np.exp(-t * 35) + .4 * bp(noise(d), 2000, 6000) * np.exp(-t * 60)
    return norm(x)
def muscle_grow():  # muscles bulging: rubbery creak rising
    a, b = stretch(), squish_grow(); n = max(len(a), len(b)); x = np.zeros(n); x[:len(a)] += .7 * a; x[:len(b)] += .6 * b; return norm(x)
def jaw_snap():
    d = .4; t = t_(d)
    x = bp(noise(d), 1500, 8000) * np.exp(-t * 90) + .9 * np.sin(2 * np.pi * 140 * t) * np.exp(-t * 25) + .5 * lp(noise(d), 400) * np.exp(-t * 15)
    return norm(x)
def bone_crunch():
    d = .7; x = np.zeros(int(d * SR))
    for k in range(9):
        p = int(rng.uniform(0, .3) * SR); dd = .06; c = bp(noise(dd), 1200, 9000) * np.exp(-t_(dd) * 60) * rng.uniform(.5, 1)
        x[p:p + len(c)] += c
    x += .6 * lp(noise(d), 500) * np.exp(-t_(d) * 10) + .5 * np.sin(2 * np.pi * 80 * t_(d)) * np.exp(-t_(d) * 14)
    return norm(x)
def tick():
    d = .06; t = t_(d)
    return norm(bp(noise(d), 2500, 8000) * np.exp(-t * 300) + .5 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 150), .7)
def lub():
    d = .35; t = t_(d)
    return norm(lp(np.sin(2 * np.pi * (55 + 25 * np.exp(-t * 20)) * t) * np.exp(-t * 14) * np.minimum(1, t / .01) + .3 * lp(noise(d), 150) * np.exp(-t * 20), 300))
def dub():
    d = .3; t = t_(d)
    return norm(lp(np.sin(2 * np.pi * (70 + 30 * np.exp(-t * 25)) * t) * np.exp(-t * 18) * np.minimum(1, t / .008), 400), .8)
def tooth_crack():
    d = .5; t = t_(d)
    x = bp(noise(d), 2000, 10000) * np.exp(-t * 70) + .6 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 40) + .4 * bp(noise(d), 500, 2000) * np.exp(-t * 20)
    return norm(x)
def tooth_tink():   # broken tooth falling and clinking
    x = np.zeros(int(.5 * SR))
    for k, (o, g) in enumerate([(0, 1), (.14, .5), (.24, .25)]):
        d = .12; t = t_(d); c = g * (np.sin(2 * np.pi * 3100 * t) + .5 * np.sin(2 * np.pi * 4700 * t)) * np.exp(-t * 40)
        p = int(o * SR); x[p:p + len(c)] += c
    return norm(x, .8)
def tooth_grow():
    d = .7; t = t_(d)
    f = 200 + 900 * (t / d) ** 2
    x = bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .5 * np.sin(2 * np.pi * 45 * t)), 150, 4000) * np.sin(np.pi * t / d) ** .5
    x[-int(.06 * SR):] += blip(900, 2000, .06)
    return norm(x)
def tooth_pop():
    b = blip(500, 1600, .07); return norm(b + .3 * (bp(noise(.07), 2000, 8000) * np.exp(-t_(.07) * 60))[:len(b)])
def scale_rustle():
    return skin_sweep()
def croc_hiss():
    d = 1.1; t = t_(d)
    return norm(bp(noise(d), 2500, 9000) * np.minimum(1, t / .08) * np.exp(-t * 2.5) + .5 * lp(noise(d), 200) * np.exp(-t * 3), .8)

BANK = {"thump": thump(), "thump_big": thump(True), "stretch": stretch(), "sizzle": sizzle(), "sizzle_soft": sizzle(2.2, True),
        "sand_sink": sand_sink(), "sand_pull": sand_pull(), "step_sand": step_sand(), "leather_stretch": leather(.9),
        "leather_creak": leather(.6), "stomach": stomach(), "squish_grow": squish_grow(), "jelly": jelly(), "sand_wind": sand_wind(),
        "grit": grit(), "brush": brush(), "door_slam": door_slam(), "splash": splash(), "gulp": gulp(), "heartbeat": heartbeat(),
        "bubble_deep": bubble_deep(), "balloon": balloon(), "pop_wet": pop_wet(), "skin_sweep": skin_sweep()}
for _n in ["lap","splash_big","submerge","murk","bubbles_escape","bubble_single","squelch_slide","surface_pop","snorkel_breath","jaw_creak","water_gush","gulp_big","flesh_flap","zebra_snort","hoof_kick","muscle_grow","jaw_snap","bone_crunch","tick","lub","dub","tooth_crack","tooth_tink","tooth_grow","tooth_pop","scale_rustle","croc_hiss"]:
    BANK[_n] = globals()[_n]()

def main():
    ev_path, voice_path, dur, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    n = int((dur + .1) * SR)
    v, vsr = sf.read(voice_path, dtype="float32")
    if v.ndim > 1: v = v.mean(1)
    v = signal.resample_poly(v, SR, vsr)
    voice = np.zeros(n); p = int(.35 * SR); voice[p:p + len(v)] = v[:n - p]
    fx = np.zeros((n, 2))
    for e in json.load(open(ev_path)):
        s = BANK[e["sfx"]] * e.get("gain", 1)
        p = int(e["t"] * SR)
        if p >= n: continue
        s = s[:n - p]
        pan = rng.uniform(-.25, .25)
        fx[p:p + len(s), 0] += s * (1 - pan); fx[p:p + len(s), 1] += s * (1 + pan)
    voice = voice / (np.max(np.abs(voice)) or 1) * .9
    mix = np.stack([voice, voice], 1) + fx * 10 ** (-8 / 20)   # foley sits under the voice
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    gain = 10 ** ((-14 - meter.integrated_loudness(mix)) / 20)  # one fixed gain, no riding
    mix *= gain
    # look-ahead peak limiter at -1.2 dBFS
    ceil = 10 ** (-1.2 / 20)
    peak = np.max(np.abs(mix), 1)
    g = np.minimum(1, ceil / np.maximum(peak, 1e-9))
    win = int(.004 * SR)
    g = -signal.minimum_filter1d(-g, 1) if False else np.minimum.reduce([np.roll(g, -k) for k in range(0, win, 8)])
    rel = np.exp(-1 / (.08 * SR)); sm = np.empty_like(g); cur = 1.
    for i in range(len(g)):
        cur = g[i] if g[i] < cur else g[i] + (cur - g[i]) * rel
        sm[i] = cur
    mix *= sm[:, None]
    mix = np.clip(mix, -ceil, ceil)
    sf.write(out, mix.astype(np.float32), SR)
    print(json.dumps({"lufs": round(meter.integrated_loudness(mix), 2), "peak_db": round(20 * np.log10(np.max(np.abs(mix))), 2), "gain_db": round(20 * np.log10(gain), 2)}))

if __name__ == "__main__":
    main()
