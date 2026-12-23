"""finish.py framesdir fps out.mp4 [W H] : grade, captions, audio"""
import sys, json, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, fps, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; WW, HH = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1080, 1920)
VO = .35; W = [dict(w, start=w["start"] + VO, end=w["end"] + VO) for w in json.load(open("../croc-build/words.json"))]
clean = lambda w: "".join(c for c in w.lower() if c.isalpha() or c == "'")
KEY = set("zebra drinking underwater see breathe eyes nose top snorkel mouth river throat flap slams shut strong strongest bite crush bone wait hour slow heart beats teeth tooth breaks back fifty crocodile no god".split())
C = []; i = 0
while i < len(W):
    c = [W[i]]
    if i + 1 < len(W) and W[i + 1]["scene"] == W[i]["scene"] and not W[i]["w"][-1] in ".,?!" and len(clean(W[i]["w"])) + len(clean(W[i + 1]["w"])) <= 9: c.append(W[i + 1])
    C.append(c); i += len(c)
F = "/tmp/claude-0/s/991423776420/scratchpad/ArchivoBlack.ttf"; k = WW / 1080; cache = {}
def capt(j, sc):
    key = (j, round(sc, 2))
    if key in cache: return cache[key]
    c = C[j]; f = ImageFont.truetype(F, int(84 * k * sc)); ws = ["".join(ch for ch in w["w"].upper() if ch.isalnum() or ch in "'?") for w in c]; sp = f.getlength(" "); L = [f.getlength(w) for w in ws]; x = WW / 2 - (sum(L) + sp * (len(ws) - 1)) / 2; y = HH * .725
    im = Image.new("RGBA", (WW, HH)); sh = Image.new("RGBA", (WW, HH)); d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh)
    for w, l, o in zip(ws, L, c):
        ds.text((x + 4 * k, y + 7 * k), w, font=f, fill=(0, 0, 0, 170), anchor="lm", stroke_width=int(9 * k), stroke_fill=(0, 0, 0, 170)); d.text((x, y), w, font=f, fill=(255, 212, 38) if clean(o["w"]) in KEY else (255, 255, 255), anchor="lm", stroke_width=max(1, int(8 * k)), stroke_fill=(8, 8, 10)); x += l + sp
    r = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * k)), im); bb = r.getbbox(); r = (r.crop(bb), bb[:2]); cache[key] = r; return r
files = sorted(f for f in os.listdir(src) if f.endswith(".png")); p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WW}x{HH}", "-r", str(fps), "-i", "-", "-i", "mix.wav", "-af", "volume=-0.5dB", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for f in files:
    t = int(f[:-4]) / fps; im = Image.open(f"{src}/{f}").convert("RGB")
    if im.size != (WW, HH): im = im.resize((WW, HH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2 * k, 55, 1))
    a = np.asarray(im, np.float32) / 255; l = a @ np.float32([.3, .59, .11]); a = l[..., None] + (a - l[..., None]) * 1.20; a = np.clip(a * 1.04, 0, 1); a = a + .16 * (a * a * (3 - 2 * a) - a); im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    j = [n for n, c in enumerate(C) if c[0]["start"] - .03 <= t]
    if j:
        j = j[-1]; end = C[j][-1]["end"] + (.35 if j + 1 < len(C) else 1.2)
        if t < end: u = min(1, (t - C[j][0]["start"] + .03) / .12); r, pos = capt(j, .86 + .20 * u - .06 * max(0, (u - .6) / .4)); im.paste(r, pos, r)
    t5 = next(w["start"] for w in W if clean(w["w"]) == "fifty" ) - .10; tb = next(w["start"] for w in W if w["scene"] == "built") - .12
    if t5 <= t < tb:
        n = min(50, 10 * (1 + int((t - t5) / .30))); f = ImageFont.truetype(F, int(120 * k * (1 + .12 * max(0, 1 - ((t - t5) % .30) / .10)))); ImageDraw.Draw(im).text((WW / 2, HH * .13), f"×{n}", font=f, fill=(255, 255, 255), anchor="mm", stroke_width=int(9 * k), stroke_fill=(8, 8, 10))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
