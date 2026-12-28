"""Block Buddies: original toy-style characters on a rooftop garden. Every pose is a pure function of t.
  python film.py still OUTPREFIX t1 t2 ...      python film.py seq OUTDIR start step
env: ASPECT=16:9|9:16  SC=resolution scale  SPP=samples
x = screen right, z = up, characters face -y (towards the camera)."""
import bpy, bmesh, math, os, sys, time, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
import timing as T, face as FC
ASPECT = os.environ.get("ASPECT", "16:9"); TALL = ASPECT == "9:16"
SC = float(os.environ.get("SC", ".5")); SPP = int(os.environ.get("SPP", "12"))
sin, cos, pi = math.sin, math.cos, math.pi
clamp = lambda x, a=0., b=1.: min(b, max(a, x))
lerp = lambda a, b, u: a + (b - a) * u
def sm(a, b, x): u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u)
def pop(u): return 0. if u <= 0 else 1 - math.exp(-6.5 * u) * cos(13 * u)      # springy 0 -> 1

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("cycles", default_set=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ materials
def hexc(h): return tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)
def mat(name, col, rough=.55, bump=0., scale=60., coat=0., emit=0., sss=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; c = hexc(col)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.06, .025, .015); b.inputs["Subsurface Scale"].default_value = 1.
    if bump:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 2
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = bump
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"]); nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m

