"""Arabic Shorts engine: one JSON per Short in shorts/.
  python short.py <name> time     voice lines (vo/<id>.wav) -> out/<name>/timing.json + voice.wav (words aligned with Whisper)
  python short.py <name> sound    -> out/<name>/mix.wav
  python short.py <name> sheet    contact sheet of every shot
  python short.py <name>          -> out/<name>.mp4
Folders from the environment: CLIPS, VO (voice.py), MUS, FONTS (OFL fonts), WSP (Whisper model). Clips and voices are not stored in the repo.
Times are anchors: "id", "id$" (end), "id:2" (start of 2nd word), each +/- seconds, or "END". Everything drawn depends on t only."""
import json, os, re, sys, math, subprocess, functools
import numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt, resample_poly
W, H, FPS, SR = 1080, 1920, 30, 48000
HERE = os.path.dirname(os.path.abspath(__file__)); NAME = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else ""
OUT = f"{HERE}/out/{NAME}"; os.makedirs(OUT, exist_ok=True); E = os.environ; J = json.load(open(f"{HERE}/shorts/{NAME}.json"))
strip = lambda s: re.sub("[\u064b-\u0652]", "", s)
def audio(f, a=None, d=None):
    c = ["ffmpeg", "-nostdin", "-v", "error"]+(["-ss", str(a), "-t", str(d)] if a is not None else [])+["-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
if MODE == "time":
    from faster_whisper import WhisperModel
    wm = WhisperModel(E["WSP"], device="cpu", compute_type="int8"); pos, out, T = .05, [np.zeros(int(.05*SR))], []
    for l in J["lines"]:
        if "real" in l: x = audio(f"{E['CLIPS']}/{l['real'][0]}", l["real"][1], l["real"][2]-l["real"][1]); x = sosfilt(butter(2, 110, "hp", fs=SR, output="sos"), x)
        else:
            x = audio(f"{E['VO']}/{l['id']}.{l.get('take', 1)}.wav"); k = np.where(np.abs(x) > .02*np.abs(x).max())[0]; x = x[max(0, k[0]-600):k[-1]+2400]
            sp = l.get("speed", J.get("speed", 1))
            if sp != 1: sf.write(f"{OUT}/_.wav", x, SR); subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",f"{OUT}/_.wav","-af",f"rubberband=tempo={sp}",f"{OUT}/__.wav"], check=True); x = sf.read(f"{OUT}/__.wav")[0]
        x = x/np.sqrt((x[np.abs(x) > .05*np.abs(x).max()]**2).mean())*.12; n = min(240, len(x)//4); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); d = len(x)/SR; toks = strip(l["text"]).split()
        if "real" in l: st = l["caps"]
        else:       # heard words are matched to the script by their share of the letters: robust to spelling differences
            hw = [w for g in wm.transcribe(resample_poly(x, 1, 3).astype(np.float32), language="ar", word_timestamps=True, initial_prompt=strip(l["text"]))[0] for w in g.words]
            hc = np.cumsum([0]+[len(w.word.strip()) for w in hw]); hc = hc/max(hc[-1], 1); ht = [w.start for w in hw]+[hw[-1].end if hw else d]; tc = np.cumsum([0]+[len(z) for z in toks]); st = list(np.interp(tc[:-1]/tc[-1], hc, ht)); st[0] = 0
        T.append(dict(id=l["id"], start=round(pos, 3), end=round(pos+d, 3), words=[[w, round(pos+float(s), 3)] for w, s in zip(toks, st)])); g = l.get("after", .12); out += [x, np.zeros(int(g*SR))]; pos += d+g
    v = np.concatenate(out); sf.write(f"{OUT}/voice.wav", v, SR); json.dump(dict(duration=round(len(v)/SR, 3), lines=T), open(f"{OUT}/timing.json", "w"), ensure_ascii=False, indent=1); print(f"{len(v)/SR:.2f}s", " ".join(f"{t['id']}@{t['start']:.2f}-{t['end']:.2f}" for t in T)); sys.exit()
D = json.load(open(f"{OUT}/timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]; REAL = {l["id"] for l in J["lines"] if "real" in l}
def at(x):
    if isinstance(x, (int, float)): return float(x)
    m = re.match(r"^(\w+)(\$|:\d+)?([+-][\d.]+)?$", x); assert m, x
    i, e, d = m.groups(); d = float(d or 0)
    if i == "END": return DUR+d
    return (L[i]["end"] if e == "$" else L[i]["words"][int(e[1:])-1][1] if e else L[i]["start"])+d
if MODE == "sound":
    N = int(DUR*SR); subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",f"{OUT}/voice.wav","-af","highpass=f=75,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1:g=2,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.6,alimiter=limit=0.89","-ar",str(SR),f"{OUT}/st.wav"], check=True)
    v = sf.read(f"{OUT}/st.wav")[0]; v = np.pad(v, (0, max(0, N-len(v))))[:N]; v = v/np.abs(v).max()*.8; env = np.convolve(np.abs(v), np.ones(5760)/5760, "same"); vr = np.sqrt((v[env > .05]**2).mean()); mix = v.copy()
    duck = 1-.4*np.convolve(np.clip(env/.06, 0, 1), np.ones(7200)/7200, "same"); T_ = np.arange(N)/SR
    for f, src, a, b, db in J["music"]:
        i, j = max(0, int(at(a)*SR)), min(N, int(at(b)*SR)); x = audio(f"{E['MUS']}/{f}.mp3", src, (j-i)/SR+.1)[:j-i]; x = x*vr*10**(db/20)/np.sqrt((x**2).mean()); n = int(.12*SR); x[:480] *= np.linspace(0, 1, 480); x[-n:] *= np.linspace(1, 0, n) if j < N else 1; mix[i:i+len(x)] += x*duck[i:i+len(x)]
    def fx(name):
        if name == "wind": r = np.random.RandomState(3); x = sosfilt(butter(2, [180, 900], "bp", fs=SR, output="sos"), r.normal(size=SR*8)); return x*(.6+.4*np.sin(np.arange(len(x))/SR*1.3))
        if name == "riser": n = int(.9*SR); r = np.random.RandomState(5); x = sosfilt(butter(2, [700, 5000], "bp", fs=SR, output="sos"), r.normal(size=n)); return x*np.linspace(0, 1, n)**2.5
        if name == "pop": n = int(.09*SR); t = np.arange(n)/SR; return np.sin(2*np.pi*(520*t+2600*t*t))*np.exp(-t*38)
        if name == "ding": n = int(.8*SR); t = np.arange(n)/SR; return (np.sin(2*np.pi*1175*t)+.5*np.sin(2*np.pi*2350*t))*np.exp(-t*7)
        x, sr = sf.read(f"{HERE}/../shorts-engine/sfx/{name}.wav", always_2d=True); return resample_poly(x.mean(1), SR, sr)
    for name, w, db, *cut in J["sfx"]:
        x = fx(name); x = x[int(cut[0]*SR):int(cut[1]*SR)].copy() if cut else x.copy(); x = x/np.abs(x).max()*10**(db/20); n = min(len(x)//5, 2400); x[-n:] *= np.linspace(1, 0, n); i = max(0, int(at(w)*SR)); x = x[:N-i]; mix[i:i+len(x)] += x
    sf.write(f"{OUT}/raw.wav", mix/np.abs(mix).max()*.9, SR); subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",f"{OUT}/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ac","2","-ar",str(SR),f"{OUT}/mix.wav"], check=True); print("sound ok"); sys.exit()
cv2.setNumThreads(1)
# shots: [from, clip, source second, [cx, cy, zoom], [cx, cy, zoom], options]; options: full (fills the screen, for sharp stock), h (picture height), speed, punch, whip 1/-1, ring [cx, cy, r, from, to, cross]
SH = [dict(a=max(0, at(s[0])), clip=s[1], src=s[2], c0=s[3], c1=s[4], **(s[5] if len(s) > 5 else {})) for s in J["shots"]]; SH[0]["a"] = 0
for a, b in zip(SH, SH[1:]+[dict(a=DUR)]): a["b"] = b["a"]; assert a["b"]-a["a"] > .3, a
def probe(c): q = cv2.VideoCapture(f"{E['CLIPS']}/{c}.mp4"); return q.get(cv2.CAP_PROP_FPS), int(q.get(7)), int(q.get(3)), int(q.get(4))
INFO = {c: probe(c) for c in {s["clip"] for s in SH}}
for s in SH: f, n, _, _ = INFO[s["clip"]]; e = s["src"]+(s["b"]-s["a"])*s.get("speed", 1); assert e <= n/f+.02, (s["clip"], "runs out", e, n/f)
CAPS = {}
@functools.lru_cache(12)
def src(c, i):
    i = min(max(i, 0), INFO[c][1]-1); q = CAPS.setdefault(c, [cv2.VideoCapture(f"{E['CLIPS']}/{c}.mp4"), 0])
    if not 0 <= i-q[1] < 25: q[0].set(cv2.CAP_PROP_POS_FRAMES, i); q[1] = i
    while True:
        ok, fr = q[0].read(); q[1] += 1; assert ok, (c, i)
        if q[1] > i: return fr
x_ = np.arange(256)/255; x_ = x_*.68+.32*x_*x_*(3-2*x_); LUT = [np.clip(x_*k*255, 0, 255).astype(np.uint8) for k in (.93, 1.0, 1.06)]   # warm look, BGR
def crop(im, cx, cy, z, w, h):
    ih, iw = im.shape[:2]; bw = min(iw, ih*w/h)/z; bh = bw*h/w; x0, y0 = min(max(cx*iw-bw/2, 0), iw-bw), min(max(cy*ih-bh/2, 0), ih-bh); k = w/bw
    return cv2.warpAffine(im, np.float32([[k, 0, -x0*k], [0, k, -y0*k]]), (w, h), flags=cv2.INTER_LANCZOS4 if k > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), (x0, y0, k)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1-.55*np.clip(((XX/W-.5)**2*1.3+(YY/H-.5)**2*1.6)*1.5, 0, 1))[..., None]
def ring(a, s, t, x0, y0, k, oy):
    for cx, cy, r, f0, f1, *cr in s.get("ring", []):
        q = t-s["a"]-f0
        if not 0 <= q or t-s["a"] > f1: continue
        _, _, iw, ih = INFO[s["clip"]]; x, y = int((cx*iw-x0)*k), int((cy*ih-y0)*k+oy); p = 1+.9*math.exp(-q*14)+.03*math.sin(q*9); R = int(r*p); g = np.zeros((H//4, W//4, 3), np.uint8); cv2.circle(g, (x//4, y//4), R//4, (40, 30, 255), 7)
        if cr: d = int(R*.7); cv2.line(g, ((x-d)//4, (y-d)//4), ((x+d)//4, (y+d)//4), (40, 30, 255), 7)
        a = cv2.add(a, cv2.resize(cv2.GaussianBlur(g, (0, 0), 6), (W, H)))
        cv2.circle(a, (x, y), R, (40, 30, 255), 20, cv2.LINE_AA); cv2.circle(a, (x, y), R, (235, 235, 255), 7, cv2.LINE_AA)
        if cr: cv2.line(a, (x-d, y-d), (x+d, y+d), (40, 30, 255), 24, cv2.LINE_AA)
    return a
def base(s, t):
    u = min(1, max(0, (t-s["a"])/(s["b"]-s["a"]))); cx, cy, z = [p+(q-p)*u for p, q in zip(s["c0"], s["c1"])]; q = t-s["a"]
    if 0 <= q < .25: z *= 1+(.2 if s.get("punch") else .06)*(1-q/.25)**2
    f = INFO[s["clip"]][0]; im = src(s["clip"], int(round((s["src"]+max(0, q)*s.get("speed", 1))*f)))
    if s.get("full"): a, (x0, y0, k) = crop(im, cx, cy, z, W, H); oy = 0
    else:           # smaller source: sharp picture in the middle, its own blurred light above and below
        h = s.get("h", 1300); oy = s.get("y", 300); p, (x0, y0, k) = crop(im, cx, cy, z, W, h); p = cv2.addWeighted(p, 1.55, cv2.GaussianBlur(p, (0, 0), 2.2), -.55, 0)
        g = cv2.resize(p, (54, 96), interpolation=cv2.INTER_AREA); g = cv2.GaussianBlur(g, (0, 0), 4); g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC); a = (g*.62).astype(np.float32); m = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1])/110, 0, 1); m = (m*m*(3-2*m))[:, None, None].astype(np.float32); a[oy:oy+h] = a[oy:oy+h]*(1-m)+p*m; a = a.astype(np.uint8)
    a = np.dstack([LUT[i][a[..., i]] for i in range(3)]); g = cv2.resize(a, (W//4, H//4), interpolation=cv2.INTER_AREA).astype(np.float32); g = np.clip(g-150, 0, 255)*1.5; g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 8)*.35+cv2.GaussianBlur(g, (0, 0), 30)*.5, (W, H)); a = 255-(255-a.astype(np.float32))*(255-np.clip(g, 0, 255))/255
    return ring(np.clip(a*VIG, 0, 255).astype(np.uint8), s, t, x0, y0, k, oy)
@functools.lru_cache(300)
def font(s, f="Lalezar-Regular.ttf"): return ImageFont.truetype(f"{E['FONTS']}/{f}", s)
AR = dict(direction="rtl", language="ar"); RED, YEL, WHT, GRN, INK = (255,52,52), (255,214,48), (255,255,255), (66,214,116), (12,10,14)
norm = lambda s: re.sub(r"[^\u0621-\u064a]", "", s); KEY = {norm(k): c for c, ks in J.get("key", {}).items() for k in ks}; COL = dict(r=RED, y=YEL, g=GRN)
CAP = []
for l in D["lines"]:
    buf = []
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 15): CAP.append((l["id"], buf)); buf = []
        buf.append((w, t))
        if w[-1] in "،.!؟:": CAP.append((l["id"], buf)); buf = []
    if buf: CAP.append((l["id"], buf))
CT = [(c[0][1]-.03, min(CAP[i+1][1][0][1]-.03 if i+1 < len(CAP) else DUR, L[l]["end"]+.25), l, c) for i, (l, c) in enumerate(CAP)]
@functools.lru_cache(64)
def cap_img(i):
    _, _, l, c = CT[i]; ws = [re.sub("[،.:]", "", x[0]) for x in c]; q = l in REAL; s = 148; f = font(s); sp = 34; tot = sum(f.getlength(w, **AR) for w in ws)+sp*(len(ws)-1)
    if tot > 940: s = int(s*940/tot); f = font(s); tot = sum(f.getlength(w, **AR) for w in ws)+sp*(len(ws)-1)
    im = Image.new("RGBA", (W, 330)); lay = [Image.new("RGBA", im.size) for _ in range(3)]; x = W/2+tot/2
    for w, (o, _) in zip(ws, c):        # first word on the right
        col = YEL if q else COL.get(KEY.get(norm(o)), WHT); ln = f.getlength(w, **AR)
        ImageDraw.Draw(lay[0]).text((x, 170), w, font=f, fill=col+(255,), anchor="rm", stroke_width=10, stroke_fill=col+(255,), **AR); ImageDraw.Draw(lay[1]).text((x, 178), w, font=f, fill=(0,0,0,220), anchor="rm", stroke_width=18, stroke_fill=(0,0,0,220), **AR)
        ImageDraw.Draw(lay[2]).text((x, 165), w, font=f, fill=INK, anchor="rm", stroke_width=13, stroke_fill=INK, **AR); x -= ln+sp
    x = W/2+tot/2
    for w, (o, _) in zip(ws, c): ImageDraw.Draw(lay[2]).text((x, 165), w, font=f, fill=YEL if q else COL.get(KEY.get(norm(o)), WHT), anchor="rm", **AR); x -= f.getlength(w, **AR)+sp
    for a in (lay[0].filter(ImageFilter.GaussianBlur(24)), lay[1].filter(ImageFilter.GaussianBlur(9)), lay[2]): im = Image.alpha_composite(im, a)
    return im
def put(im, lay, k, cy, al=1.0):
    if k != 1: lay = lay.resize((max(2, int(lay.width*k)), max(2, int(lay.height*k))), Image.BICUBIC)
    if al < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v*al)))
    im.paste(lay, (W//2-lay.width//2, int(cy-lay.height/2)), lay)
# cards at the top: [from, to, small text, big text, colour, number]
@functools.lru_cache(20)
def card_img(i):
    _, _, a, b, c, n = J["cards"][i]; col = COL.get(c, WHT); f1, f2 = font(50), font(92); tw = max(f1.getlength(a, **AR), f2.getlength(b, **AR)); w = int(tw+110+(150 if n else 0)); im = Image.new("RGBA", (w+80, 290)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, w+40, 250), 52, fill=col+(150,)); im = im.filter(ImageFilter.GaussianBlur(16)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 40, w+40, 250), 52, fill=INK+(236,), outline=col, width=7); r = w-10
    if n: d.ellipse((w-120, 80, w+10, 210), fill=col); d.text((w-55, 141), n, font=font(100), fill=INK, anchor="mm", **AR); r = w-150
    d.text((r, 88), a, font=f1, fill=WHT, anchor="rm", **AR); d.text((r, 178), b, font=f2, fill=col, anchor="rm", **AR); return im
def frame(t):
    n = next((i for i, s in enumerate(SH) if s["a"] <= t < s["b"]), len(SH)-1); a = base(SH[n], t)
    for m in range(max(1, n), min(len(SH), n+2)):
        sg, c0 = SH[m].get("whip"), SH[m]["a"]
        if sg and abs(t-c0) < .12:
            p = (t-c0+.12)/.24; p = p*p*(3-2*p); A, B = base(SH[m-1], t), base(SH[m], t); pair = np.concatenate([A, B] if sg > 0 else [B, A], 1); o = int(W*(p if sg > 0 else 1-p)); b = max(1, int(150*math.sin(math.pi*p))); a = cv2.blur(pair, (b, 1))[:, o:o+W]
    fl = max([max(0, 1-(t-s["a"])/.1) for s in SH if s.get("punch") and t >= s["a"]] or [0]); a = cv2.addWeighted(a, 1-.45*fl, np.full_like(a, 255), .45*fl, 0) if fl else a
    im = Image.fromarray(cv2.cvtColor(np.ascontiguousarray(a), cv2.COLOR_BGR2RGB))
    for i, c in enumerate(J.get("cards", [])):
        x, y = at(c[0]), at(c[1])
        if x <= t < y: q = t-x; put(im, card_img(i), 1 if x <= 0 else max(.05, 1-math.exp(-q*12)*math.cos(q*18)), J.get("card_y", 300), min(1, (y-t)/.15))
    for a_, b_, tx in J.get("notes", []):
        if at(a_) <= t < at(b_): ImageDraw.Draw(im).text((W//2, 1665), tx, font=font(38), fill=(225,225,225), anchor="mm", stroke_width=4, stroke_fill=INK, **AR)
    for i, (x, y, l, c) in enumerate(CT):
        if x <= t < y: u = min(1, (t-x)/.15); put(im, cap_img(i), 1-.2*(1-u)**2+.07*math.sin(math.pi*u), J.get("cap_y", 1440))
    return im
if MODE == "sheet":
    ts = [x for s in SH for x in (s["a"]+min(.35, (s["b"]-s["a"])*.4), s["b"]-.14)]; c = 10; sh = Image.new("RGB", (c*242, math.ceil(len(ts)/c)*446)); d = ImageDraw.Draw(sh)
    for n, t in enumerate(ts): sh.paste(frame(t).resize((240, 427)), (n % c*242, n//c*446+16)); d.text((n % c*242+3, n//c*446+2), f"{t:.2f}s #{n//2+1}", fill="yellow")
    sh.save(f"{OUT}/sheet.png"); print(f"{DUR:.2f}s {len(SH)} shots, longest {max(s['b']-s['a'] for s in SH):.2f}s"); sys.exit()
if MODE == "at": frame(float(sys.argv[3])).save(f"{OUT}/f{sys.argv[3]}.png"); sys.exit()
n, K = int(DUR*FPS), 4
if E.get("PART"):
    k = int(E["PART"]); p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-threads","2","-preset","medium","-crf","16","-pix_fmt","yuv420p",f"{OUT}/p{k}.mp4"], stdin=subprocess.PIPE)
    for i in range(n*k//K, n*(k+1)//K): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
ps = [subprocess.Popen([sys.executable, __file__, NAME], env={**E, "PART": str(k)}) for k in range(K)]; assert not any([p.wait() for p in ps]); open(f"{OUT}/l.txt", "w").write("".join(f"file 'p{k}.mp4'\n" for k in range(K)))
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/l.txt","-i",f"{OUT}/mix.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-t",str(n/FPS),"-movflags","+faststart",f"{HERE}/out/{NAME}.mp4"], check=True); print("done", NAME)
