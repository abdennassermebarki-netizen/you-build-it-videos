"""Voice + synthesised music bed + reveal pops + flight whooshes. python audio.py OUT.wav"""
import sys, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 45.7; N = int(SR * DUR); rng = np.random.default_rng(7)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", HERE + "/voice.mp3", "-af", "highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-2:LRA=7",
    "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
v = np.zeros(N); r = np.frombuffer(raw, np.float32)[:N]; v[:len(r)] = r
F = lambda k, f, x: sosfilt(butter(2, f, k, fs=SR, output="sos"), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bpm = 122; b = 60 / bpm; bed = np.zeros((N, 2))
def add(buf, x, t, g=1., pan=0.):
    i = int(t * SR); 
    if i >= N or i < 0: return
    x = x[:N - i]; buf[i:i + len(x), 0] += x * g * (1 - max(0, pan)); buf[i:i + len(x), 1] += x * g * (1 + min(0, pan))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
prog = [(45, (57, 60, 64, 67)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67))]  # Am7 F C G
nb = int(DUR / b) + 1
for bar in range(nb // 4 + 1):
    root, ch = prog[bar % 4]; t0 = bar * 4 * b; n = int(4.2 * b * SR); t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * hz(m) * d * t + m) + .3 * np.sin(4 * np.pi * hz(m) * d * t) for m in ch for d in (.997, 1.003)) / 8
    add(bed, F("low", 1800, pad) * np.minimum(1, t / .5) * np.minimum(1, (t[-1] - t) / .4), t0, .30)
    for k in range(8):                                    # off-beat bass and plucked arpeggio
        n = int(.4 * SR); t = np.arange(n) / SR
        if bar >= 1: add(bed, np.tanh(1.6 * np.sin(2 * np.pi * hz(root - 12 * (root > 44)) * t)) * env(n, .006, .13), t0 + k * b / 2, .20 if k % 2 else .13)
        for j in range(2):
            f = hz(ch[(k * 2 + j * 3) % 4] + 12); x = (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)) * env(n, .003, .11)
            add(bed, x, t0 + (k + j / 2) * b / 2, .075, (-.4, .4)[(k + j) % 2])
    for k in range(4):
        if bar >= 1:
            n = int(.3 * SR); t = np.arange(n) / SR
            add(bed, np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * env(n, .002, .10), t0 + k * b, .42)
            h = F("high", 7500, rng.normal(size=int(.08 * SR))) * env(int(.08 * SR), .001, .018); add(bed, h, t0 + (k + .5) * b, .10, .2)
            if k % 2: add(bed, F("band", (1200, 5000), rng.normal(size=int(.2 * SR))) * env(int(.2 * SR), .002, .05), t0 + k * b, .12)
t = np.arange(N) / SR
e = np.sqrt(np.maximum(0, F("low", 4, v ** 2))); duck = 1 / (1 + 7 * np.clip(e, 0, .2))
q = 1 - .55 * np.clip((t - 41.0) / .4, 0, 1) * np.clip((45.7 - t) / 1.2, 0, 1)      # dip under the closing question
rms = lambda x: np.sqrt((x ** 2).mean()); vr = rms(v[np.abs(v) > .02])
bed *= (duck * q * np.clip(t / .3, 0, 1) * np.clip((DUR - t) / 1.0, 0, 1))[:, None]; bed *= vr * 10 ** (-17.5 / 20) / rms(bed)
fx = np.zeros((N, 2))
for i, x in enumerate((0.07, 0.2, 4.66, 5.73, 6.63, 7.68, 8.63, 9.63, 11.03, 11.89, 12.9, 13.72, 14.55, 15.36, 16.25, 17.06, 18.02, 18.87, 19.58, 20.3, 21.14, 22.4, 23.31, 24.22, 25.28, 26.22, 27.15, 27.9, 28.6, 29.26, 30.62, 31.47, 32.35, 32.91, 34.1, 35.04, 37.12)):       # glassy pop on each logo
    n = int(.35 * SR); u = np.arange(n) / SR; f = 880 * (1, 1.125, 1.25)[i % 3]
    add(fx, (np.sin(2 * np.pi * (f * u + 14 * (1 - np.exp(-u * 60)))) + .4 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 20)) * env(n, .002, .06), x - .06, .22 if x == 37.12 else .075)
for a, z, g in ((3.1, 4.9, .9), (35.5, 37.1, 1.1), (40.8, 42.3, .8)):  # flights
    n = int((z - a) * SR); u = np.linspace(0, 1, n); nz = rng.normal(size=n)
    w = F("band", (250, 900), nz) * (1 - np.sin(np.pi * u)) + F("band", (700, 2600), nz) * np.sin(np.pi * u); add(fx, w * np.sin(np.pi * u) ** 2.2, a, .10 * g)
m = np.stack([v, v], 1) + bed + fx; pk = np.abs(m).max(); m *= min(1, .84 / pk)
print(f"peak {pk:.2f}  bed/voice {20*np.log10(rms(bed)/vr):.1f} dB")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", sys.argv[1]], input=m.astype(np.float32).tobytes(), check=True)
