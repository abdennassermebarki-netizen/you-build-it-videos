"""python edit.py <out.mp4> | python edit.py <sheet.png> t1,t2,...   Clips: Pexels ids in clips/. First run: python edit.py frames"""
import json, subprocess, sys, math, functools, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, SW, SH = 1080, 1920, 30, 3641, 1920
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
FR = os.environ.get("FRAMES", "out/frames")
def cue(i, w, n=0): return [t for x, t in L[i]["words"] if x.lower().strip(".,?'") == w][n]
S = {k: L[k]["start"]-.07 for k in L}
FB = .2966   # crop width (share of the source) that fills the screen; wider views sit on a blurred backdrop
# start, end, clip, src0, src1, camera (cx, cy, width) from -> to
frm, bolt = cue("but","from")-.05, cue("drill","that's")-.05
tr, line, undo = cue("trace","traces")-.05, cue("cut","he")-.05, cue("cut","because")-.05
mask, sud, runs, turn = cue("cut","gloves")-.05, cue("off","suddenly")-.05, cue("sand","so")-.05, cue("sand","turning")-.05
this, signs, shoes, name = cue("hand","this")-.05, cue("sign","then")-.05, cue("grip","so")-.05, cue("grip","and")-.05
SHOT = [
 (0, S["but"], "4889077", 5.0, 9.6, (.47,.56,.27), (.425,.6,.17)),
 (S["but"], frm, "4888939", 9.5, 9.5+frm-S["but"], (.5,.5,.6), (.5,.5,.56)),
 (frm, S["blank"], "4888841", 12.3, 12.3+S["blank"]-frm, (.42,.55,.8), (.42,.55,.74)),
 (S["blank"], S["drill"], "4889117", 4.6, 9.0, (.62,.5,.6), (.6,.5,.52)),
 (S["drill"], bolt, "4889118", .3, .3+bolt-S["drill"], (.52,.5,FB), (.54,.5,.27)),
 (bolt, S["trace"], "4888936", 3.4, 3.4+S["trace"]-bolt, (.56,.5,FB), (.58,.5,.27)),
 (S["trace"], tr, "4889117", 18.3, 18.3+tr-S["trace"], (.55,.5,.5), (.55,.5,.46)),
 (tr, S["cut"], "4889117", 24.4, 24.4+S["cut"]-tr, (.52,.6,FB), (.5,.6,.25)),
 (S["cut"], mask, "4888940", 1.5, 1.5+mask-S["cut"], (.72,.5,FB), (.7,.5,.27)),
 (mask, line, "4888935", 4.2, 4.2+(line-mask)*1.7, (.5,.45,FB), (.5,.4,.26)),
 (line, undo, "4888841", 26, 26+(undo-line)*1.3, (.32,.5,.6), (.3,.5,.54)),
 (undo, S["off"], "4889140", 56, 56+S["off"]-undo, (.42,.5,FB), (.42,.55,.26)),
 (S["off"], sud, "4888867", 27.4, 27.4+(sud-S["off"])*1.4, (.42,.5,.62), (.44,.5,.56)),
 (sud, S["sand"], "4889082", .1, .1+(S["sand"]-sud), (.62,.5,.56), (.6,.5,.52)),
 (S["sand"], runs, "4888871", 5.2, 5.2+runs-S["sand"], (.4,.65,.24), (.44,.7,.2)),
 (runs, turn, "4889082", 15.0, 15.0+(turn-runs), (.56,.5,.52), (.56,.5,.48)),
 (turn, S["hand"], "4889082", 19.0, 19.0+S["hand"]-turn, (.58,.5,FB), (.6,.5,.27)),
 (S["hand"], this, "4888905", 6.0, 6.0+(this-S["hand"])*1.2, (.4,.55,.6), (.4,.55,.54)),
 (this, S["blow"], "4889151", 5.0, 5.0+(S["blow"]-this)*1.2, (.5,.5,FB), (.46,.5,.28)),
 (S["blow"], S["sign"], "4889110", 14.9, 14.9+S["sign"]-S["blow"], (.5,.5,FB), (.49,.5,.28)),
 (S["sign"], cue("sign","he")-.05, "4888939", 2, 2+cue("sign","he")-S["sign"], (.47,.5,FB), (.45,.55,.27)),
 (cue("sign","he")-.05, signs, "4889077", .4, .4+(signs-cue("sign","he"))*1.3, (.46,.6,.24), (.46,.62,.2)),
 (signs, S["grip"], "4889077", 9.6, 11.3, (.42,.6,.17), (.425,.64,.12)),
 (S["grip"], shoes, "4625096", 2.2, 2.2+shoes-S["grip"], (.38,.5,FB), (.38,.5,FB)),
 (shoes, name, "4730923", 11.6, 11.6+name-shoes, (.46,.5,FB), (.46,.5,FB)),
 (name, S["ride"], "4889077", 12.2, 12.2+(S["ride"]-name)*1.05, (.5,.55,.4), (.5,.55,.36)),
 (S["ride"], S["ask"], "4730922", 2.6, 2.6+S["ask"]-S["ride"], (.45,.5,.62), (.5,.5,.58)),
 (S["ask"], DUR+1, "4888903", 1.6, 1.6+DUR-S["ask"], (.36,.5,FB), (.36,.5,FB)),
]
SHOT = [(*s[:5], *[(c[0], c[1], min(c[2], z) if c[2] < .45 else c[2]) for c, z in zip(s[5:], (FB, FB-.02))]) for s in SHOT]   # nearly full views fill the screen
CUTS = [s[0] for s in SHOT[1:]]
STEP = [(S["blank"], S["drill"], "1  PRESS THE WOOD"), (S["drill"], S["trace"], "2  DRILL THE HOLES"), (S["trace"], S["cut"], "3  TRACE THE SHAPE"), (S["cut"], S["sand"], "4  CUT IT OUT"), (S["sand"], S["hand"], "5  SAND THE EDGES"), (S["hand"], S["blow"], "6  SMOOTH BY HAND"), (S["blow"], S["sign"], "7  BLOW OFF THE DUST"), (S["sign"], S["grip"], "8  SIGN IT"), (S["grip"], S["ride"], "9  ADD GRIP TAPE")]
def extract():
    need = {}
    for s in SHOT: a, b = need.get(s[2], (99, 0)); need[s[2]] = (min(a, s[3]), max(b, s[4]))
    def one(c):
        a, b = need[c]; os.makedirs(f"{FR}/{c}", exist_ok=True); n0 = int(a*24)
        subprocess.run(["ffmpeg","-v","error","-y","-threads","1","-ss",str(n0/24),"-t",str(b-a+.5),"-i",f"clips/{c}.mp4","-vf",f"fps=24,scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}","-q:v","3","-start_number",str(n0),f"{FR}/{c}/%04d.jpg"], check=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(one, need))
