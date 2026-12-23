from lib import *
import mats as M
from scipy.ndimage import gaussian_filter
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bankx(y): return 3.05 + .16 * np.sin(y * 1.1 + .5) - .05 * np.maximum(y, 0) - .02 * np.maximum(y - 3, 0) ** 1.6
def height(x, y):
    d = x - bankx(y); near = np.where(d > 0, .03 + .22 * ss(0, 1.6, d) + .05 * np.sin(x * .9 + y * .7) * ss(1, 4, d), -1.75 * ss(0, 1.15, -d) + .06 * np.sin(x * 2.1 + y * 1.7) * ss(.5, 1.5, -d))
    far = -1.75 + 2.15 * ss(15, 19, y + .6 * np.sin(x * .3)) + .25 * np.sin(x * .13 + y * .1) * ss(19, 30, y); return np.maximum(near, far)
def blade_clump(seed, n, h, spread, w=.012, lean=.5):
    g = np.random.default_rng(seed); parts = []
    for i in range(n):
        a = g.uniform(0, TAU); r = spread * g.uniform(0, 1) ** .7; L = h * g.uniform(.45, 1.1); ln = lean * g.uniform(.2, 1.3); u = np.linspace(0, 1, 5)
        P = np.stack([math.cos(a) * (r + ln * L * u ** 2), math.sin(a) * (r + ln * L * u ** 2), L * (u - .22 * ln * u ** 2.5)], -1); S = np.array([-math.sin(a), math.cos(a), 0]) * w * g.uniform(.6, 1.3)
        W = (1 - u ** 2)[:, None] * S + 1e-4; V = np.r_[P - W, P + W]; parts.append((V, [(k, k + 1, k + 6, k + 5) for k in range(4)], np.c_[np.tile(u, 2), np.full(10, g.uniform())]))
    return parts
def grassmat(name, a, b, tip, fog=True):
    s = Sh(name); u = s.xyz(s.co(which="UV")); c = s.mix(u[1], a, b); c = s.mix(s.ma("POWER", u[0], 2.), c, tip); c = s.mix(s.ss(.25, 0., u[0]), c, tuple(q * .35 for q in a)); return s.out(s.bsdf(c, .75, spec=.2))
