"""story.json -> voice.wav + timing.json. Usage: python voice.py <kokoro model dir> [voice]"""
import json, sys, difflib, re
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
M, V = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "af_heart")
k, wm = Kokoro(f"{M}/kokoro.onnx", f"{M}/voices.bin"), WhisperModel("base.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# espeak spells diphthongs as two letters; Kokoro was trained on single codes (boy = bˈY, face = fˈAs)
MAP = [("aɪ","I"),("aʊ","W"),("dʒ","ʤ"),("eɪ","A"),("tʃ","ʧ"),("ɔɪ","Y"),("oʊ","O"),("əl","ᵊl"),("ɜːɹ","ɜɹ"),("ɜː","ɜɹ"),("ɚ","əɹ"),("ɐ","ə"),("ɾ","T"),("r","ɹ"),("ː","")]
def say(text):
    p = k.tokenizer.phonemize(text, "en-us")
    for a, b in MAP: p = p.replace(a, b)
    p = p.replace("fəɹðə", "fɔɹ ðə")
    print(p); return p
SR = 24000; AFTER = {"hook": .3, "bottle": .25, "hug": .25, "look": .7, "watch": 1.7, "payoff": .5, "end": .12}   # let the action play without talking over it
pos, out, T = .12, [np.zeros(int(.12*SR))], []
for s in json.load(open("story.json")):
    a, _ = k.create(say(s["text"]), voice=V, speed=.96, is_phonemes=True)
    l = np.where(np.abs(a) > .012)[0]; a = a[max(0, l[0]-500): l[-1]+1500]
    n = int(len(a)*16000/SR); a16 = np.interp(np.arange(n)*SR/16000, np.arange(len(a)), a).astype(np.float32)
    heard = [w for g in wm.transcribe(a16, word_timestamps=True)[0] for w in g.words]; toks = s["text"].split(); W = [None]*len(toks)
    for b in difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(w.word) for w in heard], autojunk=False).get_matching_blocks():
        for i in range(b.size): W[b.a+i] = heard[b.b+i].start
    W[0] = 0 if W[0] is None else W[0]
    known = [(i, x) for i, x in enumerate(W) if x is not None] + [(len(W), len(a)/SR)]
    W = np.interp(range(len(W)), *zip(*known))
    print(sum(1 for i, _ in known)-1, "/", len(toks), "".join(w.word for w in heard))
    T.append({"id": s["id"], "start": round(pos, 3), "end": round(pos+len(a)/SR, 3), "words": [[x, round(pos+float(t), 3)] for x, t in zip(toks, W)]})
    g = int(AFTER.get(s["id"], .16)*SR); out += [a, np.zeros(g)]; pos += (len(a)+g)/SR
v = np.concatenate(out); sf.write("voice.wav", v/np.abs(v).max()*.88, SR); json.dump({"duration": round(pos, 3), "lines": T}, open("timing.json", "w"), indent=1)
for x in T: print(x["id"], x["start"], x["end"])
print("total", pos)
