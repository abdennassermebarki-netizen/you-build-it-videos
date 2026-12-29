"""Voices for one lesson, made locally with the free Kokoro model (Apache 2.0): voices.py lesson01 KOKORO_DIR
Writes lesson01/voice/*.wav and lesson01/mouth.json (how open the mouth is on every frame, and its shape)."""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import importlib.util
EP, K = sys.argv[1:3]; sp = importlib.util.spec_from_file_location("story", f"{EP}/story.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); os.makedirs(f"{EP}/voice", exist_ok=True)
VOICE = dict(nour=("af_heart", 1.0), milo=("am_puck", 1.09))       # voice, pitch. Nour is the teacher: her voice stays completely natural
SHAPE = dict(a=(.070, .078, 0), e=(.050, .078, 0), i=(.036, .084, 0), o=(.066, .054, .8), u=(.044, .046, 1), y=(.036, .080, 0)); M = {}; k = Kokoro(f"{K}/kokoro-v1.0.onnx", f"{K}/voices-v1.0.bin"); end = 0
def trim(a, sr): on = np.flatnonzero(np.abs(a) > .02 * np.abs(a).max()); a = a[max(0, on[0] - 300):on[-1] + 1800].copy(); a[-900:] *= np.linspace(1, 0, 900); a[:100] *= np.linspace(0, 1, 100); return a
def split(a, sr, n):
    """cut at the n-1 longest silences, so the melody of the whole sentence survives while the pauses can be set"""
    if n == 1: return [a]
    h = sr // 100; e = np.array([np.abs(a[i:i + h]).max() for i in range(0, len(a), h)]); q = e < .035 * e.max(); runs, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        if q[i] and i > 0 and j < len(q): runs.append((j - i, (i + j) // 2 * h))
        i = j
    assert len(runs) >= n - 1, "not enough pauses"; c = sorted(x for _, x in sorted(runs)[-(n - 1):]); return [a[u:v] for u, v in zip([0] + c, c + [len(a)])]
for i, who, t, text, speed, _, gap in T.LINES:
    v, p = VOICE[who]; parts = [x.strip() for x in text.split("/")]; a, sr = k.create(" ".join(parts), voice=v, speed=speed / p, lang="en-us"); a = np.interp(np.arange(0, len(a), p), np.arange(len(a)), a); segs, out, pos = [], [], 0
    for x in split(trim(a, sr), sr, len(parts)): x = trim(x, sr); segs.append([round(pos / sr, 3), round((pos + len(x)) / sr, 3)]); out += [x, np.zeros(int(gap * sr))]; pos += len(x) + int(gap * sr)
    a = np.concatenate(out[:-1]) if len(out) > 1 else out[0]; a = a * .8 / np.abs(a).max(); sf.write(f"{EP}/voice/{i}.wav", a, sr); n = int(np.ceil(len(a) / sr * T.FPS)); h = sr // T.FPS
    r = np.array([np.sqrt(np.mean(a[j * h:(j + 1) * h] ** 2)) if len(a[j * h:(j + 1) * h]) else 0 for j in range(n)]); r = np.clip(r / (np.percentile(r, 85) + 1e-6), 0, 1.1) ** .7; shape = [SHAPE["e"]] * n
    for (u, w), tx in zip(segs, parts):
        tx = tx.lower(); vow = [c for q, c in enumerate(tx) if c in SHAPE and not (q and tx[q - 1] in SHAPE)] or ["e"]
        for j in range(int(u * T.FPS), min(n, int(w * T.FPS) + 1)): shape[j] = SHAPE[vow[min(len(vow) - 1, max(0, int((j / T.FPS - u) / (w - u) * len(vow))))]]
    M[i] = dict(open=[round(float(x), 3) for x in r], shape=shape, segs=segs); d = len(a) / sr; print(f"{'OVERLAP' if t < end else ''}{i:4s} {t:6.2f} -> {t + d:6.2f}  {segs} {text}"); end = t + d
json.dump(M, open(f"{EP}/mouth.json", "w"))