def build():
    W = {}; sc = bpy.context.scene
    # sky
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; s = Sh.__new__(Sh); s.t = w.node_tree; s.t.nodes.clear()
    d = s.co(which="Generated"); q = s.xyz(d); z = s.ma("MAXIMUM", q[2], 0.); base = s.mix(s.ma("POWER", s.ss(0, .55, z), .6), (.36, .60, .86), (.012, .105, .44))
    pv = s.vec(s.ma("DIVIDE", q[0], s.add(z, .22)), s.ma("DIVIDE", q[1], s.add(z, .22)), G["CLOUDT"]); n = s.noise(pv, 1.25, 9., .56); big = s.noise(pv, .5, 2.); cl = s.mul(s.ss(.50, .60, s.add(n, s.mul(s.sub(big, .5), .55))), s.ss(.02, .10, z)); sh = s.noise(pv, 2.6, 5.)
    c = s.mix(s.mul(cl, .92), base, s.mix(s.ss(.35, .65, sh), (.50, .50, .52), (.92, .87, .76)))
    sd = Vector((.16, .88, .43)).normalized(); dt = s.n("ShaderNodeVectorMath", operation="DOT_PRODUCT"); s.put(dt.inputs[0], d); dt.inputs[1].default_value = sd; dv = dt.outputs["Value"]
    c = s.mix(s.mul(s.ss(.90, 1., dv), .45), c, (.95, .95, .90)); c = s.mix(s.ss(.99945, .9996, dv), c, (3, 3, 2.8))
    lp = s.n("ShaderNodeLightPath").outputs["Is Camera Ray"]; b1 = s.n("ShaderNodeBackground"); s.put(b1.inputs[0], c); b1.inputs[1].default_value = 1.; b2 = s.n("ShaderNodeBackground"); b2.inputs[0].default_value = (.40, .52, .72, 1); b2.inputs[1].default_value = .75
    o = s.n("ShaderNodeOutputWorld"); s.t.links.new(s.mixs(lp, b2.outputs[0], b1.outputs[0]), o.inputs[0])
    L = bpy.data.lights.new("sun", "SUN"); L.energy = 4.6; L.angle = .02; L.color = (1, .93, .80); W["sun"] = link(bpy.data.objects.new("sun", L)); W["sun"].rotation_euler = (.80, .30, 0)
    # ground, with the river cut open at the front
    ys = np.r_[np.linspace(-1, 6, 90), np.linspace(6.15, 20, 60), np.geomspace(20.6, 160, 40)]; xs = np.r_[-np.geomspace(90, 8.2, 40), np.linspace(-8, 14, 300), np.geomspace(14.2, 110, 40)]; X, Y = np.meshgrid(xs, ys, indexing="ij"); Z = height(X, Y); nr = np.random.default_rng(1).standard_normal(Z.shape); Z = Z + gaussian_filter(nr, 1.5) * .05 * (Y < 25)
    s = Sh("ground"); p = s.pos(); pz = s.xyz(p)[2]; n1 = s.noise(p, .7, 4.); n2 = s.noise(p, 9., 4.); dry = s.mix(s.ss(.3, .7, n1), (.46, .32, .135), (.62, .47, .23)); dry = s.mix(s.mul(s.ss(.5, .7, n2), .4), dry, (.36, .25, .11)); wet = s.mix(s.ss(.35, .65, n2), (.10, .066, .036), (.17, .115, .062)); bed = s.mix(s.ss(.35, .65, n2), (.26, .22, .13), (.42, .36, .22))
    crk = s.voro(p, 5.5, "DISTANCE_TO_EDGE")[0]; c = s.mix(s.ss(.05, .20, s.add(pz, s.mul(s.sub(n2, .5), .10))), wet, dry); c = s.mix(s.ss(-.5, -1.4, pz), c, bed); mud = s.mul(s.ss(.015, .06, pz), s.ss(.24, .14, pz)); c = s.mix(s.mul(mud, s.ss(.035, .0, crk)), c, (.035, .022, .012))
    gm = s.out(s.bsdf(c, .85, 0, s.bump(s.add(n2, s.mul(s.ss(0, .06, crk), mud)), .03, .7), spec=.25)); nx, ny = X.shape
    mesh("ground", np.stack([X, Y, Z], -1).reshape(-1, 3), [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)], gm)
    s = Sh("soil"); p = s.pos(); q = s.xyz(p); n2 = s.noise(p, 5., 5.); n3 = s.noise(p, 28., 3.); lay = s.sin(s.add(s.mul(q[2], 6.), s.mul(s.noise(p, .9, 4.), 11.))); c = s.mix(s.add(s.mul(lay, .5), .5), (.115, .066, .034), (.235, .15, .08)); st = s.voro(p, 7.); c = s.mix(s.mul(s.ss(.24, .20, st[0]), .85), c, s.mix(s.xyz(st[1])[0], (.30, .26, .20), (.16, .13, .10))); c = s.mix(s.mul(n3, .35), c, (.05, .03, .018))
    sm = s.out(s.bsdf(c, .9, 0, s.bump(s.add(n3, s.mul(s.ss(.24, .15, st[0]), 1.5)), .04, .9), spec=.2), fog=False); z0 = Z[:, 0]
    mesh("cut", np.r_[np.c_[xs, 0 * xs - 1, z0], np.c_[xs, 0 * xs - 1, 0 * xs - 9]], [(i, i + nx, i + nx + 1, i + 1) for i in range(nx - 1)], sm)
    # water surface
    s = Sh("water"); p = s.pos(); a = s.noise(s.vec(s.xyz(p)[0], s.mul(s.xyz(p)[1], 1.), G["RAYT"]), 2.4, 3.); b = s.noise(s.vec(s.xyz(p)[0], s.xyz(p)[1], s.mul(G["RAYT"], 1.7)), 7., 2.); nn = s.bump(s.add(a, s.mul(b, .35)), .10, .55)
    fr = s.n("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.33; s.put(fr.inputs["Normal"], nn); gl = s.n("ShaderNodeBsdfAnisotropic" if False else "ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .06; s.put(gl.inputs["Normal"], nn); gl.inputs["Color"].default_value = (.85, .92, .95, 1)
    dep = s.mixs(.52, s.transp((.80, .95, .95)), s.emis((.018, .12, .125), 1.)); bk = s.n("ShaderNodeNewGeometry").outputs["Backfacing"]; und = s.emis(s.mix(s.ss(.38, .66, a), (.05, .36, .37), (.42, .86, .80)), 1.); wm = s.out(s.mixs(bk, s.mixs(s.ma("MINIMUM", s.mul(fr.outputs[0], 1.1), .85), dep, gl.outputs[0]), und), fog=False)
    wx = np.r_[-np.geomspace(90, 5.1, 30), np.linspace(-5, 3.6, 260)]; wy = np.r_[np.linspace(-1, 4, 70), np.linspace(4.3, 22, 40)]; WX, WY = np.meshgrid(wx, wy, indexing="ij"); W["wg"] = (WX, WY); kx, ky = WX.shape
    W["water"] = mesh("water", np.stack([WX, WY, 0 * WX], -1).reshape(-1, 3), [(i * ky + j, (i + 1) * ky + j, (i + 1) * ky + j + 1, i * ky + j + 1) for i in range(kx - 1) for j in range(ky - 1)], wm); W["water"].visible_shadow = False; W["water"].visible_diffuse = False
    s = Sh("line"); W["linemat"] = s.out(s.emis((.55, .90, .92), .9), fog=False); W["line"] = None
    # plants
    C = lambda me, name: bpy.data.objects.new(name, me)
    gold = grassmat("gold", (.50, .33, .07), (.78, .58, .20), (.92, .76, .38)); olive = grassmat("olive", (.17, .20, .05), (.34, .35, .11), (.60, .55, .26)); weed = grassmat("weed", (.03, .13, .05), (.10, .28, .08), (.22, .42, .14)); reed = grassmat("reed", (.13, .23, .03), (.30, .40, .08), (.60, .56, .20))
    def cl(name, m, *a, **k): V, F, U = merge(blade_clump(*a, **k)); return mesh(name, V, F, m, uv=U, add=False)
    g1 = [cl(f"g{i}", gold if i % 4 else olive, i, 60, .40, .085) for i in range(8)]; w1 = [cl(f"w{i}", weed, 50 + i, 26, .62, .07, w=.018, lean=.35) for i in range(4)]; r1 = [cl(f"r{i}", reed, 80 + i, 22, 1.15, .12, w=.014, lean=.28) for i in range(4)]; gt = [cl(f"t{i}", gold, 120 + i, 90, .62, .12) for i in range(4)]
    batch = {}; cache = {}
    def put(me, x, y, sc_, z=None, a=None, dz=0.):
        if me.name not in cache:
            n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv) if me.uv_layers else uv.fill(0); cache[me.name] = (co.reshape(-1, 3), lt, lv, uv.reshape(-1, 2))
        co, lt, lv, uv = cache[me.name]; a = rng.uniform(0, TAU) if a is None else a; ca, sa = math.cos(a), math.sin(a); q = np.c_[co[:, 0] * ca - co[:, 1] * sa, co[:, 0] * sa + co[:, 1] * ca, co[:, 2]] * sc_ + (x, y, (float(height(x, y)) - .02 if z is None else z) + dz)
        uv = uv.copy(); uv[:, 1] = uv[:, 1] * .6 + rng.uniform(0, .4); batch.setdefault(me.materials[0].name, []).append((q, lt, lv, uv))
    def flush():
        for mn, L_ in batch.items():
            off = np.cumsum([0] + [len(q[0]) for q in L_]); V = np.concatenate([q[0] for q in L_]); lv = np.concatenate([q[2] + o for q, o in zip(L_, off)]); lt = np.concatenate([q[1] for q in L_]); uv = np.concatenate([q[3] for q in L_]); me = bpy.data.meshes.new("batch" + mn); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv); me.polygons.add(len(lt)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(lt)[:-1]].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(lt), bool)); me.uv_layers.new(name="UV").data.foreach_set("uv", uv.astype(np.float32).ravel()); me.update(); me.validate(); me.materials.append(bpy.data.materials[mn]); link(bpy.data.objects.new("batch" + mn, me))
    W["grass"] = []; k = 0
    while k < 3000:
        y = -.95 + 58 * rng.uniform() ** 2.0; x = rng.uniform(-14 - y * .5, 16 + y * .7); h = float(height(x, y))
        if h < .10 or (y > 15 and h < .25) or (3 < x < 5.6 and -1 < y < 1.3): continue
        if 4.6 < x < 10.4 and 7.5 < y < 14 and rng.uniform() < .985: continue
        put(g1[k % 8] if y > 3 or rng.uniform() < .8 else gt[k % 4], x, y, rng.uniform(.55, 1.2) * (1 + .012 * y)); k += 1
    for i in range(130):
        x, y = rng.uniform(-7, 2.0), rng.uniform(1.6, 6); put(w1[i % 4], x, y, rng.uniform(.6, 1.5))
    for i in range(26): put(w1[i % 4], rng.uniform(-6, 1.5), rng.uniform(.9, 1.6), rng.uniform(.4, .8))
    for i in range(70):
        y = rng.uniform(2.2, 9); put(r1[i % 4], float(bankx(y)) + rng.uniform(-.45, .25), y, rng.uniform(.7, 1.25))
    rk = M.plain("rock", (.20, .18, .14), .8, n=.4, bump=.03, bs=9); ro = [mesh(f"rk{i}", *(lambda e: (e[0] * (1 + .16 * np.sin(e[0] * 5 + i)[:, [1, 2, 0]]), e[1]))(ellip((0, 0, 0), (1, .8, .6), 14, 20)), rk, add=False) for i in range(4)]
    for i in range(70): x, y = rng.uniform(-7, 2.2), rng.uniform(-.8, 5) ; put(ro[i % 4], x, y, rng.uniform(.04, .16) * (1 if y < 1 else 1.8), dz=.02)
    # acacias, bushes, mountains
    bark = M.plain("bark", (.20, .145, .10), .9, n=.3, bump=.03, bs=14); leaf = M.plain("leaf", (.095, .185, .035), .85, n=.55, bump=.08, bs=11); trees = []
    for v in range(3):
        g = np.random.default_rng(v + 3); tr = [tube(spline([(0, 0, -.2), (.1, .05, 1.2), (.05, .1, 2.2)], 14), np.linspace(.17, .11, 14), nv=10)]; lf = []
        for i in range(7):
            a = i / 7 * TAU + g.uniform(0, .5); r = g.uniform(1., 2.1); top = np.array([math.cos(a) * r, math.sin(a) * r, 3.6 + g.uniform(-.2, .35)]); tr.append(tube(spline([(.05, .1, 2.1), tuple(top * (.45, .45, .80)), tuple(top)], 12), np.linspace(.085, .03, 12), nv=8))
            for j in range(9):
                p = top + np.array([g.normal(0, .48), g.normal(0, .48), g.normal(.08, .10)]); r_ = g.uniform(.26, .5); e = ellip((0, 0, 0), (r_, r_, r_ * .42), 10, 14); lf.append((e[0] * (1 + .16 * np.sin(e[0] * 14 + j)[:, [1, 2, 0]]) + p, e[1], e[2]))
        trees.append((obj("trk", tr, bark), obj("lf", lf, leaf)))
    for t1, t2 in trees: t1.hide_render = t2.hide_render = True
    for i, (x, y, k) in enumerate([(-6, 24, 1.1), (1.5, 27, 1.25), (7.4, 21, 1.15), (13, 25, 1.2), (19, 34, 1.3), (-14, 32, 1.2), (4, 42, 1.3), (11, 46, 1.2), (-5, 48, 1.3), (25, 48, 1.3), (-22, 44, 1.2), (17, 60, 1.4), (-1, 64, 1.4), (8, 68, 1.4), (-12, 66, 1.4), (30, 70, 1.4)]):
        for m_ in trees[i % 3]: put(m_.data, x, y, k, a=i * 1.7)
    bush = obj("bush", [(lambda e: (e[0] * (1 + .15 * np.sin(e[0] * 17)[:, [1, 2, 0]]) + c, e[1], e[2]))(ellip((0, 0, 0), (r, r, r * .8), 10, 14)) for c, r in [((rng.normal(0, .35), rng.normal(0, .3), rng.uniform(.1, .45)), rng.uniform(.18, .32)) for _ in range(20)]], leaf); bush.hide_render = True
    for i in range(46): y = rng.uniform(9, 55); x = rng.uniform(-18, 28); (float(height(x, y)) > .12 and not (2 < x < 13 and y < 17.5)) and put(bush.data, x, y, rng.uniform(.8, 1.7))
    flush()
    mx = np.linspace(-220, 260, 260); my = np.linspace(0, 70, 50); MX, MY = np.meshgrid(mx, my, indexing="ij"); nz = np.random.default_rng(9).standard_normal(MX.shape); f = sum(np.abs(gaussian_filter(nz, sg) * sg) / (i + 1) for i, sg in enumerate((14, 7, 3.5, 1.8))); f = f / f.max(); MZ = (f * 46 + 7) * np.sin(np.clip(MY / 70, 0, 1) * np.pi) ** .7
    s = Sh("mount"); pz = s.xyz(s.pos())[2]; nzv = s.xyz(s.n("ShaderNodeNewGeometry").outputs["Normal"]); c = s.mix(s.ss(-.2, .7, nzv[0]), (.10, .155, .25), (.33, .42, .54)); c = s.mix(s.ss(14, 0, pz), c, (.45, .50, .50)); mm = s.out(s.emis(c, 1.), fog=False)
    mesh("mount", np.stack([MX, MY + 175, MZ - 1.5], -1).reshape(-1, 3), [(i * 50 + j, (i + 1) * 50 + j, (i + 1) * 50 + j + 1, i * 50 + j + 1) for i in range(259) for j in range(49)], mm)
    return W
