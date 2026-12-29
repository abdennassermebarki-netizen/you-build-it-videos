"""Hand-drawn style faces. draw(style, expression) -> RGBA array that film.py wraps onto the front of a head.
Units are head-metres: x right, z up, origin at the base of the head. Everything is a plain function of its numbers, so expressions blend."""
import math, numpy as np, skia
X0, X1, Z0, Z1 = -.36, .36, .0, .58; PX = 1400                       # patch of head that is drawn on, pixels per metre
W, H = round((X1 - X0) * PX), round((Z1 - Z0) * PX)
BASE = dict(open=1., lo=0., tilt=0., eye=1., pupil=1., gx=0., gz=0., arc=1., wink=0., spark=0., tremble=0.,       # eyes
            brow=0., ang=0., arch=.5, uneven=0.,                                                                # brows
            w=.07, mo=0., smile=.55, round=0., teeth=0., tongue=0., mx=0., wob=0.,                               # mouth
            blush=.5, sweat=0., tear=0., well=0., gloom=0.)
X = dict(
    neutral=dict(), happy=dict(smile=1., w=.085, lo=.12, blush=.7, brow=.012),
    laugh=dict(open=0, arc=1, mo=.105, w=.115, smile=1., teeth=1, tongue=1, brow=.03, arch=.9, blush=1.),
    grin=dict(mo=.075, w=.11, smile=1., teeth=1, tongue=.8, lo=.22, brow=.02, blush=.9),
    worried=dict(open=.86, tilt=-.32, ang=-1., brow=.012, smile=-.6, w=.064, wob=.45, pupil=.92, blush=.3, sweat=1.),
    sad=dict(open=.66, tilt=-.42, ang=-1.25, smile=-1.05, w=.075, gz=-.35, well=1., wob=.35, blush=.45),
    cry=dict(open=0, arc=-.55, ang=-1.4, mo=.085, w=.09, smile=-.9, teeth=.7, tongue=1, tear=1., blush=.9, wob=.25),
    shock=dict(open=1.15, eye=1.17, pupil=.42, brow=.052, arch=1., mo=.125, w=.052, round=1., smile=0, blush=.1, tongue=.4),
    awe=dict(open=1.1, eye=1.13, pupil=1.28, spark=1., brow=.035, arch=.9, mo=.062, w=.078, smile=.9, teeth=1, tongue=.8, blush=1.),
    curious=dict(open=1., brow=.012, uneven=1., smile=.25, w=.055, mx=.012, blush=.5),
    smug=dict(open=.52, lo=.22, ang=.35, uneven=.6, smile=.9, w=.075, mx=.03, gx=.4, blush=.6),
    angry=dict(open=.74, tilt=.55, ang=1.6, brow=-.03, pupil=.72, mo=.048, w=.09, smile=-.55, teeth=2, blush=.85),
    focus=dict(open=.72, lo=.2, tilt=.2, ang=.8, brow=-.014, smile=-.1, w=.045, pupil=1.05),
    wink=dict(wink=1., smile=1., mo=.055, w=.092, teeth=1, tongue=.8, brow=.015, uneven=.5, blush=1.),
    dread=dict(open=1.02, tilt=-.2, pupil=.5, ang=-1.1, brow=.015, smile=-.6, w=.085, mo=.03, teeth=2, wob=.6, sweat=1., gloom=1., blush=0.))
def expr(name, **kw): return {**BASE, **X[name], **kw}
def blend(a, b, u): return {k: a[k] + (b[k] - a[k]) * u for k in BASE}

def col(h, a=1.): return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * max(0, min(1, a))))
def fill(h, a=1., blur=0., shader=None):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur * PX, False))
    if shader: p.setShader(shader)
    return p
def line(h, w, a=1.): return skia.Paint(AntiAlias=True, Color=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*map(float, pts[0])); [p.lineTo(*map(float, q)) for q in pts[1:]]; close and p.close(); return p
def oval(x, z, a, b): return skia.Rect.MakeLTRB(x - a, z - b, x + a, z + b)
U = np.linspace(-1, 1, 61)
def ribbon(x, z, th):                                                # brush stroke whose width varies along it
    dx, dz = np.gradient(x), np.gradient(z); L = np.hypot(dx, dz) + 1e-9; nx, nz = -dz / L, dx / L
    return poly(np.r_[np.c_[x + nx * th, z + nz * th], np.c_[x - nx * th, z - nz * th][::-1]])
