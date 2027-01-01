"""frames + lesson graphics + sound -> 1080x1920 mp4:  lesson_finish.py lesson01 FRAMES SOUND.wav OUT.mp4   (or: lesson_finish.py lesson01 test IMAGE t OUT.png)"""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np, lesson
EP = sys.argv[1]; T = lesson.load(EP); W, H = 1080, 1920; DARK, YEL, CREAM, PINK = "#2a1838", "#ffd34d", "#fffaf0", "#ff6f91"; FT = os.path.join(lesson.HERE, "font/LilitaOne.ttf"); C = {}
def font(s): s = round(s); return C.setdefault(s, ImageFont.truetype(FT, s))
def ease(u): u = max(0, min(1, u)); return 1 + 1.9 * (u - 1) ** 3 + .9 * (u - 1) ** 2                      # settles with a little bounce
def seg(s):                                                                                              # "a *b* c" -> [(a, 0), (b, 1), (c, 0)]
    return [(p, i % 2) for i, p in enumerate(s.split("*")) if p]
def words(d, cx, y, s, sz, k=1.):
    """centred lines; key words yellow"""
    for j, ln in enumerate(s.split("|")):
        z = sz * k; ps = seg(ln); w = sum(font(z).getlength(p) for p, _ in ps)
        if w > 940: z *= 940 / w; w = 940
        f = font(z); st = round(z * .13); yy = y + j * sz * 1.12
        for off, fill_ in ((z * .07, None), (0, 1)):
            for pas in (0, 1):                                                                           # outlines first so neighbours never cover letters
                x = cx - sum(f.getlength(p) for p, _ in ps) / 2
                for p, hi in ps:
                    if pas == 0: d.text((x, yy + off), p, font=f, anchor="lm", fill=DARK, stroke_width=st, stroke_fill=DARK)
                    elif fill_: d.text((x, yy), p, font=f, anchor="lm", fill=YEL if hi else CREAM)
                    x += f.getlength(p)
def pill(d, x, y, parts, sz):
    x0 = x
    for txt, bg, fg in parts:
        w = font(sz).getlength(txt) + sz * 1.0; d.rounded_rectangle((x0 - 6, y - 6, x0 + w + 6, y + sz * 1.55 + 6), sz * .5, fill=DARK); d.rounded_rectangle((x0, y, x0 + w, y + sz * 1.55), sz * .42, fill=bg); d.text((x0 + w / 2, y + sz * .78), txt, font=font(sz), anchor="mm", fill=fg); x0 += w + 10
def mic(d, x, y, s):
    for g, c in ((9, DARK), (0, CREAM)):
        d.rounded_rectangle((x - s * .26 - g, y - s * .62 - g, x + s * .26 + g, y + s * .18 + g), s * .3, fill=c); d.arc((x - s * .46 - g, y - s * .42 - g, x + s * .46 + g, y + s * .42 + g), 10, 170, fill=c, width=round(s * .11) + 2 * g); d.rounded_rectangle((x - s * .055 - g, y + s * .38 - g, x + s * .055 + g, y + s * .66 + g), 5, fill=c); d.rounded_rectangle((x - s * .26 - g, y + s * .60 - g, x + s * .26 + g, y + s * .70 + g), 6, fill=c)
def petals(d, x, y, r, n):
    """little flower: open petals pink, the rest still to come"""
    for i in range(29, -1, -1):
        a = i * 2 * math.pi / 30; q = (x + r * math.sin(a), y - r * math.cos(a)); s = r * .10; d.ellipse((q[0] - s, q[1] - s, q[0] + s, q[1] + s), fill=PINK if i < n else "#7a6a8c")
