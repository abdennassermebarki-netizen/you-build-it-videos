"""python edit.py <out.mp4> | python edit.py <sheet.png> t1,t2,...   Clips: Pexels ids in clips/. First run: python edit.py frames"""
import json, subprocess, sys, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, SW, SH = 1080, 1920, 30, 3414, 1920
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
FR = os.environ.get("FRAMES", "out/frames")
def cue(i, w, n=0): return [t for x, t in L[i]["words"] if x.lower().strip(".,?'") == w][n]
S = {k: L[k]["start"]-.07 for k in L}
FB = .3163   # crop width (share of the source) that fills the screen; wider views sit on a blurred backdrop
# start, end, clip, src0, src1, camera (cx, cy, width) from -> to
up, down, called, skip = cue("center","squeezes"), cue("center","then"), cue("center","this"), cue("center","skip")
neck, lift, look = cue("shape","to",1)-.05, cue("wire","and")-.05, cue("why","look")-.05
ou, he2 = cue("pull","he")-.05, cue("clay","he")-.05
SHOT = [
 (0, S["half"], "6610714", 0, 4.05, (.33,.5,FB), (.43,.5,FB)),
 (S["half"], S["promise"], "6610714", 2.9, 4.5, (.43,.5,.56), (.44,.5,.52)),
 (S["promise"], S["clay"], "6610553", 9.5, 13.7, (.46,.5,FB), (.43,.5,.29)),
 (S["clay"], he2, "6610724", 0, he2-S["clay"], (.2,.5,FB), (.2,.5,.29)),
 (he2, S["wedge"], "6610724", 2.4, 2.4+S["wedge"]-he2, (.22,.5,.5), (.24,.5,.46)),
 (S["wedge"], S["wedge"]+2.3, "6610558", 0, 2.4, (.64,.5,FB), (.66,.5,.3)),
 (S["wedge"]+2.3, S["wedge"]+4.2, "6610558", 4.2, 6.2, (.78,.5,FB), (.74,.5,FB)),
 (S["wedge"]+4.2, S["stick"], "6610562", 4, 4+S["stick"]-S["wedge"]-4.2, (.6,.5,FB), (.6,.5,.3)),
 (S["stick"], S["center"], "6610726", 0, 4.6, (.5,.5,.42), (.5,.5,.36)),
 (S["center"], down, "6610554", 2.0, 10.0, (.56,.5,FB), (.55,.5,FB)),
 (down, called, "6610554", 11.6, 15.4, (.55,.5,FB), (.55,.5,.3)),
 (called, skip, "6610713", 2.5, 2.5+(skip-called)*1.2, (.5,.5,.44), (.5,.5,.4)),
 (skip, S["open"], "6610559", 11, 11+S["open"]-skip, (.52,.5,.4), (.52,.5,.34)),
 (S["open"], S["pull"], "6610559", 20.6, 23.6, (.5,.55,.4), (.5,.6,.34)),
 (S["pull"], ou, "6610565", 0, 5.2, (.47,.5,.4), (.5,.5,.36)),
 (ou, S["shape"], "6610552", 3.6, 3.6+(S["shape"]-ou)*1.15, (.53,.5,FB), (.53,.5,FB)),
 (S["shape"], neck, "6610564", 8.0, 8.0+(neck-S["shape"]), (.42,.5,FB), (.44,.5,.29)),
 (neck, S["wire"], "6610557", 0.3, 0.3+(S["wire"]-neck), (.66,.5,.36), (.62,.5,.32)),
 (S["wire"], lift, "6610550", 0, 1.95, (.5,.5,.5), (.5,.5,.46)),
 (lift, S["why"], "6610550", 4.0, 6.7, (.49,.5,FB), (.45,.5,FB)),
 (S["why"], look, "6610714", 7.5, 7.5+look-S["why"], (.5,.5,.42), (.5,.5,.4)),
 (look, S["even"], "6610714", 8.7, 8.7+(S["even"]-look)*.55, (.52,.45,.3), (.5,.4,.27)),
 (S["even"], S["end"], "6610714", 10.0, 14.2, (.52,.5,FB), (.63,.5,FB)),
 (S["end"], S["ask"], "6610560", 0.2, 0.2+S["ask"]-S["end"], (.36,.5,.56), (.36,.5,.5)),
 (S["ask"], DUR+1, "6610714", .6, 3.75, (.35,.5,FB), (.43,.5,FB)),
]
SHOT = [(*s[:5], *[(c[0], c[1], min(c[2], z) if c[2] < .45 else c[2]) for c, z in zip(s[5:], (FB, FB-.02))]) for s in SHOT]   # nearly full views fill the screen
CUTS = [s[0] for s in SHOT[1:]]
STEP = [(S["clay"], S["wedge"], "1  CUT THE CLAY"), (S["wedge"], S["stick"], "2  KNEAD IT"), (S["stick"], S["center"], "3  STICK IT DOWN"), (S["center"], S["open"], "4  CENTER IT"),
        (S["open"], S["pull"], "5  OPEN IT"), (S["pull"], S["shape"], "6  PULL THE WALL"), (S["shape"], S["wire"], "7  SHAPE IT"), (S["wire"], S["why"], "8  CUT IT FREE"), (S["even"], S["end"], "THE WALL TEST"), (S["end"], S["ask"], "9  DRY AND FIRE")]
