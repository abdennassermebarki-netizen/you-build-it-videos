"""One engine, one JSON per Short.
  python short.py <name> sheet            contact sheet of every shot (start / end)
  python short.py <name>                  out/<name>.mp4
Times in the JSON are anchors: "id" (line start), "id.word" (word, "id.word#2" = second one), "id$" (line end), any of them +/- seconds, or "END" (end of the video).
shots: [from, clip, source second, camera from [cx,cy,zoom], camera to, options]; a shot ends where the next one starts.
  options: "whip" 1/-1 (pan into the shot, only when the story moves on), "speed", "punch" (impact zoom on the cut), "neg" (X-ray negative)
Clips are read from $CLIPS/<id>.mp4. Everything drawn depends on t only."""
import json, os, re, subprocess, sys, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import cv2
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); NAME = sys.argv[1]; OUT = f"{HERE}/out/{NAME}"; CLIPS = os.environ["CLIPS"]
J = json.load(open(f"{HERE}/shorts/{NAME}.json")); D = json.load(open(f"{OUT}/timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
norm = lambda s: re.sub(r"[^a-z0-9']", "", s.lower())
def at(x):
    if isinstance(x, (int, float)): return float(x)
    m = re.match(r"^([a-zA-Z0-9_]+)(\$)?(?:\.([a-z0-9']+)(?:#(\d))?)?\s*([+-]\s*[\d.]+)?$", x); assert m, x
    i, e, w, n, d = m.groups(); d = float(d.replace(" ", "")) if d else 0
    if i == "END": return DUR+d
    if w: return [t for q, t in L[i]["words"] if norm(q) == w][int(n or 1)-1]-.06+d
    return (L[i]["end"] if e else L[i]["start"]-.06)+d
FILM0 = J.get("film_clips", {})   # clip name -> second in the film where that clip starts
def source(s):   # a number = second in the clip; "sync" = follow the film dialogue line this shot sits in, so lips match the sound
    if s[2] != "sync": return s[2]-FILM0.get(str(s[1]), 0)
    a = max(0, at(s[0])); l = [x for x in D["lines"] if "film" in x and x["start"]-.1 <= a < x["end"]][-1]; return l["film"][0]+a-l["start"]-FILM0[str(s[1])]
SH = [dict(a=max(0, at(s[0])), clip=str(s[1]), src=source(s), c0=s[3], c1=s[4], **(s[5] if len(s) > 5 else {})) for s in J["shots"]]; SH[0]["a"] = 0
for a, b in zip(SH, SH[1:]+[{"a": DUR}]): a["b"] = b["a"]; assert a["b"]-a["a"] > .25, (a, "too short")
ease = lambda u: u*u*(3-2*u)
def probe(c):
    q = cv2.VideoCapture(f"{CLIPS}/{c}.mp4"); r = q.get(cv2.CAP_PROP_FPS), int(q.get(cv2.CAP_PROP_FRAME_COUNT)), int(q.get(3)), int(q.get(4)); q.release(); return r
INFO = {c: probe(c) for c in {s["clip"] for s in SH}}
for s in SH:
    f, n, _, _ = INFO[s["clip"]]; e = s["src"]+(s["b"]-s["a"])*s.get("speed", 1); assert e <= n/f+.02, f"{s['clip']} runs out: needs {e:.2f}s of {n/f:.2f}s"
CAPS = {}
@functools.lru_cache(24)
def src(c, i):
    i = min(max(i, 0), INFO[c][1]-1); q = CAPS.setdefault(c, [cv2.VideoCapture(f"{CLIPS}/{c}.mp4"), 0])
    if not 0 <= i-q[1] < 20: q[0].set(cv2.CAP_PROP_POS_FRAMES, i); q[1] = i
    while True:
        ok, fr = q[0].read(); q[1] += 1; assert ok, (c, i)
        if q[1] > i: return cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
LOOK = {**dict(warm=1.03, cool=.96, sat=1.1, gain=1.04, curve=.25), **J.get("look", {})}
x_ = np.arange(256)/255; x_ = np.clip((x_-.015)*LOOK["gain"], 0, 1); x_ = x_*x_*(3-2*x_)*LOOK["curve"]+x_*(1-LOOK["curve"])
LUT = [np.clip(x_*k*255, 0, 255).astype(np.uint8) for k in (LOOK["warm"], 1, LOOK["cool"])]
def grade(a):
    a = np.dstack([LUT[k][a[..., k]] for k in range(3)]); g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); return cv2.addWeighted(a, LOOK["sat"], g, 1-LOOK["sat"], 0)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1-LOOK.get("vig", 0)*np.clip(((XX/W-.5)**2*1.5+(YY/H-.5)**2*1.7)*1.7, 0, 1); VIG = VIG[..., None]
def cinema(im, t):
    if not (LOOK.get("bloom") or LOOK.get("vig") or LOOK.get("grain")): return im
    a = np.asarray(im).astype(np.float32); q = cv2.resize(a, (W//4, H//4), interpolation=cv2.INTER_AREA)
    if LOOK.get("bloom"):
        g = np.clip(q-LOOK.get("thr", 120), 0, 255)*1.6; g = cv2.GaussianBlur(g, (0, 0), 9)*.6+cv2.GaussianBlur(g, (0, 0), 34)*.8; g = cv2.resize(g, (W, H))*np.float32([1.06, .98, .92])*LOOK["bloom"]; a = 255-(255-a)*(255-np.clip(g, 0, 255))/255
    a = a*VIG
    if LOOK.get("grain"): n = np.random.RandomState(int(round(t*FPS))).normal(0, LOOK["grain"], (H//2, W//2)).astype(np.float32); a = a+cv2.resize(n, (W, H))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def base(s, t):
    u = min(1, max(0, (t-s["a"])/(s["b"]-s["a"]))); e = u if s is SH[0] or s is SH[-1] else ease(u); cx, cy, z = [p+(q-p)*e for p, q in zip(s["c0"], s["c1"])]
    q = t-s["a"]
    if 0 <= q < .22: z *= 1+(.16 if s.get("punch") else .05)*(1-q/.22)**2
    f, _, w, h = INFO[s["clip"]]; im = src(s["clip"], int(round((s["src"]+(t-s["a"])*s.get("speed", 1))*f)))
    bw = min(w, h*W/H)/z; bh = bw*H/W; x0 = min(max(cx*w-bw/2, 0), w-bw); y0 = min(max(cy*h-bh/2, 0), h-bh); k = W/bw
    a = grade(cv2.warpAffine(im, np.float32([[k, 0, -x0*k], [0, k, -y0*k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    if s.get("neg"): a = ((255-a)*np.array([.72, .92, 1.0])).astype(np.uint8)   # X-ray look
    return Image.fromarray(a)
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(400)
def font(s, f="Inter-Black.otf"): return ImageFont.truetype(FD+f, s)
YEL, WHT, GRN, RED, INK = (255,218,58), (255,255,255), (62,205,110), (255,72,72), (16,14,20)
KEY = set(J.get("key", [])); CAP = []
SPK = {x["id"]: tuple(x["colour"]) for x in J["lines"] if "colour" in x}; CCOL = []
for l in D["lines"]:
    buf = []; n0 = len(CAP)
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 16): CAP.append(buf); buf = []
        buf.append((w, t))
        if w[-1] in ".,?!": CAP.append(buf); buf = []
    if buf: CAP.append(buf)
    CCOL += [SPK.get(l["id"], WHT)]*(len(CAP)-n0)
CT = [(c[0][1]-.04, min(CAP[i+1][0][1]-.04 if i+1 < len(CAP) else DUR, c[-1][1]+.8), c, CCOL[i]) for i, c in enumerate(CAP)]
def caption(im, t):
    for a, e, c, col in CT:
        if not a <= t < e: continue
        u = min(1, (t-a)/.16); k = 1-.18*(1-u)**2+.06*math.sin(math.pi*u); ws = [x[0].strip(".,").upper() for x in c]
        s = 106; f = font(s); tot = sum(f.getlength(x) for x in ws)+f.getlength(" ")*(len(ws)-1); f = font(max(8, round(min(s, s*930/tot)*k)))
        sp = f.getlength(" "); tot = sum(f.getlength(x) for x in ws)+sp*(len(ws)-1); y = J.get("cap_y", 1390); lay = Image.new("RGBA", (W, 260)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w in ws: d.text((x, 138), w, font=f, fill=(0,0,0,190), anchor="lm", stroke_width=14, stroke_fill=(0,0,0,190)); x += f.getlength(w)+sp
        lay = lay.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        if J.get("glow"):
            gl = Image.new("RGBA", lay.size); d = ImageDraw.Draw(gl); x = W/2-tot/2
            for w, (o, wt) in zip(ws, c): d.text((x, 130), w, font=f, fill=(YEL if norm(o) in KEY else col)+(255,), anchor="lm", stroke_width=8, stroke_fill=(YEL if norm(o) in KEY else col)+(255,)); x += f.getlength(w)+sp
            gl = gl.filter(ImageFilter.GaussianBlur(20)); lay = Image.alpha_composite(lay, gl); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w, (o, wt) in zip(ws, c): d.text((x, 130), w, font=f, fill=YEL if norm(o) in KEY else col, anchor="lm", stroke_width=9, stroke_fill=INK); x += f.getlength(w)+sp
        im.paste(lay, (0, y-130), lay)
# the tracker: a small label at the top that poses the question and only resolves at the payoff. states: [from, small text, big text, colour]
TR = [(at(a), s, b, {"y": YEL, "g": GRN, "r": RED, "w": WHT}[c]) for a, s, b, c in J["tracker"]]; TE = at(J.get("tracker_end", "END"))
def tracker(im, t):
    if not TR or not TR[0][0] <= t < TE: return
    a, s, b, col = [x for x in TR if x[0] <= t][-1]; q = t-a; k = 1+.22*math.exp(-q*9)*math.cos(q*17) if a > TR[0][0] else 1-math.exp(-q*11)*math.cos(q*19)
    m = re.match(r"^timer:(.+)$", b)                    # timer:<anchor it stops at>
    if m: b = f"0:{max(0, min(t, at(m[1]))-TR[0][0]):04.1f}"
    f1, f2 = font(36, "Inter-ExtraBold.otf"), font(62); w = int(max(f1.getlength(s), f2.getlength(b))+110); lay = Image.new("RGBA", (w+40, 200)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((20, 20, w+20, 180), 56, fill=INK+(228,), outline=col, width=7); d.text((w/2+20, 66), s, font=f1, fill=WHT, anchor="mm"); d.text((w/2+20, 124), b, font=f2, fill=col, anchor="mm")
    k = max(.05, k); lay = lay.resize((int(lay.width*k), int(200*k)), Image.BICUBIC); al = min(1, (TE-t)/.18)
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*al)))
    im.paste(lay, (W//2-lay.width//2, J.get("track_y", 270)-lay.height//2), lay)
def card(im, t):
    for a, b, s, x in J.get("cards", []):
        a, b = at(a), at(b)
        if not a <= t < b: continue
        q = t-a; k = max(.05, 1-math.exp(-q*12)*math.cos(q*18)); f1, f2 = font(38, "Inter-ExtraBold.otf"), font(92); w = int(max(f1.getlength(s), f2.getlength(x))+120); lay = Image.new("RGBA", (w+80, 310)); d = ImageDraw.Draw(lay)
        d.rounded_rectangle((40, 40, w+40, 270), 60, fill=(255,255,255,235)); lay = lay.filter(ImageFilter.GaussianBlur(14)); d = ImageDraw.Draw(lay); d.rounded_rectangle((40, 40, w+40, 270), 60, fill=(246,246,250,250))
        d.text((90, 98), s, font=f1, fill=(120,120,130), anchor="lm"); d.text((90, 190), x, font=f2, fill=(18,16,22), anchor="lm"); lay = lay.resize((int(lay.width*k), int(310*k)), Image.BICUBIC); im.paste(lay, (W//2-lay.width//2, J.get("card_y", 760)-lay.height//2), lay)
def frame(t):
    n = next(i for i, s in enumerate(SH) if s["a"] <= t < s["b"] or i == len(SH)-1); im = base(SH[n], t)
    for m in range(max(1, n), min(len(SH), n+2)):
        sg, c0 = SH[m].get("whip"), SH[m]["a"]
        if sg and abs(t-c0) < .13:
            a, b = base(SH[m-1], t), base(SH[m], t); p = ease((t-c0+.13)/.26); pair = np.concatenate([np.asarray(a), np.asarray(b)] if sg > 0 else [np.asarray(b), np.asarray(a)], 1); o = int(W*(p if sg > 0 else 1-p)); B = max(1, int(150*math.sin(math.pi*p)))
            im = Image.fromarray(cv2.blur(np.pad(pair, ((0,0),(B,B),(0,0)), "edge"), (B, 1))[:, B+o:B+o+W])
    im = cinema(im, t); card(im, t)
    if J.get("note") and at(J["note"][1]) <= t < at(J["note"][2]): ImageDraw.Draw(im).text((W//2, 1560), J["note"][0], font=font(30, "Inter-Bold.otf"), fill=(225,225,225), anchor="mm", stroke_width=3, stroke_fill=INK)
    tracker(im, t); caption(im, t); return im
if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "sheet":
        ts = [x for s in SH for x in (s["a"]+min(.3, (s["b"]-s["a"])*.4), s["b"]-.16)]; c = 12; sh = Image.new("RGB", (c*182, math.ceil(len(ts)/c)*336)); d = ImageDraw.Draw(sh)
        for n, t in enumerate(ts): sh.paste(frame(t).resize((180, 320)), (n % c*182, n//c*336+14)); d.text((n % c*182+2, n//c*336+1), f"{t:.2f}s #{n//2+1}", fill="yellow")
        sh.save(f"{OUT}/sheet.png"); print(NAME, f"{DUR:.2f}s {len(SH)} shots, longest {max(s['b']-s['a'] for s in SH):.2f}s"); sys.exit()
    n = int(DUR*FPS); K = 4
    if os.environ.get("PART"):
        k = int(os.environ["PART"]); cv2.setNumThreads(1); p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","2","-preset","fast","-crf","17","-pix_fmt","yuv420p",f"{OUT}/p{k}.mp4"], stdin=subprocess.PIPE)
        for i in range(n*k//K, n*(k+1)//K): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    ps = [subprocess.Popen([sys.executable, __file__, NAME], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any([p.wait() for p in ps]); open(f"{OUT}/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/l.txt","-i",f"{OUT}/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-t",str(n/FPS),"-movflags","+faststart",f"{HERE}/out/{NAME}.mp4"], check=True); print("done", NAME)