def star(x, z, r, n=4, inner=.32, rot=0.): return poly([(x + (r if i % 2 == 0 else r * inner) * math.sin(rot + i * math.pi / n), z + (r if i % 2 == 0 else r * inner) * math.cos(rot + i * math.pi / n)) for i in range(2 * n)])

def draw(st, e, t=0.):
    a = np.zeros((H, W, 4), np.uint8); surf = skia.Surface(a); c = surf.getCanvas(); c.clear(0); c.scale(PX, -PX); c.translate(-X0, -Z1); ink = st["ink"]
    # blush: soft glow plus pencil hatching
    for k in (-1, 1):
        c.drawOval(oval(k * .243, .185, .062, .036), fill(st["blush"], .62 * e["blush"], .014))
        if e["blush"] > .55:
            for i in (-1, 0, 1): c.drawLine(k * .243 + i * .020 - .006, .173, k * .243 + i * .020 + .006, .197, line(st["blush2"], .0055, (e["blush"] - .55) * 1.9))
        for x, z in st.get("freckles", ()): c.drawCircle(k * x, z, .0062, fill(st["blush2"], .75))
    if e["gloom"] > .02:
        for i in range(9): x = -.25 + i * .0625; c.drawLine(x, .52, x, .44 - .045 * (i % 3), line("4a4f8f", .006, .55 * e["gloom"]))
    # eyes
    for k in (-1, 1):
        op = e["open"] * (1 - (e["wink"] if k == st["wink"] else 0)); cx, cz = k * .158, .292; rx, rz = .078 * e["eye"], .100 * e["eye"]; x = cx + rx * U; ro = k * U; dome = np.sqrt(np.clip(1 - U ** 2, 0, 1))
        if op < .13:                                                 # closed: a single confident brush curve
            arc = e["arc"] if not (e["wink"] > .5 and k == st["wink"]) else 1.; z = cz - .012 + arc * .050 * (1 - U ** 2) - arc * .018; th = .0105 * (.35 + .65 * dome)
            c.drawPath(ribbon(x, z, th), fill(ink))
            if st["lash"]: [c.drawPath(ribbon(np.linspace(xx, xx + k * .024, 8), np.linspace(zz, zz + dz, 8), np.linspace(.006, .001, 8)), fill(ink)) for xx, zz, dz in ((cx + k * rx * .97, z[-1], .012), (cx + k * rx * .82, z[-6], .024))]
        else:
            shape = np.clip(1 - np.abs(U) ** 2.7, 0, 1) ** (1 / 2.3); up = -rz + 2 * rz * op * .98 + e["tilt"] * rz * ro + .20 * rz * (1 - U ** 2) * min(1, op); lowl = -rz + e["lo"] * rz * 1.3 * (.55 + .45 * (1 - U ** 2))
            top = np.minimum(shape * rz, up); bot = np.maximum(-shape * rz, lowl); bad = top < bot; mid = (top + bot) / 2; top = np.where(bad, mid, top); bot = np.where(bad, mid, bot)
            P = poly(np.r_[np.c_[x, cz + top], np.c_[x, cz + bot][::-1]]); c.drawPath(P, fill("fffdf8")); c.save(); c.clipPath(P, skia.ClipOp.kIntersect, True)
            tr = e["tremble"] * .004; ix = cx + e["gx"] * .030 + tr * math.sin(t * 61); iz = cz - .004 + e["gz"] * .034 + tr * math.cos(t * 47); R = .060 * (.55 + .45 * e["pupil"]) * e["eye"]; Rz = R * 1.24
            g = skia.GradientShader.MakeLinear([skia.Point(ix, iz + Rz), skia.Point(ix, iz - Rz)], [col(st["iris"][0]), col(st["iris"][1]), col(st["iris"][2])], [0., .5, 1.])
            c.drawOval(oval(ix, iz, R, Rz), fill(ink)); c.drawOval(oval(ix, iz, R * .86, Rz * .88), fill("ffffff", shader=g))
            q = .56 if e["pupil"] > .6 else .5; c.drawOval(oval(ix, iz + .006, R * q, Rz * q), fill("160d18"))
            c.drawArc(oval(ix, iz, R * .66, Rz * .68), 215, 110, False, line(st["iris"][3], .0075, .75))                               # light caught in the iris
            c.drawPath(poly(np.r_[np.c_[x, cz + top + .02], np.c_[x, cz + top - .017][::-1]]), fill("6d5a8c", .33, .004))            # shadow under the lid
            if e["well"] > .02: c.drawPath(poly(np.r_[np.c_[x, cz + bot + e["well"] * (.022 + .005 * np.sin(U * 7 + t * 6))], np.c_[x, cz + bot - .01][::-1]]), fill("bfe6ff", .85))
            s = e["spark"]; c.drawOval(oval(ix - .020 * R / .06, iz + .034 * R / .06, .019 * R / .06, .023 * R / .06), fill("ffffff", 1 - .999 * s)); c.drawCircle(ix + .021 * R / .06, iz - .032 * R / .06, .0095 * R / .06, fill("ffffff"))
            if s > .02: w = 1 + .16 * math.sin(t * 9 + k); c.drawPath(star(ix - .012, iz + .022, .043 * s * w, 4, .36, .12 * math.sin(t * 4)), fill("ffffff")); c.drawPath(star(ix + .024, iz - .030, .021 * s / w, 4, .36), fill("fff3b8"))
            c.restore()
            c.drawPath(ribbon(x, cz + top, .0105 * (.30 + .70 * dome) * np.where(ro > 0, 1 + .35 * ro, 1)), fill(ink)); m = np.abs(U) < .62; c.drawPath(ribbon(x[m], (cz + bot)[m], .0032 * dome[m]), fill(ink, .8))
            if op < .8: c.drawPath(ribbon(x[m], (cz + top)[m] + .020, .0025 * dome[m]), fill(ink, .35))                             # eyelid crease
            if st["lash"]:
                j = -5 if k > 0 else 4
                for d, l, dz in ((0, .032, .016), (6, .030, .029)): i = j - d if k > 0 else j + d; c.drawPath(ribbon(np.linspace(x[i], x[i] + k * l, 8), cz + top[i] + dz * np.linspace(0, 1, 8) ** 1.5, np.linspace(.0075, .001, 8)), fill(ink))
        # brows
        b = np.linspace(-1, 1, 30); ro = k * b; br = e["brow"] + (.030 * e["uneven"] * (1 if k == st["wink"] * -1 else -.35)); z = .447 + br + .020 * e["ang"] * ro + .018 * e["arch"] * (1 - b ** 2); th = st["browth"] * (1 - .55 * np.clip(ro, 0, 1)) * np.clip(1.25 - np.abs(b) ** 6, .3, 1)
        c.drawPath(ribbon(k * .160 + .068 * b - k * .006 * abs(e["ang"]), z, th), fill(st["brow"]))
        # tears
        if e["tear"] > .02:
            for i in range(3):
                q = (t * 1.5 + i / 3 + .2 * k) % 1; tx, tz = k * (.185 + .035 * q), .262 - .23 * q; r_ = .017 * e["tear"] * min(1, 5 * q + .3); c.drawPath(drop(tx, tz, r_), fill("8fd6ff", .95)); c.drawCircle(tx - .3 * r_, tz - .2 * r_, .25 * r_, fill("ffffff"))
    # nose: two small strokes
    c.drawPath(ribbon(np.linspace(-.014, .016, 14), .213 - .009 * (1 - np.linspace(-1, 1, 14) ** 2), .0042 * (1 - .8 * np.linspace(-1, 1, 14) ** 2)), fill(st["blush2"], .95)); c.drawCircle(-.004, .232, .007, fill("ffffff", .45, .002))
    # mouth
    w, o, sm = e["w"], e["mo"], e["smile"]; x = e["mx"] + w * U; cor = .034 * sm * (w / .08); z0 = .140; tilt = e["mx"] * .55 * U; wob = e["wob"] * .0065 * np.sin(U * 8.5 + t * 14 * e["wob"])
    base = z0 + cor * (U ** 2) - cor * .35 + tilt + wob
    if o < .012:
        c.drawPath(ribbon(x, base, .0072 * (.45 + .55 * np.sqrt(1 - U ** 2 * .98))), fill(ink))
        if sm > .4: [c.drawPath(ribbon(e["mx"] + k * w + k * np.linspace(-.006, .008, 8), base[0 if k < 0 else -1] + np.linspace(.008, -.007, 8), np.linspace(.002, .005, 8)), fill(ink)) for k in (-1, 1)]
        if sm < -.4: c.drawPath(ribbon(e["mx"] + .018 * np.linspace(-1, 1, 9), z0 - .034 + 0 * np.linspace(-1, 1, 9), np.full(9, .0022)), fill(ink, .5))
    else:
        dome = np.clip(1 - np.abs(U) ** (2.0 + .6 * (1 - e["round"])), 0, 1) ** .5; up = base + dome * o * (.42 * e["round"] + (.30 if sm < 0 else .05)); lo = base - dome * o * (.62 * e["round"] + (.62 if sm < 0 else 1.) * (1 - e["round"]))
        P = poly(np.r_[np.c_[x, up], np.c_[x, lo][::-1]]); c.drawPath(P, fill("5c1428")); c.save(); c.clipPath(P, skia.ClipOp.kIntersect, True)
        if e["tongue"] > .02: c.drawOval(oval(e["mx"] + .004, lo.min() + .004, w * .62, o * .42 * min(1, e["tongue"])), fill("f0707c")); c.drawLine(e["mx"] + .004, lo.min(), e["mx"] + .004, lo.min() + o * .26, line("c94c60", .004, .8))
        if e["teeth"] > .02: d = min(1, e["teeth"]) * min(.024, o * .42); c.drawPath(poly(np.r_[np.c_[x, up + .02], np.c_[x, up - d][::-1]]), fill("fffaf0"))
        if e["teeth"] > 1.2:                                          # clenched
            c.drawPath(P, fill("fffaf0", (e["teeth"] - 1) * 1.)); c.drawPath(ribbon(x, (up + lo) / 2, np.full(61, .0022)), fill(ink, .8)); [c.drawLine(e["mx"] + q * w, .05, e["mx"] + q * w, .25, line(ink, .004, .7)) for q in (-.6, -.2, .2, .6)]
        c.restore(); q = skia.Path(P); c.drawPath(q, line(ink, .0105))
    if e["sweat"] > .02: r_ = .024 * e["sweat"]; z = .405 - .020 * ((t * .8) % 1); c.drawPath(drop(.292, z, r_), fill("7fcdf7")); c.drawPath(drop(.292, z, r_), line("3f8fc4", .004)); c.drawCircle(.285, z - .006, .005, fill("ffffff"))
    im = a.astype(np.float32)                                        # numpy surfaces are straight (unpremultiplied) alpha
    if skia.kN32_ColorType == skia.kBGRA_8888_ColorType: im = im[..., [2, 1, 0, 3]]
    rgb = np.where(im[..., 3:] > 0, im[..., :3], np.array(st["skin"], np.float32)); return np.concatenate([rgb, im[..., 3:]], -1) / 255