def extract():
    need = {}
    for s in SHOT: a, b = need.get(s[2], (99, 0)); need[s[2]] = (min(a, s[3]), max(b, s[4]))
    def one(c):
        a, b = need[c]; os.makedirs(f"{FR}/{c}", exist_ok=True); n0 = int(a*25)
        subprocess.run(["ffmpeg","-v","error","-y","-threads","1","-ss",str(n0/25),"-t",str(b-a+.5),"-i",f"clips/{c}.mp4","-vf",f"scale={SW}:{SH}","-q:v","3","-start_number",str(n0),f"{FR}/{c}/%04d.jpg"], check=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, need))
@functools.lru_cache(12)
def src(c, i):
    while not os.path.exists(f"{FR}/{c}/{i:04d}.jpg"): i -= 1; assert i >= 0, c
    return Image.open(f"{FR}/{c}/{i:04d}.jpg").convert("RGB")
ease = lambda u: u*u*(3-2*u)
def grade(im):   # the source is pale and cool: add contrast, warmth and colour
    a = np.asarray(im).astype(np.float32)/255; a = np.clip((a-.05)*1.08, 0, 1); a = a*a*(3-2*a)*.45+a*.55
    a = np.clip(a*np.array([1.045,1.0,.93], np.float32), 0, 1); g = a.mean(2, keepdims=True); return Image.fromarray((np.clip(g+(a-g)*1.3, 0, 1)*255).astype(np.uint8))
def view(c, st, cx, cy, w):
    q = st*25; i = int(q); a = q-i; cw = w*SW; ch = cw*H/W; full = ch <= SH+4; ch = min(ch, SH); oh = H if full else round(ch*W/cw)
    x0 = min(max(cx*SW-cw/2, 0), SW-cw); y0 = min(max(cy*SH-ch/2, 0), SH-ch); box = (x0, y0, x0+cw, y0+ch)
    get = lambda j: src(c, j).resize((W, oh), Image.BICUBIC, box=box); f = get(i)
    if a > .04: f = Image.blend(f, get(i+1), a)
    f = grade(f)
    if full: return f
    bg = src(c, i).resize((108, 192), Image.BILINEAR, box=(max(0,cx*SW-540), 0, min(SW,cx*SW+540), SH)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    can = grade(bg).point(lambda v: int(v*.6)); top = 800-oh//2; can.paste(f, (0, top)); return can
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(400)
def font(s, f="Inter-Black.otf"): return ImageFont.truetype(FD+f, s)
YEL, WHT = (255,218,58), (255,255,255)
KEY = {"vase","watch","sliced","half","purpose","end","why","yourself","block","clay","presses","rolls","air","smooth","middle","sticks","squeezes","cone","centering","wobble","hole","magic","inside","outside","taller","belly","neck","wire","free","gently","edge","check","wall","even","thick","crack","survive","slowly","kiln","honest"}
CAP = []
for l in D["lines"]:
    buf = []
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 14): CAP.append(buf); buf = []
        buf.append((w, t))
        if w[-1] in ".,?": CAP.append(buf); buf = []
    if buf: CAP.append(buf)
