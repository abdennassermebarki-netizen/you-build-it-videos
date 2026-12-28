"""Put real sounds at exact times under a voice. Usage: place.py <sounds.json> <voice.wav> <duration> <out.wav>
sounds.json: list of {t: seconds, s: file name in fx/real or fx, g: loudness 0..1, from?, len?: seconds of the file to use, at?: "peak" (default) or "start", rate?: 1 = normal pitch}"""
import sys, json, pathlib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
SR = 48000; D = float(sys.argv[3]); N = int(D * SR); FX = pathlib.Path(__file__).parent / "fx"; bus = np.zeros(N)
def load(p):
    x, r = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; g = np.gcd(SR, r); return resample_poly(x, SR // g, r // g)
for e in json.load(open(sys.argv[1])):
    p = next(q for q in (FX / "real" / f'{e["s"]}.wav', FX / f'{e["s"]}.wav') if q.exists())
    x = load(p); a = int(e.get("from", 0) * SR); x = x[a:a + int(e["len"] * SR)] if "len" in e else x[a:]
    if e.get("rate", 1) != 1: x = resample_poly(x, 100, round(100 * e["rate"]))
    x = x / np.abs(x).max(); k = min(len(x) // 4, int(.12 * SR)); x[-k:] *= np.linspace(1, 0, k); f = min(48, len(x)); x[:f] *= np.linspace(0, 1, f)
    i = int(e["t"] * SR) - (int(np.argmax(np.abs(x))) if e.get("at", "peak") == "peak" else 0); x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]; bus[i:i + len(x)] += x * e["g"]
v = load(sys.argv[2])[:N]; v = np.pad(v, (0, N - len(v))); k = int(.12 * SR); env = np.convolve(np.abs(v) > .02, np.ones(k) / k, "same")
o = np.tanh((v + bus * (1 - .3 * np.clip(env * 2, 0, 1))) * 1.05); k = int(.12 * SR); o[-k:] *= np.linspace(1, .2, k); sf.write(sys.argv[4], o / np.abs(o).max() * .9, SR)