# ------------------------------------------------------------------ modelling
def put(ob, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    sc.collection.objects.link(ob); ob.parent = parent; ob.location = loc; ob.rotation_euler = rot; return ob
def empty(parent=None, loc=(0, 0, 0)): return put(bpy.data.objects.new("e", None), parent, loc)
def finish(bm, m, parent, loc, rot, name="o"):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return put(bpy.data.objects.new(name, me), parent, loc, rot)
def box(size, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), top=(1, 1), puff=0., seg=5):
    """rounded box; top = x/y scale of the upper end; puff swells the sides like a stuffed toy"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); sx, sy, sz = size
    for v in bm.verts:
        k = top if v.co.z > 0 else (1, 1); v.co = (v.co.x * sx * k[0], v.co.y * sy * k[1], v.co.z * sz)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(r, min(size) * .49), segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
    if puff:
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > min(size) * .25], cuts=5, use_grid_fill=True)
        for v in bm.verts:
            x, y, z = v.co; a, b, c = [1 - min(1, abs(q) / (s / 2)) ** 2 for q, s in ((x, sx), (y, sy), (z, sz))]
            v.co = (x * (1 + puff * b * c), y * (1 + puff * a * c), z * (1 + puff * a * b))
    return finish(bm, m, parent, loc, rot)
def ball(r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=20):
    r = (r,) * 3 if not hasattr(r, "__len__") else r; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n + 4, v_segments=n, radius=1)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts); return finish(bm, m, parent, loc, rot)
def lathe(prof, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=40):
    bm = bmesh.new(); rings = [[bm.verts.new((r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z)) for i in range(n)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return finish(bm, m, parent, loc, rot)
def tube(pts, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.materials.append(m)
    s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = min(4, len(pts))
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    return put(bpy.data.objects.new("t", cu), parent, loc, rot)

INK = mat("ink", "1d1420", .18, coat=.8); WHITE = mat("white", "ffffff", .3, emit=.5); MOUTH = mat("mouth", "5a1626", .5); TONGUE = mat("tongue", "e8606c", .4)

# ------------------------------------------------------------------ characters
def decal(shell, head, style):
    """a thin sheet that hugs the front of the head and carries the drawn face"""
    bvh = BVHTree.FromPolygons([v.co[:] for v in shell.data.vertices], [p.vertices[:] for p in shell.data.polygons]); off = shell.location; nx, nz = 72, 58; V, uv, ids, F = [], [], {}, []
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / nz; x, z = FC.X0 + (FC.X1 - FC.X0) * u, FC.Z0 + (FC.Z1 - FC.Z0) * v; hit = bvh.ray_cast(Vector((x, -2, z)) - off, Vector((0, 1, 0)))
            if hit[0] and hit[1].y < -.12: ids[i, j] = len(V); V.append(hit[0] + off + hit[1] * .0022); uv.append((u, v))
    for j in range(nz):
        for i in range(nx):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in ids for k in q): F.append([ids[k] for k in q])
    me = bpy.data.meshes.new("face"); me.from_pydata(V, [], F); lay = me.uv_layers.new(name="UV")
    for lp in me.loops: lay.data[lp.index].uv = uv[lp.vertex_index]
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("face"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; tx = nt.nodes.new("ShaderNodeTexImage"); tx.interpolation = "Cubic"; tx.extension = "CLIP"
    nt.links.new(tx.outputs[0], b.inputs["Base Color"]); nt.links.new(tx.outputs[1], b.inputs["Alpha"]); nt.links.new(tx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .16; b.inputs["Roughness"].default_value = .38; me.materials.append(m)
    return put(bpy.data.objects.new("face", me), head), tx
def acting(who, t):
    """blend from one drawn expression to the next, add blinks and speech"""
    K = T.ACT[who]; i = [k for k, a in enumerate(K) if a[0] <= t][-1]; e = FC.expr(K[i][1], **K[i][2])
    if i and t - K[i][0] < .30:
        u = (t - K[i][0]) / .30; u = 1 - math.exp(-7 * u) * cos(7.5 * u); p = FC.expr(K[i - 1][1], **K[i - 1][2]); e = FC.blend(p, e, u)
        for k in ("mo", "open", "w", "blush", "teeth", "tongue", "spark", "well", "tear", "sweat", "gloom", "lo"): e[k] = max(0, e[k])
        if (p["open"] == 0) != (FC.expr(K[i][1])["open"] == 0): e["open"] = max(0, e["open"])
    b = blink(t, .55 if who == "nour" else 1.2); e["open"] *= 1 - b; e["arc"] = e["arc"] if K[i][1] in ("laugh", "cry") else lerp(e["arc"], -.35, b > 0)
    v = T.syllable(who, t)
    if v: (o, w, r), k = v; e.update(mo=max(.014, o * k), w=w, round=r, teeth=.8 * (r < .5), tongue=.7, wob=0, smile=e["smile"] * .5)
    return e
OLD = []
class Buddy:
    """pivots: root > hips > (legs) torso > (arms) head"""
    def __init__(s, style, skin, top, sleeve, legs, shoe):
        s.root = empty(); s.hips = empty(s.root, (0, 0, .44)); s.torso = empty(s.hips); s.neck = empty(s.torso, (0, 0, .50))
        s.leg, s.arm, s.elbow, s.hand = {}, {}, {}, {}
        box((.56, .38, .56), .13, top, s.torso, (0, 0, .24), top=(.80, .84), puff=.10)
        for k in (-1, 1):
            L = s.leg[k] = empty(s.hips, (k * .135, 0, .02)); box((.225, .25, .36), .08, legs, L, (0, 0, -.17), puff=.06)
            box((.25, .36, .17), .075, shoe, L, (0, -.045, -.375), puff=.08); box((.262, .375, .05), .024, SOLE, L, (0, -.045, -.435))
            A = s.arm[k] = empty(s.torso, (k * .275, 0, .42)); box((.185, .20, .28), .085, sleeve, A, (0, 0, -.10), puff=.08)
            E = s.elbow[k] = empty(A, (0, 0, -.20)); box((.17, .185, .20), .075, sleeve, E, (0, 0, -.05), puff=.06)
            box((.19, .205, .055), .026, sleeve, E, (0, 0, -.135))
            H = s.hand[k] = empty(E, (0, 0, -.215)); box((.15, .165, .165), .068, skin, H, puff=.1); box((.06, .075, .11), .028, skin, H, (-k * .085, -.03, .02), (0, k * .5, 0))
        h = s.head = empty(s.neck)
        shell = box((.74, .62, .60), .185, skin, h, (0, 0, .29), puff=.07)
        for k in (-1, 1): box((.08, .15, .16), .038, skin, h, (k * .385, .02, .27))
        s.style, s.faceob, s.tex = style, *decal(shell, h, style)
    def pose(s, x=0, y=0, z=0, yaw=0, bob=0, lean=0, side=0, squash=0, head=(0, 0, 0), legs=((0, 0), (0, 0)), L=(0, .12, 0, 0), R=(0, .12, 0, 0), e=None, t=0., take=0):
        """angles in radians; arms = (forward, outward, elbow forward, elbow inward)"""
        s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw); q = 1 - squash; s.root.scale = (1 + squash * .55, 1 + squash * .55, q)
        s.hips.location.z = .44 + bob; s.torso.rotation_euler = (lean, side, 0); s.head.rotation_euler = head
        for k, (sw, up) in zip((-1, 1), legs): s.leg[k].rotation_euler = (-sw, 0, 0); s.leg[k].location.z = .02 + up - bob
        for k, a in ((-1, L), (1, R)): s.arm[k].rotation_euler = (-a[0], -k * a[1], 0); s.elbow[k].rotation_euler = (-a[2], k * a[3], 0)
        a = FC.draw(s.style, e, t); old = s.tex.image; img = bpy.data.images.new("face", FC.W, FC.H, alpha=True); img.alpha_mode = "STRAIGHT"      # a new image each frame: Cycles caches old ones
        img.pixels.foreach_set(a[::-1].ravel()); img.update(); s.tex.image = img; OLD.append(old)                                  # freeing at once lets the other face inherit the cached picture
        if len(OLD) > 40: o = OLD.pop(0); o and bpy.data.images.remove(o)
        s.head.scale = (1 - .5 * take, 1 - .5 * take, 1 + take)

SOLE = mat("sole", "f6ead8", .6)
def make_nour():
    skin = mat("skinN", "b9764a", .5, sss=.12); hair = mat("hairN", "3a2030", .42, .010, 22, coat=.25); shirt = mat("shirtN", "ff8a70", .8, .004, 120); den = mat("denN", "2f8f7c", .8, .005, 140); boot = mat("bootN", "ffc531", .25, coat=.6)
    b = Buddy(FC.NOUR, skin, den, shirt, den, boot); h = b.head; gold = mat("gold", "ffd977", .3, coat=.5)
    box((.50, .37, .15), .07, shirt, b.torso, (0, 0, .45), top=(.86, .86))                                     # shirt above the bib
    box((.20, .03, .13), .03, mat("pock", "26796a", .8, .004, 140), b.torso, (0, -.205, .20), (-.05, 0, 0))
    for k in (-1, 1): box((.065, .43, .035), .015, den, b.torso, (k * .145, 0, .525)); box((.065, .035, .16), .015, den, b.torso, (k * .145, -.195, .44), (-.12, 0, 0)); ball((.026, .014, .026), gold, b.torso, (k * .145, -.222, .385))
    box((.83, .52, .40), .19, hair, h, (0, .115, .455), puff=.08); box((.84, .30, .56), .14, hair, h, (0, .23, .27), puff=.07)      # cap + back
    for x, w, a, z in ((-.24, .27, .18, .585), (.0, .29, -.05, .60), (.25, .26, -.2, .585)): box((w, .17, .17), .075, hair, h, (x, -.275, z), (.15, a, 0), puff=.1)
    for k in (-1, 1): box((.10, .22, .34), .045, hair, h, (k * .385, -.11, .40), (0, -k * .05, 0), puff=.08)
    ball((.185, .185, .165), hair, h, (.04, .08, .79)); lathe([(.12, -.03), (.145, 0), (.12, .03)], mat("band", "ff8a70", .6), h, (.035, .08, .665))
    leaf = mat("leafclip", "8fd14f", .4, coat=.4)
    for a in (-.6, .5): ball((.035, .016, .075), leaf, h, (.33 + .045 * a, -.335, .575), (0, a, 0))
    return b
def make_milo():
    skin = mat("skinM", "f2bd97", .5, sss=.15); hair = mat("hairM", "d9622b", .5, .010, 24, coat=.15); knit = mat("knit", "3f5fb0", .9, .007, 90); shirt = mat("shirtM", "f7efe0", .8, .004, 120); sh = mat("shorts", "c58b4e", .85, .005, 140); shoe = mat("shoeM", "e5484d", .4, coat=.3)
    b = Buddy(FC.MILO, skin, knit, shirt, sh, shoe); h = b.head
    box((.30, .33, .08), .035, shirt, b.torso, (0, -.01, .505)); box((.545, .375, .07), .03, mat("trim", "ffc84a", .9, .006, 90), b.torso, (0, 0, .03))
    for i, x in enumerate((-.10, 0, .10)): box((.055, .02, .055), .008, mat(f"dia{i}", "ffc84a", .9), b.torso, (x, -.205, .22), (-.05, pi / 4, 0))
    strap = mat("strap", "8a4f2d", .5, .003, 80)
    box((.40, .20, .42), .09, strap, b.torso, (0, .28, .27), puff=.1); box((.30, .07, .20), .04, mat("bagp", "a8683d", .5, .003, 80), b.torso, (0, .395, .20))
    for k in (-1, 1): box((.06, .035, .40), .015, strap, b.torso, (k * .185, -.185, .33), (-.10, 0, 0)); box((.06, .42, .035), .015, strap, b.torso, (k * .185, .02, .525))
    box((.82, .34, .46), .14, hair, h, (0, .19, .31), puff=.07)
    for k in (-1, 1): box((.10, .22, .24), .045, hair, h, (k * .385, -.08, .43), puff=.1)
    for x, a in ((-.23, .35), (-.06, .15), (.11, -.1), (.26, -.35)): box((.19, .13, .15), .06, hair, h, (x, -.29, .535), (.2, a, 0), puff=.12)
    hat = mat("hat", "f0a63a", .85, .006, 100); rot = (-.06, .05, 0)                                           # bucket hat
    box((.80, .70, .27), .12, hat, h, (0, .01, .695), rot, top=(.80, .80), puff=.05); box((1.02, .93, .075), .035, hat, h, (0, .0, .585), rot, top=(.84, .84)); box((.835, .735, .055), .025, mat("hatband", "e5484d", .8), h, (0, .008, .625), rot)
    return b
nour, milo = make_nour(), make_milo()

# ------------------------------------------------------------------ rooftop
rnd = random.Random(11)
def build_set():
    woods = [mat(f"wood{i}", c, .6, .004, 14) for i, c in enumerate(("c98f5e", "bd8150", "d39c6b", "b67a4c"))]
    for i in range(34):
        x = -7 + i * .42
        for j, (y0, y1) in enumerate(((-6.5, -1.9 + (i % 3) * .7), (-1.9 + (i % 3) * .7, 3.0))): box((.405, y1 - y0 - .015, .1), .014, woods[rnd.randrange(4)], None, (x, (y0 + y1) / 2, -.05), seg=2)
    bricks = [mat(f"brick{i}", c, .8, .006, 30) for i, c in enumerate(("c8674f", "b9583f", "d67a5d", "a94f3d"))]
    box((16, .16, .82), .02, mat("mortar", "e2c4aa", .9), None, (0, 3.12, .41))
    for r in range(5):
        for i in range(36): box((.41, .22, .145), .022, bricks[rnd.randrange(4)], None, (-7.6 + i * .435 + (r % 2) * .217, 3.10, .085 + r * .165), seg=2)
    cap = mat("cap", "f3e3cd", .7, .004, 20); [box((1.18, .42, .11), .035, cap, None, (-7 + i * 1.2, 3.1, .90), seg=3) for i in range(13)]
    greens = [mat(f"g{i}", c, .5, sss=.05) for i, c in enumerate(("4d9e4a", "6fbf55", "38865a", "8fcb5b"))]; soil = mat("soil", "5b3a2a", .95, .02, 25)
    blooms = [mat(f"b{i}", c, .5) for i, c in enumerate(("ff7f9f", "ffd257", "fff4e6", "b58cf2"))]; crate = [mat(f"crate{i}", c, .6, .004, 20) for i, c in enumerate(("3f8f9b", "e9785a", "e7b04c"))]
    def planter(x, y, w, c, tall):
        box((w, .55, .42), .05, crate[c], None, (x, y, .22)); box((w + .07, .62, .08), .03, crate[c], None, (x, y, .43)); box((w - .1, .45, .06), .02, soil, None, (x, y, .46))
        for i in range(int(w * 15)):
            px, py, h = x + rnd.uniform(-.44, .44) * w, y + rnd.uniform(-.2, .2), rnd.uniform(.5, 1) * tall; g = greens[rnd.randrange(4)]
            ball((.13 * rnd.uniform(.7, 1.3), .12, .16 * rnd.uniform(.8, 1.3)), g, None, (px, py, .47 + h * .55), (rnd.uniform(-.5, .5), rnd.uniform(-.6, .6), 0), n=10)
            if rnd.random() < .5:
                c0 = (px, py - .1, .55 + h * .85); bl = blooms[rnd.randrange(4)]
                for a in range(5): ball((.042, .022, .042), bl, None, (c0[0] + .05 * cos(a * 1.257), c0[1], c0[2] + .05 * sin(a * 1.257)), n=8)
                ball(.026, blooms[1] if bl != blooms[1] else blooms[2], None, (c0[0], c0[1] - .02, c0[2]), n=8)
    planter(-2.75, 2.45, 1.7, 0, .75); planter(-.75, 2.55, 1.5, 2, .5); planter(1.25, 2.5, 1.7, 1, .65); planter(3.4, 2.5, 1.7, 0, .8); planter(-4.8, 2.4, 1.6, 1, .6); planter(5.4, 2.4, 1.6, 2, .6)
    # string lights between two posts
    post = mat("post", "6b4631", .6, .004, 20); wire = mat("wire", "3a2a35", .6); bulb = mat("bulb", "ffc979", .3, emit=9.); bulbs = [(-3.6, 2.75), (-.2, 2.95), (3.4, 2.75)]
    for x, y in bulbs: box((.11, .11, 3.0), .025, post, None, (x, y, 1.5)); ball(.10, post, None, (x, y, 3.02))
    def strand(a, b, sag, n):
        P = [tuple(lerp(p, q, i / n) for p, q in zip(a[:2], b[:2])) + (lerp(a[2], b[2], i / n) - sag * 4 * (i / n) * (1 - i / n),) for i in range(n + 1)]; tube(P, .010, wire)
        for p in P[1:-1]: lathe([(.024, 0), (.024, .05)], wire, None, (p[0], p[1], p[2] - .055), n=10); ball((.048, .048, .062), bulb, None, (p[0], p[1], p[2] - .11), n=12)
    for (x0, y0), (x1, y1) in zip(bulbs, bulbs[1:]): strand((x0, y0, 2.95), (x1, y1, 2.95), .42, 9)
    strand((-3.6, 2.75, 2.95), (-6.5, -2, 3.3), .4, 9); strand((3.4, 2.75, 2.95), (6.5, -2, 3.3), .4, 9)
    # water tower
    tw = empty(None, (4.4, 9.5, -.6)); tank = mat("tank", "b0714a", .7, .01, 12); band = mat("tband", "5d3d33", .6); lathe([(1.30, 0), (1.36, .1), (1.30, 2.1)], tank, tw, (0, 0, 2.3)); lathe([(1.55, 0), (1.5, .1), (.06, .95)], mat("roof", "4b7f86", .6), tw, (0, 0, 4.4))
    for z in (2.6, 3.3, 4.0): lathe([(1.37, 0), (1.39, .03), (1.37, .09)], band, tw, (0, 0, z))
    for a in range(4): q = pi / 4 + a * pi / 2; box((.17, .17, 4), .03, band, tw, (cos(q), sin(q), .3))
    # skyline with lit windows
    walls = [mat(f"wall{i}", c, .85) for i, c in enumerate(("c9798a", "9a74a8", "e09a7c", "7f7fb8", "b9688f"))]; lit = mat("lit", "ffd88a", .5, emit=2.6); dark = mat("dark", "57507f", .3); ledge = mat("ledge", "f0c3a8", .8)
    for row, (y, n, hmin, hmax) in enumerate(((12, 12, -1.2, 2.2), (19, 14, 1.5, 5.6), (29, 18, 3.5, 9.5))):
        for i in range(n):
            w = rnd.uniform(1.9, 2.9) * (1 + row * .22); x = (i - (n - 1) / 2) * 2.75 * (1 + row * .2) + rnd.uniform(-.3, .3); h = rnd.uniform(hmin, hmax)
            if row == 0 and abs(x - 4.4) < 2.2: h = -1.6
            box((w, 2, h + 6), .06, walls[rnd.randrange(5)], None, (x, y, (h - 6) / 2), seg=2); box((w + .16, 2.16, .16), .04, ledge, None, (x, y, h), seg=2)
            nx = max(2, int(w / .62)); gx = w / nx
            for a in range(nx):
                for c in range(int((h + 1.8) / .85)): box((gx * .5, .06, .44), .02, lit if rnd.random() < .42 else dark, None, (x - w / 2 + gx * (a + .5), y - 1.01, h - .62 - c * .85), seg=1)
    cl = mat("cloud", "ffe3d6", 1., emit=.35)
    for cx, cy, cz, k in ((-9, 40, 13, 1.5), (6, 42, 17, 1.8), (-3, 44, 22, 1.4), (17, 40, 12, 1.3), (-21, 42, 17, 1.7)):
        for i in range(6): ball(tuple(k * q for q in (1.3 + .5 * sin(i * 2.1), .8, .8 + .35 * cos(i * 1.7))), cl, None, (cx + (i - 2.5) * 1.05 * k, cy, cz + .28 * k * sin(i * 1.3)), n=16)
    # props: stool with a pile of pots, rug
    rug = mat("rug", "f3dcc0", .95, .01, 60); rug2 = mat("rug2", "e9785a", .95, .01, 60); lathe([(1.55, 0), (1.57, .012), (1.55, .024)], rug2, None, (0, -.15, .0), n=80); lathe([(1.40, 0), (1.40, .030)], rug, None, (0, -.15, 0), n=80); lathe([(1.02, 0), (1.02, .034)], rug2, None, (0, -.15, 0), n=80); lathe([(.92, 0), (.92, .038)], rug, None, (0, -.15, 0), n=80)
    terra = mat("terra", "d9774f", .7, .003, 30); pot = [(.10, 0), (.15, .22), (.18, .22), (.18, .29), (.15, .29), (.14, .25)]
    for x, y, z in ((-2.15, 1.15, 0), (-2.55, 1.35, 0), (2.35, 1.35, 0)): lathe(pot, terra, None, (x, y, z)); [ball((.09, .08, .13), greens[(i + int(x * 9)) % 4], None, (x + .09 * cos(i * 2), y + .07 * sin(i * 2), .37 + .05 * (i % 2)), (0, .5 * cos(i * 2), 0), n=10) for i in range(5)]
    return greens, soil, terra
greens, soil, terra = build_set()
def bake_static(keep):
    """join everything built so far (except the characters) into one mesh per material, so each frame exports fast"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); by = {}
    for o in [o for o in sc.collection.objects if o.type in ("MESH", "CURVE") and o not in keep]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); by.setdefault(me.materials[0].name, []).append(me); bpy.data.objects.remove(o)
    for n, ms in by.items():
        bm = bmesh.new(); [bm.from_mesh(me) for me in ms]; finish(bm, bpy.data.materials[n], None, (0, 0, 0), (0, 0, 0), "set_" + n); [bpy.data.meshes.remove(me) for me in ms]