def overlay(im, t):
    if getattr(T, "GAME", None): import game; return game.overlay(im, t, T, globals())
    d = ImageDraw.Draw(im); LD = getattr(T, "LEAD", 1.05); c1, c2 = getattr(T, "CARD_STEPS", (.75, 1.3)); a, b, say = next((q for q in getattr(T, "TURNS", None) or [(*T.TURN, T.SAY)] if q[0] - LD <= t < q[1]), (0, 0, "")); turn = b > 0
    if t < T.CARD and not any(u - 1e-3 <= t < v - 1e-3 for u, v in getattr(T, "CLEAR", [])): pill(d, 54, 118, [(f"LESSON {T.N}", YEL, DARK), (T.TITLE, CREAM, DARK)], 46)
    if getattr(T, "NEW", None) and .35 <= t < 5.6: k = ease((t - .35) / .22); pill(d, 54 - 900 * (1 - k), 212, [(T.NEW, PINK, CREAM)], 38)
    for q, (i, who, s, _, _, c, _) in enumerate(T.LINES):
        cs, sg = [x.strip() for x in c.split("/")], T.M[i]["segs"]; last = T.LINES[q + 1][2] - .04 if q + 1 < len(T.LINES) else 1e9
        for j, (x, (u, w)) in enumerate(zip(cs, sg)):
            e = s + sg[j + 1][0] - .03 if j + 1 < len(sg) else min(s + w + .40, last)
            if x and s + u - .03 <= t < e and not turn and not any(u <= t < v for u, v in getattr(T, "QUIET", [])): words(d, W / 2, 1420, x, 128 if "|" in x else 150, .78 + .22 * ease((t - s - u + .03) / .16))
    for t0, t1, (px, py) in getattr(T, "MARKS", []):
        for j, (ox, oy, z) in enumerate(((-.16, .035, 130), (.02, 0, 190), (.19, .04, 120))):
            k = ease((t - t0 - .10 * j) / .2) if t0 + .10 * j <= t < t1 else 0
            if k > .1: words(d, W * (px + ox), H * (py + oy) + 9 * math.sin(t * 6 + j), "*?*", z, k)
    if turn:
        k = ease((t - a + LD) / .2); words(d, W / 2, 340, "YOUR TURN!", 140, .6 + .4 * k)
        if t >= a - .1:
            words(d, W / 2, 510, say, 190, .6 + .4 * ease((t - a + .1) / .2)); x, y, r = W / 2, 1480, 118; u = max(0, min(1, (t - a) / (b - a))); d.ellipse((x - r - 16, y - r - 16, x + r + 16, y + r + 16), fill=DARK); d.ellipse((x - r, y - r, x + r, y + r), fill=PINK)
            d.arc((x - r - 8, y - r - 8, x + r + 8, y + r + 8), -90, -90 + 360 * (1 - u), fill=YEL, width=18); mic(d, x, y, 120 + 7 * math.sin(t * 9))
    P = T.PETAL + .1
    if P <= t < P + 1.7:
        k = ease((t - P) / .22) * (1 if t < P + 1.5 else max(.01, (P + 1.7 - t) / .2)); r = 88 * k; x, y = W - 175, 420
        if k > .2: d.ellipse((x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35), fill=DARK); petals(d, x, y, r, T.N); d.text((x, y), f"{T.N}/30", font=font(56 * k), anchor="mm", fill=CREAM)
    if T.CARD <= t < getattr(T, "CARD_END", 1e9):
        words(d, W / 2, 250, f"*LESSON {T.N + 1}*", 175, .6 + .4 * ease((t - T.CARD) / .22))
        if t > T.CARD + c1: words(d, W / 2, 430, "TOMORROW!", 125, .6 + .4 * ease((t - T.CARD - c1) / .2))
        if t > T.CARD + c2: words(d, W / 2, 1400, T.CTA, 84, .6 + .4 * ease((t - T.CARD - c2) / .2))
    return im
def big(p): return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
def lens(im, t):
    """edit effects on the picture, before the text: quick push, swish between shots, flash on the petal"""
    z = 1 + sum(a * math.exp(-5.5 * (t - t0)) * min(1, (t - t0 + .042) / .084) for t0, a in getattr(T, "PUNCH", []) if t0 - 1e-6 <= t < t0 + .9)
    if z > 1.002: w, h = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, (W / 2 - w / 2, H * .44 - h * .44, W / 2 + w / 2, H * .44 + h * .56))
    for c in getattr(T, "WHIP", []):
        k = round((t - c) * T.FPS); n = {-2: 90, -1: 330, 0: 300, 1: 110, 2: 30}.get(k, 0)
        if n:
            a = np.asarray(im, np.float32); a = np.concatenate([a[:, ::-1], a, a[:, ::-1]], 1); s = np.cumsum(np.pad(a, ((0, 0), (1, 0), (0, 0))), 1); o = (140 if k < 0 else -140) * n // 330; i = np.arange(W) + W + o
            im = Image.fromarray(((s[:, i + n // 2] - s[:, i - n // 2]) / (n // 2 * 2)).clip(0, 255).astype(np.uint8))
    f = .55 * math.exp(-14 * (t - T.PETAL)) if t >= T.PETAL - 1e-6 else 0
    return Image.blend(im, Image.new("RGB", (W, H), "#fff6d8"), f) if f > .01 else im
if __name__ == "__main__":
    if sys.argv[2] == "test": overlay(lens(big(sys.argv[3]), float(sys.argv[4])), float(sys.argv[4])).save(sys.argv[5]); sys.exit()
    D, WAV, OUT = sys.argv[2:]; n = round(T.DUR * T.FPS); F = [f"{D}/{i:05d}.png" for i in range(n)]; miss = [f for f in F if not os.path.exists(f)]; assert not miss, f"{len(miss)} of {n} frames missing"
    g = "eq=contrast=1.08:brightness=0.03:gamma=1.10:saturation=1.22"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(T.FPS), "-i", "-", "-i", WAV, "-vf", g + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    for i, f in enumerate(F): ff.stdin.write(overlay(lens(big(f), i / T.FPS), i / T.FPS).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
