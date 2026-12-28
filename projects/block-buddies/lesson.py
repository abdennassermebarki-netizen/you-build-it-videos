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
    from mathutils import Vector
    T = F.T = load(EP); sm, lerp, clamp, sin, cos, pi, TALL = F.sm, F.lerp, F.clamp, math.sin, math.cos, math.pi, F.TALL
    # flower with thirty petals, one per lesson
    for o in list(F.bloom.children): o.name.startswith("o") and bpy.data.objects.remove(o)
    F.ball((.135, .075, .135), F.core, F.bloom, (0, -.03, 0)); petals = []
    for i in range(30):
        ring, a = i // 10, (i % 10) * pi / 5 + (i // 10) * pi / 15; r = (.215, .235, .25)[ring]; e = F.empty(F.bloom, (.09 * sin(a), .035 * ring, .09 * cos(a))); e.rotation_euler = (0, a, 0)
        F.ball((.085, .042, .15), (F.petA, F.petB, F.petA)[ring], e, (0, 0, r - .09)); petals.append(e)
    stem = [o for o in F.flower.children_recursive]
    # cameras
    NF, MF, cu = F.NF, F.MF, F.cu; t_ = TALL
    def two(z, d0, d1, l, aim, dw=.62): return ((0, -d0, z), (0, -d1, z), (0, 0, aim), (0, 0, aim), l) if t_ else ((0, -d0 * dw, z), (0, -d1 * dw, z), (0, 0, aim - .1), (0, 0, aim - .1), l * 1.25)
    F.SHOT.update(wide=two(1.6, 7.7, 7.3, 34, 1.2), duo=two(1.35, 7.2, 6.8, 34, 1.15), duo2=two(1.25, 7.3, 6.8, 34, 1.2), face=two(1.30, 6.9, 6.5, 34, 1.12), leave=two(1.5, 7.9, 7.9, 34, 1.2),
        miloCU=(*cu(MF, -.24, 3.3, 2.95, 1.25, 1.20, 0 if t_ else -.25), 43 if t_ else 56), miloCU2=(*cu(MF, -.30, 3.7, 3.45, 1.25, 1.17, 0 if t_ else -.25), 40 if t_ else 56), miloCU3=(*cu(MF, -.16, 3.6, 3.3, 1.2, 1.20, 0 if t_ else -.25), 40 if t_ else 56),
        nourCU=(*cu(NF, .30, 3.8, 3.1, 1.22, 1.17, 0 if t_ else .25), 40 if t_ else 58), nourCU2=(*cu(NF, .30, 3.7, 3.4, 1.22, 1.17, 0 if t_ else .25), 40 if t_ else 58), nourCU3=(*cu(NF, .24, 3.7, 3.1, 1.2, 1.17, 0 if t_ else .25), 40 if t_ else 58),
        flower=((0, -3.3, 1.05), (0, -2.9, 1.0), (0, 0, .88), (0, 0, .92), 47 if t_ else 50), stuck=(*cu((1.30, -.02), -.20, 3.9, 2.9, 1.25, 1.20, 0 if t_ else -.25), 42 if t_ else 56))
    ZERO = dict(x=0., yaw=0., lean=0., head=(0, 0, 0), L=T.REST, R=T.REST, wL=0., wR=0., shiver=0.)
    def body(who, t):
        s = dict(ZERO)
        for t0, d, ch in T.BODY[who]:
            if t < t0: break
            u = sm(t0, t0 + d, t) if t0 > 0 else 1.; u += .12 * sin(pi * clamp((t - t0) / d - .75, 0, 1)) if d < .4 and t0 > 0 else 0      # small overshoot on quick moves
            for k, v in ch.items(): s[k] = tuple(lerp(a, b, u) for a, b in zip(s[k], v)) if isinstance(v, tuple) else lerp(s[k], v, u)
        return s
    def act(who, B, t):
        s = body(who, t); vx = (body(who, t + .03)["x"] - body(who, t - .03)["x"]) / .06; mv = clamp(abs(vx) / .35) if t > .1 else 0; ph = s["x"] / .30 * pi; z = q = 0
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
        act("nour", F.nour, t); act("milo", F.milo, t); P = T.PETAL; first = T.N == 1; g = F.pop((t - P + .28) * 1.25) if first else 1.; there = g > 0; tall = .62 + .38 * T.N / 30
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
        p, tg, lens = F.shot(t); F.cam.location = p; F.cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); F.cd.lens = lens; F.cd.dof.focus_distance = (Vector((tg.x, -.34, 1.1)) - p).length; F.cd.dof.aperture_fstop = 1.1 if (tg - p).length > 4.5 else 2.4
    def shoot(t, fn): frame(t); F.r.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn)
    if MODE == "still":
        for t in map(float, ARGS[1:]): shoot(t, f"{ARGS[0]}_{t:05.2f}.png"); print("T", t, flush=True)
    else:
        out, st, step = ARGS[0], int(ARGS[1]), int(ARGS[2]); os.makedirs(out, exist_ok=True)
        for i in range(st, round(T.DUR * T.FPS), step):
            fn = f"{out}/{i:05d}.png"
            if not os.path.exists(fn): shoot(i / T.FPS, fn); print("F", i, flush=True)
