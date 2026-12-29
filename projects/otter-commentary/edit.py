"""Commentary edit of source.webm: python edit.py <out.mp4> [t1,t2,... for stills]"""
import json, subprocess, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
D = json.load(open("timing.json")); L = {x["id"]: x for x in D["lines"]}; DUR = D["duration"]
def cue(i, w): return next(t for x, t in L[i]["words"] if x.lower().strip(".,?'").startswith(w))
raw = subprocess.run(["ffmpeg","-v","error","-i","source.webm","-vf","fps=30,format=gray","-f","rawvideo","-"], capture_output=True, check=True).stdout
SRC = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080)
S = {k: L[k]["start"]-.06 for k in L}
ease = lambda u: u*u*(3-2*u)
# out-time keys -> source time, and camera (centre x, centre y, view height in source px); "|" cuts share a time
b, w3 = cue("shape","look"), cue("rule","you")
SHOT = [ # start, end, src0, src1, cam0, cam1
 (0, S["shape"], 0, 1.5, (400,850,1090), (430,860,880)),
 (S["shape"], b+.02, 1.5, 1.6, (430,860,880), (430,860,870)),
 (b+.02, b+.42, 1.6, 1.62, (430,860,870), (262,712,500)),
 (b+.42, S["eyes"], 1.62, 1.95, (262,712,500), (262,712,430)),
 (S["eyes"], cue("eyes","and"), 2.5, 3.9, (300,640,620), (300,640,470)),
 (cue("eyes","and"), S["rule"], 3.9, 5.05, (300,650,470), (430,740,640)),
 (S["rule"], w3-.05, 5.05, 5.3, (560,855,620), (560,855,480)),
 (w3-.05, S["heist"], 5.3, 5.75, (440,800,860), (440,800,700)),
 (S["heist"], L["heist"]["end"]+.0, 5.75, 6.75, (430,830,800), (420,850,960)),
 (L["heist"]["end"], S["replay"], 6.75, 9.0, (420,850,960), (420,880,1080)),
 (S["replay"], cue("replay","and"), 6.15, 7.7, (400,820,700), (420,860,620)),
 (cue("replay","and"), S["stare"], 7.7, 8.95, (430,870,760), (430,890,960)),
 (S["stare"], cue("stare","you")-.08, 9.15, 9.9, (480,820,860), (495,815,560)),
 (cue("stare","you")-.08, cue("stare","you")+.1, 9.9, 9.92, (495,815,560), (505,808,330)),
 (cue("stare","you")+.1, DUR+1, 9.92, 10.3, (505,808,330), (505,808,300)),
]
CUTS = [S["eyes"], S["rule"], w3-.05, S["replay"], S["stare"]]
def shot(t):
    s = next(x for x in SHOT if x[0] <= t < x[1]); u = (t-s[0])/(s[1]-s[0]); e = ease(u)
    return s[2]+(s[3]-s[2])*u, [a+(c-a)*e for a, c in zip(s[4], s[5])]
# duotone: cold shadows, slightly warm highlights
g = np.linspace(0, 1, 256); c = np.clip((g-.03)*1.22, 0, 1)**.86; c = c*c*(3-2*c)*.45+c*.55
LUT = np.stack([6+c*243, 11+c*233, 27+c*203], 1)
yy, xx = np.mgrid[0:H, 0:W]; VIG = np.clip(1.08-.62*(((xx-W/2)/(W*.85))**2+((yy-H*.47)/(H*.68))**2), .25, 1)[..., None].astype(np.float32)
FD = "/usr/share/fonts/opentype/inter/"; font = lambda s, f="Inter-Black.otf": ImageFont.truetype(FD+f, int(s))
YEL, WHT = (255,214,40), (255,255,255)
KEY = {"otter","dinner","behind","watching","glowing","eyes","closer","predators","not","steal","raccoon","again","gone","stares","saw","that","right"}
CAP = []
for l in D["lines"]:
    buf = []
    def flush():
        if buf: CAP.append(buf[:]); buf.clear()
    for w, t in l["words"]:
        if buf and (len(buf) == 3 or len(" ".join(x[0] for x in buf)+w) > 13): flush()
        buf.append((w, t))
        if w[-1] in ".,?": flush()
    flush()
CAPT = [(c[0][1]-.03, min(CAP[i+1][0][1]-.03 if i+1 < len(CAP) else DUR-.35, c[-1][1]+.75), c) for i, c in enumerate(CAP)]
def caption(im, t):
    for a, e, c in CAPT:
        if not a <= t < e: continue
        k = 1+.16*max(0, 1-(t-a)/.11); s = 104; ws = [x[0].strip(".,").upper() if x[0] != "like..." else "LIKE..." for x in c]
        f = font(s); sp = f.getlength(" "); tot = sum(f.getlength(x) for x in ws)+sp*(len(ws)-1)
        if tot > 920: s = s*920/tot
        f = font(s*k); sp = f.getlength(" "); tot = sum(f.getlength(x) for x in ws)+sp*(len(ws)-1); x = W/2-tot/2; d = ImageDraw.Draw(im)
        for w, (o, wt) in zip(ws, c):
            d.text((x+5, 1345+8), w, font=f, fill=(0,0,0), anchor="lm", stroke_width=15, stroke_fill=(0,0,0))
            x += f.getlength(w)+sp
        x = W/2-tot/2
        for w, (o, wt) in zip(ws, c):
            d.text((x, 1345), w, font=f, fill=YEL if o.lower().strip(".,?") in KEY else WHT, anchor="lm", stroke_width=11, stroke_fill=(0,0,0)); x += f.getlength(w)+sp
