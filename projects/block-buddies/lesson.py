"""Daily English lessons. An episode is a folder with story.py; everything else is shared.
  python lesson.py still lesson01 PREFIX t1 t2 ...      python lesson.py seq lesson01 OUTDIR start step
Run voices.py first: it makes the voices and lesson01/mouth.json. Same env settings as film.py."""
import sys, os, json, math, importlib.util, time
HERE = os.path.dirname(os.path.abspath(__file__))
class Clock: pass
def load(ep):
    sp = importlib.util.spec_from_file_location("story", f"{HERE}/{ep}/story.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
    M = json.load(open(f"{HERE}/{ep}/mouth.json"))
    def syllable(who, t):
        for i, w, s, *_ in T.LINES:
            m = M[i]; k = (t - s) * T.FPS
            if w == who and 0 <= k < len(m["open"]): return m["shape"][int(k)], m["open"][int(k)]
    T.syllable = syllable; T.M = M; return T
if __name__ == "__main__":
    MODE, EP = sys.argv[1:3]; ARGS = sys.argv[3:]; sys.argv = ["film.py"]
    import film as F, bpy
    from mathutils import Vector, Quaternion
    T = F.T = load(EP); sm, lerp, clamp, sin, cos, pi, TALL = F.sm, F.lerp, F.clamp, math.sin, math.cos, math.pi, F.TALL
    cast = dict(nour=F.nour, milo=F.milo)
    if "lila" in T.BODY: import lila; cast["lila"] = lila.make(F)
    # flower with thirty petals, one per lesson
    for o in list(F.bloom.children): o.name.startswith("o") and bpy.data.objects.remove(o)
    F.ball((.135, .075, .135), F.core, F.bloom, (0, -.03, 0)); petals = []
    for i in range(30):
        ring, a = i // 10, (i % 10) * pi / 5 + (i // 10) * pi / 15; r = (.215, .235, .25)[ring]; e = F.empty(F.bloom, (.09 * sin(a), .035 * ring, .09 * cos(a))); e.rotation_euler = (0, a, 0)
        F.ball((.085, .042, .15), (F.petA, F.petB, F.petA)[ring], e, (0, 0, r - .09)); petals.append(e)
    stem = [o for o in F.flower.children_recursive]
    # rooftop classroom: a chalkboard behind Nour
    wood, slate, chalk = F.mat("frame", "9a6238", .6, .004, 20), F.mat("slate", "24584d", .85, .004, 8), F.mat("chalk", "fff8e6", .9, emit=.35); bd = F.empty(None, (-1.22, 1.35, -.10))
    F.box((1.90, .06, 1.02), .02, slate, bd, (0, 0, 2.42)); [F.box((2.02, .10, .09), .03, wood, bd, (0, -.01, z)) for z in (1.90, 2.94)]; [F.box((.09, .10, 1.10), .03, wood, bd, (x, -.01, 2.42)) for x in (-.97, .97)]; [F.box((.08, .08, 2.0), .025, wood, bd, (x, .05, 1.0)) for x in (-.80, .80)]
    fnt = bpy.data.fonts.load(f"{HERE}/font/LilitaOne.ttf"); words = []
    for t0, tx in T.BOARD:
        cu = bpy.data.curves.new("w", "FONT"); cu.body = tx; cu.font = fnt; cu.size = .50 if len(tx) < 8 else .44 if len(tx) < 10 else .31; cu.size = .36 if "\n" in tx else cu.size; cu.space_line = .9; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .004; cu.materials.append(chalk); words.append((t0, F.put(bpy.data.objects.new("w", cu), bd, (0, -.04, 2.50 if "\n" in tx else 2.46), (pi / 2, 0, 0))))
        dn = .07 if "\n" in tx else 0
        if tx: words.append((t0, F.tube([(-.55, -.04, 2.13 - dn), (-.1, -.04, 2.17 - dn), (.55, -.04, 2.14 - dn)], .014, F.petB, bd)))
    # camera: it circles a point, pushes in, breathes a little
    def camera(t):
        i = [k for k, c in enumerate(T.CUTS) if c[0] <= t + 1e-6][-1]; t0, c = T.CUTS[i]; t1 = T.CUTS[i + 1][0] if i + 1 < len(T.CUTS) else T.DUR; u = (t - t0) / (t1 - t0); u = u if c.get("ease") == "lin" else 1 - (1 - u) ** 2.2
        d = lerp(c["d0"], c["d1"], u); x = lerp(c["x"], c.get("x1", c["x"]), u); y = c["yaw"]; aim = Vector((x, 0, c["aim"])); h = .0035 * d * (1 + 1.6 * c.get("hand", 0)); p = Vector((x + d * sin(y) + h * sin(t * 1.9 + i), -d * cos(y), c["z"] + h * sin(t * 2.7 + 2 * i)))
        sh = .035 * math.exp(-7 * (t - T.PETAL)) if t >= T.PETAL else 0; aim += Vector((sh * sin(t * 90), 0, sh * cos(t * 77))); F.cam.location = p; F.cam.rotation_euler = ((aim - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), c.get("roll", 0))).to_euler()
        F.cd.lens = c["lens"] * (1 if TALL else 1.35); F.cd.dof.focus_distance = c.get("focus", d - .30); F.cd.dof.aperture_fstop = 1.4 if d > 4.2 else 2.8 if d > 2.2 else 5.6
    ZERO = dict(x=0., yaw=0., lean=0., head=(0, 0, 0), L=T.REST, R=T.REST, wL=0., wR=0., shiver=0.)
    def body(who, t):
        s = dict(ZERO)
        for t0, d, ch in T.BODY[who]:
            if d <= .1: t0 = min([c[0] for c in T.CUTS if abs(c[0] - t0) < .16] or [t0], key=lambda c: abs(c - t0)); d = .001      # changes of position hide exactly in the cut
            if t < t0 - 1e-6: break
            u = 1. if d < .01 else sm(t0, t0 + d, t) + (.12 * sin(pi * clamp((t - t0) / d - .75, 0, 1)) if d < .4 else 0)      # small overshoot on quick moves
            for k, v in ch.items(): s[k] = tuple(lerp(a, b, u) for a, b in zip(s[k], v)) if isinstance(v, tuple) else lerp(s[k], v, u)
        return s
    if "lila" in cast: cast["lila"].root.location = (60, 0, 0)
    def act(who, B, t):
        s = body(who, t); vx = (body(who, t + .02)["x"] - body(who, t - .02)["x"]) / .04; mv = clamp(abs(vx) / .35) if t > .1 and abs(vx) < 4 else 0; ph = s["x"] / .30 * pi; z = q = 0
        for w, a, d in T.JUMPS:
            if w != who: continue
            u = (t - a) / d
            if 0 <= u <= 1: z = max(z, .30 * 4 * u * (1 - u))
            q = max(q, .11 * clamp(1 - abs(t - a + .04) / .09), .11 * clamp(1 - abs(t - a - d - .04) / .09))
        v = T.syllable(who, t); k = v[1] if v else 0; off = 0 if who == "nour" else 1; sh = s["shiver"] * .012 * sin(t * 75)
        arm = lambda a, w: (a[0], a[1], a[2], a[3] + w * .45 * sin(t * 15))
        leg = lambda p: (.55 * sin(p) * mv, .07 * max(0, cos(p)) * mv)
        h = s["head"]; B.pose(s["x"] + sh, -.02, z, s["yaw"], bob=.008 * sin(t * 2.6 + off) + .03 * abs(sin(ph)) * mv, lean=s["lean"], side=.05 * sin(ph) * mv, squash=q, legs=(leg(ph), leg(ph + pi)),
            head=(h[0] - .05 * k, h[1] + .035 * sin(t * 1.7 + off), h[2] + sh * 2), L=arm(s["L"], s["wL"]), R=arm(s["R"], -s["wR"]), e=F.acting(who, t), t=t)
    def frame(t):
        [act(w, b, t) for w, b in cast.items() if abs(body(w, t)["x"]) < 50 or w in "nour milo"]; P = T.PETAL; first = T.N == 1; g = F.pop((t - P + .28) * 1.25) if first else 1.; there = g > 0; tall = .62 + .38 * T.N / 30
        q = sm(P - 1., P - .28, t) * (1 - sm(P - .28, P, t)); F.potE.rotation_euler = (0, .08 * q * sin(t * 55), .04 * q * sin(t * 41)); F.potE.scale = (1 + .07 * q,) * 2 + (1 - .07 * q,)
        F.sprout.scale = (.001,) * 3 if there else (1.25 + .2 * q,) * 3; F.sprout.rotation_euler = (0, .25 + .12 * sin(t * 2), 0)
        for o in stem: o.hide_render = not there
        F.flower.scale = (max(.01, max(g, 0) ** .8) * .9,) * 2 + (max(.01, g) * tall,); F.flower.rotation_euler = (0, .05 * sin(t * 3), 0); F.bloom.rotation_euler = (.10, .08 * sin(t * 2.4), 0); F.bloom.scale = (1, 1, 1 / tall)
        for i, e in enumerate(petals):
            k = 1. if i < T.N - 1 else max(0, F.pop((t - P) * 1.3)) if i == T.N - 1 else 0; e.scale = (max(.001, k),) * 3
            for o in e.children: o.hide_render = k < .01 or not there
        F.can.location = (-1.75, .55, .32); F.can.rotation_euler = (0, 0, .7)
        for o in F.drops: o.hide_render = True
        a = t - P
        for o, (vx, vy, vz, sp) in zip(F.conf, F.cr):
            o.hide_render = not 0 <= a < 4.2
            if a >= 0: dr = 1 - math.exp(-2.2 * a); z = .9 + 1.7 * vz * dr - .52 * max(0, a - .35) ** 1.15; o.location = (F.PX + 1.5 * vx * dr + .12 * sin(sp * t), F.PY + (.5 + .7 * abs(vy)) * dr, max(.05, z)); o.rotation_euler = (sp * a * 1.2, sp * a * .8, sp * a)
        for k, (t0, o) in enumerate(words): t1 = min([q for q, _ in words if q > t0] + [1e9]); o.hide_render = not t0 <= t < t1
        camera(t)
    if getattr(T, "GAME", None): F.potE.location.x -= 1.3; F.flower.location.x -= 1.3 if F.flower.parent is None else 0; F.sprout.location.x -= 1.3 if F.sprout.parent is None else 0        # the word game needs the free space in front of Nour
    def shoot(t, fn): frame(t); F.r.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn)
    if MODE == "still":
        for t in map(float, ARGS[1:]): shoot(t, f"{ARGS[0]}_{t:05.2f}.png"); print("T", t, flush=True)
    else:
        out, st, step = ARGS[0], int(ARGS[1]), int(ARGS[2]); os.makedirs(out, exist_ok=True)
        for i in range(st, round(T.DUR * T.FPS), step):
            fn = f"{out}/{i:05d}.png"
            if not os.path.exists(fn): shoot(i / T.FPS, fn); print("F", i, flush=True)
