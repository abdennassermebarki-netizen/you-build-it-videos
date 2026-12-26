"""Continuous-camera map film: "Which country actually builds the world's ships?"

Every frame is a pure function of t. Usage:
  python render.py DATA_DIR still OUT.jpg W H t1 t2 ...     contact sheet
  python render.py DATA_DIR part OUT.mp4 W H i n            part i of n
DATA_DIR holds the mosaics + map.json from tiles.py and ne.geojson.
"""
import sys, os, json, math, io, subprocess
import numpy as np, cv2, cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, DUR = 30, 61.0
FD = "/usr/share/fonts/opentype/inter/"
def font(sz, w="ExtraBold"): return ImageFont.truetype(FD + f"InterDisplay-{w}.otf", int(sz))

def mx(lon): return (lon + 180) / 360
def my(lat): return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x): u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u)
def sss(u): return u * u * u * (u * (6 * u - 15) + 10)

# ---------------------------------------------------------------- story
C = {  # colour (RGB), highlight in, highlight out
 "Italy":       ((0, 178, 148), 4.45, 10.6),
 "Japan":       ((255, 100, 82), 11.45, 24.4),
 "South Korea": ((255, 176, 20), 24.9, 40.2),
 "China":       ((222, 42, 134), 40.6, 99),
}
OUTRO = 54.4
# t_start, t_end, lon, lat, view width in degrees (portrait), arc height
CAM = [(-1, -1, 74, 40, 158, 0), (3.0, 4.95, 12.4, 42.0, 15.5, 0), (5.35, 6.5, 12.7, 43.3, 12.5, 0),
       (9.75, 11.95, 137.6, 38.4, 23, 1.55), (17.1, 18.2, 134.6, 34.9, 14, 0), (19.1, 20.2, 136.5, 35.4, 15, 0),
       (23.4, 25.2, 127.8, 36.3, 9.5, .35), (26.0, 27.0, 128.3, 36.0, 7.4, 0), (31.2, 32.2, 128.6, 35.5, 7.0, 0),
       (39.1, 41.2, 104, 37.5, 67, 0), (45.4, 47.0, 119.6, 32.3, 13.5, 0), (53.6, 56.0, 76.5, 43, 168, 0)]
# key, reveal time, card anchor lon/lat, dot lon/lat, camera view width at reveal, label
CARDS = [("fin", 5.66, 16.2, 43.7, 13.53, 45.80, 12.5, "Cruise ship builder"),
 ("imb", 17.84, 132.3, 36.9, 133.0, 34.07, 14, "Imabari Shipbuilding"),
 ("jmu", 19.52, 139.4, 38.1, 139.63, 35.45, 15, "Japan Marine United"),
 ("hd", 26.56, 130.35, 36.85, 129.43, 35.50, 7.4, "HD Hyundai"),
 ("samsung", 31.76, 126.75, 35.75, 128.60, 34.93, 6.6, "Samsung Heavy"),
 ("hanwha", 32.64, 129.95, 33.95, 128.70, 34.87, 6.6, "Hanwha Ocean"),
 ("cssc", 46.44, 118.0, 34.3, 121.55, 31.25, 13.5, "China State Shipbuilding"),
 ("yzj", 50.16, 117.4, 29.9, 120.27, 31.95, 13.5, "Yangzijiang Shipbuilding")]
HEAD = [("ITALY", "Italy", 4.6, 9.9, [("50%+ of cruise ships on order", 6.82, 9.9)]),
 ("JAPAN", "Japan", 11.5, 23.6, [("Once 35%+ of the market", 13.1, 15.0), ("Now 10% or less", 15.4, 17.4),
                              ("World's 4th-largest shipbuilder", 21.0, 23.6)]),
 ("SOUTH KOREA", "South Korea", 25.2, 39.2, [("5,000 ships delivered", 29.4, 31.3), ("Gas cargo at \u2212163 \u00b0C", 36.4, 39.2)]),
 ("CHINA", "China", 40.75, 53.7, [("50%+ of new ship orders, 2025", 42.1, 45.6), ("World's largest listed shipbuilder", 47.7, 49.9),
                               ("About 250 more ships on order", 51.3, 53.7)])]

# ---------------------------------------------------------------- captions
def captions():
    raw = json.load(open(HERE + "/words.json")); w = []
    for a, b, c in raw:
        if a == ",000": w[-1][0] += a; w[-1][2] = c
        else: w.append([a, b, c])
    out = []
    for i, (a, b, c) in enumerate(w):
        nx = w[i + 1][1] if i + 1 < len(w) else DUR
        end = nx if nx - c < .3 else c + .2
        out.append((a.rstrip(".,!"), b, max(end, min(b + .16, nx))))
    return out
