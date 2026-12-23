from lib import *
import mats as M
from mathutils.bvhtree import BVHTree
BODY = Loft([(1.16,.29,.15,.13,2.2),(.95,.285,.21,.17,2.2),(.65,.275,.31,.215,2.3),(.2,.27,.385,.245,2.4),(-.3,.27,.37,.235,2.4),(-.75,.27,.26,.205,2.3),(-1.05,.26,.185,.185,2.2),(-1.6,.23,.115,.155,2.1),(-2.3,.17,.05,.105,2.),(-2.95,.11,.008,.03,2.)])
UP = Loft([(-.12,.075,.115,.065,2.6),(-.04,.075,.165,.085,3.2),(.1,.07,.19,.088,3.4),(.24,.058,.172,.075,3.),(.38,.042,.146,.060,2.6),(.52,.034,.134,.052,2.6),(.62,.034,.142,.054,2.6),(.72,.027,.112,.043,2.5),(.80,.029,.102,.043,2.5),(.92,.038,.122,.052,2.4),(1.0,.037,.104,.049,2.3),(1.05,.030,.055,.030,2.2),(1.062,.022,.008,.006,2.)])
JAW = Loft([(-.20,-.05,.05,.03,2.2),(-.13,-.07,.14,.05,2.4),(0,-.085,.172,.058,2.5),(.2,-.078,.158,.046,2.6),(.4,-.066,.130,.036,2.6),(.6,-.060,.112,.032,2.6),(.75,-.056,.098,.031,2.6),(.9,-.052,.098,.030,2.5),(1.0,-.045,.066,.024,2.3),(1.03,-.040,.008,.006,2.)])
HINGE = (1.0, 0, .315)
NT, SEG, TX = 10, .2, -.92
sides = [1, -1]
th = lambda t, s: t if s > 0 else TAU - t

def scute(c, l, w, h):
    a = np.linspace(-1, 1, 9); V = []; U = []
    for x in a:
        for y in a:
            r = max(abs(x), abs(y)); e = (1 - r ** 4); z = h * e * (.45 + .55 * (1 - abs(y)) ** 1.5) * (1 - .35 * x)
            V.append((x * l, y * w, z - .004)); U.append((x * 1.3, y * 1.3))
    F = [(i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1) for i in range(8) for j in range(8)]
    return np.array(V) + np.array(c), F, np.array(U)
def tooth(p, L, lean=0., back=.25, down=True, r=None):
    n = 12; u = np.linspace(0, 1, n); sg = -1 if down else 1; r = r or L * .23
    P = np.stack([p[0] - back * L * u ** 2, p[1] + lean * L * u * (1 - .6 * u), p[2] + sg * L * u], -1)
    return tube(P, r * (1 - u ** 1.6) + .0006, nv=12)
