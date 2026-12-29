"""Narration with the open Kokoro voice model -> voice.wav + timeline.json (word-timed).
Usage: python voice.py <dir holding kokoro.onnx and voices.bin> [voice]
Needs: pip install kokoro-onnx faster-whisper soundfile"""
import json, sys, difflib, re, math
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
M, VOICE = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "am_michael")
k = Kokoro(f"{M}/kokoro.onnx", f"{M}/voices.bin")
wm = WhisperModel("base.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
SR, SENT_GAP, SCENE_GAP = 24000, .26, .46
pos, chunks, scenes, caps = .3, [np.zeros(int(.3*SR))], [], []

def align(toks, a):
    """Word times for one sentence; words the recogniser spells differently share the gap."""
    n = int(len(a)*16000/SR)
    a16 = np.interp(np.arange(n)*SR/16000, np.arange(len(a)), a).astype(np.float32)
    heard = [w for g in wm.transcribe(a16, word_timestamps=True)[0] for w in g.words]
    T, end = [None]*len(toks), len(a)/SR
    sm = difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(w.word) for w in heard], autojunk=False)
    hit = 0
    for b in sm.get_matching_blocks():
        for i in range(b.size): T[b.a+i] = [heard[b.b+i].start, min(end, heard[b.b+i].end)]; hit += 1
    i = 0
    while i < len(T):
        if T[i]: i += 1; continue
        j = i
        while j < len(T) and not T[j]: j += 1
        lo = T[i-1][1] if i else 0; hi = T[j][0] if j < len(T) else end
        L = [len(x) for x in toks[i:j]]; c = lo
        for q in range(i, j): d = (hi-lo)*L[q-i]/sum(L); T[q] = [c, c+d]; c += d
        i = j
    print(f"  {hit}/{len(toks)}", " ".join(toks), "|", "".join(w.word for w in heard))
    return T

for s in json.load(open("narration.json")):
    words, s0 = [], pos
    for sent in re.split(r"(?<=[.?!]) ", s["text"]):
        a, sr = k.create(sent, voice=VOICE, speed=1.04, lang="en-us"); assert sr == SR
        loud = np.where(np.abs(a) > .012)[0]; a = a[max(0, loud[0]-600): loud[-1]+1800]
        toks = sent.split()
        words += [{"text": x, "start": round(pos+t[0], 3), "end": round(pos+t[1], 3)} for x, t in zip(toks, align(toks, a))]
        end = pos + len(a)/SR
        chunks += [a, np.zeros(int(SENT_GAP*SR))]; pos = end + int(SENT_GAP*SR)/SR
    chunks.append(np.zeros(int((SCENE_GAP-SENT_GAP)*SR))); pos += int((SCENE_GAP-SENT_GAP)*SR)/SR
    scenes.append({"scene": s["scene"], "start": round(s0, 3), "end": round(end, 3), "words": words})
    clause = []
    for w in words:
        clause.append(w)
        if w["text"][-1] not in ".,?!:": continue
        n = max(math.ceil(len(clause)/4), math.ceil(len(" ".join(x["text"] for x in clause))/24))
        cut = [round(i*len(clause)/n) for i in range(n+1)]
        for i, j in zip(cut, cut[1:]):
            c = clause[i:j]; caps.append({"start": c[0]["start"], "end": c[-1]["end"], "text": " ".join(x["text"] for x in c)})
        clause = []
chunks.append(np.zeros(int(1.4*SR))); pos += 1.4
for x, y in zip(caps, caps[1:]): x["end"] = round(y["start"] if y["start"]-x["end"] < .3 else x["end"]+.2, 3)
v = np.concatenate(chunks); sf.write("voice.wav", v/np.abs(v).max()*.85, SR)
json.dump({"duration": round(pos, 3), "scenes": scenes, "captions": caps}, open("timeline.json", "w"), indent=1)
print("total", round(pos, 2))