@functools.lru_cache(12)
def src(c, i):
    while not os.path.exists(f"{FR}/{c}/{i:04d}.jpg"): i -= 1; assert i >= 0, c
    return Image.open(f"{FR}/{c}/{i:04d}.jpg").convert("RGB")
ease = lambda u: u*u*(3-2*u)
RIDE = {"4625096", "4730923", "4730922"}   # already bright and colourful
def grade(im, c):   # the workshop is dark and cool: lift it, warm it, add contrast
    if c in RIDE: return im
    a = np.asarray(im).astype(np.float32)/255; a = np.clip((a-.03)*1.12, 0, 1)**.76; a = a*a*(3-2*a)*.55+a*.45
    a = np.clip(a*np.array([1.05,1.0,.8 if c == "4888867" else .94], np.float32), 0, 1); g = a.mean(2, keepdims=True); return Image.fromarray((np.clip(g+(a-g)*1.25, 0, 1)*255).astype(np.uint8))
def view(c, st, cx, cy, w):
    q = st*24; i = int(q); a = q-i; cw = w*SW; ch = cw*H/W; full = ch <= SH+4; ch = min(ch, SH); oh = H if full else round(ch*W/cw)
    x0 = min(max(cx*SW-cw/2, 0), SW-cw); y0 = min(max(cy*SH-ch/2, 0), SH-ch); box = (x0, y0, x0+cw, y0+ch)
    get = lambda j: src(c, j).resize((W, oh), Image.BICUBIC, box=box); f = get(i)
    if a > .04: f = Image.blend(f, get(i+1), a)
    f = grade(f, c)
    if full: return f
    bg = src(c, i).resize((108, 192), Image.BILINEAR, box=(max(0,cx*SW-540), 0, min(SW,cx*SW+540), SH)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC)
    can = grade(bg, c).point(lambda v: int(v*.6)); top = 800-oh//2; can.paste(f, (0, top)); return can
FD = "/usr/share/fonts/opentype/inter/"
@functools.lru_cache(400)
def font(s, f="Inter-Black.otf"): return ImageFont.truetype(FD+f, s)
YEL, WHT = (255,218,58), (255,255,255)
KEY = {"nobody","this","glued","curve","holes","wheels","traces","scary","gloves","mask","slowly","undo","skateboard","rough","sanding","smooth","breath","gone","secret","number","size","signs","grip","tape","disappears","name","hiding","honest","ride","wall"}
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
    s = next(x for x in SHOT if x[0] <= t < x[1]); u = min(1, (t-s[0])/(min(s[1], DUR)-s[0])); e = ease(u) if s[2] not in RIDE else u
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
    ev = [(0, "marker", .4), (frm, "impact", .3), (line, "whoosh", .25), (signs, "marker", .35), (name, "whoosh", .3), (S["ride"], "chime", .2), (S["ask"], "pop", .3)] + [(a, "whoosh", .22) for a, _, _ in STEP] + [(a+.12, "pop", .3) for a, _, _ in STEP]
    json.dump([dict(t=round(max(0, a), 3), sfx=s, gain=g) for a, s, g in ev], open("out/events.json", "w"))
    subprocess.run([sys.executable, "../../core/audio/mix_master.py", "--duration", str(DUR), "--bgm", "bento_warm", "--bgm-gain", "0.22", "--events-json", "out/events.json", "--voice", "voice_studio.wav", "--out", "out/mix.wav"], check=True, stdout=subprocess.DEVNULL)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1]], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any([p.wait() for p in ps]); open("out/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","out/l.txt","-i","out/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(n/FPS),"-movflags","+faststart",sys.argv[1]], check=True)