bake_static(set(nour.root.children_recursive) | set(milo.root.children_recursive))

# ------------------------------------------------------------------ hero pot, flower, can, particles
PX, PY = 0., -.15
potE = empty(None, (PX, PY, .038)); hp = mat("heropot", "4fa3c7", .22, coat=.7); lathe([(.19, 0), (.21, .02), (.27, .33), (.31, .34), (.315, .42), (.27, .42), (.25, .36)], hp, potE)
for i in range(10): a = i * 2 * pi / 10; ball((.032, .032, .032), mat("dot", "fff1dc", .3) if i == 0 else bpy.data.materials["dot"], potE, (.243 * cos(a), .243 * sin(a), .18), n=10)
lathe([(.262, .33), (.262, .385), (.02, .40)], soil, potE)
sprout = empty(potE, (0, 0, .39)); tube([(0, 0, 0), (.01, 0, .06), (.03, 0, .11)], .012, greens[1], sprout)
for a in (-1, 1): ball((.055, .03, .018), greens[1], sprout, (.03 + a * .05, 0, .115), (0, a * -.35, 0), n=12)
flower = empty(potE, (0, 0, .38)); tube([(0, 0, 0), (.05, 0, .25), (-.04, 0, .5), (0, 0, .80)], .030, greens[1], flower)
for a, z in ((-1, .22), (1, .36)): ball((.17, .07, .028), greens[0], flower, (a * .18, 0, z + .05), (0, -a * .5, 0))
bloom = empty(flower, (0, -.02, .86)); petA, petB = mat("petA", "ff6f91", .45, coat=.2), mat("petB", "ffa3b5", .45, coat=.2); core = mat("core", "ffcf4a", .6, .012, 40)
for i in range(8): a = i * pi / 4; ball((.115, .045, .175), petA, bloom, (.215 * sin(a), 0, .215 * cos(a)), (0, a, 0)); b_ = a + pi / 8; ball((.10, .04, .15), petB, bloom, (.20 * sin(b_), .045, .20 * cos(b_)), (0, b_, 0))
ball((.135, .075, .135), core, bloom, (0, -.03, 0))
can = empty(); cm = mat("can", "ff9f43", .28, coat=.7); lathe([(.12, -.31), (.135, -.29), (.115, -.10), (.10, -.09), (.09, -.10)], cm, can); tube([(0, .09, -.12), (0, .10, .0), (0, -.02, .035), (0, -.09, -.10)], .017, cm, can)
tube([(0, -.10, -.25), (0, -.20, -.22), (0, -.30, -.10), (0, -.34, -.07)], .022, cm, can); lathe([(.024, 0), (.055, .05), (.05, .06)], cm, can, (0, -.33, -.08), (.9, 0, 0))
TIP = Vector((0, -.385, -.045))
water = mat("water", "8fd8ff", .1, emit=.6); drops = [ball((.018, .018, .030), water, n=8) for _ in range(42)]
pm = [petA, petB, core, bpy.data.materials["b2"], greens[3], mat("sky", "5fc4e8", .5)]; conf = [ball((.042, .012, .028), pm[i % 6], n=8) for i in range(70)]
cr = [(random.Random(i).uniform(-1, 1), random.Random(i + 99).uniform(-.9, .9), random.Random(i + 200).uniform(.55, 1), random.Random(i + 300).uniform(2, 7)) for i in range(70)]

