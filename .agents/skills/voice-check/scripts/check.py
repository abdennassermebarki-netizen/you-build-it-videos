"""Score how lively voices sound, next to a reference. Usage: check.py REFERENCE FILE [FILE...] [--json]
Accepts audio or video. Numbers only compare like with like: same length of clip, same language, voices without loud music."""
import json, os, subprocess, sys
import numpy as np, torch
from transformers import ASTForAudioClassification, AutoFeatureExtractor, AutoModelForAudioClassification

SR, WIN = 16000, 48000
EMO, TAG = "superb/wav2vec2-base-superb-er", "MIT/ast-finetuned-audioset-10-10-0.4593"  # Apache-2.0, BSD-3


def load(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, dtype=np.float32)
    if p.returncode or len(a) < SR * 2:
        sys.exit(f"{path}: no usable audio (needs 2 s or more). {p.stderr.decode()[:200]}")
    return a.copy()


def prosody(a, w=640, h=160):
    F = np.lib.stride_tricks.sliding_window_view(a, w)[::h]; F = F - F.mean(1, keepdims=True)
    db = 20 * np.log10(np.sqrt((F ** 2).mean(1)) + 1e-6); hann = np.hanning(w)
    ac = np.fft.irfft(np.abs(np.fft.rfft(F * hann, 2048)) ** 2) / (np.fft.irfft(np.abs(np.fft.rfft(hann, 2048)) ** 2) + 1e-9)
    lo, hi = SR // 600, SR // 75; r = ac[:, lo:hi] / (ac[:, :1] + 1e-12); on = db > db.max() - 34
    f = (SR / (r.argmax(1) + lo))[(r.max(1) > .6) & (db > db.max() - 32)]
    edge = np.diff(np.r_[0, on.astype(int), 0]); s, e = np.where(edge == 1)[0], np.where(edge == -1)[0]; gaps = (s[1:] - e[:-1]) * h / SR
    return {"pitch_spread_st": round(float((12 * np.log2(f / np.median(f))).std()), 1) if len(f) else None,
            "sound_pct": round(100 * float(on.mean())), "longest_pause_s": round(float(gaps.max()), 2) if len(gaps) else 0.0}


@torch.no_grad()
def main():
    args = [x for x in sys.argv[1:] if x != "--json"]
    if len(args) < 2: sys.exit(__doc__)
    torch.set_num_threads(max(1, min(4, os.cpu_count() or 1)))
    ef, em = AutoFeatureExtractor.from_pretrained(EMO), AutoModelForAudioClassification.from_pretrained(EMO).eval()
    tf, tm = AutoFeatureExtractor.from_pretrained(TAG), ASTForAudioClassification.from_pretrained(TAG).eval()
    idx = {v[:3].lower(): int(k) for k, v in em.config.id2label.items()}
    music = [i for i, n in tm.config.id2label.items() if n in ("Music", "Musical instrument", "Background music")]
    out = []
    for path in args:
        a = load(path); live, mus, flat = [], [], []
        cut = lambda n: [a[i:i + n] for i in range(0, max(1, len(a) - n // 2), n)]
        for i, c in enumerate(cut(WIN)):
            p = em(**ef(c, sampling_rate=SR, return_tensors="pt")).logits.softmax(-1)[0]; v = float(p[idx["hap"]] + p[idx["ang"]]); live.append(v)
            if v < .4: flat.append(i * WIN // SR)
        for c in cut(10 * SR):
            q = torch.sigmoid(tm(**tf(c, sampling_rate=SR, return_tensors="pt")).logits)[0]; mus.append(float(q[music].max()))
        out.append({"file": os.path.basename(path), "seconds": round(len(a) / SR, 1), "lively": round(float(np.mean(live)), 2),
                    "music_pct": round(100 * float(np.mean(np.array(mus) > .2))), **prosody(a), "flat_at_s": flat})
    if "--json" in sys.argv: print(json.dumps(out, indent=1)); return
    print(f"{'':28}{'lively':>7}{'pitch':>7}{'sound%':>8}{'pause':>7}{'music%':>8}{'sec':>7}")
    for n, d in enumerate(out):
        print(f"{('REF ' if n == 0 else '    ') + d['file'][:23]:28}{d['lively']:>7}{d['pitch_spread_st'] or 0:>7}{d['sound_pct']:>8}{d['longest_pause_s']:>7}{d['music_pct']:>8}{d['seconds']:>7}")
    if max(d["music_pct"] for d in out) > 20: print("WARNING: music detected. It changes these scores; use the voice track alone.")
    for d in out[1:]: print(f"{d['file']}: flat 3 s windows start at {d['flat_at_s'] or 'none'}")


main()
