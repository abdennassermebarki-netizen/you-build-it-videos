"""python edit.py <out.mp4> | python edit.py <sheet.png> t1,t2,...   (frames/<clip>/%04d.jpg extracted from clips/)"""
import json, subprocess, sys, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS, U = 1080, 1920, 30, 12          # U: camera units are 1/320 of the 4K width
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
def cue(i, w, n=0): return [t for x, t in L[i]["words"] if x.lower().strip(".,?'") == w][n]
S = {k: L[k]["start"]-.07 for k in L}
A, B, C, E, F, G, K_, M = "5125497", "5135468", "5135472", "5135473", "5135469", "5135465", "5135470", "5135466"
N = {c: len(os.listdir(f"frames/{c}")) for c in (A, B, C, E, F, G, K_, M)}
surp, he2, looks, lov = cue("tease","about")-.05, cue("bro","he")-.07, cue("mom","looks")-.1, cue("alone","suddenly")-.05
dad2, tb, bec, rep = cue("dad","and")-.05, L["give"]["end"], cue("end","because")-.07, L["payoff"]["end"]-.3
# start, end, clip, src0, src1, camera (cx, cy, width) from -> to. width 101 fills the screen; wider views sit on a blurred backdrop
SHOT = [
 (0, 1.2, A, .6, 1.5, (212,82,94), (212,80,86)),
 (1.2, S["tease"], A, 1.5, 2.5, (212,66,70), (210,64,64)),
 (S["tease"], surp, K_, 4.4, 5.9, (160,90,316), (176,96,262)),
 (surp, S["bro"], G, 5.0, 6.6, (228,84,101), (228,72,80)),
 (S["bro"], he2, A, .1, 1.2, (170,90,160), (176,90,146)),
 (he2, S["face"], A, 2.75, 4.0, (170,90,101), (165,90,94)),
 (S["face"], S["mom"], A, 9.0, 10.2, (188,84,84), (212,62,56)),
 (S["mom"], looks, M, .2, 1.3, (182,90,101), (186,90,97)),
 (looks, S["alone"], M, 1.4, 2.6, (196,66,86), (198,58,72)),
 (S["alone"], lov, E, 1.55, 2.95, (206,84,101), (200,72,84)),
 (lov, S["dad"], B, 5.9, 7.1, (212,66,94), (216,62,84)),
 (S["dad"], dad2, F, .2, 1.6, (78,90,112), (88,90,104)),
 (dad2, S["give"], F, 2.5, 4.5, (160,90,316), (160,90,268)),
 (S["give"], tb, C, .95, 2.05, (160,90,204), (158,90,194)),
 (tb, S["payoff"], C, 2.05, 4.0, (158,90,194), (157,90,170)),
 (S["payoff"], rep, C, 1.15, 3.35, (205,90,101), (116,78,84)),
 (rep, S["end"], C, 3.35, 4.3, (116,78,84), (108,72,76)),
 (S["end"], bec, F, 7.2, 8.6, (150,90,300), (150,90,262)),
 (bec, DUR+1, A, .2, 1.9, (212,86,101), (212,79,82)),      # runs into the first frame: the last word starts the first sentence again
]
SHOT[-1] = (bec, DUR, A, .25, .6, (212,86,101), (212,82,94))
WHIP = {S["tease"]: 1, S["bro"]: -1, S["mom"]: 1, S["alone"]: -1, S["dad"]: 1, S["end"]: -1}      # story moves to a new person -> fast pan
CUTS = [s[0] for s in SHOT[1:-1] if s[0] not in (tb, rep, *WHIP)]
ease = lambda u: u*u*(3-2*u)
def grade(im):
    a = np.asarray(im).astype(np.float32)/255; a = np.clip((a-.02)*1.05, 0, 1); a = a*a*(3-2*a)*.28+a*.72
    a = np.clip(a*np.array([1.03,1.0,.955], np.float32), 0, 1); g = a.mean(2, keepdims=True); return np.clip(g+(a-g)*1.12, 0, 1)