CT = [(c[0][1]-.04, min(CAP[i+1][0][1]-.04 if i+1 < len(CAP) else DUR-.2, c[-1][1]+.7), c) for i, c in enumerate(CAP)]
def caption(im, t):
    for a, e, c in CT:
        if not a <= t < e: continue
        u = min(1, (t-a)/.16); k = 1-.18*(1-u)**2+.06*math.sin(math.pi*u); ws = [x[0].strip(".,").upper() for x in c]
        s = 104; f = font(s); tot = sum(f.getlength(x) for x in ws)+f.getlength(" ")*(len(ws)-1); s = min(s, s*900/tot); f = font(max(8, round(s*k)))
        sp = f.getlength(" "); tot = sum(f.getlength(x) for x in ws)+sp*(len(ws)-1); y = 1400
        lay = Image.new("RGBA", (W, 260)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w in ws: d.text((x, 138), w, font=f, fill=(0,0,0,190), anchor="lm", stroke_width=14, stroke_fill=(0,0,0,190)); x += f.getlength(w)+sp
        lay = lay.filter(ImageFilter.GaussianBlur(7)); d = ImageDraw.Draw(lay); x = W/2-tot/2
        for w, (o, wt) in zip(ws, c):
            d.text((x, 130), w, font=f, fill=YEL if o.lower().strip(".,?") in KEY else WHT, anchor="lm", stroke_width=9, stroke_fill=(16,14,20)); x += f.getlength(w)+sp
        im.paste(lay, (0, y-130), lay)
def step(im, t):
    for a, e, s in STEP:
        if a <= t < e:
            u = ease(min(1, (t-a)/.25)); f = font(50, "Inter-Bold.otf"); w = f.getlength(s)+72; x = W/2-w/2; y = 210-60*(1-u)
            o = Image.new("RGBA", (W, 330)); d = ImageDraw.Draw(o); d.rounded_rectangle((x, y, x+w, y+92), 46, fill=(168,62,31,int(245*u))); d.text((W/2, y+46), s, font=f, fill=(255,255,255,int(255*u)), anchor="mm"); im.paste(o, (0, 0), o)
def frame(t):
    s = next(x for x in SHOT if x[0] <= t < x[1]); u = min(1, (t-s[0])/(min(s[1], DUR)-s[0])); e = ease(u) if s[2] != "6610714" else u
    cam = [a+(b-a)*e for a, b in zip(s[5], s[6])]
    for c0 in CUTS:
        if 0 <= t-c0 < .2: cam[2] *= 1-.04*(1-(t-c0)/.2)**2
    im = view(s[2], s[3]+(s[4]-s[3])*u, *cam); step(im, t); caption(im, t); return im
if __name__ == "__main__":
    if sys.argv[1] == "frames": extract(); sys.exit()
    if len(sys.argv) > 2:
        from concurrent.futures import ProcessPoolExecutor
        ts = [float(x) for x in sys.argv[2].split(",")]; c = 9; sh = Image.new("RGB", (c*212, math.ceil(len(ts)/c)*376))
        with ProcessPoolExecutor(4) as ex:
            for n, f in enumerate(ex.map(frame, ts)): sh.paste(f.resize((210, 373)), (n % c*212, n//c*376))
        sh.save(sys.argv[1]); sys.exit()
    n = int(DUR*FPS); K = 4
    if os.environ.get("PART"):
        k = int(os.environ["PART"]); p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","1","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",f"out/p{k}.mp4"], stdin=subprocess.PIPE)
        for i in range(n*k//K, n*(k+1)//K): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    cut = 3.42*(S["half"])/4.05
    ev = [(cut, "marker", .4), (cut+.25, "impact", .3), (S["half"], "whoosh", .3)] + [(a, "whoosh", .22) for a, _, _ in STEP] + [(a+.12, "pop", .3) for a, _, _ in STEP] + [(lift, "chime", .22), (look, "pop", .3), (S["ask"], "whoosh", .3)]
    json.dump([dict(t=round(max(0, a), 3), sfx=s, gain=g) for a, s, g in ev], open("out/events.json", "w"))
    subprocess.run([sys.executable, "../../core/audio/mix_master.py", "--duration", str(DUR), "--bgm", "bento_warm", "--bgm-gain", "0.22", "--events-json", "out/events.json", "--voice", "voice_studio.wav", "--out", "out/mix.wav"], check=True, stdout=subprocess.DEVNULL)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1]], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any([p.wait() for p in ps]); open("out/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","out/l.txt","-i","out/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(n/FPS),"-movflags","+faststart",sys.argv[1]], check=True)