def waves(W, t, amp=.012, src=()):
    X, Y = W["wg"]; f = np.exp(-np.maximum(Y - 3, 0) * .3) * (X > -8); Z = amp * f * (np.sin(X * 3.1 + t * 2.1) + .6 * np.sin(X * 5.3 - t * 2.9 + Y * 2.) + .5 * np.sin(Y * 4.1 + t * 1.7))
    for x0, y0, age, a in src:
        r = np.hypot(X - x0, Y - y0)
        if age >= 0: Z = Z + a * np.exp(-age * 1.1) * np.sin((r - age * 1.5) * 17) * np.exp(-((r - age * 1.0) / (.22 + age * .45)) ** 2)
    me = W["water"].data; me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).ravel()); me.update()
    if W["line"]: bpy.data.meshes.remove(W["line"].data)
    i = X[:, 0] > -8; i &= X[:, 0] < float(bankx(-1)) + .02; P = np.c_[X[i, 0], 0 * X[i, 0] - 1.004, Z[i, 0]]; W["line"] = mesh("line", *tube(P, .003, .0075, nv=6)[:2], W["linemat"]); W["line"].visible_shadow = False
    return Z

# ---------------- zebra (faces +x; caller turns it round) ----------------
BZ = Loft([(-.72, 1.06, .05, .08, 2.), (-.66, 1.05, .16, .18, 2.1), (-.50, 1.03, .215, .245, 2.2), (-.2, .99, .235, .25, 2.2), (.15, .985, .225, .25, 2.2), (.42, 1.01, .19, .25, 2.1), (.60, 1.03, .12, .18, 2.), (.68, 1.04, .03, .06, 2.)])
def zebra(pose, name):
    root = empty(name); s = Sh("zeb" + name); at = s.n("ShaderNodeAttribute", attribute_name="st").outputs["Fac"]; dk = s.n("ShaderNodeAttribute", attribute_name="dk").outputs["Fac"]; n = s.noise(s.co(), 5., 2.); st = s.sin(s.add(s.mul(at, 1.), s.mul(s.sub(n, .5), 2.2))); c = s.mix(s.ss(-.12, .12, st), (.018, .015, .013), (.80, .75, .66)); c = s.mix(dk, c, (.025, .02, .018)); fur = s.noise(s.scale(s.co(), (1, 1, .35)), 160., 2.); m = s.out(s.bsdf(c, .7, 0, s.bump(fur, .004, .6), spec=.25))
    if pose == "drink": NK = [(.40, 0, 1.08), (.66, 0, .93), (.86, 0, .72), (1.0, 0, .56)]; HD = [(.97, 0, .60), (1.06, 0, .46), (1.18, 0, .20), (1.25, 0, .02)]
    else: NK = [(.40, 0, 1.08), (.62, 0, 1.30), (.76, 0, 1.50), (.86, 0, 1.68)]; HD = [(.82, 0, 1.70), (.96, 0, 1.70), (1.22, 0, 1.58), (1.38, 0, 1.49)]
    nk = spline(NK, 40); hd = spline(HD, 40); u = np.linspace(0, 1, 40); BP = np.array([BZ.p(x, t) for x in np.linspace(BZ.x0, BZ.x1, 60) for t in np.linspace(0, TAU, 41)]); parts = [(np.vstack([BP, BP[:40].mean(0), BP[-40:].mean(0)]), [f[::-1] for f in grid_faces(60, 41, wrap=False) + [(2460, j + 1, j) for j in range(40)] + [(2461, 59 * 41 + j, 59 * 41 + j + 1) for j in range(40)]], np.zeros((2462, 2)))]
    parts.append(tube(nk, np.interp(u, [0, .5, 1], [.13, .085, .072]), np.interp(u, [0, .5, 1], [.25, .165, .125]), nv=30)); T = np.gradient(hd, axis=0)[0]
    parts.append(tube(hd, np.interp(u, [0, .15, .4, .75, .92, 1], [.05, .088, .078, .050, .056, .035]), np.interp(u, [0, .15, .4, .75, .92, 1], [.07, .125, .115, .068, .066, .038]), nv=30))
    joints = {}
    LEG = {}
    for k, (x, y) in dict(F1=(.42, -.12), F2=(.42, .12), R1=(-.50, -.13), R2=(-.50, .13)).items():
        fr = k[0] == "F"; fx = .10 * (pose == "drink") * (1 if k == "F1" else -.6) if fr else (0 if k == "R1" else -.10); P = [(x, y, 1.0), (x + (.02 if fr else .05), y, .80), (x + (.02 if fr else -.10) + fx * .5, y, .46), (x + (.02 if fr else -.03) + fx * .85, y, .22), (x + .0 + fx, y, .10), (x + .035 + fx, y, .0)]
        LEG[k] = P; r = [.10, .085 if fr else .115, .047, .030, .034, .046]; pp = tube(spline(P, 50), np.interp(np.linspace(0, 1, 50), np.linspace(0, 1, 6), r) * .92, np.interp(np.linspace(0, 1, 50), np.linspace(0, 1, 6), [r[0] * 1.5, r[1] * 1.45, *[q * 1.1 for q in r[2:]]]), np.tile([1., 0, 0], (50, 1)), nv=20)
        parts.append(pp)
    ear = []
    ob = obj("zb", parts, m, root); remesh(ob, .016, 5); co = np.array([v.co for v in ob.data.vertices])
    def dist(P): d = np.linalg.norm(co[:, None] - P[None], axis=2); return d.min(1), d.argmin(1) / (len(P) - 1)
    dn, un = dist(nk); dh, uh = dist(hd); body = np.maximum(0, np.abs(co[:, 0]) - .6) + np.maximum(0, np.abs(co[:, 2] - 1.) - .22); st = co[:, 0] * 36 + np.maximum(0, -co[:, 0] - .1) * (co[:, 2] - .8) * 40 * -1; dk = np.zeros(len(co)); nearn = (dn < .20) & (un > .10); st = np.where(nearn, un * 46, st); nh = (dh < .15) & (uh > .02) & (dh < dn + .02); st = np.where(nh, uh * 44 + 8 * np.abs(co[:, 1]) * 6, st)
    lg = co[:, 2] < .74
    if pose == "drink": lg &= ~(nh | nearn)
    st = np.where(lg, co[:, 2] * 62, st); dk = np.maximum(np.where(nh, ss(.80, .88, uh), 0), np.where(lg, ss(.075, .06, co[:, 2]), 0))
    for nm, a in (("st", st), ("dk", dk)): ob.data.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", a.astype(np.float32))
    blk = M.plain("zblack", (.02, .017, .015), .6); wht = M.plain("zwhite", (.72, .67, .58), .8); eye = M.plain("zeye", (.012, .008, .006), .05, 1.); mane = [[], []]; N = np.cross(np.gradient(nk, axis=0), [0, 1, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; N *= np.sign(N[20] @ np.array([-.3, 0, 1.])) or 1
    g = np.random.default_rng(3)
    for i in range(900):
        f = g.uniform(.12, 1.); k = f * 39; k0 = int(min(k, 38)); a = nk[k0] + (nk[k0 + 1] - nk[k0]) * (k - k0); nn = N[k0]; a = a + nn * (np.interp(f, [0, .5, 1], [.25, .165, .125]) - .02) + (0, g.uniform(-.014, .014), 0); e = a + nn * g.uniform(.10, .135) + (g.normal(0, .008), g.normal(0, .012), 0); mane[int(math.sin(f * 46) > 0)].append(tube(np.linspace(a, e, 4), np.array([.007, .006, .005, .001]), nv=5))
    obj("mn", mane[0], blk, root); obj("mn2", mane[1], wht, root); hT = (hd[8] - hd[0]) / np.linalg.norm(hd[8] - hd[0]); hN = np.cross(hT, [0, 1, 0]); hN *= np.sign(hN @ N[-1]) or 1
    for sg in sides_:
        b = hd[3] + hN * .10 + np.array([0, .055 * sg, 0]); up = hN * .95 - hT * .35 + np.array([0, .28 * sg, 0]); up /= np.linalg.norm(up); uu = np.linspace(0, 1, 16); obj("ear", [tube(b + up * uu[:, None] * .22, .018 * np.sin(np.pi * np.clip(uu * .80 + .16, 0, 1)), .054 * np.sin(np.pi * np.clip(uu * .80 + .16, 0, 1)) ** .8, np.tile(hT, (16, 1)), 14)], wht, root)
        p = hd[11] + hN * .055 + np.array([0, .078 * sg, 0]); obj("eyr", [ellip(p, (.040, .016, .032), 14, 20)], wht, root); obj("ey", [ellip(p + (0, .009 * sg, 0), (.029, .018, .025), 14, 20)], eye, root); q = hd[36] + hN * .035 + np.array([0, .040 * sg, 0]); obj("no", [ellip(q, (.014, .010, .012), 10, 12)], eye, root)
    obj("tl", [tube(spline([(-.70, 0, 1.10), (-.80, 0, .95), (-.82, 0, .62)], 20), np.linspace(.026, .014, 20), nv=10)], wht, root); obj("tl2", [tube(spline([(-.82 + g.normal(0, .01), g.normal(0, .01), .70), (-.83 + g.normal(0, .03), g.normal(0, .025), g.uniform(.30, .42))], 6), np.linspace(.008, .002, 6), nv=5) for _ in range(40)], blk, root)
    return root
sides_ = (1, -1)