def ring(im, cx, cy, rx, ry, p, col=(255,52,52)):
    if p <= 0: return
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov); n = int(64*min(1, p))+1
    pts = [(cx+rx*(1+.05*math.sin(i*.21))*math.cos(-1.9+i*.103), cy+ry*(1+.04*math.cos(i*.17))*math.sin(-1.9+i*.103)) for i in range(n)]
    if len(pts) > 1: d.line(pts, fill=(0,0,0,120), width=24, joint="curve"); d.line(pts, fill=col+(255,), width=14, joint="curve")
    im.paste(ov, (0, 0), ov)
EYES = [(2.5,214,618),(3.0,238,614),(3.5,268,622),(4.0,315,634),(4.5,362,640),(5.0,398,688)]
def frame(t):
    st, (cx, cy, h) = shot(t); q = min(st*30, len(SRC)-1.001); i = int(q); a = q-i
    if t < 1: h *= 1
    for c0 in CUTS:
        if 0 <= t-c0 < .16: h *= 1-.07*(1-(t-c0)/.16)       # small punch on every cut
    hit = L["heist"]["end"]+.25; sh = 9*max(0, 1-abs(t-hit)/.45)
    h = min(h, 1090); w = h*W/H; cx += sh*math.sin(t*71); cy += sh*math.cos(t*83)
    x0 = min(max(cx-w/2, 0), 1080-w); y0 = min(max(cy-h/2, 251), 1341-h); k = W/w
    X0, Y0, X1, Y1 = int(x0), int(y0), min(1080, int(x0+w)+2), min(1344, int(y0+h)+2)
    f = SRC[i, Y0:Y1, X0:X1].astype(np.float32)*(1-a)+SRC[min(i+1, len(SRC)-1), Y0:Y1, X0:X1]*a
    im = Image.fromarray(f.astype(np.float32), "F").resize((W, H), Image.BICUBIC, box=(x0-X0, y0-Y0, min(x0-X0+w, X1-X0), min(y0-Y0+h, Y1-Y0)))
    v = np.asarray(im); rgb = LUT[np.clip(v, 0, 255).astype(np.uint8)]*VIG
    fl = max([0]+[1-(t-c0)/.1 for c0 in CUTS if 0 <= t-c0 < .1]); rgb = rgb+(255-rgb)*.38*fl
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); P = lambda x, y: ((x-x0)*k, (y-y0)*k)
    tw = cue("shape","something")
    if tw-.1 < t < S["eyes"]: ring(im, *P(262,712), 100*k, 78*k, (t-tw+.1)/.3)
    tg = cue("eyes","glowing")
    if tg < t < cue("eyes","and")+.9:
        ex, ey = np.interp(st, [e[0] for e in EYES], [e[1] for e in EYES]), np.interp(st, [e[0] for e in EYES], [e[2] for e in EYES]); ring(im, *P(ex-5, ey-3), 44*k, 38*k, (t-tg)/.3)
    d = ImageDraw.Draw(im)
    if S["replay"] <= t < S["stare"]:
        d.rounded_rectangle((70,250,350,330), 18, fill=(235,40,45)); d.polygon([(100,290),(126,270),(126,310)], fill=WHT); d.polygon([(126,290),(152,270),(152,310)], fill=WHT); d.text((168,291), "REPLAY", font=font(38,"Inter-ExtraBold.otf"), fill=WHT, anchor="lm")
    caption(im, t)
    d.text((W/2, 1580), "Footage: Smithsonian / SERC, CC BY 3.0", font=font(25,"Inter-SemiBold.otf"), fill=(205,208,216), anchor="mm", stroke_width=3, stroke_fill=(0,0,0))
    return im
if len(sys.argv) > 2:
    ts = [float(x) for x in sys.argv[2].split(",")]; c = 8; sh = Image.new("RGB", (c*272, math.ceil(len(ts)/c)*484))
    for n, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), (n % c*272, n//c*484))
    sh.save(sys.argv[1]); sys.exit()
ev = [(.02,"sub_drop",.5),(b,"whoosh",.55),(cue("shape","something"),"marker",.7),(S["eyes"],"sub_drop",.65),(cue("eyes","glowing"),"radar_ping",.4),(S["rule"]-1.7,"riser",.3),(S["rule"],"shutter",.5),(w3-.05,"stamp",.6),
      (S["heist"]+.6,"riser",.35),(L["heist"]["end"]+.1,"whoosh",.9),(L["heist"]["end"]+.35,"stamp",.6),(L["heist"]["end"]+1.1,"whoosh",.8),(S["replay"],"glitch",.4),(cue("replay","straight"),"whoosh",.5),(cue("replay","gone"),"pop",.7),(S["stare"],"shutter",.45),(cue("stare","you")-.08,"whoosh",.55),(cue("stare","right")+.35,"chime",.35)]
os.makedirs("out", exist_ok=True); json.dump([dict(t=round(max(0, a)+.25, 3), sfx=s, gain=g_) for a, s, g_ in ev], open("out/events.json", "w"))
subprocess.run([sys.executable, "../../core/audio/mix_master.py", "--duration", str(DUR+.3), "--bgm", "docu_drone", "--bgm-gain", "0.3", "--events-json", "out/events.json", "--voice", "voice.wav", "--out", "out/mix.wav"], check=True, stdout=subprocess.DEVNULL)
VO = .25  # mix_master delays the voice by 0.25 s, so trim that from the mix head
p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-ss",str(VO),"-i","out/mix.wav","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t",str(DUR),"-movflags","+faststart",sys.argv[1]], stdin=subprocess.PIPE)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex:
    for im in ex.map(lambda n: frame(n/FPS).tobytes(), range(int(DUR*FPS))): p.stdin.write(im)
p.stdin.close(); p.wait()
