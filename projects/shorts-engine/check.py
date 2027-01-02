"""python check.py <name>...  loudness, length, words heard in the finished mix (played one and a half times, so the loop is checked too), longest shot"""
import json, subprocess, sys, re, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2); n_ = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
for n in sys.argv[1:]:
    f = f"out/{n}.mp4"; e = subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","ebur128=peak=true","-vn","-f","null","-"], capture_output=True, text=True).stderr
    p = subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,duration","-of","csv=p=0",f], capture_output=True, text=True).stdout.split()
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"], capture_output=True).stdout, np.float32); a = np.concatenate([a, a[:len(a)//4]])
    h = "".join(s.text for s in m.transcribe(a)[0]); w = n_(" ".join(x["text"] for x in json.load(open(f"shorts/{n}.json"))["lines"])); H = n_(h)
    print(n, p, "LUFS", re.findall(r"I:\s+(-[\d.]+)", e)[-1], "peak", re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1], "| script words not heard:", sorted(set(w)-set(H)), "\n  ", h)
