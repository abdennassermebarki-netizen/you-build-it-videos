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

BANK = {"thump": thump(), "thump_big": thump(True), "stretch": stretch(), "sizzle": sizzle(), "sizzle_soft": sizzle(2.2, True),
        "sand_sink": sand_sink(), "sand_pull": sand_pull(), "step_sand": step_sand(), "leather_stretch": leather(.9),
        "leather_creak": leather(.6), "stomach": stomach(), "squish_grow": squish_grow(), "jelly": jelly(), "sand_wind": sand_wind(),
        "grit": grit(), "brush": brush(), "door_slam": door_slam(), "splash": splash(), "gulp": gulp(), "heartbeat": heartbeat(),
        "bubble_deep": bubble_deep(), "balloon": balloon(), "pop_wet": pop_wet(), "skin_sweep": skin_sweep()}

def main():
    ev_path, voice_path, dur, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    n = int((dur + .1) * SR)
    v, vsr = sf.read(voice_path, dtype="float32")
    if v.ndim > 1: v = v.mean(1)
    v = signal.resample_poly(v, SR, vsr)
    voice = np.zeros(n); p = int(.25 * SR); voice[p:p + len(v)] = v[:n - p]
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
