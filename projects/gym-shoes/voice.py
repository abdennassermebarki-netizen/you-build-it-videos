"""script.json -> out/voice.wav + timeline.json (line times + 30 fps mouth openness).
Usage: voice.py <kokoro model dir>   Voices are stock Kokoro voices, pitched for cartoon characters."""
import json, sys, pathlib, subprocess, tempfile, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
here = pathlib.Path(__file__).parent; m = pathlib.Path(sys.argv[1])
k = Kokoro(str(m/"kokoro-v1.0.int8.onnx"), str(m/"voices-v1.0.bin"))
CAST = {"lefty": ("am_puck", 1.08, 1.22), "righty": ("af_bella", 1.08, 1.16), "barb": ("bf_emma", 0.92, 0.86)}  # voice, speed, pitch
def pitch(a, sr, p):
    d = tempfile.mkdtemp(); i, o = os.path.join(d, "i.wav"), os.path.join(d, "o.wav"); sf.write(i, a, sr)
    subprocess.run(["ffmpeg","-v","error","-y","-i",i,"-af",f"asetrate={int(sr*p)},aresample={sr},atempo={1/p:.5f}",o], check=True)
    return sf.read(o, dtype="float32")[0]
sr, t, out, lines = 24000, 0.5, [np.zeros(12000, np.float32)], []
for ln in json.loads((here/"script.json").read_text()):
    v, sp, p = CAST[ln["who"]]
    a, sr = k.create(ln["text"], voice=v, speed=sp, lang="en-gb" if v[0] == "b" else "en-us")
    a = pitch(np.asarray(a, np.float32).ravel(), sr, p)
    loud = np.where(np.abs(a) > 0.012)[0]; a = a[max(0, loud[0]-300):loud[-1]+1500]
    a = a * (0.11/np.sqrt(np.mean(a[np.abs(a) > 0.012]**2)))
    n = sr//30; e = [float(np.sqrt(np.mean(a[i:i+n]**2))) for i in range(0, len(a), n)]; hi = np.percentile(e, 92)
    lines.append(dict(id=ln["id"], who=ln["who"], text=ln["text"], start=round(t,3), end=round(t+len(a)/sr,3), mouth=[round(min(1, x/hi), 2) for x in e]))
    out += [np.clip(a, -.98, .98), np.zeros(int(ln["gap"]*sr), np.float32)]; t += len(a)/sr + ln["gap"]
sf.write(here/"out/voice.wav", np.concatenate(out), sr)
(here/"timeline.json").write_text("{\"duration\": %.2f, \"lines\": [\n%s\n]}\n" % (t, ",\n".join(json.dumps(l) for l in lines)))
print(round(t,2)); [print(l["id"], l["who"], l["start"], l["end"]) for l in lines]