# ------------------------------------------------------------------ light, sky, camera
def lamp(kind, col, e, loc=None, rot=None, aim=None, **kw):
    d = bpy.data.lights.new("l", kind); d.color = hexc(col)[:3]; d.energy = e; [setattr(d, k, v) for k, v in kw.items()]; o = put(bpy.data.objects.new("l", d)); o.location = loc
    o.rotation_euler = (Vector(aim) - o.location).to_track_quat("-Z", "Y").to_euler(); return o
lamp("SUN", "ffd2a0", 3.4, (-5, -7, 6.2), aim=(0, 0, 0), angle=.10); lamp("AREA", "ffb0a0", 260, (4.5, 4.2, 4.6), aim=(0, 0, .8), size=3.0); lamp("AREA", "a9b8ff", 90, (5, -6, 3.2), aim=(0, 0, .8), size=4.)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); cr_ = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs[2], cr_.inputs[0]); nt.links.new(cr_.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .85
el = cr_.color_ramp.elements; el[0].position = 0; el[0].color = hexc("ffc08a"); el[1].position = .75; el[1].color = hexc("6f7fd0")
for p, c in ((.12, "ff9f8f"), (.28, "e58fb4"), (.48, "a98ad0")): e = el.new(p); e.color = hexc(c)
cd = bpy.data.cameras.new("cam"); cam = put(bpy.data.objects.new("cam", cd)); sc.camera = cam; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.1; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
NF, MF = (-.88, -.02), (.85, -.02)
def cu(c, yaw, d0, d1, z, tz, dx=0., side=0.): a = lambda d: (c[0] + d * sin(yaw + side), c[1] - d * cos(yaw + side), z); return a(d0), a(d1), (c[0] + dx, c[1], tz), (c[0] + dx, c[1], tz)
SHOT = dict(     # start position, end position, start aim, end aim, lens
    wide=((-.5, -8.8, 1.75), (-.3, -8.6, 1.75), (0, 0, 1.25), (0, 0, 1.25), 34) if TALL else ((-.9, -7.6, 1.65), (-.7, -7.3, 1.65), (.1, 0, 1.12), (.1, 0, 1.12), 50),
    wide2=((-.3, -8.6, 1.75), (0, -8.3, 1.75), (0, 0, 1.25), (0, 0, 1.25), 35) if TALL else ((-.6, -7.3, 1.65), (-.2, -7.0, 1.65), (.1, 0, 1.12), (.1, 0, 1.12), 50),
    nourCU=(*cu(NF, .42, 3.7, 3.3, 1.22, 1.13, .06 if TALL else .25), 43 if TALL else 60), miloCU=(*cu(MF, -.30, 3.7, 3.35, 1.25, 1.17, 0 if TALL else -.25), 40 if TALL else 56), nourCU2=(*cu(NF, .30, 3.6, 3.05, 1.18, 1.12, 0 if TALL else .25), 42 if TALL else 60),
    pot=((0, -4.5, 1.25), (0, -4.0, 1.25), (0, 0, .98), (0, 0, .98), 32) if TALL else ((0, -3.2, 1.1), (0, -2.85, 1.1), (0, 0, .92), (0, 0, .92), 38),
    shock=((0, -7.3, 1.35), (0, -6.6, 1.35), (0, 0, 1.18), (0, 0, 1.18), 34) if TALL else ((0, -4.1, 1.30), (0, -3.6, 1.30), (0, 0, 1.17), (0, 0, 1.17), 47),
    party=((-.4, -8.0, 1.35), (.3, -7.6, 1.35), (0, 0, 1.36), (0, 0, 1.36), 34) if TALL else ((-.5, -7.0, 1.15), (.3, -6.7, 1.15), (0, 0, 1.18), (0, 0, 1.18), 48),
    end=((0, -7.4, 1.35), (0, -6.7, 1.35), (0, 0, 1.18), (0, 0, 1.18), 34) if TALL else ((0, -4.4, 1.25), (0, -4.0, 1.25), (0, 0, 1.12), (0, 0, 1.12), 46))
def shot(t):
    i = [k for k, c in enumerate(T.CUTS) if c[0] <= t][-1]; t1 = T.CUTS[i + 1][0] if i + 1 < len(T.CUTS) else T.DUR; u = (t - T.CUTS[i][0]) / (t1 - T.CUTS[i][0]); u = 1 - (1 - u) ** 2; p, q, a, b, l = SHOT[T.CUTS[i][1]]
    return Vector(p).lerp(Vector(q), u), Vector(a).lerp(Vector(b), u), l

# ------------------------------------------------------------------ performance
def blink(t, off):
    b = 0
    for k in range(8): b = max(b, 1 - abs(t - (off + k * 1.9 + .35 * sin(k * 5 + off))) / .085)
    return clamp(b)
def jump(t):
    """height, squash, arms-up amount"""
    z = s = 0
    for a, d in T.JUMPS:
        u = (t - a) / d
        if 0 <= u <= 1: z = max(z, .42 * 4 * u * (1 - u))
        s = max(s, .13 * clamp(1 - abs(t - a + .04) / .09), .13 * clamp(1 - abs(t - a - d - .04) / .09))
    return z, s
def frame(t):
    br = sin(t * 2.6); end = sm(T.END - .05, T.END + .2, t); near = sm(5.8, 6.15, t) * (1 - sm(T.POP, T.POP + .12, t)); shock = sm(T.POP, T.POP + .08, t) * (1 - sm(7.62, 7.85, t)); awe = sm(7.65, 7.9, t) * (1 - sm(8.1, 8.25, t)); hap = sm(8.1, 8.25, t); jz, js = jump(t)
    up = hap * (1 - end); pour = sm(.05, .30, t) * (1 - sm(1.75, 2.0, t)); look = sm(2.05, 2.35, t) * (1 - sm(5.7, 6.0, t)); wv = .45 * sin(t * 15); take = .10 * math.exp(-5 * max(0, t - T.POP)) * sin(26 * max(0, t - T.POP)); face = sm(7.1, 7.2, t); wob = shock * .02 * sin(t * 70)
    A = lambda a: [lerp(a[0], 0, up), lerp(a[1], 2.55 + .15 * sin(t * 18), up), lerp(a[2], 0, up), lerp(a[3], 0, up)]
    mixl = lambda a, b, u: [lerp(p, q, u) for p, q in zip(a, b)]
    # Nour
    sob = sm(5.65, 5.8, t) * (1 - sm(5.9, 6.0, t)); sigh = sm(1.3, 1.6, t) * (1 - sm(1.8, 2.05, t)); shake = .26 * sin((t - 4.95) * 12) * sm(4.9, 5.05, t) * (1 - sm(5.6, 5.75, t)); hi = sm(2.4, 2.6, t) * (1 - sm(3.1, 3.35, t)); held = t < T.CUTS[3][0]; droop = sm(4.95, 5.4, t) * (1 - sm(5.85, 6.05, t))
    yaw = lerp(lerp(.80, .66, look), .34, max(face, hap)); yaw = lerp(yaw, .12, end); talk = T.mouth("nour", t)
    R = [lerp(.55, 1.30, pour), .10, lerp(.35, .60, pour), 0] if held else [.12 + .04 * br, .14, .25, .1]; L = [.15, .14 + 2.35 * hi, .2 * (1 - hi), -.35 * hi + wv * hi]; L = mixl(L, (.75, .25, .9, .2 + .15 * sin(t * 13)), sm(4.95, 5.1, t) * (1 - sm(5.6, 5.75, t)))
    L, R = mixl(L, (.5, .9, .8, 0), shock), mixl(R, (.5, .9, .8, 0), shock); L, R = mixl(L, (1.1, -.05, 1.75, .35), awe), mixl(R, (1.1, -.05, 1.75, .35), awe); L, R = A(L), A(R); L = mixl(L, (0, 2.3, 0, -.25 + wv), end); R = mixl(R, (.1, .16, .2, .1), end)
    nour.pose(-.88 - .10 * shock + .05 * near, -.02, jz, yaw, bob=.008 * br - .02 * sigh + .012 * sob * sin(t * 38), lean=.08 * pour + .05 * sigh + .30 * near + .06 * droop - .12 * shock, squash=js,
              head=(.10 * pour + .10 * sigh + .20 * near + .12 * droop - .05 * look - .06 * shock - .08 * hap, .05 * sin(t * 1.7) + .14 * end * sm(10.6, 10.8, t) + wob - .08 * droop, .10 * look + shake - .22 * sm(.7, .8, t) * (1 - sm(1.75, 1.85, t)) - .20 * sm(4.7, 4.8, t) * (1 - sm(5.8, 5.95, t))),
              L=L, R=R, e=acting("nour", t), t=t, take=take)
    # Milo
    a, b = T.WALK; u = clamp((t - a) / (b - a)); eu = u * (1.35 - .35 * u); x = lerp(*T.WALK_X, eu); mv = sm(a - .1, a + .1, t) * (1 - sm(b - .2, b, t)); ph = (T.WALK_X[0] - x) / T.STEP * pi
    leg = lambda q: (.62 * sin(q) * mv, .07 * max(0, cos(q)) * mv); hi = sm(2.1, 2.3, t) * (1 - sm(3.1, 3.35, t)); talk = T.mouth("milo", t); point = sm(3.5, 3.7, t) * (1 - sm(4.65, 4.9, t))
    yaw = lerp(lerp(-1.25, -.66, sm(2.8, 3.3, t)), -.34, max(face, hap)); yaw = lerp(yaw, -.12, end)
    L = mixl([.55 * sin(ph) * mv + .10, .14, .30, .0], (1.15 + .08 * sin(t * 12), .05, .15, .1), point); R = mixl([-.55 * sin(ph) * mv + .10, .14, .30, 0], (0, 2.45, 0, -.25 + wv), hi)
    L, R = mixl(L, (.5, .9, .8, 0), shock), mixl(R, (.5, .9, .8, 0), shock); L, R = mixl(L, (1.1, -.05, 1.75, .35), awe), mixl(R, (1.1, -.05, 1.75, .35), awe); L, R = A(L), A(R); R = mixl(R, (0, 2.3, 0, -.25 - wv), end); L = mixl(L, (.1, .16, .2, .1), end)
    milo.pose(x + .10 * shock - .05 * near, -.02, jz, yaw, bob=.035 * abs(sin(ph)) * mv + .008 * sin(t * 2.6 + 1), lean=.07 * mv + .30 * near + .05 * point - .12 * shock, side=.05 * sin(ph) * mv, squash=js,
              head=(.10 * point + .20 * near - .05 * mv - .06 * shock - .08 * hap, .06 * sin(ph) * mv + .16 * point - .14 * end * sm(10.8, 11.0, t) + wob, -.05 * (1 - end) + .45 * hi + .22 * point), legs=(leg(ph), leg(ph + pi)), L=L, R=R, e=acting("milo", t), t=t, take=take)
    # pot, sprout, flower
    q = sm(6.2, T.POP, t) * (1 - sm(T.POP, T.POP + .25, t)); potE.rotation_euler = (0, .10 * q * sin(t * 55), .05 * q * sin(t * 41)); k = 1 + .10 * q; potE.scale = (k, k, 1 - .10 * q + .12 * math.exp(-max(0, t - T.POP) * 9) * (t > T.POP))
    g = pop((t - T.POP) * 1.25); gone = t > T.POP; sprout.scale = (0.001,) * 3 if gone else (1 + .2 * q,) * 3; sprout.rotation_euler = (0, .25 + .12 * sin(t * 2) , 0)
    for o in flower.children_recursive: o.hide_render = not gone
    flower.scale = (max(.01, g ** .8 if g > 0 else 0),) * 2 + (max(.01, g),); flower.rotation_euler = (0, .06 * sin(t * 5) * gone, 0); bloom.rotation_euler = (.10, .12 * sin(t * 4.4), 0); f = max(.01, pop((t - T.POP - .08) * 1.2)); bloom.scale = (f,) * 3
    # watering can
    bpy.context.view_layer.update()
    if held: can.location = nour.hand[1].matrix_world.translation + Vector((0, 0, -.02)); can.rotation_euler = (lerp(.0, .62, pour), 0, nour.root.rotation_euler.z)
    else: can.location = (-1.55, -.55, .32); can.rotation_euler = (0, 0, .7)
    bpy.context.view_layer.update(); tip = can.matrix_world @ TIP
    for i, o in enumerate(drops):
        life = .30; a = (t + i * life / 42) % life; born = t - a; o.hide_render = not (.25 < born < 1.78) or t > 2.2; r = random.Random(i)
        d = Vector((PX, PY, 0)) - Vector((tip.x, tip.y, 0)); o.location = (tip.x + d.x * a / life * .9 + r.uniform(-.03, .03) * (.3 + a * 3), tip.y + d.y * a / life * .9 + r.uniform(-.03, .03) * (.3 + a * 3), tip.z + .1 * a - 4.9 * a * a)
        if o.location.z < .43: o.hide_render = True
    # petal confetti
    a = t - T.POP
    for o, (vx, vy, vz, sp) in zip(conf, cr):
        o.hide_render = a < 0
        if a >= 0: dr = 1 - math.exp(-2.2 * a); z = .8 + 1.9 * vz * dr * 1.15 - .52 * max(0, a - .35) ** 1.15; o.location = (PX + 1.75 * vx * dr + .12 * sin(sp * t), PY + (.5 + .7 * abs(vy)) * dr, max(.05, z)); s_ = 1 if z > .05 else .0; o.rotation_euler = (sp * a * 1.2, sp * a * .8, sp * a)
    p, tg, lens = shot(t); im = math.exp(-max(0, t - T.POP) * 7) * (t > T.POP) * .03; tg = tg + Vector((im * sin(t * 90), 0, im * cos(t * 77))); cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens; cd.dof.focus_distance = (Vector((tg.x, -.36, 1.1)) - p).length; cd.dof.aperture_fstop = 1.1 if (tg - p).length > 4.5 else 2.4

r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = (1080, 1920) if TALL else (1920, 1080); r.resolution_percentage = round(SC * 100); r.use_persistent_data = True; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("THREADS", "4"))
c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 8; c.caustics_reflective = c.caustics_refractive = False
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35; r.image_settings.file_format = "PNG"
if __name__ == "__main__":
    if sys.argv[1] == "still":
        for t in map(float, sys.argv[3:]): a = time.time(); frame(t); r.filepath = f"{sys.argv[2]}_{t}.png"; bpy.ops.render.render(write_still=True); print("T", t, round(time.time() - a, 1), flush=True)
    else:
        out, st, step = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
        for i in range(st, int(T.DUR * T.FPS), step):
            fn = f"{out}/{i:05d}.png"
            if os.path.exists(fn): continue
            if i < int(os.environ.get("FROM", 0)): continue
            frame(i / T.FPS); r.filepath = fn + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(fn + ".tmp.png", fn); print("F", i, flush=True)
