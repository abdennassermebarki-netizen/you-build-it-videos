"""Small modelling + shading toolkit on top of bpy. x = forward, z = up, camera looks along +y (near side is -y)."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from scipy.interpolate import PchipInterpolator, CubicSpline
rng = np.random.default_rng(5)
TAU = 2 * math.pi

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils; addon_utils.enable("cycles", default_set=True)

def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    return ob
def empty(name, parent=None, loc=(0, 0, 0)):
    return_ = bpy.data.objects.new(name, None); return_.location = loc
    return link(return_, parent)
def mesh(name, V, F, mat=None, parent=None, uv=None, smooth=True, add=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in f) for f in F])
    if uv is not None:                       # uv is per vertex
        lay = me.uv_layers.new(name="UV"); li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li)
        lay.data.foreach_set("uv", np.asarray(uv, np.float32)[li].ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update()
    if mat: me.materials.append(mat)
    if not add: return me
    return link(bpy.data.objects.new(name, me), parent)

def grid_faces(nu, nv, wrap=True):
    F = []
    for i in range(nu - 1):
        for j in range(nv if wrap else nv - 1):
            k = (j + 1) % nv if wrap else j + 1
            F.append((i * (nv + (0)) + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    return F
def merge(parts):
    V, F, U, o = [], [], [], 0
    for v, f, u in parts:
        v = np.asarray(v, float); c = v.mean(0); q = np.array([(a[0], a[1], a[2]) for a in f] + [(a[0], a[2], a[3]) for a in f if len(a) > 3]); w = v[q] - c
        if np.einsum("ij,ij->i", w[:, 0], np.cross(w[:, 1], w[:, 2])).sum() < -1e-12: f = [a[::-1] for a in f]
        V.append(v); U.append(u); F += [tuple(i + o for i in q) for q in f]; o += len(v)
    return np.concatenate(V), F, np.concatenate(U)

def spow(a, p): return np.sign(a) * np.abs(a) ** p
class Loft:
    """rows: x, zc, hw, hh, exponent. theta 0 = top, pi/2 = near side, pi = belly."""
    def __init__(s, rows):
        r = np.array(sorted(rows), float); s.r = r
        s.f = [PchipInterpolator(r[:, 0], r[:, k]) for k in range(1, 5)]; s.x0, s.x1 = r[0, 0], r[-1, 0]
    def p(s, x, th, lift=0.):
        x = np.asarray(x, float); th = np.asarray(th, float); zc, hw, hh, e = [f(np.clip(x, s.x0, s.x1)) for f in s.f]
        sn, cs = np.sin(th), np.cos(th)
        y = -(hw + lift) * spow(sn, 2 / e); z = zc + (hh + lift) * spow(cs, 2 / e)
        return np.stack([x + 0 * th, y, z], -1)
    def mesh(s, name, mat, parent=None, nx=160, nv=72, lift=0., disp=None, uvs=(1, 1)):
        xs = np.linspace(s.x0, s.x1, nx); th = np.linspace(0, TAU, nv + 1)
        X, T = np.meshgrid(xs, th, indexing="ij"); L = lift + (disp(X, T) if disp else 0)
        P = s.p(X, T, L).reshape(-1, 3); uv = np.stack([X * uvs[0], T / TAU * uvs[1]], -1).reshape(-1, 2)
        F = grid_faces(nx, nv + 1, wrap=False); n = nv + 1
        a, b = len(P), len(P) + 1
        P = np.vstack([P, P[:nv].mean(0), P[-n:-1].mean(0)]); uv = np.vstack([uv, uv[0], uv[-1]])
        F += [(a, j + 1, j) for j in range(nv)] + [(b, (nx - 1) * n + j, (nx - 1) * n + j + 1) for j in range(nv)]
        F = [f[::-1] for f in F]
        return mesh(name, P, F, mat, parent, uv)

def spline(pts, n):
    pts = np.asarray(pts, float)
    if len(pts) == 2: return pts[0] + (pts[1] - pts[0]) * np.linspace(0, 1, n)[:, None]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1) + 1e-6)]
    return CubicSpline(d / d[-1], pts)(np.linspace(0, 1, n))
def tube(P, w, h=None, N=None, nv=20, cap=True):
    """sweep an ellipse (w sideways, h along N) along points P"""
    P = np.asarray(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    if N is None:
        ref = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([0, 1., 0]); N = np.tile(ref, (n, 1))
    N = N - (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    S = np.cross(T, N); w = np.broadcast_to(w, n); h = w if h is None else np.broadcast_to(h, n)
    a = np.linspace(0, TAU, nv + 1)
    V = P[:, None] + S[:, None] * (np.cos(a)[None, :, None] * w[:, None, None]) + N[:, None] * (np.sin(a)[None, :, None] * h[:, None, None])
    U = np.stack(np.broadcast_arrays(np.linspace(0, 1, n)[:, None], a[None] / TAU), -1)
    V = np.vstack([V.reshape(-1, 3), P[0], P[-1]]); F = grid_faces(n, nv + 1, wrap=False); a, b, m = n * (nv + 1), n * (nv + 1) + 1, nv + 1
    F += [(a, j + 1, j) for j in range(nv)] + [(b, (n - 1) * m + j, (n - 1) * m + j + 1) for j in range(nv)]
    return V, F, np.vstack([U.reshape(-1, 2), (0, .5), (1, .5)])
def belly(n, sharp=.75, tip=.12):
    u = np.linspace(0, 1, n); return np.maximum(np.sin(np.pi * u) ** sharp, tip * (1 - np.abs(2 * u - 1) ** 14))
def muscle(path, w, h=None, N=None, n=40, nv=28, sharp=.75):
    P = spline(path, n); b = belly(n, sharp); h = w * .6 if h is None else h
    return tube(P, w * b, h * b, N, nv)
def on(loft, pts, w, h=None, n=44, lift=0., sharp=.75):
    """muscle lying on a loft; pts are (x, theta)"""
    q = spline(pts, n); P = loft.p(q[:, 0], q[:, 1], lift); C = loft.p(q[:, 0], q[:, 1], lift + .05)
    return tube(P, w * belly(n, sharp), (w * .5 if h is None else h) * belly(n, sharp), C - P, 28)
def ellip(c, r, nu=24, nv=32, R=None):
    a = np.linspace(0, np.pi, nu); b = np.linspace(0, TAU, nv + 1); A, B = np.meshgrid(a, b, indexing="ij")
    V = np.stack([np.sin(A) * np.cos(B) * r[0], np.sin(A) * np.sin(B) * r[1], np.cos(A) * r[2]], -1).reshape(-1, 3)
    if R is not None: V = V @ np.asarray(R).T
    return V + np.asarray(c), grid_faces(nu, nv + 1, wrap=False), np.stack([B / TAU, A / np.pi], -1).reshape(-1, 2)
def rot(ax, a):
    return np.array(Matrix.Rotation(a, 3, ax))
def obj(name, parts, mat, parent=None):
    V, F, U = merge(parts); return mesh(name, V, F, mat, parent, U)
def remesh(ob, voxel, smooth=6):
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m.use_smooth_shade = True
    s = ob.modifiers.new("s", "SMOOTH"); s.iterations = smooth; s.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear()
    mats = list(ob.data.materials); ob.data = me; me.materials.clear(); [me.materials.append(x) for x in mats]
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return ob

# ---------------- shader DSL ----------------
G = {}                                    # shared empties / value nodes
class Sh:
    def __init__(s, name, group=False):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
    def n(s, ty, **kw):
        nd = s.t.nodes.new(ty); [setattr(nd, k, v) for k, v in kw.items()]; return nd
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif v is not None:
            if hasattr(sock.default_value, "__len__") and not hasattr(v, "__len__"): v = (v,) * 3
            if sock.type == "RGBA" and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def ma(s, op, a, b=0., c=None, clamp=False):
        nd = s.n("ShaderNodeMath", operation=op, use_clamp=clamp); s.put(nd.inputs[0], a); s.put(nd.inputs[1], b)
        if c is not None: s.put(nd.inputs[2], c)
        return nd.outputs[0]
    def add(s, a, b): return s.ma("ADD", a, b)
    def sub(s, a, b): return s.ma("SUBTRACT", a, b)
    def mul(s, a, b): return s.ma("MULTIPLY", a, b)
    def sin(s, a): return s.ma("SINE", a)
    def ss(s, a, b, x):
        nd = s.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); s.put(nd.inputs[0], x); s.put(nd.inputs[1], a); s.put(nd.inputs[2], b); return nd.outputs[0]
    def mix(s, f, a, b):
        nd = s.n("ShaderNodeMix", data_type="RGBA"); s.put(nd.inputs[0], f); s.put(nd.inputs[6], a); s.put(nd.inputs[7], b); return nd.outputs[2]
    def co(s, ob=None, which=None):
        nd = s.n("ShaderNodeTexCoord")
        if ob: nd.object = ob; return nd.outputs["Object"]
        return nd.outputs[which or "Object"]
    def xyz(s, v): nd = s.n("ShaderNodeSeparateXYZ"); s.put(nd.inputs[0], v); return nd.outputs
    def vec(s, a, b, c): nd = s.n("ShaderNodeCombineXYZ"); [s.put(nd.inputs[i], q) for i, q in enumerate((a, b, c))]; return nd.outputs[0]
    def noise(s, v, scale, detail=3., rough=.5):
        nd = s.n("ShaderNodeTexNoise"); s.put(nd.inputs["Vector"], v); s.put(nd.inputs["Scale"], scale); s.put(nd.inputs["Detail"], detail); s.put(nd.inputs["Roughness"], rough); return nd.outputs[0]
    def voro(s, v, scale, feature="F1", rnd=1.):
        nd = s.n("ShaderNodeTexVoronoi", feature=feature); s.put(nd.inputs["Vector"], v); s.put(nd.inputs["Scale"], scale); s.put(nd.inputs["Randomness"], rnd); return nd.outputs
    def scale(s, v, k): nd = s.n("ShaderNodeVectorMath", operation="MULTIPLY"); s.put(nd.inputs[0], v); nd.inputs[1].default_value = k; return nd.outputs[0]
    def bump(s, h, dist=.01, strength=1.):
        nd = s.n("ShaderNodeBump"); nd.inputs["Strength"].default_value = strength; nd.inputs["Distance"].default_value = dist; s.put(nd.inputs["Height"], h); return nd.outputs[0]
    def bsdf(s, col, rough=.5, coat=0., nrm=None, sss=0., emit=None, spec=.5, trans=0.):
        nd = s.n("ShaderNodeBsdfPrincipled"); I = nd.inputs
        s.put(I["Base Color"], col); s.put(I["Roughness"], rough); I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .15
        I["Specular IOR Level"].default_value = spec; I["Transmission Weight"].default_value = trans
        if nrm is not None: s.put(I["Normal"], nrm)
        if emit is not None: s.put(I["Emission Color"], emit[0]); s.put(I["Emission Strength"], emit[1])
        return nd.outputs[0]
    def emis(s, col, k=1.): nd = s.n("ShaderNodeEmission"); s.put(nd.inputs[0], col); s.put(nd.inputs[1], k); return nd.outputs[0]
    def mixs(s, f, a, b): nd = s.n("ShaderNodeMixShader"); s.put(nd.inputs[0], f); s.put(nd.inputs[1], a); s.put(nd.inputs[2], b); return nd.outputs[0]
    def transp(s, c=(1, 1, 1)): nd = s.n("ShaderNodeBsdfTransparent"); s.put(nd.inputs[0], c); return nd.outputs[0]
    def pos(s): return s.n("ShaderNodeNewGeometry").outputs["Position"]
    def out(s, sh, cut=None, fog=True):
        """fog: haze with distance in air, teal water behind the glass front (y = -FRONT) below z = 0"""
        if fog:
            p = s.xyz(s.pos()); cam = s.n("ShaderNodeCameraData").outputs["View Distance"]
            under = s.ma("LESS_THAN", p[2], 0.)
            depth = s.ma("MAXIMUM", s.add(p[1], G["FRONT"]), 0.)
            fw = s.sub(1, s.ma("EXPONENT", s.mul(depth, -.2))); fw = s.mul(s.add(s.mul(fw, .88), .06), under)
            zt = s.ss(-2.2, 0., p[2]); ray = s.ss(.42, .72, s.noise(s.vec(s.add(s.mul(p[0], 1.6), s.mul(p[2], .55)), s.mul(p[1], .12), G['RAYT']), 1.3, 1.)); wc = s.mix(zt, (.008, .085, .10), (.05, .34, .35)); wc = s.mix(s.mul(s.mul(ray, zt), .5), wc, (.30, .72, .66))
            fa = s.mul(s.sub(1, s.ma("EXPONENT", s.mul(s.ma("MAXIMUM", s.sub(cam, 18.), 0.), -.0032))), s.sub(1, under))
            f = s.add(fw, s.mul(fa, .85)); lp = s.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
            sh = s.mixs(s.mul(f, lp), sh, s.emis(s.mix(under, (.44, .63, .84), wc), 1.))
        if cut is not None: sh = s.mixs(cut, sh, s.transp())
        o = s.n("ShaderNodeOutputMaterial"); s.t.links.new(sh, o.inputs[0]); return s.m
