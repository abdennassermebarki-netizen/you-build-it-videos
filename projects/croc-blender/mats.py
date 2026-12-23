from lib import *
def cutmask(s, kind):
    """returns (mask that removes the surface, pink rim mask)"""
    cuts = []; rim = 0.
    if kind in ("ana", "bone"):
        h = s.xyz(s.co(G["HOLE"]))                               # round window over the heart (unit radius, near side only)
        r = s.ma("SQRT", s.add(s.mul(h[0], h[0]), s.mul(h[2], h[2]))); r = s.add(r, s.mul(s.sub(s.noise(s.co(G["HOLE"]), 1.6, 1.), .5), .22))
        near = s.ma("LESS_THAN", h[1], 0.); cuts.append(s.mul(s.ma("LESS_THAN", r, 1.), near)); rim = s.mul(s.mul(s.ma("LESS_THAN", r, 1.07), near), s.ma("LESS_THAN", 1., r))
        q = s.xyz(s.co(G["HEADCUT"]))                            # half of the head removed (unit box, near side only)
        cuts.append(s.mul(s.mul(s.ma("LESS_THAN", q[1], 0.), s.ma("GREATER_THAN", s.add(q[0], s.mul(s.noise(s.co(G["HEADCUT"]), 9., 1.), .1)), 0.)), s.ma("LESS_THAN", q[0], 1.4)))
    w = s.xyz(s.co(G["SWEEP"])); e = s.add(w[0], s.mul(s.sub(s.noise(s.co(G["SWEEP"]), 9., 2.), .5), .16))
    cuts.append(s.ma("LESS_THAN", e, 0.) if kind != "skin" else s.ma("GREATER_THAN", e, 0.))
    c = cuts[0]
    for x in cuts[1:]: c = s.ma("MAXIMUM", c, x)
    return c, rim
def flesh(name, light=True, lines=26, along=True, tendon=True, kind="ana", dist=.0035):
    s = Sh(name); uv = s.xyz(s.co(which="UV")); ob = s.co()
    v = uv[1] if along else uv[0]
    rid = s.sin(s.mul(v, lines * TAU)); ridn = s.add(s.mul(rid, .5), .5)
    n1 = s.noise(ob, 5., 3.)
    if light: col = s.mix(s.ss(.3, .75, n1), (.40, .018, .016), (.62, .045, .032))
    else: col = s.mix(s.ss(.3, .72, n1), (.13, .004, .008), (.27, .012, .014))
    col = s.mix(s.mul(s.sub(1, ridn), .5), col, (.10, .003, .006))
    if tendon:
        jag = s.mul(s.sub(s.noise(s.vec(s.mul(uv[0], 2.), s.mul(uv[1], 16.), 0.), 3., 2.), .5), .16)
        e = s.add(s.ma("ABSOLUTE", s.sub(uv[0], .5)), jag); col = s.mix(s.ss(.40, .455, e), col, (.80, .74, .62))
    c, rim = cutmask(s, kind); col = s.mix(rim, col, (.85, .30, .25))
    return s.out(s.bsdf(col, .34, .55, s.bump(ridn, dist, .8)), c)
def bone(name="bone", pits=0., col=(.74, .68, .55), kind="bone"):
    s = Sh(name); ob = s.co(); n = s.noise(ob, 9., 4.); c1 = s.mix(s.ss(.25, .75, n), tuple(x * .72 for x in col), col)
    h = s.mul(s.noise(ob, 45., 3.), .35)
    if pits:
        d = s.voro(ob, 42., "F1")[0]; pit = s.ss(.10, .38, d); h = s.add(h, s.mul(pit, pits))
        c1 = s.mix(s.mul(s.sub(1, pit), .5), c1, (.40, .31, .20))
    c, rim = cutmask(s, kind); return s.out(s.bsdf(c1, .42, .15, s.bump(h, .008, .7)), c)
def plain(name, col, rough=.4, coat=0., kind=None, n=.15, bump=.0, bs=30.):
    s = Sh(name); ob = s.co(); f = s.noise(ob, 6., 3.); c = s.mix(f, tuple(x * (1 - n) for x in col), tuple(min(1, x * (1 + n)) for x in col))
    cut = cutmask(s, kind)[0] if kind else None
    return s.out(s.bsdf(c, rough, coat, s.bump(s.noise(ob, bs, 3.), bump) if bump else None), cut)
def eye(name="eye"):
    s = Sh(name); o = s.xyz(s.co())          # unit sphere, looks along -y; vertical slit pupil
    r = s.ma("SQRT", s.add(s.mul(o[0], o[0]), s.mul(o[2], o[2])))
    slit = s.ma("SQRT", s.add(s.mul(s.mul(o[0], o[0]), 22.), s.mul(o[2], o[2])))
    n = s.noise(s.scale(s.co(), (12, 12, 3)), 3., 3.)
    c = s.mix(s.ss(.2, .75, n), (.42, .30, .02), (.80, .66, .06)); c = s.mix(s.ss(.62, .72, r), c, (.05, .06, .02)); c = s.mix(s.ss(.66, .56, slit), c, (.003, .003, .003))
    return s.out(s.bsdf(c, .06, 1.))
def heart():
    s = Sh("heart"); ob = s.co(); n = s.noise(ob, 4., 3.); c = s.mix(s.ss(.3, .7, n), (.42, .02, .018), (.75, .085, .05))
    return s.out(s.bsdf(c, .2, .9, s.bump(s.noise(ob, 14., 2.), .02, .5)))
def skin():
    s = Sh("skin"); uv = s.co(which="UV"); u = s.xyz(uv); g = s.n("ShaderNodeNewGeometry"); nz = s.xyz(g.outputs["Normal"])[2]
    d = s.voro(uv, 1., "DISTANCE_TO_EDGE", .55)[0]; cell = s.voro(uv, 1., "F1", .55)[1]; ce = s.xyz(cell)[0]
    dome = s.ss(0., .15, d); ob = s.co(); n = s.noise(ob, 3.2, 3.); fine = s.noise(ob, 60., 3.)
    top = s.mix(s.ss(.35, .65, n), (.095, .115, .040), (.255, .255, .095)); top = s.mix(s.mul(ce, .35), top, (.34, .32, .14))
    band = s.ss(.52, .66, s.noise(s.scale(ob, (2.6, .5, .5)), 1.6, 2.)); top = s.mix(s.mul(band, .65), top, (.050, .062, .024))
    c = s.mix(s.ss(-.15, -.75, nz), top, (.66, .58, .34)); c = s.mix(s.mul(s.sub(1, dome), .75), c, (.018, .018, .010))
    h = s.add(dome, s.mul(fine, .22)); return s.out(s.bsdf(c, .55, .06, s.bump(h, .009, .85)), cutmask(s, "skin")[0])
