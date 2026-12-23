import sys, os, json, time; from lib import *; import lib
SCALE = float(os.environ.get("SC", ".5")); SPP = int(os.environ.get("SPP", "16")); SCR = "/tmp/claude-0/s/991423776420/scratchpad"
reset(); G["FRONT"] = 1.0
# time-varying shader values live on one empty, read by drivers-free object colour trick: a location of an empty
for k, l in dict(HOLE=(0, 0, -99), HEADCUT=(99, 0, 0), SWEEP=(-99, 0, 0), WFLOW=(0, 0, 0)).items(): G[k] = empty(k, None, l)
G["RAYT"] = 0.; G["CLOUDT"] = 0.
TIMEN = []
_old = Sh.put
def put(s, sock, v):
    if isinstance(v, str): nd = s.n("ShaderNodeValue"); nd.label = v; TIMEN.append((nd, v)); v = nd.outputs[0]
    _old(s, sock, v)
Sh.put = put; G["RAYT"] = "ray"; G["CLOUDT"] = "cloud"
import mats as M, croc, world
P = "/home/user/doorlessai/explainer-video/projects/croc-build/"; VO = .35
WORDS = [dict(w, start=w["start"] + VO, end=w["end"] + VO) for w in json.load(open(P + "words.json"))]
clean = lambda w: "".join(c for c in w.lower() if c.isalpha() or c == "'")
def cue(sc, w, n=0): return [x["start"] for x in WORDS if x["scene"] == sc and clean(x["w"]) == w][n]
order = []; [order.append(w["scene"]) for w in WORDS if w["scene"] not in order]
first = {k: next(w["start"] for w in WORDS if w["scene"] == k) for k in order}; cuts = {k: (0 if i == 0 else first[k] - .12) for i, k in enumerate(order)}; DUR = WORDS[-1]["end"] + 2.05
def sceneat(t): return [k for k in order if cuts[k] <= t][-1] if t > 0 else "hook"
lerp = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
def sm(a, b, x): u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u)
def back(a, d, x): u = clamp((x - a) / d); return 0. if u <= 0 else 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2
def beats():
    o = []; t = cuts["heart"] - .1; g = .40
    while t < cuts["teeth"] + .2: o.append(t); t += g; g = min(1.45, g * 1.36)
    return o
