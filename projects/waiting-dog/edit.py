"""python edit.py <out.mp4> | python edit.py <sheet.png> t1,t2,...   (frames/<clip>/%04d.jpg extracted from clips/)"""
import json, subprocess, sys, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS, SF = 1080, 1920, 30, 24000/1001
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
def cue(i, w, n=0): return [t for x, t in L[i]["words"] if x.lower().strip(".,?'") == w][n]
S = {k: L[k]["start"]-.07 for k in L}
CRY, DOG, BOT, HUG, SIT, WAIT, EYE, LOOK, BED, RUN, KISS, MOMS, SLEEP = "7267525 7280808 7267518 7267514 7280799 7280805 7267516 7267527 7280802 7280801 7280817 7280815 7280818".split()
N = {c: len(os.listdir(f"frames/{c}")) for c in (CRY, DOG, BOT, HUG, SIT, WAIT, EYE, LOOK, BED, RUN, KISS, MOMS, SLEEP)}
nope, still, dog1, baby1 = cue("bottle","nope")-.1, cue("hug","still")-.1, cue("wait","the",1)-.07, cue("drink","the")-.07
run2, and2, one, qui, unt = L["watch"]["end"]+.05, cue("payoff","and")-.1, cue("end","one")-.1, cue("end","and")-.1, cue("end","until")-.06
# start, end, clip, src0, src1, camera (cx, cy as 0..1 of the picture, zoom) from -> to
SHOT = [
 (0, .95, CRY, 6.6, 7.55, (.55,.36,1.12), (.54,.34,1.2)),
 (.95, S["tease"], CRY, 7.55, 8.5, (.52,.33,1.6), (.52,.32,1.75)),
 (S["tease"], S["bottle"], DOG, .3, 2.2, (.62,.2,1.5), (.42,.55,1.3)),        # tilt down: baby -> the dog nobody noticed
 (S["bottle"], nope, BOT, 7.1, 8.1, (.45,.38,1.15), (.42,.36,1.25)),
 (nope, S["hug"], BOT, 8.35, 9.6, (.35,.34,1.5), (.33,.32,1.65)),
 (S["hug"], still, HUG, 2.0, 3.2, (.45,.4,1.12), (.42,.38,1.22)),
 (still, S["wait"], SIT, 4.05, 5.2, (.5,.3,1.2), (.48,.3,1.3)),
 (S["wait"], dog1, WAIT, 3.0, 4.0, (.5,.45,1.0), (.6,.48,1.3)),
 (dog1, S["look"], EYE, 1.4, 3.3, (.6,.5,1.0), (.6,.52,1.14)),
 (S["look"], S["drink"], LOOK, 7.9, 9.75, (.55,.5,1.0), (.7,.52,1.55)),
 (S["drink"], baby1, RUN, .8, 1.8, (.5,.45,1.0), (.45,.4,1.1)),
 (baby1, S["watch"], BOT, 3.2, 4.4, (.4,.36,1.25), (.38,.35,1.4)),
 (S["watch"], run2, RUN, 8.75, 9.95, (.45,.46,1.0), (.42,.44,1.12)),
 (run2, S["payoff"], KISS, .3, 2.2, (.42,.42,1.1), (.38,.4,1.32)),
 (S["payoff"], and2, KISS, 4.95, 6.5, (.45,.34,1.45), (.43,.32,1.6)),
 (and2, S["end"], KISS, .5, 2.1, (.36,.4,1.55), (.35,.38,1.8)),
 (S["end"], one, SIT, 6.2, 7.3, (.5,.42,1.02), (.5,.42,1.1)),
 (one, qui, MOMS, 3.0, 4.4, (.5,.48,1.05), (.48,.45,1.2)),
 (qui, unt, SLEEP, 2.0, 3.4, (.48,.5,1.05), (.45,.5,1.25)),
 (unt, DUR, CRY, 6.0, 6.6, (.55,.38,1.04), (.55,.36,1.12)),                   # the baby wakes: runs into the first frame
]
WHIP = {S["bottle"]: 1, S["hug"]: -1, S["wait"]: 1, S["drink"]: -1}
CUTS = [s[0] for s in SHOT[1:-1] if s[0] not in WHIP and s[0] != S["tease"]]
ease = lambda u: u*u*(3-2*u)
def grade(im):
    a = np.asarray(im).astype(np.float32)/255; a = np.clip((a-.02)*1.05, 0, 1); a = a*a*(3-2*a)*.28+a*.72
    a = np.clip(a*np.array([1.03,1.0,.955], np.float32), 0, 1); g = a.mean(2, keepdims=True); return np.clip(g+(a-g)*1.12, 0, 1)
