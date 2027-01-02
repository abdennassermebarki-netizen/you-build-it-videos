"""Narration -> out/voice.wav + timeline.json. Usage: voice.py <kokoro model dir>  (free Kokoro voice model)"""
import json, sys, pathlib
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here = pathlib.Path(__file__).parent; m = pathlib.Path(sys.argv[1])
k = Kokoro(str(m/"kokoro-v1.0.int8.onnx"), str(m/"voices-v1.0.bin"))
out, t, lines, sr = [], 0.35, [], 24000
out.append(np.zeros(int(t*sr), np.float32))
for ln in json.loads((here/"narration.json").read_text()):
    a, sr = k.create(ln["text"], voice="af_heart", speed=1.0, lang="en-us")
    a = np.asarray(a, np.float32).ravel()
    loud = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, loud[0]-400):loud[-1]+1500]
    d = len(a)/sr
    # cue boundaries: proportional guess, snapped to the quietest nearby moment
    n = [len(c)+4 for c in ln["cues"]]; cum = np.cumsum(n)/sum(n)
    env = np.convolve(np.abs(a), np.ones(1200)/1200, "same"); cuts = [0.0]
    for f in cum[:-1]:
        c = int(f*len(a)); lo, hi = max(0, c-int(.45*sr)), min(len(a), c+int(.45*sr))
        cuts.append((lo+int(np.argmin(env[lo:hi])))/sr)
    cuts.append(d)
    lines.append(dict(id=ln["id"], start=round(t,3), end=round(t+d,3),
      cues=[dict(start=round(t+cuts[i],3), end=round(t+cuts[i+1],3), text=c) for i,c in enumerate(ln["cues"])]))
    g = np.zeros(int(ln["gap"]*sr), np.float32); out += [a, g]; t += d + len(g)/sr
sf.write(here/"out/voice.wav", np.concatenate(out), sr)
(here/"timeline.json").write_text(json.dumps(dict(duration=round(t,2), lines=lines), indent=1)+"\n")
print(round(t,2)); [print(l["id"], l["start"], l["end"], [c["start"] for c in l["cues"]]) for l in lines]