HB = beats(); CHOMP = [cue("teeth", "all") + .02, cue("teeth", "biting") + .05]
if __name__ == "__main__" or os.environ.get("BUILD"):
    R = croc.build(); W = world.build(); ZD = world.zebra("drink", "zd"); ZA = world.zebra("alert", "za"); sc = bpy.context.scene
    for z in (ZD, ZA): z.rotation_euler.z = math.pi
    kids = lambda o: [o] + [c for q in o.children for c in kids(q)]; ZDk, ZAk = kids(ZD), kids(ZA)
    G["SWEEP"].parent = R["root"]; G["HEADCUT"].parent = R["head"]; G["HOLE"].parent = R["body"]; G["WFLOW"].parent = R["head"]; ALLC = [o for o in kids(R["root"]) if o.type == "MESH"]
    bone = obj("prop", [(lambda V, F, U: (V, F, U))(*tube(spline([(0, -.36, 0), (0, .36, 0)], 60), .026 * (.8 + 1.1 * np.abs(np.linspace(-1, 1, 60)) ** 8), nv=20)), *[ellip((x, y, 0), (.036, .040, .034), 14, 18) for y in (-.36, .36) for x in (-.026, .026)]], M.plain("propbone", (.82, .76, .62), .4, .2, bump=.01, bs=30))
    shm = M.plain("shard", (.86, .80, .66), .5); shards = [mesh("sh", *(lambda e: (e[0] * rng.uniform(.4, 1.5, 3), e[1]))(ellip((0, 0, 0), (.024, .009, .010), 5, 6)), shm, smooth=False) for _ in range(34)]; sd = [(rng.normal(0, 1, 3) * (1.1, .9, .8) + (0, -.5, .9), rng.uniform(-9, 9, 3)) for _ in shards]
    bs = Sh("bubble"); lw = bs.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45; bm = bs.out(bs.mixs(bs.ma("POWER", lw.outputs["Facing"], 1.6), bs.mixs(.12, bs.transp(), bs.emis((.7, 1, 1), 1.)), bs.emis((.75, .97, .97), 1.)), fog=False); bme = mesh("bub", *ellip((0, 0, 0), (1, 1, 1), 14, 20)[:2], bm, add=False); bub = [link(bpy.data.objects.new("b", bme)) for _ in range(60)]
    ds = Sh("drop"); dm = ds.out(ds.bsdf((.62, .85, .90), .08, 1., emit=((.4, .7, .75), .35)), fog=False); dme = mesh("drop", *ellip((0, 0, 0), (1, 1, 1), 8, 10)[:2], dm, add=False); drops = [link(bpy.data.objects.new("d", dme)) for _ in range(120)]; dr = [(rng.normal(0, 1, 2), rng.uniform(.5, 1.), rng.uniform(.4, 1.)) for _ in drops]
    ps = Sh("puff"); lw = ps.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; al = ps.n("ShaderNodeObjectInfo").outputs["Alpha"]; pm = ps.out(ps.mixs(ps.mul(ps.ma("POWER", ps.sub(1, lw.outputs["Facing"]), 1.5), al), ps.transp(), ps.emis((.95, .98, 1.), .95)), fog=False); pme = mesh("puff", *ellip((0, 0, 0), (1, 1, 1), 16, 22)[:2], pm, add=False); puff = [link(bpy.data.objects.new("p", pme)) for _ in range(18)]
    for o in bub + drops + puff: o.visible_shadow = False
    c = bpy.data.cameras.new("c"); co = link(bpy.data.objects.new("c", c)); sc.camera = co; c.dof.use_dof = True
    fill = bpy.data.lights.new("fill", "AREA"); fill.size = 1.2; fo = link(bpy.data.objects.new("fill", fill))
    sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .06; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 3; cy.diffuse_bounces = 0; cy.glossy_bounces = 1; cy.use_light_tree = False; cy.debug_bvh_type = 'DYNAMIC_BVH'; cy.transparent_max_bounces = 10; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 3; cy.seed = 3
    try: cy.denoising_prefilter = "FAST"; cy.denoising_quality = "FAST"
    except Exception as e: print(e)
    sc.render.resolution_x, sc.render.resolution_y = int(1080 * SCALE), int(1920 * SCALE); sc.render.use_persistent_data = True; sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -.05
def camera(target, H, yaw=0., pitch=.05, D=7., fstop=2.2, focus=None, up=.10, shake=(0, 0)):
    """H = height of the frame in metres at the target; up lifts the subject above the captions"""
    t = Vector(target); d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))); co.location = t + d * D; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    c.lens = 36 * D / H; c.shift_y = -up + shake[1]; c.shift_x = shake[0]; c.dof.focus_distance = focus or D; c.dof.aperture_fstop = fstop * (c.lens / 100) ; c.clip_end = 900
