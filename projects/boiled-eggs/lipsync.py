"""Soundtrack -> timeline.json (30 fps mouth openness + mouth width). Usage: lipsync.py <audio or video file>"""
import json, pathlib, subprocess, sys
import numpy as np
here = pathlib.Path(__file__).parent; sr, n = 24000, 800
a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-vn","-ac","1","-ar",str(sr),"-f","f32le","-"], check=True, capture_output=True).stdout, np.float32)
f = np.fft.rfftfreq(n, 1/sr); o, w = [], []
for i in range(0, len(a) - n, n):
    x = a[i:i+n]; s = np.abs(np.fft.rfft(x * np.hanning(n)))**2
    o.append(float(np.sqrt(np.mean(x**2)))); w.append(float(s[f > 1500].sum() / (s[f > 120].sum() + 1e-9)))
hi = np.array([np.percentile(o[max(0, i-45):i+45], 92) for i in range(len(o))])  # local gain: quiet lines still move
o = np.clip((np.array(o) / np.maximum(hi, 0.05) - 0.08) / 0.92, 0, 1); w = np.clip(np.array(w) * 2.2, 0, 1)
(here/"timeline.json").write_text(json.dumps({"duration": round(len(a)/sr, 2), "open": [round(float(x), 2) for x in o], "wide": [round(float(x), 2) for x in w]}) + "\n")
print(len(a)/sr, len(o))
