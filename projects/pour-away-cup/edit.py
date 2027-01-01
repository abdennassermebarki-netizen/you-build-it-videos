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
makes, huh2 = cue("hook","and")-.05, cue("huh","watch")-.05
plas, skin = cue("thirsty","and")-.05, cue("thirsty","so")-.05
short, long = cue("clock","too")-.05, cue("clock","too",2)-.05
extra, stays = cue("pour","the")-.05, cue("pour","but")-.05
look, up, there = cue("trim","look")-.05, cue("lift","lifts"), cue("lift","and",1)-.05
kiln, mold2 = cue("draw","and")-.05, cue("home","with")-.05
LIFT0, LIFT1 = 6.3, 7.35   # the mold starts to rise / the cup is fully visible
SHOT = [
 (0, makes, "9736448", .75, .75+makes*1.1, (.43,.55,FB), (.43,.55,FB)),
 (makes, S["huh"], "9736897", 2.6, 2.6+S["huh"]-makes, (.52,.5,FB), (.52,.5,.27)),
 (S["huh"], huh2, "9736363", 6.0, 6.0+huh2-S["huh"], (.42,.5,.5), (.42,.5,.46)),
 (huh2, S["mix"], "9736322", .5, .5+S["mix"]-huh2, (.5,.5,FB), (.5,.48,.29)),
 (S["mix"], cue("mix","it",1)-.05, "9736326", 8, 8+cue("mix","it",1)-S["mix"], (.5,.5,FB), (.5,.6,.28)),
 (cue("mix","it",1)-.05, S["sieve"]+1.6, "9736230", 1, 1+S["sieve"]+1.65-cue("mix","it",1), (.55,.5,FB), (.55,.5,.28)),
 (S["sieve"]+1.6, S["fill"], "9736230", 8, 8+S["fill"]-S["sieve"]-1.6, (.45,.5,.62), (.47,.5,.56)),
 (S["fill"], S["thirsty"], "9736345", 24, 24+(S["thirsty"]-S["fill"])*2, (.4,.5,FB), (.4,.55,.3)),
 (S["thirsty"], plas, "9736317", 12, 12+(plas-S["thirsty"])*1.5, (.5,.5,.62), (.5,.5,.56)),
 (plas, skin, "9736342", 30, 30+(skin-plas)*2, (.48,.6,FB), (.5,.65,.28)),
 (skin, S["clock"], "9736366", 2.2, 2.2+(S["clock"]-skin), (.5,.5,.6), (.5,.5,.5)),
 (S["clock"], short, "9736322", .3, .3+short-S["clock"], (.5,.55,FB), (.5,.7,.2)),
 (short, long, "9736361", 4, 4+long-short, (.52,.6,.46), (.56,.66,.4)),
 (long, S["pour"], "9736361", 9, 9+S["pour"]-long, (.45,.5,.62), (.45,.5,.58)),
 (S["pour"], stays, "9736448", .55, .55+min(3.0, stays-S["pour"]), (.36,.55,.5), (.38,.5,.46)),
 (stays, S["drip"], "9736363", 7.4, 7.4+(S["drip"]-stays)*.9, (.54,.4,FB), (.54,.35,.26)),
 (S["drip"], S["trim"], "9736442", 3.2, 3.2+(S["trim"]-S["drip"])*1.2, (.5,.5,.5), (.55,.5,.44)),
 (S["trim"], look, "9736391", 19.5, 19.5+(look-S["trim"])*1.3, (.46,.5,.5), (.46,.5,.46)),
 (look, S["lift"], "9736391", 25.4, 25.4+(S["lift"]-look)*1.25, (.62,.5,.5), (.62,.5,.44)),
 (S["lift"], up, "9736859", LIFT0-(up-S["lift"]), LIFT0, (.49,.5,FB), (.48,.5,.28)),
 (up, there, "9736859", LIFT0, LIFT1, (.48,.5,.28), (.48,.5,.28)),
 (there, S["shrink"], "9736859", LIFT1, LIFT1+(S["shrink"]-there), (.48,.5,.28), (.46,.55,.22)),
 (S["shrink"], S["again"], "9736859", 12.5, 12.5+(S["again"]-S["shrink"])*.9, (.47,.55,FB), (.44,.55,.24)),
 (S["again"], S["draw"], "9736300", 3.6, 3.6+(S["draw"]-S["again"])*1.1, (.6,.55,.6), (.6,.55,.54)),
 (S["draw"], kiln, "9736881", 15, 15+(kiln-S["draw"])*1.6, (.5,.5,FB), (.5,.55,.28)),
 (kiln, S["home"], "9732951", 7.2, 7.2+S["home"]-kiln, (.42,.5,.62), (.45,.5,.56)),
 (S["home"], mold2, "9736882", .4, .4+mold2-S["home"], (.45,.5,.52), (.45,.5,.46)),
 (mold2, S["ask"], "9736342", 56, 56+(S["ask"]-mold2)*1.5, (.5,.5,.6), (.5,.5,.54)),
 (S["ask"], S["loop"], "9736897", .2, .2+S["loop"]-S["ask"], (.52,.5,FB), (.52,.5,.27)),
 (S["loop"], DUR+1, "9736363", 4.6, 4.6+DUR-S["loop"], (.42,.45,.5), (.42,.5,.44)),
]
SHOT = [(*s[:5], *[(c[0], c[1], min(c[2], z) if c[2] < .45 else c[2]) for c, z in zip(s[5:], (FB, FB-.02))]) for s in SHOT]   # nearly full views fill the screen
CUTS = [s[0] for s in SHOT[1:]]
STEP = [(S["mix"], S["fill"], "1  MIX AND STRAIN"), (S["fill"], S["clock"], "2  FILL THE MOLD"), (S["clock"], S["pour"], "3  WAIT"), (S["pour"], S["trim"], "4  POUR IT OUT"), (S["trim"], S["lift"], "5  TRIM THE EDGE"), (S["lift"], there, "6  LIFT THE MOLD")]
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
DARK = {"9736859", "9736881", "9736882", "9736391", "9736322", "9736897", "9736300", "9736345", "9736442"}
def grade(im, c):   # the source is flat and hazy: set the blacks, lift the mids, add contrast and colour
    a = np.asarray(im).astype(np.float32)/255; a = np.clip((a-.07)*(1.42 if c in DARK else 1.22), 0, 1)**(.82 if c in DARK else .95); a = a*a*(3-2*a)*.6+a*.4
    a = np.clip(a*np.array([1.0,1.0,.97], np.float32), 0, 1); g = a.mean(2, keepdims=True); return Image.fromarray((np.clip(g+(a-g)*1.08, 0, 1)*255).astype(np.uint8))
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
KEY = {"away","cup","backwards","watch","wet","milkshake","lump","molds","mold","plaster","thirsty","skin","clock","thin","thick","bucket","stays","flips","trims","clean","moment","lifts","there","slides","best","color","kiln","home","drink","stare"}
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
    s = next(x for x in SHOT if x[0] <= t < x[1]); u = min(1, (t-s[0])/(min(s[1], DUR)-s[0])); e = ease(u) if s[2] != "9736859" else u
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
    ev = [(makes, "pop", .35), (huh2, "impact", .3), (short, "marker", .2), (up, "whoosh", .35), (there, "chime", .35), (S["ask"], "pop", .3)] + [(a, "whoosh", .22) for a, _, _ in STEP[:-1]] + [(a+.12, "pop", .3) for a, _, _ in STEP]
    json.dump([dict(t=round(max(0, a), 3), sfx=s, gain=g) for a, s, g in ev], open("out/events.json", "w"))
    subprocess.run([sys.executable, "../../core/audio/mix_master.py", "--duration", str(DUR), "--bgm", "bento_warm", "--bgm-gain", "0.22", "--events-json", "out/events.json", "--voice", "voice_studio.wav", "--out", "out/mix.wav"], check=True, stdout=subprocess.DEVNULL)
    ps = [subprocess.Popen([sys.executable, __file__, sys.argv[1]], env={**os.environ, "PART": str(k)}) for k in range(K)]
    assert not any([p.wait() for p in ps]); open("out/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","out/l.txt","-i","out/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-t",str(n/FPS),"-movflags","+faststart",sys.argv[1]], check=True)
