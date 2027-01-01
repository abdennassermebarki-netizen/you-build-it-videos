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
    ZERO = dict(x=0., y=-.02, yaw=0., lean=0., head=(0, 0, 0), L=T.REST, R=T.REST, wL=0., wR=0., shiver=0.)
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
        h = s["head"]; B.pose(s["x"] + sh, s["y"], z, s["yaw"], bob=.008 * sin(t * 2.6 + off) + .03 * abs(sin(ph)) * mv, lean=s["lean"], side=.05 * sin(ph) * mv, squash=q, legs=(leg(ph), leg(ph + pi)),
            head=(h[0] - .05 * k, h[1] + .035 * sin(t * 1.7 + off), h[2] + sh * 2), L=arm(s["L"], s["wL"]), R=arm(s["R"], -s["wR"]), e=F.acting(who, t), t=t)
    def shake(t):
        """two people hold hands: both right arms reach for the same moving point (two bones each)"""
        for a, b, amp, fq in getattr(T, "HOLD", []):
            if not a <= t < b: continue
            p = amp * sin(fq * t); u = sm(a, a + .12, t) if a == T.HOLD[0][0] else 1.; cast["lila"].hips.location.z += .30 * max(0, amp - .05) * sin(fq * t - .8); cast["lila"].head.rotation_euler.x += 1.1 * max(0, amp - .05) * sin(fq * t - 1.4); bpy.context.view_layer.update()
            sh = {w: cast[w].arm[-1].matrix_world.translation.copy() for w in ("milo", "lila")}; mid = (sh["milo"] + sh["lila"]) / 2; mid.z = .80 + p
            for w in sh:
                B = cast[w]; back = (sh[w] - mid); back.z = 0; v = B.torso.matrix_world.to_3x3().inverted() @ (mid + back.normalized() * .05 - sh[w]); l1, l2 = .20, .215; d = min(v.length, l1 + l2 - .002)
                e = math.acos(clamp((d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2), -1, 1)); f = math.asin(clamp(-v.y / v.length, -1, 1)) - math.atan2(l2 * sin(e), l1 + l2 * cos(e)); o = math.atan2(-v.x, -v.z)
                if v.z > 0: o = math.atan2(v.x, v.z); f = pi - math.asin(clamp(-v.y / v.length, -1, 1)) - math.atan2(l2 * sin(e), l1 + l2 * cos(e))
                r0, e0 = B.arm[-1].rotation_euler, B.elbow[-1].rotation_euler; B.arm[-1].rotation_euler = (lerp(r0.x, -f, u), lerp(r0.y, o, u), 0); B.elbow[-1].rotation_euler = (lerp(e0.x, -e, u), lerp(e0.y, 0, u), 0); B.gap = (v.length - d)
    CK = getattr(T, "COOKIES", None) or ([("lila", T.COOKIE, 1e9, 0)] if getattr(T, "COOKIE", None) else []); cks = []; chip = CK and F.mat("chip", "4a2a1c", .4, coat=.3)
    for n, (who, *_, bite) in enumerate(CK):
        ck = F.empty(cast[who].hand[-1], (0, -.15, -.05)); c = F.lathe([(0, -.022), (.115, -.022), (.140, 0), (.118, .026), (0, .032)], bpy.data.materials.get("cookie") or F.mat("cookie", "d9944f", .8, .012, 40), ck); cks.append(ck); cut = (0, -.15, .085)      # centre and size of a bite
        for r, a in ((.02, 1), (.075, .3), (.08, 1.7), (.07, 2.9), (.085, 4.1), (.075, 5.3)):
            for s in (-1, 1):
                if not bite or math.hypot(r * cos(a) - cut[0], r * sin(a) - cut[1]) > cut[2] + .015: F.ball((.021, .021, .014), chip, ck, (r * cos(a), r * sin(a), s * .029))
        if bite:
            tool = F.lathe([(0, -.1), (cut[2], -.1), (cut[2], .1), (0, .1)], c.data.materials[0], ck, (cut[0], cut[1], 0)); tool.hide_render = True; tool.name = "tool"; md = c.modifiers.new("bite", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = tool
    can = getattr(T, "CAN", None)
    if can:
        pud = F.empty(None, (0, 0, .043)); wet = F.mat("puddle", "7cc8f0", .06, coat=1.)
        for x, y, q in ((0, 0, .30), (.24, .06, .20), (-.22, -.05, .22), (.08, -.17, .20), (-.10, .14, .19)): F.ball((q, q * .8, .010), wet, pud, (x, y, 0))
    def spill(t):
        """the watering can stands near the pot, then falls on its side and the water runs out"""
        if t >= can.get("reset", 1e9) - 1e-6: t = -1
        f = Vector((*can["to"], 0)).normalized(); u = clamp((t - can["fall"]) / .38); a = t - can["fall"] - .38; g = pi / 2 * u * u - (.16 * abs(sin(a * 15)) * math.exp(-7 * a) if a > 0 else 0); q = Quaternion(Vector((0, 0, 1)).cross(f), g); base = Vector((*can["at"], .035)) + f * .135
        F.can.location = base + q @ (f * -.135 + Vector((0, 0, .31))); F.can.rotation_euler = (q @ Quaternion((0, 0, 1), math.atan2(f.y, f.x))).to_euler(); mouth = base + f * .32; b = max(0, t - can["fall"] - .22); k = 1 - math.exp(-1.5 * b); pud.location = mouth + f * (.10 + .10 * k); pud.location.z = .043; pud.scale = (max(.001, 1.05 * k), max(.001, .95 * k), 1)
        for o in pud.children: o.hide_render = b <= 0
        for i, o in enumerate(F.drops):
            h = lambda n: (sin(i * 127.1 + n * 311.7) * 43758.5453) % 1; s = b - .22 * h(5); z = .16 + (1.0 + 1.5 * h(1)) * s - 4.9 * s * s; w = f * (.3 + 1.3 * h(2)) + Vector((-f.y, f.x, 0)) * (h(3) - .5) * 1.8; o.hide_render = not (b > 0 and s > 0 and z > .04); o.location = (mouth.x + w.x * s, mouth.y + w.y * s, max(.04, z)); o.scale = (1.1,) * 3
    def frame(t):
        for (_, t0, t1, _), e in zip(CK, cks):
            for o in e.children: o.hide_render = not t0 - 1e-6 <= t < t1 - 1e-6 or o.name.startswith("tool")
        [act(w, b, t) for w, b in cast.items() if abs(body(w, t)["x"]) < 50 or w in "nour milo"]; shake(t); P = T.PETAL; first = T.N == 1; g = F.pop((t - P + .28) * 1.25) if first else 1.; there = g > 0; tall = .62 + .38 * T.N / 30
        q = sm(P - 1., P - .28, t) * (1 - sm(P - .28, P, t)); F.potE.rotation_euler = (0, .08 * q * sin(t * 55), .04 * q * sin(t * 41)); F.potE.scale = (1 + .07 * q,) * 2 + (1 - .07 * q,)
        F.sprout.scale = (.001,) * 3 if there else (1.25 + .2 * q,) * 3; F.sprout.rotation_euler = (0, .25 + .12 * sin(t * 2), 0)
        for o in stem: o.hide_render = not there
        F.flower.scale = (max(.01, max(g, 0) ** .8) * .9,) * 2 + (max(.01, g) * tall,); F.flower.rotation_euler = (0, .05 * sin(t * 3), 0); F.bloom.rotation_euler = (.10, .08 * sin(t * 2.4), 0); F.bloom.scale = (1, 1, 1 / tall)
        for i, e in enumerate(petals):
            k = 1. if i < T.N - 1 else max(0, F.pop((t - P) * 1.3)) if i == T.N - 1 else 0; e.scale = (max(.001, k),) * 3
            for o in e.children: o.hide_render = k < .01 or not there
        F.can.location = (-1.75, .55, .32); F.can.rotation_euler = (0, 0, .7)
        for o in F.drops: o.hide_render = True
        if can:
            for o in pud.children: o.hide_render = True
            if t >= can["since"] - 1e-6: spill(t)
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
