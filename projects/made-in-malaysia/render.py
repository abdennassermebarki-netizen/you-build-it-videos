"""Made in Malaysia: 35 brands. Reuses the ship-map engine; every frame depends only on t.
  python render.py DATA still OUT.jpg W H t1 t2 ...   |   python render.py DATA part OUT.mp4 W H i n"""
import sys, os, json, math, io, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../ship-map")
import render as R
from render import *
HERE = os.path.dirname(os.path.abspath(__file__))  # the star import brings the ship map's own HERE
DUR, FPS = 42.6, 30
KL = (101.69, 3.14)
B = [  # name, category, spoken at, lon, lat, logo file
 ("Petronas", "Energy", 5.55, *KL), ("Proton", "Cars", 6.44, 101.53, 3.07), ("Perodua", "Cars", 7.06, 101.6, 3.37), ("Modenas", "Motorcycles", 7.74, 100.48, 5.82),
 ("AirAsia", "Airline", 8.45, 101.7, 2.75), ("Malaysia Airlines", "Airline", 9.17, 101.55, 3.13), ("Maybank", "Bank", 10.5, *KL), ("CIMB", "Bank", 11.2, *KL),
 ("Genting", "Resorts", 12.09, 101.79, 3.42), ("Maxis", "Mobile network", 12.6, *KL), ("Astro", "Television", 13.28, *KL), ("Mamee", "Snacks", 14.1, 102.25, 2.2),
 ("Julie's", "Biscuits", 14.62, 102.21, 2.38), ("Ramly", "Burgers", 15.2, *KL), ("BOH", "Tea", 16.0, 101.42, 4.5), ("Spritzer", "Mineral water", 16.5, 100.74, 4.85),
 ("Farm Fresh", "Milk", 17.0, 103.74, 1.55), ("Adabi", "Spices", 17.92, *KL), ("OldTown", "White coffee", 18.97, 101.08, 4.6), ("ZUS Coffee", "Coffee", 20.65, *KL),
 ("Tealive", "Bubble tea", 21.43, *KL), ("Secret Recipe", "Cakes and cafes", 22.16, *KL), ("Marrybrown", "Fast food", 23.16, 103.74, 1.49), ("Padini", "Fashion", 24.2, *KL),
 ("Vincci", "Shoes", 24.8, *KL), ("Bonia", "Leather goods", 25.36, *KL), ("Parkson", "Department stores", 25.85, *KL), ("MR D.I.Y.", "Hardware stores", 26.35, *KL),
 ("Mydin", "Supermarkets", 27.43, 102.24, 6.12), ("Pensonic", "Home appliances", 28.0, 100.33, 5.38), ("Khind", "Home appliances", 28.7, 101.4, 3.3), ("Royal Selangor", "Pewter", 29.4, *KL),
 ("Top Glove", "Gloves", 30.6, 101.45, 3.13), ("Carsome", "Used cars", 31.24, 101.6, 3.1), ("Grab", "Rides and delivery", 33.65, *KL)]
INK = dict(Petronas="00A19C", Proton="0B3B7A", Perodua="0A7A3B", Modenas="D71920", AirAsia="E4002B", Maybank="1A1A1A", CIMB="B3121D", Genting="C8102E", Maxis="2DA52B", Astro="D6006D", Mamee="1D4FA3", Ramly="D21F26", BOH="0B6B3A", Spritzer="0A74C4", Adabi="C9211E", OldTown="7A4A21", Tealive="6B2C91", Marrybrown="D71920", Padini="111111", Vincci="B0215A", Bonia="6B4A2B", Parkson="1B3F8B", Mydin="1C7A3E", Pensonic="C8102E", Khind="D71920", Carsome="1F3FBF")
INK.update({"Malaysia Airlines": "0B2A6F", "Julie's": "C8202F", "Farm Fresh": "1F7A33", "ZUS Coffee": "15307A", "Secret Recipe": "8C1D2B", "MR D.I.Y.": "D9A400", "Royal Selangor": "3E4A57", "Top Glove": "0C4DA2"})
key = lambda n: re.sub("[^a-z]", "", n.lower())
CAM = [(-1, -1, 109.6, 6.2, 23.5, 0), (3.5, 5.5, 102.0, 4.3, 6.6, 0), (31.7, 33.3, 102.6, 2.9, 4.6, 0), (37.6, 39.0, 109.6, 6.2, 24, 0)]
WORDS = json.load(open(HERE + "/words.json"))

