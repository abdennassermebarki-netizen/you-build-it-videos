"""Voices for one lesson, made locally with the free Kokoro model (Apache 2.0): voices.py lesson01 KOKORO_DIR
Writes lesson01/voice/*.wav and lesson01/mouth.json (how open the mouth is on every frame, and its shape)."""
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import importlib.util
EP, K = sys.argv[1:3]; sp = importlib.util.spec_from_file_location("story", f"{EP}/story.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T); os.makedirs(f"{EP}/voice", exist_ok=True)
VOICE = dict(nour=("af_heart", 1.05), milo=("am_puck", 1.16), narr=("am_michael", 1.0))       # voice, pitch
SHAPE = dict(a=(.070, .078, 0), e=(.050, .078, 0), i=(.036, .084, 0), o=(.066, .054, .8), u=(.044, .046, 1), y=(.036, .080, 0)); M = {}; k = Kokoro(f"{K}/kokoro-v1.0.onnx", f"{K}/voices-v1.0.bin"); end = {}
for i, who, t, text, speed, _ in T.LINES:
    v, p = VOICE[who]; a, sr = k.create(text, voice=v, speed=speed / p, lang="en-us"); a = np.interp(np.arange(0, len(a), p), np.arange(len(a)), a)        # raise pitch, keep length
    on = np.flatnonzero(np.abs(a) > .02 * np.abs(a).max()); a = a[max(0, on[0] - 200):on[-1] + 1500]; a = a * .8 / np.abs(a).max(); a[-600:] *= np.linspace(1, 0, 600); sf.write(f"{EP}/voice/{i}.wav", a, sr)
    n = int(np.ceil(len(a) / sr * T.FPS)); h = sr // T.FPS; r = np.array([np.sqrt(np.mean(a[j * h:(j + 1) * h] ** 2)) if len(a[j * h:(j + 1) * h]) else 0 for j in range(n)]); r = np.clip(r / (np.percentile(r, 90) + 1e-6), 0, 1.1) ** .7
    vow = [c for q, c in enumerate(text.lower()) if c in SHAPE and not (q and text.lower()[q - 1] in SHAPE)] or ["e"]; vow = [c for c in vow]
    M[i] = dict(open=[round(float(x), 3) for x in r], shape=[SHAPE[vow[min(len(vow) - 1, int(j / n * len(vow)))]] for j in range(n)]); d = len(a) / sr
    if t < end.get("x", 0): print("OVERLAP before", i)
    end["x"] = t + d; print(f"{i:5s} {who} {t:6.2f} -> {t + d:6.2f}  {text}")
json.dump(M, open(f"{EP}/mouth.json", "w"))