def sidepoly(name, pts, y, mat, parent, thick=.02):
    pts = np.asarray(pts, float); n = len(pts); V = np.vstack([np.c_[pts[:, 0], np.full(n, y), pts[:, 1]], np.c_[pts[:, 0], np.full(n, y + thick), pts[:, 1]]])
    F = [tuple(range(n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(name, V, F, mat, parent, smooth=False, uv=np.c_[V[:, 0], V[:, 2]])

def arm(body, obs):
    ad = bpy.data.armatures.new("tail"); a = link(bpy.data.objects.new("tail", ad), body); bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT"); b = ad.edit_bones.new("torso"); b.head = (1.2, 0, .27); b.tail = (TX, 0, .27); par = b
    for i in range(NT):
        e = ad.edit_bones.new(f"t{i}"); e.head = (TX - i * SEG, 0, .25); e.tail = (TX - (i + 1) * SEG, 0, .25); e.parent = par; par = e
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in obs:
        gs = [ob.vertex_groups.new(name="torso")] + [ob.vertex_groups.new(name=f"t{i}") for i in range(NT)]
        for v in ob.data.vertices:
            f = np.clip((TX - v.co.x) / SEG + .5, 0, NT - .001); i = int(f); w = f - i
            gs[i].add([v.index], 1 - w, "REPLACE")
            if i + 1 <= NT and w > 0: gs[min(i + 1, NT)].add([v.index], w, "ADD")
        m = ob.modifiers.new("a", "ARMATURE"); m.object = a
    for p in a.pose.bones: p.rotation_mode = "XYZ"
    return a

def make_heart(parent):
    H = empty("heart", parent); hm = M.heart(); red = M.plain("aorta", (.72, .10, .045), .22, .8); blue = M.plain("vein", (.07, .09, .46), .22, .8); pur = M.plain("pulm", (.27, .13, .50), .22, .8)
    cor = M.plain("coronary", (.90, .20, .06), .25, .7); cov = M.plain("corvein", (.12, .13, .55), .25, .7); fat = M.plain("fat", (.86, .62, .28), .35, .4)
    v = obj("ventr", [ellip((-.12, 0, -.10), (.50, .44, .62)), ellip((.20, -.03, -.12), (.44, .42, .56)), ellip((.10, -.02, -.52), (.30, .29, .40), R=rot("Y", .3))], hm, H); remesh(v, .035, 8)
    au = obj("auric", [ellip((-.46, -.05, .40), (.25, .26, .23)), ellip((-.30, -.17, .47), (.18, .17, .15)), ellip((.44, -.05, .42), (.23, .25, .20)), ellip((.33, -.2, .40), (.15, .14, .13))], M.plain("auric", (.55, .06, .05), .25, .8), H); remesh(au, .03, 4)
    T = lambda P, r, n=40: tube(spline(P, n), r, nv=24)
    obj("ao", [T([(0, .05, .35), (-.02, 0, .85), (.12, .02, 1.12), (.42, .10, 1.12), (.60, .16, .80), (.62, .2, -.1)], .135)] + [T([(x, .04, 1.1), (x + .02, .02, 1.5)], .05) for x in (.08, .22, .36)], red, H)
    obj("pu", [T([(.10, -.25, .30), (.10, -.27, .62), (-.06, -.18, .86), (-.55, -.05, .93)], .125), T([(.05, -.22, .80), (.4, -.1, .88), (.78, 0, .86)], .09)] + [T([(-.5, -.05, .93), (-.85, -.05, .93 + d)], .055) for d in (.14, 0., -.14)], pur, H)
    obj("vc", [T([(-.42, .05, .3), (-.44, .06, .9), (-.42, .08, 1.45)], .12), T([(-.42, .1, .2), (-.46, .16, -.5), (-.44, .2, -1.1)], .11)], blue, H)
    bv = BVHTree.FromPolygons([x.co[:] for x in v.data.vertices], [p.vertices[:] for p in v.data.polygons])
    def lay(pts, r, taper=True, n=26):
        o = []
        for x, z in spline(pts, n):
            h = bv.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))[0]
            if h: o.append(np.array(h) + (0, -r * .35, 0))
        u = np.linspace(1, .3 if taper else 1, len(o)); return tube(np.array(o), r * u, nv=10) if len(o) > 3 else None
    def tree(x0, z0, x1, z1, r, seed):
        g = np.random.default_rng(seed); main = [(x0, z0), (lerp(x0, x1, .35) + .03, lerp(z0, z1, .35)), (lerp(x0, x1, .7) - .03, lerp(z0, z1, .7)), (x1, z1)]; P = [lay(main, r, n=50)]
        for u in np.linspace(.12, .88, 8):
            for sg in sides:
                bx, bz = lerp(x0, x1, u), lerp(z0, z1, u); L = .30 * (1 - .5 * u) * g.uniform(.8, 1.2); e = (bx + sg * L, bz - L * .75); mid = (bx + sg * L * .5, bz - L * .25)
                P.append(lay([(bx, bz), mid, e], r * .55)); P.append(lay([mid, (mid[0] + sg * L * .15, mid[1] - L * .5)], r * .35))
        return [p for p in P if p]
    lerp = lambda a, b, t: a + (b - a) * t
    obj("cor", tree(.10, .28, .14, -.80, .022, 1) + [lay([(-.5, .22), (-.2, .27), (.15, .25), (.5, .2)], .03, False)], cor, H)
    obj("cov", tree(.055, .27, .09, -.78, .019, 2), cov, H)
    obj("fatb", [ellip((x, -.40 + .35 * abs(x) ** 1.4, .26 + .02 * math.sin(x * 20)), (.07, .05, .045), 10, 14) for x in np.linspace(-.42, .46, 12)], fat, H)
    return H

def build():
    root = empty("croc"); body = empty("body", root); R = {"root": root, "body": body}
    dark = M.flesh("dark", False, 64, tendon=False, dist=.003); red = M.flesh("red", True, 9); redthin = M.flesh("redthin", True, 6); ivory = M.bone("ivory"); skull = M.bone("skull", pits=1.)
    skinm = M.skin(); toothm = M.plain("tooth", (.80, .75, .62), .22, .6, n=.08); pink = M.plain("pink", (.66, .25, .22), .3, .6, "ana", bump=.004); claw = M.plain("claw", (.07, .06, .05), .3, .4)
    R["mats"] = dict(red=red, ivory=ivory, pink=pink)
    B = []
    # -------- body: dark base, ribs, muscles, back plates
    B.append(BODY.mesh("base", dark, body, 220, 96))
    ribs = []
    for i, x in enumerate(np.linspace(.62, -.50, 11)):
        for s in sides:
            t = np.linspace(.50, 2.30, 40); P = BODY.p(x - .10 * np.sin((t - .5) / 1.8 * np.pi * .5), th(t, s), .004); C = BODY.p(x + 0 * t, th(t, s), .2)
            ribs.append(tube(P, .0135 * belly(40, .25, .5), .012, C - P, 14))
    ribs += [ellip((x, 0, float(BODY.f[0](x) + BODY.f[2](x)) + .008), (.020, .020, .026), 12, 16) for x in np.arange(1.02, -2.7, -.075)]
    B.append(obj("ribs", ribs, ivory, body))
    mus = []; mus2 = []
    for s in sides:
        O = lambda pts, w, h=None, lift=0., sharp=.75: on(BODY, [(x, th(t, s)) for x, t in pts], w, h, 60, lift, sharp)
        mus += [O([(1.0, .28), (.4, .24), (-.3, .24), (-.95, .28)], .062, .034), O([(1.02, .62), (.6, .50), (0, .47), (-.6, .50), (-.98, .60)], .045, .028),
                O([(-.55, .55), (-1.1, .8), (-1.7, .8), (-2.45, .8)], .062, .040), O([(-.55, 1.9), (-1.0, 2.0), (-1.55, 2.1), (-2.2, 2.1)], .085, .055), O([(-.95, .32), (-1.6, .3), (-2.6, .3)], .036, .026),
                O([(1.12, .55), (.92, .7), (.72, .95)], .050, .034), O([(1.13, 1.0), (.95, 1.15), (.72, 1.35)], .052, .036), O([(1.13, 1.5), (.95, 1.65), (.72, 1.75)], .050, .034), O([(1.13, 2.05), (.92, 2.15), (.62, 2.25)], .048, .03),
                O([(.80, .60), (.71, 1.0), (.66, 1.55)], .062, .05, .01), O([(.64, .55), (.655, 1.0), (.64, 1.6)], .058, .046, .01), O([(.88, 1.9), (.76, 1.75), (.64, 1.6)], .055, .04, .01),
                O([(-.42, .55), (-.55, 1.0), (-.60, 1.6)], .066, .05, .01), O([(-.62, .52), (-.66, 1.0), (-.64, 1.6)], .060, .05, .01), O([(-.85, .75), (-.78, 1.15), (-.68, 1.6)], .058, .045, .008)]
        for k in range(6):
            mus2.append(O([(.50 - .13 * k, .60 + .06 * k), (.57 - .05 * k, .95 + .06 * k), (.64, 1.45 + .03 * k)], .020, .014, .012))
        for k in range(7):
            x = .42 - k * .14; mus2.append(O([(x + .07, 2.42), (x, 2.28), (x - .09, 2.12)], .026, .013, .004))
        for k in range(4): mus.append(O([(.55 - k * .27, 2.72), (.40 - k * .27, 2.72), (.29 - k * .27, 2.72)], .075, .02))
        for k in range(9): x = -1.08 - k * .17; mus2.append(O([(x + .05, .95), (x - .05, 1.45), (x + .05, 1.95)], .040 - .0032 * k, .018, .002))
    B += [obj("mus", mus, red, body), obj("mus2", mus2, redthin, body)]
    pl = []; plS = []
    for x in np.arange(.80, -1.0, -.105):
        for y, w in ((.045, .040), (.135, .038)):
            for s in sides:
                t = math.asin(min(.9, (y / float(BODY.f[1](x))) ** 1.05)); p = BODY.p(x, th(t, s)); (pl if y < .1 else []).append(scute(p + (0, 0, .012), .036, w * .78, .030)); plS.append(scute(p + (0, 0, .006), .050, w, .034))
    for x in np.arange(-1.02, -2.85, -.095):
        top = float(BODY.f[0](x) + BODY.f[2](x)); f = (x + 3.1) / 2.1
        for s in (sides if x > -1.75 else [0]):
            y = s * .042 * f; k = scute((0, 0, 0), .046, .014, .085 * min(1, f + .25)); kk = (k[0] + (x, y, top - .012), k[1], k[2]); plS.append(kk); pl.append((k[0] * (.72, .8, .7) + (x, y, top - .004), k[1], k[2]))
    B.append(obj("plates", pl, ivory, body))
    skb = BODY.mesh("skinbody", skinm, body, 260, 120, .022, lambda x, t: .006 * np.sin(x * 55) * np.sin(t) ** 2 + .035 * np.exp(-((x - .64) / .14) ** 2 - ((np.minimum(t, TAU - t) - 1.3) / .5) ** 2) + .05 * np.exp(-((x + .62) / .16) ** 2 - ((np.minimum(t, TAU - t) - 1.3) / .55) ** 2), (24, 50)); B.append(skb)
    B.append(obj("skinpl", plS, skinm, body)); SK = [skb, B[-1]]; R["arm"] = arm(body, B); AN = [b for b in B if b not in SK]
    # -------- heart
    hp = empty("heartpos", body, (.40, -.03, .255)); R["heart"] = make_heart(hp); R["heartpos"] = hp; R["heart"].scale = (.125,) * 3
    cs = Sh("cavback"); cv = cs.noise(cs.co(), 14., 3.); cm = cs.out(cs.bsdf(cs.mix(cv, (.045, .004, .008), (.13, .014, .020)), .4, .4, cs.bump(cv, .02)), fog=False); a_ = np.linspace(0, TAU, 49)[:-1]; R["cav"] = sidepoly("cav", np.c_[.42 + .32 * np.cos(a_), .268 + .205 * np.sin(a_)], .13, cm, body)
    lung = obj("lung", [ellip((.02, .1, .30), (.42, .16, .13)), ellip((.05, .16, .22), (.35, .12, .09))], M.plain("lung", (.62, .26, .25), .4, .4, bump=.01, bs=22), body)
    # -------- head
    head = empty("head", body, HINGE); jaw = empty("jaw", head); R["head"] = head; R["jaw"] = jaw
    def updisp(x, t):
        tt = np.minimum(t, TAU - t); ridge = .012 * np.exp(-((tt - .55) / .16) ** 2) * np.clip((.9 - x) / .5, 0, 1) * np.clip((x - .2) / .1, 0, 1); fest = .010 * np.sin(x * 21 + .6) * np.exp(-((tt - 1.75) / .4) ** 2); back = -.035 * np.exp(-((x - .03) / .055) ** 2 - ((tt - .5) / .30) ** 2); lat = -.045 * np.exp(-((x - .075) / .05) ** 2 - ((tt - 1.25) / .24) ** 2)
        return ridge + fest + back + lat
    AN += [UP.mesh("skull", skull, head, 260, 120, 0, updisp), JAW.mesh("mandible", skull, jaw, 220, 90, 0, lambda x, t: .006 * np.sin(x * 23) * np.exp(-((np.minimum(t, TAU - t) - 1.2) / .4) ** 2) - .022 * np.exp(-((x - .10) / .06) ** 2 - ((np.minimum(t, TAU - t) - 1.5) / .3) ** 2))]
    bulge = lambda x, t: .055 * np.exp(-((x + .02) / .13) ** 2 - ((np.minimum(t, TAU - t) - 1.6) / .8) ** 2)
    SK += [UP.mesh("skinup", skinm, head, 240, 110, .010, lambda x, t: .8 * np.maximum(0, updisp(x, t)) * 1.0, (30, 34)), JAW.mesh("skinjaw", skinm, jaw, 200, 90, .010, bulge, (30, 30))]
    hm = []; jm = []; R["jowl"] = []
    for s in sides:
        Y = lambda P: [(x, -y * s, z) for x, y, z in P]; NN = lambda n: np.tile([0, -s, 0.], (n, 1))
        hm += [muscle(Y([(.30, .160, .045), (.50, .144, .028), (.72, .118, .018)]), .022, .010, NN(40)), muscle(Y([(-.10, .06, .15), (.0, .10, .158), (.10, .13, .145)]), .034, .018), muscle(Y([(-.10, .11, .11), (-.02, .165, .10), (.09, .187, .11)]), .030, .02, NN(40)), muscle(Y([(.12, .186, .06), (.24, .175, .035), (.36, .152, .02)]), .022, .012, NN(40))]
        jm += [muscle(Y([(.16, .168, -.085), (.38, .138, -.072), (.68, .112, -.064)]), .024, .012, NN(40)), muscle(Y([(-.05, .09, -.135), (.2, .08, -.128), (.55, .03, -.095)]), .035, .016)]
        for nm, P, w, h, par in (("jowl", [(.20, .150, -.095), (.08, .185, -.115), (-.07, .185, -.105), (-.17, .12, -.045)], .070, .050, jaw), ("add1", [(.105, .172, .080), (.055, .196, .01), (.045, .185, -.075)], .040, .030, head), ("add2", [(.03, .165, .085), (-.015, .195, .01), (-.03, .180, -.08)], .038, .032, head)):
            v, f, u = muscle(Y(P), w, h, NN(40)); c = v.mean(0); o = mesh(nm, v - c, f, red, par, u); o.location = c; R["jowl"].append(o); AN.append(o)
    AN += [obj("hm", hm, redthin, head), obj("jm", jm, redthin, jaw)]
    # gums, teeth, tongue
    def gx(L, x, dz, k): return np.stack([x, -k * L.f[1](x) * .90, dz + 0 * x], -1)
    x = np.linspace(.10, 1.01, 60); up = []; lo = []; gum = []; gumj = []
    for s in sides:
        gum.append(tube(gx(UP, x, 0, s) + np.c_[0 * x, 0 * x, UP.f[0](x) - UP.f[2](x) * .86], .011, .009)); gumj.append(tube(gx(JAW, x, 0, s) + np.c_[0 * x, 0 * x, JAW.f[0](x) + JAW.f[2](x) * .84], .010, .009))
        for i, xx in enumerate(np.linspace(.17, 1.0, 17)):
            L = .034 + .030 * max(0, math.sin(i * .95 + .6)) + (.022 if i in (9, 13) else 0); p = (xx, -s * float(UP.f[1](xx)) * .93, float(UP.f[0](xx) - UP.f[2](xx) * .80))
            if i == 9 and s > 0: R["bt"] = (p, .112); continue
            up.append(tooth(p, L, -s * .18))
        for i, xx in enumerate(np.linspace(.20, .985, 16)):
            L = .030 + .024 * max(0, math.sin(i * 1.1 + 2)) + (.030 if i == 11 else 0); lo.append(tooth((xx, -s * float(JAW.f[1](xx)) * .84, float(JAW.f[0](xx) + JAW.f[2](xx) * .75)), L, -s * .05, down=False))
    R["teeth"] = [obj("upt", up, toothm, head), obj("lot", lo, toothm, jaw)]; gu = [obj("gum", gum, pink, head), obj("gumj", gumj, pink, jaw)]
    tg = obj("tongue", [ellip((.42, 0, -.045), (.36, .062, .020)), ellip((.12, 0, -.045), (.12, .10, .022))], pink, jaw); pal = obj("palate", [ellip((.45, 0, UP.f[0](.5) - .040), (.48, .080, .010))], M.plain("palate", (.70, .36, .27), .35, .5, "ana", bump=.006, bs=60), head); R["tongue"] = [tg, pal]
    p, L = R["bt"]; R["bigtooth"] = mesh("bigtooth", *tooth((0, 0, 0), L, -.18, r=.024)[:2], toothm, head); R["bigtooth"].location = p; R["newtooth"] = mesh("newtooth", *tooth((0, 0, 0), L, -.18, r=.024)[:2], toothm, head); R["newtooth"].location = p
    # eyes + nostrils: own objects so they can travel to the top of the head
    em = M.eye(); lidm = M.plain("lid", (.70, .62, .47), .4, .3, "ana", bump=.004); R["eyes"] = []; R["nost"] = []; hole = M.plain("hole", (.012, .006, .006), .5)
    for s in sides:
        g = empty(f"eye{s}", head); e = obj("ball", [ellip((0, 0, 0), (1, 1, 1), 40, 48)], em, g); e.scale = (.040,) * 3; e.rotation_euler = (0, 0, 0 if s > 0 else math.pi)
        a = np.linspace(0, TAU, 40); ring = tube(np.c_[np.cos(a) * .041, 0 * a - .012 * s, np.sin(a) * .036], .0115, .013); mound = ellip((0, .030 * s, -.004), (.066, .042, .046))
        AN.append(obj("orbit", [ring, mound], lidm, g)); SK.append(obj("orbitS", [(ring[0] * 1.03, ring[1], ring[2] * 12), (ellip((0, .028 * s, -.004), (.074, .046, .052))[0], mound[1], mound[2] * 13)], skinm, g)); R["eyes"].append((g, s))
        g = empty(f"nos{s}", head); AN.append(obj("nm", [ellip((0, 0, -.008), (.036, .026, .020))], lidm, g)); SK.append(obj("nmS", [(lambda q: (q[0], q[1], q[2] * 5))(ellip((0, 0, -.008), (.040, .030, .022)))], skinm, g)); obj("nh", [ellip((.002, 0, .010), (.017, .009, .006), R=rot("Z", .35 * s))], hole, g); R["nost"].append((g, s))
    # -------- legs
    R["legs"] = {}
    def boneT(a, b, r): u = np.linspace(-1, 1, 26); return tube(spline([a, b], 26), r * (.62 + .65 * np.abs(u) ** 5) * np.where(np.abs(u) > .96, .75, 1), nv=16)
    for key, (x, y, z, L1, L2, fr) in dict(FL=(.63, .30, .24, .23, .20, 1), FR=(.63, -.30, .24, .23, .20, 1), RL=(-.62, .29, .25, .27, .23, 0), RR=(-.62, -.29, .25, .27, .23, 0)).items():
        s = 1 if y > 0 else -1; hip = empty("hip" + key, body, (x, -y, z)); kn = empty("kn" + key, hip, (0, 0, -L1)); ft = empty("ft" + key, kn, (0, 0, -L2)); W = 1.25 if not fr else 1.
        AN += [obj("ub", [boneT((0, 0, .02), (0, 0, -L1), .036 * W), ellip((0, 0, -L1), (.036 * W, .036 * W, .03))], ivory, hip), obj("lb", [boneT((.014, 0, -.02), (.014, 0, -L2), .022 * W), boneT((-.018, .004, -.02), (-.018, .004, -L2), .017 * W)], ivory, kn)]
        um = [muscle([(math.cos(a) * .03 * W, math.sin(a) * .03 * W, .05), (math.cos(a) * .062 * W, math.sin(a) * .062 * W, -L1 * .42), (math.cos(a) * .026, math.sin(a) * .026, -L1 * 1.04)], .046 * W, .036 * W, np.tile([math.cos(a), math.sin(a), 0], (40, 1))) for a in np.arange(5) * TAU / 5 + .3]
        lm = [muscle([(math.cos(a) * .024, math.sin(a) * .024, .02), (math.cos(a) * .040 * W, math.sin(a) * .040 * W, -L2 * .32), (math.cos(a) * .018, math.sin(a) * .018, -L2 * .98)], .029 * W, .023 * W, np.tile([math.cos(a), math.sin(a), 0], (40, 1)), sharp=1.3) for a in np.arange(6) * TAU / 6]
        AN += [obj("um", um, red, hip), obj("lm", lm, redthin, kn)]
        nt = 5 if fr else 4; fb = []; cl = []; fs = [ellip((.045, 0, -.022), (.085 * W, .062 * W, .034))]
        for k in range(nt):
            a = (k - (nt - 1) / 2) * (.42 if fr else .30) * s; d = np.array([math.cos(a), -math.sin(a), 0]); ln = (.165 if fr else .20) * (1 - .10 * abs(k - (nt - 1) / 2)); q = lambda u, z: d * ln * u + (0, 0, z)
            fb += [boneT(q(.02, -.004), q(.42, -.022), .0125), boneT(q(.45, -.023), q(.70, -.034), .0105), boneT(q(.73, -.035), q(.90, -.042), .009)]; cl.append(tube(spline([q(.90, -.040), q(1.02, -.040), q(1.12, -.052)], 12), .0095 * np.linspace(1, .05, 12), nv=10)); fs.append(tube(spline([q(.1, -.015), q(.5, -.024), q(.95, -.040)], 16), .023 * np.linspace(1.1, .62, 16), nv=14))
        for k in range(6): a = k * TAU / 6; fb.append(ellip((math.cos(a) * .022, math.sin(a) * .024, .002), (.017, .017, .015), 10, 12))
        AN.append(obj("fb", fb, ivory, ft)); obj("claw", cl, claw, ft); sf = remesh(obj("skf", fs, skinm, ft), .008, 5)
        lay = sf.data.uv_layers.new(name="UV"); co = np.array([v.co for v in sf.data.vertices]); li = np.empty(len(sf.data.loops), int); sf.data.loops.foreach_get("vertex_index", li); lay.data.foreach_set("uv", np.stack([co[:, 0], co[:, 1] + co[:, 2]], -1)[li].ravel() * 40); SK.append(sf)
        def lim(P, r, par, nm):
            v, f, u = tube(spline(P, 40), np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(r)), r), nv=36); SK.append(mesh(nm, v, f, skinm, par, u * (8, 18)))
        lim([(0, 0, .10), (0, 0, 0), (0, 0, -L1 * .5), (0, 0, -L1 * 1.02)], [.02, .098 * W, .108 * W, .070 * W], hip, "sku"); lim([(0, 0, .05), (0, 0, -.02), (0, 0, -L2 * .4), (0, 0, -L2), (.02, 0, -L2 - .03)], [.02, .068 * W, .066 * W, .042 * W, .038 * W], kn, "skl")
        R["legs"][key] = (hip, kn, ft, s, fr)
    # -------- section through the middle of the head (shown for the throat scenes)
    sec = []; fl = M.plain("cutflesh", (.56, .10, .085), .35, .5, bump=.004, bs=40); mar = M.bone("cutbone", .6, (.80, .66, .46), None) if False else M.plain("cutbone", (.74, .58, .37), .5, .1, bump=.003, bs=120); cav = M.plain("cavity", (.10, .010, .014), .4, .3)
    def band(L, a, b, k0, k1, n=60): x = np.linspace(a, b, n); zc, h = L.f[0](x), L.f[2](x); return np.r_[np.c_[x, zc + h * k1], np.c_[x, zc + h * k0][::-1]]
    sec += [sidepoly("su", band(UP, -.11, 1.055, -.97, .97), .0, fl, head), sidepoly("su2", band(UP, .0, 1.02, -.62, .70), -.006, mar, head), sidepoly("sj", band(JAW, -.19, 1.025, -.97, .97), .0, fl, jaw), sidepoly("sj2", band(JAW, .12, 1.0, -.66, .35), -.006, mar, jaw)]
    x = np.linspace(.40, 1.13, 40); nb = np.r_[np.c_[x, BODY.f[0](x) + BODY.f[2](x) * .97], np.c_[x, BODY.f[0](x) - BODY.f[2](x) * .97][::-1]] - (HINGE[0], HINGE[2]); sec.append(sidepoly("sn", nb, .004, fl, head))
    vb = [ellip((xx, .0, float(BODY.f[0](xx + 1) + BODY.f[2](xx + 1)) - HINGE[2] - .055), (.026, .008, .040), 12, 16) for xx in np.arange(.02, -.6, -.066)]; sec.append(obj("svb", vb, ivory_plain := M.plain("cutvert", (.80, .72, .56), .4, .3), head))
    ch = np.array([(.20, -.018), (.10, -.022), (.0, -.032), (-.15, -.055), (-.35, -.075), (-.62, -.085)]); ce = spline(ch, 80); wd = np.interp(np.linspace(0, 1, 80), [0, .15, .3, 1], [.030, .042, .040, .040])
    def chan(k): return np.r_[np.c_[ce[:, 0], ce[:, 1] + wd * k], np.c_[ce[:, 0], ce[:, 1] - wd * k][::-1]]
    sec += [sidepoly("sc", chan(1.), -.008, cav, head, .004)]; R["chan"] = (ce, wd)
    a_ = np.linspace(0, TAU, 33)[:-1]; sec.append(sidepoly("corner", np.c_[.13 + .10 * np.cos(a_), -.065 + .075 * np.sin(a_)], .012, cav, head, .004))
    rimv = [tube(np.c_[ce[:, 0], 0 * ce[:, 0] - .010, ce[:, 1] + k * wd], .006, nv=10) for k in (1, -1)]; sec.append(obj("srim", rimv, M.plain("rim", (.90, .42, .34), .25, .8), head))
    fm = M.plain("flap", (.95, .33, .36), .22, .9, bump=.003)
    def flp(L): u = np.linspace(0, 1, 24); return tube(np.stack([.010 * np.sin(u * 3), 0 * u, -L * u], -1), .035, .021 * (1 - .30 * u) * np.where(u > .93, .7, 1), np.tile([1., 0, 0], (24, 1)), 20)
    ft_ = obj("flapT", [flp(.078)], fm, head); ft_.location = (.125, -.034, .020); fb_ = obj("flapB", [flp(.088)], fm, jaw); fb_.location = (.150, -.034, -.052); R["flaps"] = (ft_, fb_); sec += [ft_, fb_]
    ws = Sh("wsec"); wn = ws.noise(ws.scale(ws.co(G["WFLOW"]), (1, 1, 2.6)), 9., 2.); wc = ws.mix(ws.ss(.35, .65, wn), (.02, .28, .72), (.25, .72, .95)); wm = ws.out(ws.bsdf(wc, .1, 1., emit=(wc, .35)), fog=False)
    R["wsec"] = []; R["wmat"] = wm; R["head_"] = head
    R["sec"] = sec; R["AN"] = AN; R["SK"] = SK; R["skin_only"] = SK
    return R