def frame(t):
    k = sceneat(t); e = t - cuts[k]; q = lambda w, n=0: cue(k, w, n)
    S = dict(pos=(0, 0, -.35), yaw=0., pitch=0., jaw=.03, eyes=1., nose=1., bite=0., sway=.10, swim=t * .55, legs="swim", sweep=-99, hole=0., cut=0, head=0., flap=None, beat=0., blink=0., look=0.)
    z = "drink"; rear = 0.; src = []; B_ = []; D_ = []; P_ = []; prop = None; shard = None; sunrot = (.80, .30, 0); wat = None; bt = nt = None; F = None; amp = .010
    muz = (3.05, 0.0)
    for j in range(6): src.append((muz[0] - .02, muz[1], (t * 1.6 + j * .0) % .62 + j * .62, .012))
    sh = (0, 0); hd = lambda x, y=0, zz=0: (S["pos"][0] + 1.0 + x, S["pos"][1] + y, S["pos"][2] + .315 + zz)
    if k == "hook":
        S.update(pos=(-.05 + .12 * e, .15, -.14), eyes=0., nose=0., swim=t * .5, sway=.14); u = sm(.5, 2.2, e); cam = dict(target=(lerp(1.35, 2.95, u), 0, lerp(.08, .55, u)), H=lerp(2.7, 5.2, u), yaw=lerp(-.25, -.10, u), pitch=.06, D=8, fstop=1.6, up=lerp(.10, .02, u))
    elif k == "hide":
        th = q("hide"); s1 = sm(th, th + .75, t); br = q("breathe"); see = q("now"); S.update(pos=(-.25, .15, lerp(-.14, -1.02, s1)), pitch=.10 * math.sin(clamp((t - th) / .75) * math.pi), eyes=0., nose=0., sway=.12 + .10 * sm(br - .3, br, t), swim=t * (.5 + .3 * sm(br - .3, br, t)))
        D_ = [((.55, -.05, .02), t - th - .05, 1.5), ((1.5, -.05, .02), t - th - .18, 1.1)]; src += [(.8, 0, t - th, .06), (1.5, 0, t - th - .2, .04)]; amp = .012
        if t < see - .1: cam = dict(target=(.95, 0, -.25), H=lerp(3.4, 3.0, sm(0, 2, e)), yaw=-.12, pitch=.05, D=8)
        else:
            u = (t - see) / 2.2; S["look"] = .5 * math.sin((t - see) * 7) * (1 - sm(br - .3, br, t)); v = sm(br - .5, br + .1, t); cam = dict(target=hd(lerp(.42, .66, v), 0, .03 + .05 * v), H=lerp(1.65, 1.95, v), yaw=lerp(.10, .24, u), pitch=.04, D=5); S["head"] = .05 * sm(br - .2, br, t) * math.sin(t * 17); S["jaw"] = .03 + .10 * sm(br - .2, br, t); B_ = [(hd(1.02, -.05, .05), br - .25, 1.)]
    elif k == "snorkel":
        te, tn, tt, ts = q("eyes"), q("nose"), q("top"), q("snorkel"); r = sm(tt, tt + .6, t); zz = lerp(-1.02, -.415, r); S.update(pos=(-.25, -.20, zz), eyes=back(te - .05, .5, t), nose=back(tn - .05, .5, t), sway=.05); a = t - ts
        if t < q("like") - .08: u = e / 2.8; cam = dict(target=hd(.62, 0, .06), H=lerp(2.05, 1.95, u), yaw=lerp(.38, .16, u), pitch=lerp(.10, .16, u), D=5)
        else: cam = dict(target=(hd(.55)[0], 0, -.10), H=lerp(2.1, 2.5, sm(0, 1.3, t - q("like"))), yaw=.0, pitch=.045, D=7); P_ = [(hd(.985, 0, .11), ts - .05, 1.)]
        if r > .6: src += [(hd(.98)[0], .13, (t * 1.1) % .9, .010), (hd(.2)[0], .1, (t * 1.1 + .4) % .9, .010)]
    elif k in ("mouth", "flap"):
        S.update(pos=(-.25, 0., -1.08), sway=.0, cut=1)
        if k == "mouth":
            to, tr, tt = q("opens"), q("river"), q("throat"); S["jaw"] = lerp(.03, .46, back(to, .4, t)); u = sm(0, 3.6, e); cam = dict(target=hd(lerp(.42, .25, u), 0, lerp(-.02, -.10, u)), H=lerp(2.0, 1.7, u), yaw=.0, pitch=.02, D=5, fstop=3); S["cut"] = int(t > to - .12); S["flap"] = 0.; f = clamp((t - tr + .05) / (tt + .15 - tr)); wat = (0., f ** .9); B_ = [(hd(.95, -.1, -.1), tr, .5)]
        else:
            tf, ts = q("flap"), q("slams"); g = back(tf - .05, .4, t); sl = sm(ts, ts + .09, t); S["jaw"] = .46; S["flap"] = sl; S["fg"] = g; wat = (0., 1. if sl < .5 else .455); S["drain"] = sm(ts + .06, ts + .7, t); u = sm(0, 1.6, e); a = t - ts - .06; sh = (.012 * math.exp(-a * 9) * math.sin(a * 70), .012 * math.exp(-a * 9) * math.cos(a * 63)) if a > 0 else (0, 0); cam = dict(target=hd(lerp(.18, .10, u), 0, -.07), H=lerp(1.35, .86, u), yaw=0., pitch=.02, D=5, fstop=3); B_ = [(hd(.35, -.1, -.1), ts + .02, .5)] if a > 0 else []
        F = 2.; sunrot = (1.0, .2, 0)
    elif k == "bite":
        ts, tg, tb, tc = q("strong"), q("strongest"), q("bite"), q("crush"); 
        if t < q("so") - .1:
            z = "alert"; a = t - q("zebra"); rear = .42 * max(0, math.sin(clamp(a / 1.75) * math.pi * 2 - .3)) if a > 0 else 0; S.update(pos=(1.05, .15, -.06), jaw=.22 + .12 * math.sin(e * 5), head=-.14); u = e / 2.4; cam = dict(target=(4.35, 0, .92), H=lerp(5.4, 5.0, u), yaw=lerp(-.14, -.06, u), pitch=.05, D=8, fstop=1.6, up=.0); D_ = [((3.0, -.1, .02), t - q("zebra") - .78, .9), ((3.0, -.1, .02), t - q("zebra") - 1.65, .9)]
        else:
            sw = back(tg - .05, .7, t); al = q("animal"); op = .50 * sm(tg + .05, tg + .42, t); jaw = lerp(op, .015, sm(tb + .02, tb + .10, t)); jaw = lerp(jaw, .40, sm(al - .1, al + .5, t)); jaw = lerp(jaw, .10, sm(tc + .02, tc + .09, t)); jaw = lerp(jaw, .02, sm(tc + .5, tc + .58, t)); S.update(pos=(-.25, .1, -.10), jaw=jaw, bite=sw, head=-.06 - .12 * jaw, sway=.03); a = max(t - tb - .06, 0) if t < al else max(t - tc - .06, 0); sh = (.010 * math.exp(-a * 10) * math.sin(a * 80), .014 * math.exp(-a * 10) * math.cos(a * 70)) if a > 0 else (0, 0)
            if t < q("it", 1) - .1: u = (t - tg) / 2.4; cam = dict(target=hd(lerp(.10, .26, u), 0, .0), H=lerp(1.35, 1.6, u), yaw=lerp(.42, .22, u), pitch=.09, D=5, fstop=1.6)
            else: u = t - tc; cam = dict(target=hd(.52, 0, -.03), H=lerp(1.15, 1.3, clamp(u)), yaw=.40, pitch=.08, D=5, fstop=1.6)
            if al + .1 < t < tc + .10: prop = (.60, .0, lerp(-.40, -.135, sm(al + .1, al + .6, t)))
            if t > tc + .06: shard = (t - tc - .06, hd(.60, -.12, -.10))
    elif k == "ask":
        tw, th = q("wait"), q("how"); u = sm(0, 5, e); S.update(pos=(-.25, .15, -1.42), sway=.025, swim=t * .25, legs="rest", blink=1. if abs(t - tw - 1.2) < .10 else 0.); d = clamp((t - tw) / 2.2); sunrot = (.80, lerp(.30, -1.0, d) if t < th - .1 else .30, 0); 
        if t < th - .1: cam = dict(target=(.70, 0, -.75), H=lerp(4.0, 3.6, u), yaw=-.10, pitch=.05, D=9, up=.03)
        else: v = (t - th) / 2.2; S['pos'] = (-.25, -.25, -1.42); cam = dict(target=hd(lerp(.40, .22, v), 0, .02), H=lerp(1.9, 1.5, v), yaw=lerp(.30, .16, v), pitch=.05, D=5); B_ = [(hd(1.0, -.05, .07), q("breath") - .05, .25)]
    elif k == "heart":
        b = 0.
        for h in HB:
            a = t - h
            if a >= 0: b += math.exp(-a * 11) * min(1, a * 30) + .55 * math.exp(-max(a - .16, 0) * 13) * min(1, max(a - .16, 0) * 30)
        tH = q("heart"); S.update(pos=(-.25, -.40, -1.42), sway=.02, swim=t * .2, legs="rest", hole=back(cuts[k] + .0, .45, t), beat=min(1., b)); u = sm(0, 3, e); cam = dict(target=(-.25 + .42, -.6, -1.42 + .265), H=lerp(1.30, .84, u), yaw=lerp(-.10, .06, u), pitch=.03, D=5, fstop=2.5); F = 26.
    elif k == "teeth":
        tb, tg, tf = q("breaks"), q("grow"), q("fifty"); j = .40
        for cc in CHOMP: j = min(j, .40 - .37 * math.exp(-((t - cc) / .075) ** 2))
        S.update(pos=(-.25, .1, -.02), jaw=j, head=-.10, sway=.02); u = sm(0, 5.5, e); cam = dict(target=hd(lerp(.55, .62, u), -.1, lerp(-.05, -.045, u)), H=lerp(1.15, .74, sm(.8, 2.2, e)), yaw=lerp(.42, .28, u), pitch=.05, D=5, fstop=1.8); bt = t - tb - .03; nt = back(tg - .05, .55, t)
        if t > tf - .10: a = t - tf + .10; p = .30; i = int(a / p); r = a % p; bt = r - .06; nt = back(.12, .17, r); S["cyc"] = i
        if t > tb: shard = (t - tb - .03, None)
    else:
        tb = cue("built", "built") - .25 ; S.update(pos=(7.45, 11.0, .47), yaw=-1.12, sway=.09, swim=t * .3, legs="stand", jaw=.05 + .05 * max(0, math.sin((t - tb) * 1.3)), sweep=lerp(-3.2, 2.4, sm(tb + .10, tb + 1.45, t)), end=1, blink=1. if abs(t - cue("no", "no") - .35) < .09 else 0.); u = sm(0, 5, t - tb); z = None; cam = dict(target=(7.50, 10.6, .50), H=lerp(4.9, 4.3, u), yaw=lerp(.04, -.10, u), pitch=lerp(.15, .12, u), D=9, fstop=2.2, up=.06); src = []
    # ---- apply: shader clocks, croc, zebra, extras, camera
    for nd, kk in TIMEN: nd.outputs[0].default_value = t * (.22 if kk == "ray" else .012 + (.16 * clamp((t - cue("ask", "wait")) / 2.2) if False else 0))
    ro = R["root"]; ro.location = S["pos"]; ro.rotation_euler = (0, S["pitch"], S["yaw"])
    for i in range(croc.NT): f = (i + 1) / croc.NT; R["arm"].pose.bones[f"t{i}"].rotation_euler = (0, 0, S["sway"] * (.35 + f) * math.sin(S["swim"] * TAU - i * .55) * .9) if False else (S["sway"] * (.35 + f) * math.sin(S["swim"] * TAU - i * .55) * 0, 0, S["sway"] * (.35 + f) * math.sin(S["swim"] * TAU - i * .55))
    R["head"].rotation_euler = (0, S["head"], -S["sway"] * .18 * math.sin(S["swim"] * TAU)); R["jaw"].rotation_euler.y = S["jaw"]
    E_, N_ = S["eyes"], S["nose"]
    for g, s in R["eyes"]: g.location = (lerp(.225, .205, E_), -s * lerp(.168, .098, E_), lerp(.075, .136, E_) + .03 * math.sin(clamp(E_) * math.pi)); g.rotation_euler = (-s * lerp(.0, .38, E_), 0, S["look"]); g.children[0].scale = (.040, .040, .040 * (1 - .9 * S["blink"]))
    for g, s in R["nost"]: g.location = (lerp(1.02, .985, N_), -s * lerp(.072, .030, N_), lerp(.030, .090, N_)); g.rotation_euler = (s * lerp(1.35, .12, N_), 0, 0)
    for i, o in enumerate(R["jowl"]): q_ = S["bite"]; o.scale = (1 + .22 * q_, 1 + .75 * q_, 1 + .30 * q_)
    for kk, (h, kn, ft, s, fr) in R["legs"].items():
        w = math.sin(S["swim"] * TAU + (0 if s > 0 else 2)) * S["sway"]
        if S["legs"] == "swim": h.rotation_euler = (-.55 * s, 1.15 + w, 0); kn.rotation_euler = (0, .35, 0); ft.rotation_euler = (0, .5, 0)
        elif S["legs"] == "rest": h.rotation_euler = (-1.15 * s, .35 if fr else -.35, 0); kn.rotation_euler = (.75 * s, .1, 0); ft.rotation_euler = (.40 * s, -.1, -.3 * s)
        else: h.rotation_euler = (-.42 * s, .30 if fr else .42, 0); kn.rotation_euler = (.42 * s, -.42 if fr else -.62, 0); ft.rotation_euler = (0, .12 if fr else .20, -.15 * s)
    b = S["beat"]; hh = R["heart"]; hh.scale = (.165 * (1 + .12 * b), .150 * (1 + .12 * b), .165 * (1 - .06 * b)); hh.rotation_euler = (0, .10 + .05 * b, .25)
    G["SWEEP"].location = (S["sweep"], 0, 0); H_ = max(.0001, S["hole"]); G["HOLE"].location = (.42, -.10, .268) if S["hole"] > 0 else (0, 0, -99); G["HOLE"].scale = (.205 * H_,) * 3
    G["HEADCUT"].location = (-.50, 0, 0) if S["cut"] else (99, 0, 0); G["WFLOW"].location = (-t * .9 % 50, 0, 0)
    cutv = bool(S["cut"]); 
    for o in R["sec"]: o.hide_render = not cutv
    for g, s in R["eyes"] + R["nost"]:
        for o in g.children: o.hide_render = cutv and s > 0
    for o in ALLC: o.visible_shadow = not cutv
    T0 = R["teeth"]; R["bigtooth"].hide_render = cutv; R["newtooth"].hide_render = True
    R["cav"].hide_render = not S["hole"]
    showskin = S["sweep"] > -50
    for o in R["skin_only"]: o.hide_render = not showskin
    if S["flap"] is not None:
        f = S["flap"]; g = max(.001, S.get("fg", 0.)); a, b2 = R["flaps"]; a.scale = b2.scale = (g,) * 3; a.rotation_euler = (0, lerp(-1.25, .10, f), 0); b2.rotation_euler = (0, math.pi + lerp(1.25, -.38 - S["jaw"] * .0, f), 0)
    water = wat if wat else (0, 0); croc.water_strip(R, water[0], water[1], S["jaw"])
    if k == "flap" and S.get("drain", 0) > 0 and S["drain"] < 1 and False: pass
    L = R["bt"][0]; bto, nto = R["bigtooth"], R["newtooth"]; bto.location = L; bto.rotation_euler = (0, 0, 0); 
    if bt is not None and bt > 0: bto.location = (L[0] + .10 * bt, L[1] - .20 * bt, L[2] + .25 * bt - 2.6 * bt * bt); bto.rotation_euler = (bt * .8, bt * 3.2, 0); bto.hide_render = bt > .75
    if nt is not None and nt > .01: nto.hide_render = False; nto.scale = (nt,) * 3
    X4 = 4.27; gz = .05
    for o in ZDk: o.hide_render = z != "drink"
    for o in ZAk: o.hide_render = z != "alert"
    ZD.location = (X4, 0, gz - .03 + .006 * math.sin(t * 10)); ZD.rotation_euler = (0, 0, math.pi)
    ZA.rotation_euler = (0, -rear if False else rear, math.pi); px = -.50; pv = Vector((px, 0, 0)); rv = Matrix.Rotation(math.pi, 3, "Z") @ (Matrix.Rotation(-rear, 3, "Y") @ pv); ZA.rotation_euler = (Matrix.Rotation(math.pi, 3, "Z") @ Matrix.Rotation(-rear, 3, "Y")).to_euler(); ZA.location = Vector((X4 + .5 + .35, 0, gz + .06)) - rv
    world.waves(W, t, amp, src)
    bone.hide_render = prop is None
    if prop: m = R["head"].matrix_world; bpy.context.view_layer.update(); bone.location = R["head"].matrix_world @ Vector(prop); bone.rotation_euler = (.12, 0, 1.12); bone.scale = (1.15, .80, 1.15)
    for i, o in enumerate(shards):
        o.hide_render = shard is None or shard[0] < 0 or shard[0] > .95
        if not o.hide_render:
            a, p0 = shard; tiny = p0 is None
            if tiny: bpy.context.view_layer.update(); p0 = R["head"].matrix_world @ Vector(L)
            v, w = sd[i]; kq = .35 if tiny else 1.; o.location = Vector(p0) + Vector(v) * a * kq + Vector((0, 0, -3.2 * a * a)); o.rotation_euler = w * a; o.scale = (.35,) * 3 if tiny else (1.15,) * 3
            if tiny and i > 14: o.hide_render = True
    n = 0
    for p0, t0, k_ in B_:
        for i in range(int(44 * k_)):
            a = t - t0 - i * .028; 
            if a < 0 or n >= len(bub): continue
            r = np.random.default_rng(i); o = bub[n]; zz = p0[2] + a * r.uniform(.5, .9) + .2 * a * a
            if zz > -.02: continue
            o.location = (p0[0] + r.normal(0, .035) + .14 * a + .03 * math.sin(a * 9 + i), p0[1] - .05 + r.normal(0, .04), zz); o.scale = (r.uniform(.008, .030) * min(1, a * 8 + .3),) * 3; o.hide_render = False; n += 1
    for o in bub[n:]: o.hide_render = True
    n = 0
    for p0, a, k_ in D_:
        if not 0 < a < 1.: continue
        for i in range(60):
            if n >= len(drops): break
            v, u_, r_ = dr[n]; vz = 2.7 * u_ * k_; zz = p0[2] + vz * a - 4.9 * a * a; o = drops[n]; n += 1; o.hide_render = zz < 0; o.location = (p0[0] + v[0] * (.18 + .55 * a) * k_, p0[1] + v[1] * (.10 + .30 * a), zz); s_ = (.010 + .018 * r_) * (1 - .4 * a); o.scale = (s_, s_, s_ * 1.5)
    for o in drops[n:]: o.hide_render = True
    n = 0
    for p0, t0, k_ in P_:
        for i in range(18):
            a = t - t0 - i * .035
            if a < 0 or a > .9: continue
            o = puff[n]; n += 1; r = np.random.default_rng(i); o.hide_render = False; o.location = (p0[0] + .12 * a + r.normal(0, .03) * (1 + 2 * a), p0[1] + r.normal(0, .02), p0[2] + .02 + .42 * a ** .7); o.scale = (.015 + .075 * a,) * 3; o.color = (1, 1, 1, .42 * (1 - a / .9))
    for o in puff[n:]: o.hide_render = True
    W["sun"].rotation_euler = sunrot; W["sun"].data.energy = 4.6 * (max(.25, math.cos(sunrot[1])))
    pass
    camera(shake=sh, **cam); ctr = Vector(cam["target"]); fill.energy = F or 0.; fo.hide_render = not F; fo.location = ctr + Vector((-.35, -2.6, .55)); fo.rotation_euler = (ctr - fo.location).to_track_quat("-Z", "Y").to_euler()
    return k
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for t in map(float, sys.argv[3:]): a = time.time(); frame(t); sc.render.filepath = f"{sys.argv[2]}_{t}.png"; bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - a, 1), flush=True)
    else:      # film.py seq outdir fps start step
        out, fps, st, step = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); os.makedirs(out, exist_ok=True)
        for i in range(st, int(DUR * fps), step):
            fn = f"{out}/{i:05d}.png"
            if os.path.exists(fn): continue
            open(fn, "w").close(); frame(i / fps); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print("F", i, flush=True)