def drop(x, z, r):
    a = np.linspace(-.5 * math.pi - 2.2, -.5 * math.pi + 2.2, 24); return poly(np.r_[np.c_[x + r * np.cos(a), z + r * np.sin(a)], [[x, z + 2.1 * r]]])

NOUR = dict(ink="2a1420", iris=("3a1a10", "8a4a1c", "e09a3c", "ffd98a"), blush="e8503f", blush2="a8402c", brow="2e1822", browth=.0125, lash=True, wink=-1, skin=(185, 118, 74))
MILO = dict(ink="2e1a1c", iris=("0f3d3a", "1f7f6c", "7fd6a0", "d8ffd0"), blush="ff7a70", blush2="d9694f", brow="b84a1c", browth=.0150, lash=False, wink=1, skin=(242, 189, 151), freckles=((.215, .222), (.262, .226), (.238, .204)))
LILA = dict(ink="1c1018", iris=("2a1546", "6b3fa8", "c79af0", "f0dcff"), blush="d9566a", blush2="8a3038", brow="1c121c", browth=.0120, lash=True, wink=1, skin=(134, 84, 58))
if __name__ == "__main__":                                            # flat proof sheet: face.py out.png
    import sys; from PIL import Image, ImageDraw
    n = list(X); o = Image.new("RGB", (8 * 300, 4 * 262), "white"); d = ImageDraw.Draw(o)
    for r, s in enumerate((NOUR, MILO)):
        for i, k in enumerate(n):
            f = Image.fromarray((draw(s, expr(k), .35) * 255).astype(np.uint8)); bg = Image.new("RGBA", f.size, s["skin"] + (255,)); bg.alpha_composite(f); p = (i % 8 * 300, (r * 2 + i // 8) * 262); o.paste(bg.convert("RGB").resize((296, 238)), p); d.text((p[0] + 6, p[1] + 240), k, fill="black")
    o.save(sys.argv[1])