def water_strip(R, u0, u1, jawopen):
    """blue water filling from the snout tip (u=0) through the mouth to the gullet (u=1); rebuilt every frame"""
    for o in R["wsec"]: bpy.data.meshes.remove(o.data)
    R["wsec"] = []
    if u1 <= u0 + .004: return
    ce, wd = R["chan"]; x = np.linspace(1.0, .20, 50); top = UP.f[0](x) - UP.f[2](x) * .93 - .012; jz = JAW.f[0](x) + JAW.f[2](x) * .95 + .012; c, s = math.cos(jawopen), math.sin(jawopen); bx = x * c + jz * s; bz = -x * s + jz * c; low = np.interp(x, bx[::-1], bz[::-1]); low = np.minimum(low, top - .004)
    T = np.r_[np.c_[x, top], np.c_[ce[:, 0], ce[:, 1] + wd * .86]]; B_ = np.r_[np.c_[x, low], np.c_[ce[:, 0], ce[:, 1] - wd * .86]]; n = len(T); i0, i1 = int(u0 * n), max(int(u0 * n) + 3, int(u1 * n)); T, B_ = T[i0:i1], B_[i0:i1]; m = len(T)
    if m < 3: return
    k = 9; a = np.linspace(-1, 1, k); V = []; e = np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1] + 1) / 4.) ** .5
    for i in range(m):
        cz, hz = (T[i, 1] + B_[i, 1]) / 2, (T[i, 1] - B_[i, 1]) / 2
        for q in a: V.append((T[i, 0], -.012 - .018 * (1 - q * q) ** .5 * e[i], cz + hz * q * (.55 + .45 * e[i])))
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)]
    R["wsec"] = [mesh("wsec", V, F, R["wmat"], R["head_"])]