@functools.lru_cache(14)
def src(c, i): return Image.open(f"frames/{c}/{min(max(i,0), N[c]-1)+1:04d}.jpg").convert("RGB")
def view(c, st, cx, cy, w):
    q = st*25; i = int(q); a = q-i; w *= U; h = w*H/W; full = h <= 2162; oh = H if full else round(2160*W/w)
    if full: x0 = min(max(cx*U-w/2, 0), 3840-w); y0 = min(max(cy*U-h/2, 0), max(0, 2160-h)); box = (x0, y0, x0+w, min(2160, y0+h))
    else: x0 = min(max(cx*U-w/2, 0), 3840-w); y0 = 0; box = (x0, 0, x0+w, 2160)
    f = src(c, i).resize((W, oh), Image.BICUBIC, box=box)
    if a > .04: f = Image.blend(f, src(c, i+1).resize((W, oh), Image.BICUBIC, box=box), a)
    if full: return Image.fromarray((grade(f)*255).astype(np.uint8)), (x0, y0, W/w, 0)
    bg = src(c, i).resize((108, 192), Image.BILINEAR, box=(x0+w/2-607, 0, x0+w/2+607, 2160)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    can = Image.fromarray((grade(bg)*.66*255).astype(np.uint8)); top = 780-oh//2
    sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).rectangle((0, top-6, W, top+oh+22), fill=120); can.paste((0,0,0), (0,0), sh.filter(ImageFilter.GaussianBlur(22)))
    can.paste(Image.fromarray((grade(f)*255).astype(np.uint8)), (0, top)); return can, (x0, 0, W/w, top)
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(400)
def font(s, f="Inter-Black.otf"): return ImageFont.truetype(FD+f, s)
YEL, WHT = (255,218,58), (255,255,255)
KEY = {"won't","anyone","someone","surprise","brother","pushes","away","face","mom","own","loves","dad","doesn't","watch","hand","nobody","fed","turn"}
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
def ring(im, cx, cy, r, p, al):
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov); n = int(64*min(1, p))+1
    pts = [(cx+r*1.1*(1+.05*math.sin(i*.21))*math.cos(-1.9+i*.103), cy+r*(1+.04*math.cos(i*.17))*math.sin(-1.9+i*.103)) for i in range(n)]
    if n > 1: d.line(pts, fill=(255,52,52,int(255*al)), width=13, joint="curve")
    im.paste(ov, (0, 0), ov)
def heart(im, cx, cy, s, al):
    z = 2; n = int(s*2.6); o = Image.new("RGBA", (n*z, n*z)); d = ImageDraw.Draw(o)
    P = lambda q: [(n*z/2+q*z*s/17*16*math.sin(v)**3, n*z/2-q*z*s/17*(13*math.cos(v)-5*math.cos(2*v)-2*math.cos(3*v)-math.cos(4*v))) for v in np.linspace(0, 2*math.pi, 90)]
    d.polygon(P(1.14), fill=(255,255,255,int(255*al))); d.polygon(P(1), fill=(255,62,84,int(255*al))); o = o.resize((n, n), Image.LANCZOS); im.paste(o, (int(cx-n/2), int(cy-n/2)), o)
HAND = [(.95,172,135),(1.4,150,130),(1.6,133,102),(2.0,121,96),(2.4,116,91)]; fed = cue("payoff","fed")
def face(c, i, cx, cy, r):
    f = src(c, i).crop([int(v*U) for v in (cx-r, cy-r, cx+r, cy+r)]).resize((148, 148), Image.LANCZOS); return Image.fromarray((grade(f)*255).astype(np.uint8))
