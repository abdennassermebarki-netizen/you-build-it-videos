"""Voices for one lesson, made locally with the free Kokoro model (Apache 2.0): voices.py lesson01 KOKORO_DIR [keep]
"keep" gives a new voice the timing of the old one, so a picture that is already rendered still fits.
Writes lesson01/voice/*.wav and lesson01/mouth.json (how open the mouth is on every frame, and its shape)."""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import importlib.util
EP, K = sys.argv[1:3]; KEEP = json.load(open(f"{EP}/mouth.json")) if "keep" in sys.argv else None; sp = importlib.util.spec_from_file_location("story", f"{EP}/story.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); os.makedirs(f"{EP}/voice", exist_ok=True)
VOICE = dict(nour=(dict(af_heart=.5, af_sarah=.5), 1.0), milo=(dict(am_puck=1.), 1.09), lila=(dict(af_bella=.6, af_sky=.4), 1.05), door=(dict(am_michael=1.), .97))       # blend of voices, pitch. Nour is the teacher: warm, lively melody, natural pitch
SHAPE = dict(a=(.070, .078, 0), e=(.050, .078, 0), i=(.036, .084, 0), o=(.066, .054, .8), u=(.044, .046, 1), y=(.036, .080, 0)); M = {}; k = Kokoro(f"{K}/kokoro-v1.0.onnx", f"{K}/voices-v1.0.bin"); end = 0
def trim(a, sr): on = np.flatnonzero(np.abs(a) > .02 * np.abs(a).max()); a = a[max(0, on[0] - 1300):on[-1] + 1800].copy(); a[-900:] *= np.linspace(1, 0, 900); a[:100] *= np.linspace(0, 1, 100); return a
def split(a, sr, n):
    """cut at the n-1 longest silences, so the melody of the whole sentence survives while the pauses can be set"""
    if n == 1: return [a]
    h = sr // 100; e = np.array([np.abs(a[i:i + h]).max() for i in range(0, len(a), h)]); q = e < .035 * e.max(); runs, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        if q[i] and i > 0 and j < len(q): runs.append((j - i, (i + j) // 2 * h))
        i = j
    if len(runs) < n - 1: return None
    c = sorted(x for _, x in sorted(runs)[-(n - 1):]); return [a[u:v] for u, v in zip([0] + c, c + [len(a)])]
for i, who, t, text, speed, _, gap in T.LINES:
    v, p = VOICE[who]; v = sum(w * k.get_voice_style(n) for n, w in v.items()); parts = [x.strip() for x in text.split("/")]; old = KEEP and KEEP[i]["segs"]
    for _ in range(6 if old else 1):                                     # with "keep": adjust the pace until the words last as long as before
        a, sr = k.create(" ".join(parts), voice=v, speed=speed / p, lang="en-us"); cut = split(trim(a, sr), sr, len(parts)); tot = len("".join(parts))
        if cut and any(len(c) / sum(map(len, cut)) < .55 * len(x) / tot for c, x in zip(cut, parts)): cut = None       # cut inside a word
        cut = cut or [k.create(x, voice=v, speed=speed / p, lang="en-us")[0] for x in parts]      # no pause to cut at: speak the parts one by one
        xs = [trim(np.interp(np.arange(0, len(x), p), np.arange(len(x)), x), sr) for x in cut]
        q = sum(len(x) for x in xs) / sr / sum(w - u for u, w in old) if old else 1
        if abs(q - 1) < .04: break
        speed *= q
    segs, out, pos = [], [], 0
    for j, x in enumerate(xs):
        if old and j: g = max(int(old[j][0] * sr) - pos, int(.05 * sr)); out[-1] = np.zeros(g); pos += g
        segs.append([round(pos / sr, 3), round((pos + len(x)) / sr, 3)]); out += [x, np.zeros(int(gap * sr))]; pos += len(x) + (0 if old else int(gap * sr))
    a = np.concatenate(out[:-1]) if len(out) > 1 else out[0]; a = a * .8 / np.abs(a).max(); sf.write(f"{EP}/voice/{i}.wav", a, sr); n = int(np.ceil(len(a) / sr * T.FPS)); h = sr // T.FPS
    r = np.array([np.sqrt(np.mean(a[j * h:(j + 1) * h] ** 2)) if len(a[j * h:(j + 1) * h]) else 0 for j in range(n)]); r = np.clip(r / (np.percentile(r, 85) + 1e-6), 0, 1.1) ** .7; shape = [SHAPE["e"]] * n
    for (u, w), tx in zip(segs, parts):
        tx = tx.lower(); vow = [c for q, c in enumerate(tx) if c in SHAPE and not (q and tx[q - 1] in SHAPE)] or ["e"]
        for j in range(int(u * T.FPS), min(n, int(w * T.FPS) + 1)): shape[j] = SHAPE[vow[min(len(vow) - 1, max(0, int((j / T.FPS - u) / (w - u) * len(vow))))]]
    M[i] = dict(open=[round(float(x), 3) for x in r], shape=shape, segs=segs); d = len(a) / sr; print(f"{'OVERLAP' if t < end else ''}{i:4s} {t:6.2f} -> {t + d:6.2f}  {segs} {old or ''} {text}"); end = t + d
json.dump(M, open(f"{EP}/mouth.json", "w"))
