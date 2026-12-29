"""python edit.py <out.mp4> | python edit.py <sheet.png> t1,t2,...   (frames/<clip>/%04d.jpg extracted from clips/)"""
import json, subprocess, sys, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, FPS, U = 1080, 1920, 30, 12          # U: camera units are 1/320 of the 4K width
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
def cue(i, w, n=0): return [t for x, t in L[i]["words"] if x.lower().strip(".,?'") == w][n]
S = {k: L[k]["start"]-.07 for k in L}
A, B, C = "5125497", "5135468", "5135472"
N = {c: len(os.listdir(f"frames/{c}")) for c in (A, B, C)}
no2, lov, tb, may, but = cue("no","then"), cue("alone","suddenly"), cue("give","bite")+.35, cue("end","maybe",1)-.07, S["alone"]
# start, end, clip, src0, src1, camera (cx, cy, width) from -> to. width 101 fills the screen; wider views sit on a blurred backdrop
SHOT = [
 (0, S["no"], A, 0, .75, (214,90,101), (212,84,94)),
 (S["no"], no2, A, .75, 2.0, (212,80,84), (206,82,84)),
 (no2, S["face"], A, 2.75, 4.35, (170,90,101), (165,90,94)),
 (S["face"], but, A, 9.0, 10.16, (188,84,84), (212,62,56)),
 (but, lov, B, .25, 2.3, (176,86,101), (170,78,92)),
 (lov, S["dad"], B, 5.9, 7.2, (212,66,94), (216,62,84)),
 (S["dad"], S["give"], C, 0, .95, (160,90,214), (160,90,204)),
 (S["give"], tb, C, .95, 2.05, (160,90,204), (158,90,194)),
 (tb, S["payoff"], C, 2.05, 4.0, (158,90,194), (157,90,186)),
 (S["payoff"], L["payoff"]["end"]-.35, C, 1.15, 3.35, (205,90,101), (116,78,84)),
 (L["payoff"]["end"]-.35, S["end"], C, 3.35, 4.3, (116,78,84), (108,72,76)),
 (S["end"], may, B, 10.7, 12.3, (200,72,98), (202,72,90)),
 (may, DUR+1, C, 4.7, 7.4, (160,90,206), (158,90,182)),
]
CUTS = [s[0] for s in SHOT[1:] if s[0] not in (tb, L["payoff"]["end"]-.35, S["give"])]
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
KEY = {"everyone","pushes","away","plate","face","own","loves","dad","close","look","bite","wouldn't","fed","picky","turn"}
CAP = []
for l in D["lines"]:
    buf = []
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 13): CAP.append(buf); buf = []
        buf.append((w, t))
        if w[-1] in ".,?": CAP.append(buf); buf = []
    if buf: CAP.append(buf)
CT = [(c[0][1]-.04, min(CAP[i+1][0][1]-.04 if i+1 < len(CAP) else DUR-.3, c[-1][1]+.7), c) for i, c in enumerate(CAP)]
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
def frame(t):
    s = next(x for x in SHOT if x[0] <= t < x[1]); u = (t-s[0])/(min(s[1], DUR)-s[0]); u = min(u, 1); e = ease(u)
    cam = [a+(b-a)*e for a, b in zip(s[5], s[6])]
    for c0 in CUTS:
        if 0 <= t-c0 < .2: cam[2] *= 1-.05*(1-(t-c0)/.2)**2
    st = s[3]+(s[4]-s[3])*u; im, (x0, y0, k, top) = view(s[2], st, *cam); P = lambda x, y: ((x*U-x0)*k, (y*U-y0)*k+top)
    tr = cue("give","look")
    if tr < t < tb+.35:
        hx, hy = (np.interp(st, [h[0] for h in HAND], [h[j] for h in HAND]) for j in (1, 2)); ring(im, *P(hx, hy), 78, (t-tr)/.35, min(1, (tb+.35-t)/.25))
    for j, (dx, dl, sz) in enumerate([(840, 0, 74), (960, .22, 46), (735, .4, 38)]):
        q = t-fed-dl
        if 0 < q < 1.7 and t < S["end"]: pop = 1+.35*math.exp(-q*9)*math.sin(q*22); heart(im, W-dx+14*math.sin(q*3+j), 345-q*70, max(6, sz*min(1, q/.12)*pop), min(1, (1.7-q)/.5))
    caption(im, t); return im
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
    ev = [(S["no"],"whoosh",.28),(cue("no","away"),"pop",.4),(cue("no","plate"),"pop",.4),(S["face"],"whoosh",.3),(but,"whoosh",.3),(lov,"chime",.22),(S["dad"],"whoosh",.3),(cue("give","look"),"marker",.35),(tb-.1,"riser",.16),(S["payoff"],"whoosh",.35),(fed,"chime",.42),(fed+.22,"pop",.3),(fed+.4,"pop",.25),(S["end"],"whoosh",.25),(may,"whoosh",.25)]
    json.dump([dict(t=round(max(0, a)+.25, 3), sfx=s, gain=g) for a, s, g in ev], open("out/events.json", "w"))
    subprocess.run([sys.executable, "../../core/audio/mix_master.py", "--duration", str(DUR+.3), "--bgm", "bento_warm", "--bgm-gain", "0.24", "--events-json", "out/events.json", "--voice", "voice_studio.wav", "--out", "out/mix.wav"], check=True, stdout=subprocess.DEVNULL)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1]], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any(p.wait() for p in ps); open("out/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","out/l.txt","-ss","0.25","-i","out/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(n/FPS),"-movflags","+faststart",sys.argv[1]], check=True)