@functools.lru_cache(14)
def src(c, i): return Image.open(f"frames/{c}/{min(max(i,0), N[c]-1)+1:04d}.jpg").convert("RGB")
def view(c, st, cx, cy, z):
    q = st*SF; i = int(q); a = q-i; w, h = 1440/z, 2560/z; x0 = min(max(cx*1440-w/2, 0), 1440-w); y0 = min(max(cy*2560-h/2, 0), 2560-h); box = (x0, y0, x0+w, y0+h)
    if a > .7: i += 1
    f = src(c, i).resize((W, H), Image.BICUBIC, box=box); return Image.fromarray((grade(f)*255).astype(np.uint8))
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(400)
def font(s, f="Inter-Black.otf"): return ImageFont.truetype(FD+f, s)
YEL, WHT = (255,218,58), (255,255,255)
KEY = {"newborn","crying","somebody","mom","bottle","nope","hug","dog","waits","face","finally","watch","kiss","saved","babies","quiet","until"}
CAP = []
for l in D["lines"]:
    buf = []
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 16): CAP.append(buf); buf = []
        buf.append((w, t))
        if w[-1] in ".,?": CAP.append(buf); buf = []
    if buf: CAP.append(buf)
CT = [(c[0][1]-.04, min(CAP[i+1][0][1]-.04 if i+1 < len(CAP) else DUR, c[-1][1]+.7), c) for i, c in enumerate(CAP)]
def caption(im, t):
    for a, e, c in CT:
        if not a <= t < e: continue
        u = min(1, (t-a)/.16); k = 1-.18*(1-u)**2+.06*math.sin(math.pi*u); ws = [x[0].strip(".,").upper() for x in c]
        s = 106; f = font(s); tot = sum(f.getlength(x) for x in ws)+f.getlength(" ")*(len(ws)-1); s = min(s, s*930/tot); f = font(max(8, round(s*k)))
        sp = f.getlength(" "); tot = sum(f.getlength(x) for x in ws)+sp*(len(ws)-1); y = 1390
        lay = Image.new("RGBA", (W, 260)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w in ws: d.text((x, 138), w, font=f, fill=(0,0,0,190), anchor="lm", stroke_width=14, stroke_fill=(0,0,0,190)); x += f.getlength(w)+sp
        lay = lay.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w, (o, wt) in zip(ws, c):
            d.text((x, 130), w, font=f, fill=YEL if o.lower().strip(".,?") in KEY else WHT, anchor="lm", stroke_width=9, stroke_fill=(16,14,20)); x += f.getlength(w)+sp
        im.paste(lay, (0, y-130), lay)
def heart(im, cx, cy, s, al):
    z = 2; n = int(s*2.6); o = Image.new("RGBA", (n*z, n*z)); d = ImageDraw.Draw(o)
    P = lambda q: [(n*z/2+q*z*s/17*16*math.sin(v)**3, n*z/2-q*z*s/17*(13*math.cos(v)-5*math.cos(2*v)-2*math.cos(3*v)-math.cos(4*v))) for v in np.linspace(0, 2*math.pi, 90)]
    d.polygon(P(1.14), fill=(255,255,255,int(255*al))); d.polygon(P(1), fill=(255,62,84,int(255*al))); o = o.resize((n, n), Image.LANCZOS); im.paste(o, (int(cx-n/2), int(cy-n/2)), o)
BITE = run2+.75; saved = cue("payoff","dog")                  # the kiss lands: her lips reach the dog
DISC = None
def waiting(im, t):                                          # runs from the moment we notice the dog until Mom does
    global DISC
    a, z = S["tease"]+1.0, S["end"]-.05
    if not a < t < z: return
    if DISC is None: DISC = Image.fromarray((grade(src(LOOK, 226).crop((790, 1000, 1270, 1480)).resize((150, 150), Image.LANCZOS))*255).astype(np.uint8))
    q, q2 = t-a, t-BITE; ok = q2 > 0; pop = 1-math.exp(-q*11)*math.cos(q*19); k = 1+(.25*math.exp(-q2*9)*math.cos(q2*16) if ok else 0)
    lay = Image.new("RGBA", (700, 210)); d = ImageDraw.Draw(lay); col = (62,205,110) if ok else YEL
    d.rounded_rectangle((60, 28, 640, 182), 77, fill=(16,14,20,225), outline=col, width=7); r = 68; m = Image.new("L", (4*r, 4*r)); ImageDraw.Draw(m).ellipse((0, 0, 4*r-1, 4*r-1), fill=255)
    lay.paste(DISC.resize((2*r, 2*r), Image.BICUBIC), (69, 105-r), m.resize((2*r, 2*r), Image.LANCZOS))
    sec = min(t, BITE)-a; d.text((226, 74), "FINALLY!" if ok else "STILL WAITING", font=font(38, "Inter-ExtraBold.otf"), fill=WHT, anchor="lm")
    d.text((226, 131), f"0:{sec:04.1f}", font=font(66), fill=col, anchor="lm")
    if ok: heart(lay, 560, 118, 34*k, 1)
    s_ = max(.05, pop*k); lay = lay.resize((int(700*s_), int(210*s_)), Image.BICUBIC); al = min(1, (z-t)/.2)
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*al)))
    side = min(1, max(0, (t-still+.12)/.24), max(0, (S["wait"]+.12-t)/.24)); side = side*side*(3-2*side)     # step aside when her face is up there
    im.paste(lay, (W//2-lay.width//2-int(225*side), 235-lay.height//2), lay)
def base(s, t):
    u = min(1, max(0, (t-s[0])/(s[1]-s[0]))); e = u if s[0] in (0, unt) else ease(u); cam = [a+(b-a)*e for a, b in zip(s[5], s[6])]
    for c0 in CUTS:
        if s[0] <= c0 <= t < c0+.2: cam[2] *= 1+.06*(1-(t-c0)/.2)**2
    return view(s[2], s[3]+(s[4]-s[3])*u, *cam)
def frame(t):
    n = next(i for i, x in enumerate(SHOT) if x[0] <= t < x[1]); im = base(SHOT[n], t)
    for c0, sg in WHIP.items():
        if abs(t-c0) < .13:
            m = n if t >= c0 else n+1; a, b = (base(SHOT[m-1], t), im) if t >= c0 else (im, base(SHOT[m], t)); p = (t-c0+.13)/.26; p = p*p*(3-2*p)
            pair = Image.new("RGB", (2*W, H)); pair.paste(a if sg > 0 else b, (0, 0)); pair.paste(b if sg > 0 else a, (W, 0)); o = int(W*(p if sg > 0 else 1-p)); q = np.asarray(pair).astype(np.float32)
            B_ = max(1, int(150*math.sin(math.pi*p))); im = Image.fromarray((sum(q[:, np.clip(np.arange(W)+o+int((j/8-.5)*B_), 0, 2*W-1)] for j in range(9))/9).astype(np.uint8))
    for j, (hx, dl, sz) in enumerate([(300, 0, 74), (190, .22, 46), (420, .4, 40)]):
        q = t-saved-dl
        if 0 < q < 1.4 and t < S["end"]: pop = 1+.35*math.exp(-q*9)*math.sin(q*22); heart(im, hx+14*math.sin(q*3+j), 560-q*90, max(6, sz*min(1, q/.12)*pop), min(1, (1.4-q)/.4))
    waiting(im, t); caption(im, t); return im
if __name__ == "__main__":
    if len(sys.argv) > 2:
        ts = [float(x) for x in sys.argv[2].split(",")]; c = 8; sh = Image.new("RGB", (c*272, math.ceil(len(ts)/c)*484))
        for n, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), (n % c*272, n//c*484))
        sh.save(sys.argv[1]); sys.exit()
    n = int(DUR*FPS); K = 4; ps = []
    if os.environ.get("PART"):
        k = int(os.environ["PART"]); p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","2","-preset","fast","-crf","17","-pix_fmt","yuv420p",f"out/p{k}.mp4"], stdin=subprocess.PIPE)
        for i in range(n*k//K, n*(k+1)//K): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    subprocess.run([os.environ.get("AUDIO_PY", sys.executable), "sound.py"], check=True)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1]], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any(p.wait() for p in ps); open("out/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","out/l.txt","-i","out/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(n/FPS),"-movflags","+faststart",sys.argv[1]], check=True)