WHO = [("BROTHER", (C, 29, 157, 66, 20), cue("bro","away")+.25), ("MOM", (G, 59, 91, 89, 28), cue("mom","way")+.2), ("DAD", (C, 29, 85, 70, 32), tb+(3.45-2.05)/(4.0-2.05)*(S["payoff"]-tb)+.08)]
DISC = None
def tracker(im, t):                                          # who gets a yes? the open question that is only answered near the end
    global DISC
    a, z = S["tease"]+.45, cue("payoff","fed")-.05
    if not a < t < z: return
    if DISC is None: DISC = [face(*w[1]) for w in WHO]
    al = min(1, (z-t)/.2, max(0, (lov-t)/.12, (t-S["dad"]+.05)/.12)); lay = Image.new("RGBA", (W, 330)); d = ImageDraw.Draw(lay)
    for j, (nm, _, when) in enumerate(WHO):
        q = t-a-j*.13
        if q <= 0: continue
        pop = 1-math.exp(-q*11)*math.cos(q*19); q2 = t-when; done = q2 > 0; yes = j == 2; act = {0: S["bro"] <= t < S["mom"], 1: S["mom"] <= t < S["alone"], 2: t >= S["dad"]}[j]
        r = int(74*pop*(1.12+.03*math.sin(t*7) if act else 1)); cx, cy = W//2+(j-1)*232, 118
        if r < 6: continue
        col = (62,205,110) if done and yes else (255,64,64) if done else YEL if act else WHT
        d.ellipse((cx-r-9, cy-r-9, cx+r+9, cy+r+9), fill=col); f = DISC[j].resize((2*r, 2*r), Image.BICUBIC); m = Image.new("L", (4*r, 4*r)); ImageDraw.Draw(m).ellipse((0, 0, 4*r-1, 4*r-1), fill=255)
        if done and not yes: f = ImageEnhance.Color(f).enhance(.15); f = ImageEnhance.Brightness(f).enhance(.62)
        lay.paste(f, (cx-r, cy-r), m.resize((2*r, 2*r), Image.LANCZOS))
        d.text((cx, 232), nm, font=font(34, "Inter-ExtraBold.otf"), fill=WHT, anchor="mm", stroke_width=6, stroke_fill=(16,14,20))
        if done and not yes:
            g = 46*(1+.9*math.exp(-q2*16)); [d.line((cx-g, cy-g*s_, cx+g, cy+g*s_), fill=(255,64,64), width=19) for s_ in (1, -1)]
        else:
            b = (cx+52, cy+48); k = 1+(.8*math.exp(-q2*14) if done else 0); R = 31*k; d.ellipse((b[0]-R, b[1]-R, b[0]+R, b[1]+R), fill=(62,205,110) if done else (16,14,20))
            if done: d.line([(b[0]-14*k, b[1]+1), (b[0]-4*k, b[1]+12*k), (b[0]+15*k, b[1]-11*k)], fill=WHT, width=9, joint="curve")
            else: d.text(b, "?", font=font(42), fill=YEL, anchor="mm")
    if al <= 0: return
    if al < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*al)))
    im.paste(lay, (0, 178), lay)
def base(s, t):
    u = min(1, max(0, (t-s[0])/(min(s[1], DUR)-s[0]))); lin = s[2] == A and s[0] in (0, bec); e = u if lin else ease(u); cam = [a+(b-a)*e for a, b in zip(s[5], s[6])]
    for c0 in CUTS:
        if s[0] <= c0 <= t < c0+.2: cam[2] *= 1-.06*(1-(t-c0)/.2)**2
    st = s[3]+(s[4]-s[3])*u; return (st, *view(s[2], st, *cam))
def frame(t):
    n = next(i for i, x in enumerate(SHOT) if x[0] <= t < x[1]); s = SHOT[n]; st, im, (x0, y0, k, top) = base(s, t); P = lambda x, y: ((x*U-x0)*k, (y*U-y0)*k+top)
    for c0, sg in WHIP.items():
        if abs(t-c0) < .13:
            m = n if t >= c0 else n+1; a, b = (base(SHOT[m-1], t)[1], im) if t >= c0 else (im, base(SHOT[m], t)[1]); p = (t-c0+.13)/.26; p = p*p*(3-2*p)
            pair = Image.new("RGB", (2*W, H)); pair.paste(a if sg > 0 else b, (0, 0)); pair.paste(b if sg > 0 else a, (W, 0)); o = int(W*(p if sg > 0 else 1-p)); q = np.asarray(pair).astype(np.float32)
            B_ = max(1, int(150*math.sin(math.pi*p))); im = Image.fromarray((sum(q[:, np.clip(np.arange(W)+o+int((j/8-.5)*B_), 0, 2*W-1)] for j in range(9))/9).astype(np.uint8))
    tr = cue("give","watch")
    if tr < t < tb+.35:
        hx, hy = (np.interp(st, [h[0] for h in HAND], [h[j] for h in HAND]) for j in (1, 2)); ring(im, *P(hx, hy), 78, (t-tr)/.35, min(1, (tb+.35-t)/.25))
    for j, (dx, dl, sz) in enumerate([(840, 0, 74), (960, .22, 46), (735, .4, 38)]):
        q = t-fed-dl
        if 0 < q < 1.4 and t < S["end"]-.13: pop = 1+.35*math.exp(-q*9)*math.sin(q*22); heart(im, W-dx+14*math.sin(q*3+j), 345-q*70, max(6, sz*min(1, q/.12)*pop), min(1, (1.4-q)/.4))
    tracker(im, t); caption(im, t); return im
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