class My(R.Film):
    MAPS = "map_my.json"; LAYERS = (("se7", 5500, 9000), ("my8", 20000, 29000))
    def geo(s, data):
        R.C = {"Malaysia": 0, "Singapore": 0}; super().geo(data)
    def flag(s, w, h):
        k = 2; im = Image.new("RGB", (w * k, h * k), "white"); d = ImageDraw.Draw(im); H, W = h * k, w * k
        for i in range(0, 14, 2): d.rectangle((0, H * i / 14, W, H * (i + 1) / 14), fill=(214, 22, 34))
        d.rectangle((0, 0, W / 2, H * 8 / 14), fill=(8, 26, 110)); c = (W * .21, H * 4 / 14); r = min(W * .17, H * .21)
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=(255, 204, 0)); q = r * .86; x = c[0] + r * .36
        d.ellipse((x - q, c[1] - q, x + q, c[1] + q), fill=(8, 26, 110)); x = c[0] + r * .95
        d.polygon([(x + math.sin(i * math.pi / 14) * r * (.78 if i % 2 == 0 else .42), c[1] - math.cos(i * math.pi / 14) * r * (.78 if i % 2 == 0 else .42)) for i in range(28)], fill=(255, 204, 0))
        return np.asarray(im.resize((w, h), Image.LANCZOS))[:, :, ::-1].copy()
    def cards(s):
        s.card = {}; q = 1; u = s.u
        for n, cat, *_ in B:
            w, h = int(600 * u), int(330 * u); p = int(50 * u); r = int(46 * u); cv = Image.new("RGBA", (w + 2 * p, h + 2 * p)); m = Image.new("L", cv.size)
            ImageDraw.Draw(m).rounded_rectangle((p, p, p + w, p + h), r, fill=255); sh = Image.new("L", cv.size); sh.paste(m, (int(8 * u), int(14 * u))); sh = sh.filter(ImageFilter.GaussianBlur(14 * u))
            cv.paste((0, 0, 0, 255), (0, 0), sh.point(lambda v: int(v * .6))); ma = np.asarray(m, np.float32) / 255
            bl = cv2.GaussianBlur(ma, (0, 0), 5 * u); d = int(5 * u); rim = bl - np.roll(np.roll(bl, d, 0), d, 1)
            f = np.clip(255 - 16 * np.linspace(0, 1, cv.height)[:, None] + np.clip(rim, 0, 1) * 50 + np.clip(rim, -1, 0) * 140, 0, 255)
            cv.alpha_composite(Image.fromarray(np.dstack([f] * 3 + [ma * 255]).astype(np.uint8), "RGBA")); dr = ImageDraw.Draw(cv); cx = p + w / 2
            lf = f"{HERE}/logos/{key(n)}.png"
            if os.path.exists(lf):
                lg = Image.open(lf).convert("RGBA"); lg = lg.crop(lg.getchannel("A").getbbox()); z = min(500 * u / lg.width, 180 * u / lg.height); lg = lg.resize((max(1, round(lg.width * z)), max(1, round(lg.height * z))), Image.LANCZOS)
                cv.alpha_composite(lg, (int(cx - lg.width / 2), int(p + 138 * u - lg.height / 2)))
            else:
                fs = 104 * u
                while font(fs, "Black").getlength(n) > 510 * u: fs *= .95
                dr.text((cx, p + 138 * u), n, font=font(fs, "Black"), fill="#" + INK.get(n, "141E34"), anchor="mm")
            dr.text((cx, p + 274 * u), cat, font=font(36 * u, "Bold"), fill=(92, 102, 122), anchor="mm")
            a = np.asarray(cv).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; s.card[n] = a[..., [2, 1, 0, 3]]
        s.small = {n: cv2.resize(a, None, fx=(.31 if s.port else .27), fy=(.31 if s.port else .27), interpolation=cv2.INTER_AREA) for n, a in s.card.items()}
    def cam(s, t):
        k0 = R.CAM; R.CAM = CAM; s.ay = .47
        x0, y0, S = super().cam(t); R.CAM = k0
        g = ss(5.4, 6.2, t) * (1 - ss(31.2, 32, t))                     # lean gently towards each brand's home
        if g > 0:
            ax = ay = 0; px, py = B[0][3], B[0][4]
            for i, (n, c, tr, lo, la) in enumerate(B[:34]):
                e = ss(tr - .12, tr + .42, t); px += (lo - px) * e; py += (la - py) * e
            x0 += (px - 101.8) / 360 * .22 * g; y0 -= (py - 3.9) / 360 * .22 * g
        return x0, y0, S
    def countries(s, im, x0, y0, S, t):
        pts = lambda r: np.round((r - (x0, y0)) * S * 16).astype(np.int32)
        l = np.zeros((s.H, s.W), np.uint8); cv2.polylines(l, [pts(r) for lo, hi, r in s.others if lo[0] < x0 + s.W / S and hi[0] > x0 and lo[1] < y0 + s.H / S and hi[1] > y0], True, 255, 1, cv2.LINE_AA, 4)
        im += (255 - im) * (l.astype(np.float32) / 255 * .3)[..., None]
        P = [pts(r) for rs in s.poly["Malaysia"] for r in rs]; m = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(m, P, 255, cv2.LINE_AA, 4)
        a = 1.; lum = (im @ np.array([.114, .587, .299], np.float32))[..., None] / 255; lay = im.copy()
        for x1, x2, y1, y2 in ((99.6, 104.6, 6.75, 1.2), (109.5, 119.3, 7.4, .85)):   # one flag per landmass
            X, Y = int((mx(x1) - x0) * S), int((my(y1) - y0) * S); w, h = int((x2 - x1) / 360 * S), int((my(y2) - my(y1)) * S)
            if X > s.W or X + w < 0 or w < 4 or h < 4: continue
            if (w, h) != s.cache.get("fs" + str(x1), (0,))[:2]: s.cache["fs" + str(x1)] = (w, h, s.flag(w, h))
            f = s.cache["fs" + str(x1)][2].astype(np.float32); a0, b0, a1, b1 = max(0, X), max(0, Y), min(s.W, X + w), min(s.H, Y + h)
            if a0 < a1 and b0 < b1: lay[b0:b1, a0:a1] = f[b0 - Y:b1 - Y, a0 - X:a1 - X]
        lay *= np.clip(.62 + .8 * lum, 0, 1.06); im += (lay - im) * (m.astype(np.float32)[..., None] / 255 * .9 * a)
        e = np.zeros((s.H, s.W), np.uint8); cv2.polylines(e, P, True, 255, max(2, round(4 * s.u)), cv2.LINE_AA, 4); im += (255 - im) * (e.astype(np.float32)[..., None] / 255 * a)
        sg = ss(34.9, 35.2, t) * (1 - ss(37.4, 37.8, t))
        if sg > 0:
            Q = [pts(r) for rs in s.poly["Singapore"] for r in rs]; q = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(q, Q, 255, cv2.LINE_AA, 4); im += (np.array([90, 200, 20], np.float32) - im) * (q.astype(np.float32)[..., None] / 255 * sg)
        return im
    def dot(s, im, X, Y, a, r=1.):
        ov = im.copy()
        for q, c in ((22, (30, 20, 10)), (18, (255, 255, 255)), (10, (40, 40, 230))): cv2.circle(ov, (int(X * 16), int(Y * 16)), int(q * r * s.u * 16), c, -1, cv2.LINE_AA, 4)
        im += (ov - im) * a
    def frame(s, t):
        u = s.u; x0, y0, S = s.cam(t); im = s.basemap(x0, y0, S); im = s.countries(im, x0, y0, S, t)
        a, b = s.cam(t - .5 / FPS), s.cam(t + .5 / FPS); z = abs(math.log(b[2] / a[2]))
        if z > .02: im = cv2.GaussianBlur(im, (0, 0), min(4, z * 40) * u)
        im *= s.vig; P = lambda lo, la: ((mx(lo) - x0) * S, (my(la) - y0) * S); cx = s.W / 2; cy = s.H * (.235 if s.port else .30); bx = s.W * (.5 if s.port else .22)
        # hook: logos on screen almost at once
        h = 1 - ss(4.6, 5.1, t)
        if h > 0:
            for i, n in enumerate(("Petronas", "AirAsia", "Top Glove", "Tealive")):
                q = clamp((t + .3 - i * .16) / .25); e = 1 - (1 - q) ** 3
                X, Y = ((.27, .36), (.73, .36), (.27, .60), (.73, .60))[i] if s.port else ((.12, .3), (.88, .3), (.12, .62), (.88, .62))[i]
                s.center(im, s.card[n], s.W * X, s.H * Y + 8 * u * math.sin(t * 2 + i), e * h, (.68 if s.port else .5) * (.85 + .15 * e))
            s.center(im, s.text("35 MALAYSIAN BRANDS", 88 * u, "Black", int(6 * u), s.W * .92), cx, s.H * .15, h); s.center(im, s.text("How many do you know?", 60 * u, "Bold", 0, None, (190, 24, 36)), cx, s.H * .15 + 104 * u, h)
        # the countdown
        cur = max((i for i in range(35) if t >= B[i][2] - .06), default=-1)
        for i in range(max(0, cur - 1), cur + 1):
            n, c, tr, lo, la = B[i]; tr -= .06; end = B[i + 1][2] - .06 if i < 34 else 37.7
            q = clamp((t - tr) / .2); e = 1 - (1 - q) ** 3; o = clamp((t - end) / .16); al = e * (1 - o)
            if i == 33: al *= 1 - ss(32.0, 32.3, t)
            if al <= 0: continue
            X, Y = P(lo, la); ov = im.copy(); bx = s.W * (.5 if s.port else .17 if i == 34 else .22); y2 = cy + 150 * u
            for col, w in (((30, 20, 10), 11), ((255, 255, 255), 6)): cv2.line(ov, (int(bx * 16), int(y2 * 16)), (int(X * 16), int(Y * 16)), col, int(w * u), cv2.LINE_AA, 4)
            im += (ov - im) * al; s.dot(im, X, Y, al, 1 + .5 * math.exp(-(t - tr) * 6)); s.center(im, s.card[n], bx, cy - 60 * u * o, al, (1.12 if i == 34 and s.port else 1) * (.8 + .2 * e + .02 * min(t - tr, 2)))
        py = s.H * (.71 if s.port else .84)
        if 0 <= cur and t < 37.6 and not (32.0 < t < 33.55):
            n = B[cur][0]; a = ss(5.3, 5.6, t) * (1 - ss(33.95, 34.2, t)); w, hh = 780 * u, 128 * u; ov = im.copy(); X, Y = cx - w / 2, py - hh / 2
            if a > 0:
                cv2.rectangle(ov, (int(X), int(Y)), (int(X + w), int(Y + hh)), (38, 22, 12), -1); cv2.rectangle(ov, (int(X), int(Y + hh - 12 * u)), (int(X + w * (cur + 1) / 35), int(Y + hh)), (40, 200, 255), -1); im += (ov - im) * a * .92
                s.center(im, s.text(f"{cur + 1}/35", 62 * u, "Black"), X + 120 * u, py - 6 * u, a); s.center(im, s.text(n, 66 * u, "ExtraBold", 0, 500 * u), X + 490 * u, py - 6 * u, a)
        if 32.0 < t < 33.65: s.center(im, s.text("NUMBER 35...", 110 * u, "Black", int(7 * u)), cx, s.H * .25, ss(32, 32.2, t) * (1 - ss(33.5, 33.62, t)))
        if t > 34.8 and t < 37.8:
            a = ss(34.9, 35.2, t) * (1 - ss(37.4, 37.7, t)); X, Y = P(103.82, 1.35); s.center(im, s.text("Singapore: based here", 42 * u, "Bold", int(4 * u)), clamp(X, 260 * u, s.W - 260 * u), Y + 56 * u, a)
            a = ss(36.1, 36.4, t) * (1 - ss(37.4, 37.7, t)); X, Y = P(*KL); s.dot(im, X, Y, a, 1.3 + .3 * math.sin(t * 9)); s.center(im, s.text("Born here", 48 * u, "Bold", int(4 * u)), X, Y + 62 * u, a)
        # score wall
        if t > 38:
            nc = 5 if s.port else 9
            for i, (n, *_) in enumerate(B):
                q = clamp((t - 38.1 - i * .035) / .25); e = 1 - (1 - q) ** 3; r, c = divmod(i, nc); sp = s.small[n]
                gx, gy = (208 * u, 132 * u) if s.port else (200 * u, 122 * u); s.center(im, sp, cx + (c - (nc - 1) / 2) * gx, s.H * (.20 if s.port else .24) + r * gy, e, .8 + .2 * e)
            s.center(im, s.text("YOUR SCORE: __ / 35", 78 * u, "Black", int(6 * u)), cx, s.H * (.13 if s.port else .10), ss(38.1, 38.4, t))
        # captions outside the countdown
        for i, (w, b0, e0) in enumerate(WORDS):
            nx = WORDS[i + 1][1] if i + 1 < len(WORDS) else DUR; end = nx if nx - e0 < .35 else e0 + .25
            if (b0 < 5.3 or b0 > 34.3 or 32.1 < b0 < 32.4) and b0 <= t < end:
                q = clamp((t - b0) / .1); s.center(im, s.text(w.strip(".,!"), 112 * u, "ExtraBold", int(9 * u), s.W * .86), cx, s.H * (.765 if s.port else .88), 1, .9 + .1 * (1 - (1 - q) ** 3)); break
        return np.clip(im * (1 - ss(DUR - .3, DUR - .02, t)), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    data, mode, out, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); F = My(data, W, H)
    if mode == "still":
        k = 360 / W if H > W else 640 / W; fr = [cv2.resize(F.frame(float(x)), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for x in sys.argv[6:]]; n = 6 if H > W else 3
        while len(fr) % n: fr.append(np.zeros_like(fr[0]))
        cv2.imwrite(out, np.vstack([np.hstack(fr[i:i + n]) for i in range(0, len(fr), n)]))
    else:
        i, n = int(sys.argv[6]), int(sys.argv[7]); N = round(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
        for f in range(N * i // n, N * (i + 1) // n): p.stdin.write(F.frame(f / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
