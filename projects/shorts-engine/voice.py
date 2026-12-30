"""python voice.py <kokoro dir> <short.json>...   -> out/<name>/voice.wav + timing.json   (all shorts in one go: models load once)"""
import json, sys, difflib, re, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
M = sys.argv[1]; k, wm = Kokoro(f"{M}/kokoro.onnx", f"{M}/voices.bin"), WhisperModel("base.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# espeak spells diphthongs as two letters; Kokoro was trained on single codes (boy = bˈY, face = fˈAs)
MAP = [("aɪ","I"),("aʊ","W"),("dʒ","ʤ"),("eɪ","A"),("tʃ","ʧ"),("ɔɪ","Y"),("oʊ","O"),("əl","ᵊl"),("ɜːɹ","ɜɹ"),("ɜː","ɜɹ"),("ɚ","əɹ"),("ɐ","ə"),("ɾ","T"),("r","ɹ"),("ː",""),("fəɹðə","fɔɹ ðə")]
SR = 24000
for path in sys.argv[2:]:
    J = json.load(open(path)); name = os.path.splitext(os.path.basename(path))[0]; o = f"out/{name}"; os.makedirs(o, exist_ok=True)
    pos, out, T = .1, [np.zeros(int(.1*SR))], []; miss = 0
    for s in J["lines"]:
        p = k.tokenizer.phonemize(s["text"], "en-us")
        for a, b in MAP: p = p.replace(a, b)
        a, _ = k.create(p, voice=s.get("voice", J.get("voice", "af_heart")), speed=s.get("speed", J.get("speed", 1.0)), is_phonemes=True)
        l = np.where(np.abs(a) > .012)[0]; a = a[max(0, l[0]-500): l[-1]+1500]
        n = int(len(a)*16000/SR); a16 = np.interp(np.arange(n)*SR/16000, np.arange(len(a)), a).astype(np.float32)
        heard = [w for g in wm.transcribe(a16, word_timestamps=True)[0] for w in g.words]; toks = s["text"].split(); W = [None]*len(toks)
        for b in difflib.SequenceMatcher(None, [norm(x) for x in toks], [norm(w.word) for w in heard], autojunk=False).get_matching_blocks():
            for i in range(b.size): W[b.a+i] = heard[b.b+i].start
        bad = [x for x, w in zip(toks, W) if w is None]; miss += len(bad)
        if bad: print(f"  {name}/{s['id']}: not matched {bad} | heard:{''.join(w.word for w in heard)} | {p}")
        W[0] = 0 if W[0] is None else W[0]; kn = [(i, x) for i, x in enumerate(W) if x is not None]+[(len(W), len(a)/SR)]; W = np.interp(range(len(W)), *zip(*kn))
        T.append({"id": s["id"], "start": round(pos, 3), "end": round(pos+len(a)/SR, 3), "words": [[x, round(pos+float(t), 3)] for x, t in zip(toks, W)]})
        g = int(s.get("after", .14)*SR); out += [a, np.zeros(g)]; pos += (len(a)+g)/SR
    v = np.concatenate(out); sf.write(f"{o}/voice.wav", v/np.abs(v).max()*.88, SR); json.dump({"duration": round(pos, 3), "lines": T}, open(f"{o}/timing.json", "w"), indent=1)
    print(name, f"{pos:.2f}s", "unmatched", miss, " ".join(f"{x['id']}@{x['start']:.2f}-{x['end']:.2f}" for x in T))