CAPS = captions()

class Film:
    MAPS = "map.json"; LAYERS = (("eu7", 5500, 9000), ("as7", 5500, 9000), ("it8", 20000, 29000), ("jk8", 20000, 29000))
    def __init__(s, data, W, H):
        s.W, s.H, s.port = W, H, H > W
        s.u = min(W, H) / 1080
        s.vk = 1 if s.port else 2.15           # landscape sees a wider slice
        s.ay = .415 if s.port else .44         # subject sits above the captions
        s.geo(data); s.maps(data); s.cards()
        s.cache = {}
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx / W - .5) / .75) ** 2 + ((yy / H - .5) / .72) ** 2)
        s.vig = (1 - .42 * np.clip(d - .45, 0, 1) ** 1.5)[..., None].astype(np.float32)

    def maps(s, data):
        meta = json.load(open(data + "/" + s.MAPS)); s.layers = {}
        lut = np.clip(255 * (np.arange(256) / 255.) ** .80 * 1.10, 0, 255).astype(np.uint8)
        for n, m in meta.items():
            im = cv2.LUT(np.load(f"{data}/{n}.npy"), lut)
            h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); h[..., 1] = np.clip(h[..., 1].astype(np.float32) * 1.14, 0, 255); im = cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
            pyr, p = [], m["ppw"]
            while min(im.shape[:2]) > 300:
                pyr.append((p, im)); im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); p /= 2
            s.layers[n] = (m["x0"], m["y0"], pyr)

    def geo(s, data):
        s.poly = {}; s.others = []
        for f in json.load(open(data + "/ne.geojson"))["features"]:
            n = f["properties"]["ADMIN"]; g = f["geometry"]
            polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            key = "China" if n in ("Hong Kong S.A.R.", "Macao S.A.R") else n
            for p in polys:
                rings = [np.array([(mx(a), my(max(-85, min(85, b)))) for a, b, *_ in r]) for r in p]
                if key in C: s.poly.setdefault(key, []).append(rings)
                else:
                    r = rings[0]
                    if np.ptp(r[:, 0]) * 360 > .4: s.others.append((r.min(0), r.max(0), r))

    # ---- logo cards
    def logo(s, k, w, h):
        f = f"{HERE}/logos/{k}"
        if os.path.exists(f + ".svg"):
            im = Image.open(io.BytesIO(cairosvg.svg2png(url=f + ".svg", output_width=1400)))
        else: im = Image.open(f + ".png")
        im = im.convert("RGBA")
        if k == "fin": im = im.crop((0, 0, im.width, int(im.height * .62)))  # wordmark without the tagline
        im = im.crop(im.getchannel("A").getbbox()); r = min(w / im.width, h / im.height)
        return im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)

    def cards(s):
        s.card = {}; q = 2; u = s.u * q
        for k, *_, label in CARDS:
            w, h = int(400 * u), int(218 * u); pad = int(46 * u); R = int(34 * u)
            cv = Image.new("RGBA", (w + 2 * pad, h + 2 * pad)); m = Image.new("L", cv.size)
            box = (pad, pad, pad + w, pad + h); ImageDraw.Draw(m).rounded_rectangle(box, R, fill=255)
            sh = Image.new("L", cv.size); sh.paste(m, (int(10 * u), int(14 * u))); sh = sh.filter(ImageFilter.GaussianBlur(13 * u))
            cv.paste((0, 0, 0, 255), (0, 0), sh.point(lambda v: int(v * .55)))
            ma = np.asarray(m, np.float32) / 255
            gy = np.linspace(0, 1, cv.height)[:, None]; face = np.repeat(255 - 20 * gy, cv.width, 1)
            bl = cv2.GaussianBlur(ma, (0, 0), 4 * u); d = int(4 * u)
            rim = bl - np.roll(np.roll(bl, d, 0), d, 1)    # + top-left, - bottom-right
            face = np.clip(face + np.clip(rim, 0, 1) * 60 + np.clip(rim, -1, 0) * 150, 0, 255)
            fa = Image.fromarray(np.dstack([face] * 3 + [ma * 255]).astype(np.uint8), "RGBA"); cv.alpha_composite(fa)
            dr = ImageDraw.Draw(cv); cx = pad + w / 2
            if k == "cssc": dr.text((cx, pad + 90 * u), "CSSC", font=font(96 * u, "Black"), fill=(24, 34, 56), anchor="mm")
            else:
                lg = s.logo(k, 330 * u, 112 * u); cv.alpha_composite(lg, (int(cx - lg.width / 2), int(pad + 88 * u - lg.height / 2)))
            fs = 28 * u
            while font(fs, "Bold").getlength(label) > 360 * u: fs *= .96
            dr.text((cx, pad + 180 * u), label, font=font(fs, "Bold"), fill=(70, 80, 100), anchor="mm")
            a = np.asarray(cv).astype(np.float32); a[..., :3] *= a[..., 3:] / 255
            s.card[k] = a[..., [2, 1, 0, 3]]

    # ---- camera
    def cam(s, t):
        st = lambda k: np.array([mx(k[2]), my(k[3]), math.log(k[4] / 360 * s.vk)])
        p = st(CAM[0])
        for k in CAM[1:]:
            if t < k[0]: break
            u = sss(clamp((t - k[0]) / (k[1] - k[0]))); q = st(k)
            # position follows the zoom so the target stays framed while diving in or out
            dz = q[2] - p[2]
            v = u if abs(dz) < .5 or k[5] else (1 - math.exp(-dz * u)) / (1 - math.exp(-dz))
            v = .5 * u + .5 * v
            p = np.array([p[0] + (q[0] - p[0]) * v, p[1] + (q[1] - p[1]) * v, p[2] + dz * u + k[5] * math.sin(math.pi * u)])
        vw = math.exp(p[2] + .022 * math.sin(2 * math.pi * t / 8.5))
        cx = p[0] + vw * .010 * math.sin(2 * math.pi * t / 11); cy = p[1] + vw * .010 * math.cos(2 * math.pi * t / 13)
        vw = min(vw, .985 * s.W / s.H if s.port else .9)
        vh = vw * s.H / s.W; y0 = clamp(cy - s.ay * vh, .004, .996 - vh); x0 = cx - vw / 2
        return x0, y0, s.W / vw

    def basemap(s, x0, y0, S):
        out = None
        for n, a in [("world", 1.)] + [(n, ss(lo, hi, S)) for n, lo, hi in s.LAYERS]:
            if a <= 0: continue
            lx, ly, pyr = s.layers[n]; pp, im = pyr[0]
            for q in pyr:
                if q[0] >= S * .85: pp, im = q
            k = S / pp; M = np.array([[k, 0, (lx - x0) * S + (k - 1) / 2], [0, k, (ly - y0) * S + (k - 1) / 2]], np.float32)
            h, w = im.shape[:2]
            if M[0, 2] > s.W or M[1, 2] > s.H or M[0, 2] + w * k < 0 or M[1, 2] + h * k < 0: continue
            wi = cv2.warpAffine(im, M, (s.W, s.H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if n == "world" else cv2.BORDER_REPLICATE).astype(np.float32)
            if out is None: out = wi; continue
            f = 60.; xs = np.arange(s.W, dtype=np.float32); ys = np.arange(s.H, dtype=np.float32)
            ax = np.clip(np.minimum(xs - M[0, 2], M[0, 2] + w * k - xs) / f, 0, 1); ay = np.clip(np.minimum(ys - M[1, 2], M[1, 2] + h * k - ys) / f, 0, 1)
            al = (a * ay[:, None] * ax[None])[..., None]; out += (wi - out) * al
        return out

    def hl(s, n, t):
        _, a, b = C[n]
        v = ss(a, a + .4, t) * (1 - ss(b, b + .5, t))
        return max(v, ss(OUTRO, OUTRO + .5, t))

    def countries(s, im, x0, y0, S, t):
        pts = lambda r: np.round((r - (x0, y0)) * S * 16).astype(np.int32)
        lay = np.zeros((s.H, s.W), np.uint8); x1, y1 = x0 + s.W / S, y0 + s.H / S
        cv2.polylines(lay, [pts(r) for lo, hi, r in s.others if lo[0] < x1 and hi[0] > x0 and lo[1] < y1 and hi[1] > y0], True, 255, 1, cv2.LINE_AA, 4)
        im += (255 - im) * (lay.astype(np.float32) / 255 * .30)[..., None]
        for n, (rgb, *_) in C.items():
            a = s.hl(n, t)
            if a <= 0: continue
            P = [pts(r) for rs in s.poly[n] for r in rs]
            m = np.zeros((s.H, s.W), np.uint8); cv2.fillPoly(m, P, 255, cv2.LINE_AA, 4)
            if not m.any(): continue
            e = np.zeros((s.H, s.W), np.uint8); cv2.polylines(e, P, True, 255, max(2, round((4 if S > 9000 else 3) * s.u)), cv2.LINE_AA, 4)
            gl = cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25), (0, 0), 7 * s.u); gl = cv2.resize(gl, (s.W, s.H)).astype(np.float32) / 255
            mf = m.astype(np.float32)[..., None] / 255; col = np.array(rgb[::-1], np.float32)
            im += (col * .9 - im) * (np.clip(gl[..., None] - mf, 0, 1) * .5 * a)         # soft halo
            lum = (im @ np.array([.114, .587, .299], np.float32))[..., None] / 255
            ys = np.where(m.any(1))[0]; g = np.clip((np.arange(s.H, dtype=np.float32) - ys[0]) / max(1, np.ptp(ys)), 0, 1)[:, None, None]
            tint = np.clip(col * (1.14 - .34 * g) * (.62 + .85 * lum), 0, 255)            # relief stays visible
            im += (tint - im) * (mf * .84 * a)
            im += (255 - im) * (e.astype(np.float32)[..., None] / 255 * a)
        return im

    # ---- overlays
    @staticmethod
    def over(im, sp, x, y, a=1.):
        x, y = int(round(x)), int(round(y)); h, w = sp.shape[:2]; H, W = im.shape[:2]
        X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if X0 >= X1 or Y0 >= Y1 or a <= 0: return
        q = sp[Y0 - y:Y1 - y, X0 - x:X1 - x]; r = im[Y0:Y1, X0:X1]
        r *= 1 - q[..., 3:] / 255 * a; r += q[..., :3] * a

    def text(s, txt, size, weight="ExtraBold", stroke=0, maxw=None, bar=None):
        key = (txt, size, weight, stroke, bar)
        if key in s.cache: return s.cache[key]
        f = font(size, weight)
        while maxw and f.getlength(txt) > maxw: size *= .95; f = font(size, weight)
        p = int(size * .35 + stroke); w, h = int(f.getlength(txt)) + 2 * p, int(size * 1.25) + 2 * p
        c = (w / 2, h / 2); sh = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(sh)
        if bar: d.rounded_rectangle((p * .35, p * .7, w - p * .35, h - p * .7), h * .3, fill=(0, 0, 0, 150))
        else: d.text((c[0], c[1] + size * .05), txt, font=f, fill=(0, 0, 0, 190), stroke_width=stroke, stroke_fill=(0, 0, 0, 190), anchor="mm")
        sh = sh.filter(ImageFilter.GaussianBlur(size * .07)); d = ImageDraw.Draw(sh)
        if bar: d.rounded_rectangle((p * .35, p * .7, w - p * .35, h - p * .7), h * .3, fill=bar + (255,))
        d.text(c, txt, font=f, fill="white", stroke_width=stroke, stroke_fill=(10, 14, 24), anchor="mm")
        a = np.asarray(sh).astype(np.float32).copy(); a[..., :3] *= a[..., 3:] / 255
        s.cache[key] = a = a[..., [2, 1, 0, 3]]; return a

    def center(s, im, sp, cx, cy, a=1., k=1.):
        if a <= 0: return
        if abs(k - 1) > .004: sp = cv2.resize(sp, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
        s.over(im, sp, cx - sp.shape[1] / 2, cy - sp.shape[0] / 2, a)

    def layout(s, t):
        """Visible cards as (key, cx, cy, scale, alpha, dotx, doty)."""
        x0, y0, S = s.cam(t); r = []
        for k, tr, lo, la, dlo, dla, vw, _ in CARDS:
            u = clamp((t - tr) / .28)
            if u <= 0: continue
            e = 1 - (1 - u) ** 3; rel = S / (s.W / (vw / 360 * s.vk)); z = min(rel ** .8, 1.12)
            out = next(c[2] for c in C.values() if c[1] - .5 <= tr <= c[2]); a = e * ss(.42, .62, z) * (1 - ss(out - .1, out + .4, t)) * (1 - ss(OUTRO - .6, OUTRO, t))
            if a <= 0: continue
            r.append((k, (mx(lo) - x0) * S, (my(la) - y0) * S, z * (.84 + .16 * e), a, (mx(dlo) - x0) * S, (my(dla) - y0) * S))
        return r

    def frame(s, t):
        x0, y0, S = s.cam(t); im = s.basemap(x0, y0, S); im = s.countries(im, x0, y0, S, t)
        # directional blur at peak flight speed
        a, b = s.cam(t - .5 / FPS), s.cam(t + .5 / FPS)
        dx = (b[0] - a[0]) * S; dy = (b[1] - a[1]) * S; L = math.hypot(dx, dy) * .5
        if L > 5:
            L = min(L, 46 * s.u); n = int(L) | 1; an = math.atan2(dy, dx); K = np.zeros((n, n), np.float32); c = n // 2
            cv2.line(K, (int(round(c - math.cos(an) * c)), int(round(c - math.sin(an) * c))), (int(round(c + math.cos(an) * c)), int(round(c + math.sin(an) * c))), 1, 1, cv2.LINE_AA)
            im = cv2.filter2D(im, -1, K / K.sum())
        im *= s.vig; u = s.u
        cards = s.layout(t)
        for k, cx, cy, z, al, X, Y in cards:   # stems first, then cards
            ov = im.copy(); p = (int(cx * 16), int(cy * 16)), (int(X * 16), int(Y * 16))
            cv2.line(ov, *p, (30, 20, 10), int(9 * u), cv2.LINE_AA, 4); cv2.line(ov, *p, (255, 255, 255), int(5 * u), cv2.LINE_AA, 4)
            for r, c in ((15, (30, 20, 10)), (12, (255, 255, 255)), (6, (40, 40, 230))): cv2.circle(ov, p[1], int(r * u * 16), c, -1, cv2.LINE_AA, 4)
            im += (ov - im) * al
        for k, cx, cy, z, al, X, Y in cards: s.center(im, s.card[k], cx, cy, al, z / 2)
        # hook title
        a = 1 - ss(3.1, 3.6, t)
        if a > 0:
            for i, (tx, sz) in enumerate((("WHO REALLY BUILDS", 84), ("THE WORLD'S SHIPS?", 84))):
                s.center(im, s.text(tx, sz * u, "Black", int(5 * u)), s.W / 2, s.H * (.15 if s.port else .12) + i * 100 * u, a)
        # country name + fact
        hy = s.H * (.125 if s.port else .10); hx = s.W * (.5 if s.port else .19)
        for nm, key, a0, a1, facts in HEAD:
            a = ss(a0, a0 + .3, t) * (1 - ss(a1, a1 + .3, t))
            if a <= 0: continue
            s.center(im, s.text(nm, 96 * u, "Black", int(5 * u)), hx, hy + 14 * u * (1 - ss(a0, a0 + .3, t)), a)
            for tx, f0, f1 in facts:
                fa = ss(f0, f0 + .25, t) * (1 - ss(f1 - .05, f1 + .2, t))
                bar = tuple(int(c * .62) for c in C[key][0]); s.center(im, s.text(tx, 46 * u, "Bold", 0, s.W * (.84 if s.port else .34), bar), hx, hy + 104 * u, fa * a)
        # closing name tags
        a = ss(55.3, 55.8, t)
        if a > 0:
            for n, lo, la in (("Italy", 12.5, 51.5), ("China", 103, 35.5), ("South Korea", 134, 23), ("Japan", 139, 46.8)):
                k = 1 + (.12 * math.exp(-((t - {"China": 54.9, "South Korea": 57.0}.get(n, -9)) / .3) ** 2))
                s.center(im, s.text(n, (58 if n == "China" else 38) * u, "ExtraBold", int(4 * u)), (mx(lo) - x0) * S, (my(la) - y0) * S, a, k)
        # one-word captions
        for w, b, e in CAPS:
            if b <= t < e:
                q = clamp((t - b) / .1); k = .9 + .1 * (1 - (1 - q) ** 3)
                s.center(im, s.text(w, 118 * u, "ExtraBold", int(9 * u), s.W * .86), s.W / 2, s.H * (.71 if s.port else .82), 1, k); break
        a = ss(0, .25, t) * (1 - ss(DUR - .35, DUR - .02, t))
        return np.clip(im * (.0 + a), 0, 255).astype(np.uint8)

if __name__ == "__main__":
    data, mode, out, W, H = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    F = Film(data, W, H)
    if mode == "still":
        T = [float(x) for x in sys.argv[6:]]; k = 360 / W if H > W else 640 / W
        fr = []
        for t in T:
            f = cv2.resize(F.frame(t), None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cv2.putText(f, f"{t:g}", (6, 16), 0, .5, (0, 255, 255), 1); fr.append(f)
        n = 6 if H > W else 3
        while len(fr) % n: fr.append(np.zeros_like(fr[0]))
        cv2.imwrite(out, np.vstack([np.hstack(fr[i:i + n]) for i in range(0, len(fr), n)]))
    else:
        i, n = int(sys.argv[6]), int(sys.argv[7]); N = round(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
        for f in range(N * i // n, N * (i + 1) // n): p.stdin.write(F.frame(f / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
