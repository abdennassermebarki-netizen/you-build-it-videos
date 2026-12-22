// Camel rig (anatomy + skin in one rig, so the skin can sweep over it) and the desert.
import { THREE, hash, procedural, strand, NOISE } from "./common.js";

const TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

export const NECK_BASE = [1.0, 1.55, 0];
export const NECK_PTS = [[-.1, .05], [.3, -.02], [.56, .2], [.7, .55], [.74, .9]];
export const POLL = [.76, .96];
export const SHOULDER = { FL: [.72, 1.38, .26], FR: [.72, 1.38, -.26], RL: [-.82, 1.38, .25], RR: [-.82, 1.38, -.25] };
export const UPPER = .7, LOWER = .6, FOOT = .08;
export const LEGLEN = UPPER + LOWER + FOOT - .04;

export async function loadGeos(base) {
  const man = await (await fetch(base + "models.json")).json();
  const geos = {};
  await Promise.all(Object.entries(man.meshes).map(async ([name, info]) => {
    const buf = await (await fetch(base + name + ".bin")).arrayBuffer();
    const nv = info.verts * 3, nt = info.tris * 3;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(buf, 0, nv), 3));
    g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(buf, nv * 4, nv), 3));
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, nv * 8, nt), 1));
    g.computeBoundingSphere();
    geos[name] = g;
  }));
  return geos;
}

// ---------------- Materials ----------------
export function camelMaterials(base) {
  const skin = procedural(new THREE.MeshStandardMaterial({ color: 0xc49a66, roughness: .95 }), {
    color: `float n1 = snoise(vObj*2.5), n2 = snoise(vObj*vec3(40.,90.,40.));
      diffuseColor.rgb *= .88 + .1*n1 + .06*n2;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.55,.4,.26), smoothstep(.9, .2, vWorld.y)*.35);`,
    height: `snoise(vObj*vec3(60.,140.,60.))*.6 + snoise(vObj*7.)*.5`, strength: .0018
  });
  const leather = procedural(new THREE.MeshStandardMaterial({ color: 0x5b4636, roughness: .8 }), {
    color: `diffuseColor.rgb *= .8 + .25*(1. - abs(snoise(vObj*28.)));`,
    height: `1. - abs(snoise(vObj*28.))`, strength: .004
  });
  const nail = new THREE.MeshStandardMaterial({ color: 0x3a2e26, roughness: .4 });
  const lash = new THREE.MeshStandardMaterial({ color: 0x241a14, roughness: .7 });
  const lid = procedural(new THREE.MeshPhysicalMaterial({ color: 0xa6464c, roughness: .45, clearcoat: .4 }), {
    color: `diffuseColor.rgb *= .85 + .2*snoise(vObj*60.);`, height: `snoise(vObj*60.)`, strength: .001
  });
  const water = new THREE.MeshPhysicalMaterial({ color: 0x2d8fb0, roughness: .06, metalness: .1, clearcoat: 1, transparent: true, opacity: .9 });
  const humpFat = procedural(new THREE.MeshPhysicalMaterial({ color: 0xf1d79a, roughness: .45, clearcoat: .35, clearcoatRoughness: .4 }), {
    color: `float lob = 1. - abs(snoise(vObj*11.)); float lob2 = 1. - abs(snoise(vObj*26. + 3.));
      diffuseColor.rgb = mix(vec3(.82,.56,.2), vec3(.98,.82,.42), .25 + .5*lob*lob + .25*lob2);
      float vein = smoothstep(.04,.0,abs(snoise(vObj*vec3(4.,6.,4.)+7.)));
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.75,.2,.2), vein*.6);`,
    height: `(1. - abs(snoise(vObj*11.))) + .4*(1. - abs(snoise(vObj*26. + 3.)))`, strength: .006
  });
  return { ...base, skin, leather, nail, lash, lid, water, humpFat };
}

// ---------------- Rig ----------------
function mesh(g, m, cast = true) { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; }
function tube(pts, r, mat, seg = 20) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  return mesh(new THREE.TubeGeometry(c, seg, r, 8), mat);
}
// leg strands in the upper and lower leg frames: [points, radius]
const LEG = {
  FU: [[[[-.08,.05,0],[-.11,-.25,0],[-.05,-.62,0]], .1], [[[.07,.02,.02],[.09,-.25,.03],[.04,-.6,.02]], .08],
       [[[0,0,.08],[.01,-.3,.09],[0,-.62,.05]], .07], [[[0,-.05,-.08],[.02,-.3,-.09],[.0,-.6,-.05]], .065]],
  RU: [[[[-.13,.1,0],[-.16,-.22,.02],[-.06,-.64,0]], .14], [[[.1,.05,.03],[.12,-.25,.04],[.05,-.62,.02]], .11],
       [[[-.02,.05,.1],[-.01,-.28,.12],[0,-.6,.06]], .1], [[[-.04,0,-.09],[-.02,-.3,-.1],[0,-.6,-.05]], .08]],
  L:  [[[[-.035,-.04,0],[-.04,-.3,0],[-.02,-.56,0]], .04], [[[.035,-.04,.0],[.04,-.3,0],[.02,-.56,0]], .035]]
};
function bodyStrands(s) {
  const z = v => v * s;
  return [
    // shoulder fan over the scapula
    [[[.55,1.78,z(.22)],[.66,1.5,z(.36)],[.74,1.22,z(.3)]], .1], [[[.75,1.8,z(.2)],[.8,1.52,z(.34)],[.78,1.2,z(.29)]], .1],
    [[[.92,1.66,z(.18)],[.92,1.42,z(.3)],[.84,1.2,z(.27)]], .09],
    // long back muscles along the spine
    [[[.95,1.66,z(.1)],[.3,1.76,z(.12)],[-.4,1.74,z(.13)],[-1.0,1.64,z(.1)]], .08, .3],
    [[[.85,1.56,z(.2)],[.2,1.64,z(.22)],[-.5,1.62,z(.22)],[-.95,1.54,z(.18)]], .07, .3],
    // rump: gluteals and hamstrings
    [[[-.55,1.72,z(.2)],[-.72,1.5,z(.3)],[-.8,1.2,z(.27)]], .13], [[[-.85,1.7,z(.18)],[-.98,1.45,z(.26)],[-.9,1.15,z(.25)]], .12],
    [[[-1.05,1.6,z(.12)],[-1.1,1.35,z(.18)],[-.95,1.05,z(.2)]], .1],
    // flank and belly
    [[[.55,1.3,z(.3)],[-.05,1.22,z(.34)],[-.6,1.32,z(.3)]], .07, .4], [[[.6,1.12,z(.16)],[0,1.08,z(.2)],[-.55,1.18,z(.18)]], .07, .4],
    // chest
    [[[1.0,1.5,z(.12)],[.95,1.25,z(.18)],[.78,1.1,z(.16)]], .09]
  ];
}
// gait: camels pace, moving both legs on one side together
const GAIT = { FL: 0, RL: .02, FR: .5, RR: .52 };
const SWING = .38, AMP = .3;
export function legPose(phase, key) {
  if (phase === null || phase === undefined) return { a: 0, bend: 0, down: true };
  const f = ((phase + GAIT[key]) % 1 + 1) % 1;
  if (f < SWING) { const u = f / SWING, e = u * u * (3 - 2 * u); return { a: lerp(-AMP, AMP, e), bend: Math.sin(Math.PI * u) * .4, down: false }; }
  const u = (f - SWING) / (1 - SWING);
  return { a: lerp(AMP, -AMP, u), bend: 0, down: true };
}
export const walkSpeed = (T, k = 1) => 2 * (UPPER + LOWER) * k * Math.sin(AMP) / ((1 - SWING) * T);

export function buildCamel(G, mats) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const ana = [], skin = [];           // meshes of each look, for visibility and clipping
  const A = (o) => { ana.push(o); return o; }, S = (o) => { skin.push(o); return o; };
  // spine
  const spine = new THREE.CatmullRomCurve3([[1.02, 1.64, 0], [.6, 1.76, 0], [0, 1.73, 0], [-.6, 1.71, 0], [-1.0, 1.62, 0], [-1.12, 1.42, 0], [-1.16, 1.0, 0]].map(p => new THREE.Vector3(...p)));
  const NV = 34, verts = new THREE.InstancedMesh(G.vertebra, mats.bone, NV); verts.castShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < NV; i++) {
    const u = i / (NV - 1), p = spine.getPointAt(u), tg = spine.getTangentAt(u);
    const tail = u > .78, tall = tail ? .3 : .9 + 1.4 * Math.exp(-Math.pow((u - .15) / .1, 2));
    const s = (tail ? lerp(.55, .25, (u - .78) / .22) : .62);
    q.setFromUnitVectors(up, new THREE.Vector3(-tg.y, tg.x, 0).normalize()); sc.set(s, s * tall, s);
    m4.compose(p, q, sc); verts.setMatrixAt(i, m4);
  }
  body.add(A(verts));
  // ribs
  for (let i = 0; i < 12; i++) {
    const x = .72 - i * .095, f = i / 11;
    const endY = lerp(1.14, 1.34, Math.pow(f, 1.3)), endZ = lerp(.08, .3, f);
    for (const s of [1, -1]) body.add(A(tube([[x, 1.7, .05 * s], [x - .03, 1.64, .26 * s], [x - .08, 1.46, .36 * s], [x - .1, 1.26, .3 * s], [x - .08, endY, endZ * s]], .022, mats.bone, 22)));
  }
  body.add(A(tube([[.86, 1.16, 0], [.5, 1.1, 0], [.15, 1.12, 0]], .045, mats.bone)));
  // pelvis and shoulder blades
  for (const s of [1, -1]) {
    const il = A(mesh(new THREE.SphereGeometry(1, 28, 18), mats.bone)); il.scale.set(.2, .1, .06); il.position.set(-.75, 1.62, .17 * s); il.rotation.z = -.45; body.add(il);
    const is = A(mesh(new THREE.SphereGeometry(1, 20, 14), mats.bone)); is.scale.set(.16, .06, .05); is.position.set(-.98, 1.45, .14 * s); is.rotation.z = .7; body.add(is);
    const sp = A(mesh(new THREE.SphereGeometry(1, 28, 18), mats.bone)); sp.scale.set(.16, .26, .025); sp.position.set(.74, 1.55, .3 * s); sp.rotation.z = .3; body.add(sp);
  }
  // organs behind the ribs
  const cav = A(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), mats.cavity)); cav.position.set(.12, 1.43, 0); cav.scale.set(.75, .26, .27); body.add(cav);
  for (const s of [1, -1]) for (const [pts, r, lo] of bodyStrands(s)) body.add(A(strand(mats.strand, pts, r * .62, { min: lo })));
  // hump fat (grows) on the spine
  const hump = A(mesh(G.humpFat, mats.humpFat)); hump.position.set(-.04, 1.66, 0); body.add(hump);
  // tail
  const tailA = A(tube([[-1.16, 1.0, 0], [-1.18, .78, .01], [-1.15, .6, .02]], .022, mats.bone)); body.add(tailA);
  body.add(S(mesh(G.skinTorso, mats.skin)));
  const tailS = S(tube([[-1.12, 1.45, 0], [-1.2, 1.1, .01], [-1.2, .75, .02]], .035, mats.skin)); body.add(tailS);

  // neck and head
  const neck = new THREE.Group(); neck.position.set(...NECK_BASE); body.add(neck);
  const nc = new THREE.CatmullRomCurve3(NECK_PTS.map(p => new THREE.Vector3(p[0], p[1], 0)));
  for (let i = 0; i < 7; i++) {
    const u = .04 + i * .14, p = nc.getPointAt(u), tg = nc.getTangentAt(u);
    const v = A(mesh(G.longBone, mats.bone));
    v.position.copy(p).addScaledVector(tg, -.06); v.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), tg); v.scale.set(.8, .17, .8);
    neck.add(v);
  }
  const off = (u, n, zz) => { const p = nc.getPointAt(u), tg = nc.getTangentAt(u); return [p.x - tg.y * n, p.y + tg.x * n, zz]; };
  for (const s of [1, -1]) for (const [n, zz, r] of [[.075, .03, .042], [.03, .07, .045], [-.03, .075, .045], [-.08, .035, .04]]) {
    neck.add(A(strand(mats.strand, [0, .2, .4, .6, .8, .97].map(u => off(u, n, zz * s)), r, { min: .5 })));
  }
  neck.add(S(mesh(G.skinNeck, mats.skin)));
  const head = new THREE.Group(); head.position.set(...POLL, 0); neck.add(head);
  head.rotation.z = -.15;
  head.add(A(mesh(G.camelSkull, mats.bone)));
  for (const s of [1, -1]) {
    head.add(A(strand(mats.strand, [[-.08, .08, .05 * s], [.02, .1, .075 * s], [.1, .06, .085 * s]], .04, { min: .4 })));     // temporal
    head.add(A(strand(mats.strand, [[.08, -.03, .1 * s], [.17, -.11, .1 * s], [.27, -.17, .075 * s]], .045)));               // masseter
    head.add(A(strand(mats.strand, [[.1, -.09, .085 * s], [.2, -.16, .08 * s], [.3, -.2, .055 * s]], .035)));                // lower masseter
    head.add(A(strand(mats.strand, [[.2, .02, .055 * s], [.32, -.03, .05 * s], [.44, -.07, .035 * s]], .028)));             // nose lifter
    head.add(A(strand(mats.strand, [[.3, -.11, .06 * s], [.4, -.14, .055 * s], [.48, -.15, .035 * s]], .03)));             // lips
    head.add(A(strand(mats.strand, [[.0, -.15, .04 * s], [.16, -.2, .045 * s], [.34, -.21, .03 * s]], .028)));             // jaw
    const ear = A(mesh(new THREE.SphereGeometry(1, 16, 12), mats.ear)); ear.scale.set(.022, .042, .01); ear.position.set(-.07, .1, .07 * s); ear.rotation.set(-.35 * s, 0, .3); head.add(ear);
    const earS = S(mesh(new THREE.SphereGeometry(1, 16, 12), mats.skin)); earS.scale.set(.026, .046, .014); earS.position.set(-.07, .1, .075 * s); earS.rotation.set(-.35 * s, 0, .3); head.add(earS);
  }
  head.add(S(mesh(G.skinHead, mats.skin)));
  // soft nose: a muscle pad over the snout tip, with two slit nostrils that can close
  const nosePad = A(mesh(new THREE.SphereGeometry(1, 28, 18), mats.muscle([1, 0, 0]))); nosePad.scale.set(.07, .032, .042); nosePad.position.set(.455, -.085, 0); nosePad.rotation.z = -.2; head.add(nosePad);
  // eyes, lashes, nostrils (shared by both looks)
  const eyes = [], lashes = [], nostrils = [];
  for (const s of [1, -1]) {
    const eg = new THREE.Group(); eg.position.set(.15, .005, .1 * s); head.add(eg);
    const ey = mesh(new THREE.SphereGeometry(.026, 24, 16), mats.eye); eg.add(ey); eyes.push(ey);
    const brow = mesh(new THREE.SphereGeometry(1, 20, 12), mats.lid); brow.scale.set(.038, .012, .02); brow.position.set(.0, .026, .008 * s); eg.add(brow);
    const lg = new THREE.Group(); eg.add(lg); lashes.push(lg);
    const n = new THREE.Vector3(.2, .15, s).normalize(), fw = new THREE.Vector3(1, 0, 0), upv = new THREE.Vector3(0, 1, 0);
    for (let row = 0; row < 2; row++) for (let k = 0; k < 11; k++) {
      const a = lerp(.25, Math.PI - .25, k / 10), r = .028 + row * .004;
      const base = fw.clone().multiplyScalar(Math.cos(a) * r).addScaledVector(upv, Math.sin(a) * r * .8).addScaledVector(n, .008 + row * .004);
      const radial = fw.clone().multiplyScalar(Math.cos(a)).addScaledVector(upv, Math.sin(a)).normalize();
      const len = (.035 + .015 * Math.sin(a)) * (row ? .8 : 1);
      const mid = base.clone().addScaledVector(radial, len * .45).addScaledVector(n, len * .35);
      const tip = base.clone().addScaledVector(radial, len * .7).addScaledVector(n, len * .35).addScaledVector(upv, len * .45);
      const cv = new THREE.QuadraticBezierCurve3(base, mid, tip);
      const l = mesh(new THREE.TubeGeometry(cv, 6, .0016, 4), mats.lash, false); lg.add(l);
    }
    const no = mesh(new THREE.SphereGeometry(1, 16, 10), mats.eye, false); no.scale.set(.026, .008, .006);
    no.position.set(.49, -.07, .036 * s); no.rotation.set(0, .55 * s, -.35); head.add(no); nostrils.push(no);
  }
  // legs
  const legs = {};
  for (const key of ["FL", "FR", "RL", "RR"]) {
    const front = key[0] === "F", sh = SHOULDER[key], zs = Math.sign(sh[2]);
    const upper = new THREE.Group(); upper.position.set(...sh); body.add(upper);
    const lower = new THREE.Group(); lower.position.set(0, -UPPER, 0); upper.add(lower);
    const foot = new THREE.Group(); foot.position.set(0, -LOWER, 0); lower.add(foot);
    const b1 = A(mesh(G.longBone, mats.bone)); b1.scale.set(.75, UPPER, .75); upper.add(b1);
    for (const [pts, r] of LEG[front ? "FU" : "RU"]) upper.add(A(strand(mats.strand, pts.map(p => [p[0] * .8, p[1], p[2] * zs * .8]), r * .62)));
    const b2 = A(mesh(G.longBone, mats.bone)); b2.scale.set(.5, LOWER, .5); lower.add(b2);
    const kn = A(mesh(new THREE.SphereGeometry(.055, 16, 12), mats.bone)); lower.add(kn);
    for (const [pts, r] of LEG.L) lower.add(A(strand(mats.strand, pts, r, { min: .5 })));
    upper.add(S(mesh(front ? G.skinUpperF : G.skinUpperR, mats.skin)));
    lower.add(S(mesh(G.skinLower, mats.skin)));
    const pad = mesh(G.footPad, mats.leather); foot.add(pad);
    for (const s of [1, -1]) { const n = mesh(G.toeNail, mats.nail); n.position.set(.2, -.035, .055 * s); foot.add(n); }
    legs[key] = { upper, lower, foot, pad };
  }

  // the sweep plane: skin shows where x > sweep, anatomy where x < sweep
  const pSkin = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0), pAna = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);
  const anaMats = new Set(ana.map(o => o.material)), skinMats = new Set(skin.map(o => o.material));
  for (const m of anaMats) m.clippingPlanes = [pAna];
  for (const m of skinMats) m.clippingPlanes = [pSkin];

  const st = { legs: 1, feet: 1, sink: 0, hump: 1, thin: 0, neckDown: 0, lashes: 1, nostril: 0, blink: 0, skin: 0, chew: 0, squint: 0 };
  function pose(t, phase = null, o = {}) {
    Object.assign(st, o);
    const k = st.legs;
    body.position.y = -(1 - k) * (UPPER + LOWER) - st.sink;
    for (const key in legs) {
      const L = legs[key], p = legPose(phase, key);
      L.upper.scale.y = k; L.foot.scale.y = 1 / k;
      L.upper.rotation.z = p.a + p.bend * .6;
      L.lower.rotation.z = key[0] === "F" ? -1.6 * p.bend : 1.2 * p.bend;
      L.foot.rotation.z = -(L.upper.rotation.z + L.lower.rotation.z) * (p.down ? 1 : .4);
      L.foot.scale.x = L.foot.scale.z = st.feet;
    }
    body.position.y += phase === null ? 0 : .03 * Math.sin(phase * TAU * 2);
    body.rotation.x = phase === null ? 0 : .03 * Math.sin(phase * TAU);   // the pace rolls side to side
    hump.scale.set(lerp(.4, 1, st.hump), Math.max(.001, st.hump * (1 - .35 * st.thin)), lerp(.4, 1, st.hump));
    body.scale.z = 1 - .12 * st.thin;
    neck.rotation.z = -1.75 * st.neckDown + .03 * Math.sin(t * .9);
    head.rotation.z = -.15 + .5 * st.neckDown + .04 * Math.sin(t * 1.3);
    // to drink it splays its front legs and drops its chest a little
    body.position.y -= .1 * st.neckDown;
    for (const key of ["FL", "FR"]) legs[key].upper.rotation.x = -Math.sign(SHOULDER[key][2]) * .1 * st.neckDown;
    for (const l of lashes) l.scale.setScalar(Math.max(.001, st.lashes));
    const close = Math.max(st.blink, st.squint);
    for (const e of eyes) e.scale.y = lerp(1, .12, close);
    for (const n of nostrils) n.scale.y = lerp(.008, .0008, st.nostril);
    const sx = root.position.x + st.skin; pSkin.constant = -sx; pAna.constant = sx;
    root.updateMatrixWorld(true);
    return phase;
  }
  // world x of the sweep given the root's position
  return { root, body, neck, head, legs, hump, pose, st, ana, skin, setSweep: (x) => { st.skin = x; pSkin.constant = -x; pAna.constant = x; } };
}

// ---------------- Desert ----------------
export function duneHeight(x, z) {
  const far = clamp((Math.abs(z + 2) - 9) / 30) * clamp(1);
  const d = 3.2 * Math.sin(x * .045 + z * .03) * Math.sin(z * .06 + 1.3) + 2.2 * Math.sin(x * .09 - z * .05 + 2) + 1.2 * Math.sin(x * .2 + z * .13);
  return Math.max(-.5, d + 3) * far;
}
export function buildDesert(mats, opts = {}) {
  const world = new THREE.Group();
  const sandMat = procedural(new THREE.MeshStandardMaterial({ color: 0xe0ac6a, roughness: 1 }), {
    uniforms: { uHeat: { value: 0 } },
    color: `float n = snoise(vec3(vWorld.xz*.08, 0.)); float m = snoise(vec3(vWorld.xz*.9, 4.));
      vec3 c = mix(vec3(.70,.45,.24), vec3(.88,.63,.38), .5 + .35*n + .12*m);
      float rip = sin(vWorld.x*7. + vWorld.z*3. + 2.*snoise(vec3(vWorld.xz*.5, 2.)));
      c *= .95 + .05*rip;
      float hot = uHeat * smoothstep(9., 0., length(vWorld.xz - vec2(0., 0.)));
      c = mix(c, vec3(1., .45, .2), hot * (.35 + .15*sin(vWorld.x*3.+vWorld.z*2.)));
      diffuseColor.rgb = c;`,
    height: `sin(vWorld.x*7. + vWorld.z*3. + 2.*snoise(vec3(vWorld.xz*.5, 2.)))*.5 + .25*snoise(vec3(vWorld.xz*14., 1.))`, strength: .006
  });
  const seg = 260, size = 420;
  const gg = new THREE.PlaneGeometry(size, size, seg, seg); gg.rotateX(-Math.PI / 2);
  const pp = gg.attributes.position;
  for (let i = 0; i < pp.count; i++) pp.setY(i, duneHeight(pp.getX(i) + 20, pp.getZ(i)));
  gg.computeVertexNormals();
  const ground = new THREE.Mesh(gg, sandMat); ground.position.x = 20; ground.receiveShadow = true; world.add(ground);
  // layered mountains far away
  const mtn = (z, h, col, seed) => {
    const N = 160, geo = new THREE.BufferGeometry(), v = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const x = -450 + i * 900 / N;
      const y = h * (.45 + .3 * Math.sin(x * .011 + seed) + .18 * Math.sin(x * .031 + seed * 2) + .07 * Math.sin(x * .09 + seed * 3) + .06 * (hash(i + seed) - .5));
      v.push(x, -5, z, x, Math.max(2, y), z);
      if (i) { const a = (i - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    }
    geo.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); geo.setIndex(idx); geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col, fog: false })); world.add(m); return m;
  };
  mtn(-420, 70, 0xc9b9b8, 1.3); mtn(-330, 52, 0xb59a8e, 4.1); mtn(-250, 30, 0xb08566, 7.7);
  // date palms
  const barkMat = procedural(new THREE.MeshStandardMaterial({ color: 0x7a5a3c, roughness: 1 }), {
    color: `diffuseColor.rgb *= .75 + .3*smoothstep(-.2,.6,sin(vObj.y*40.));`, height: `sin(vObj.y*40.)`, strength: .004
  });
  const frondMat = procedural(new THREE.MeshStandardMaterial({ color: 0x4f7a2c, roughness: .8, side: THREE.DoubleSide }), {
    color: `diffuseColor.rgb *= .75 + .4*abs(sin(vObj.x*90.+vObj.z*90.));`, height: `0.`, strength: 0
  });
  const palms = [];
  function palm(x, z, s, seed) {
    const g = new THREE.Group(); g.position.set(x, duneHeight(x, z) - .1, z); g.scale.setScalar(s);
    const lean = (hash(seed) - .5) * .5, H = 6 + 2 * hash(seed + 1);
    const top = new THREE.Vector3(lean * 2.4, H, (hash(seed + 2) - .5) * 1.2);
    const c = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0, 0), new THREE.Vector3(lean * .6, H * .5, 0), top]);
    const tr = new THREE.Mesh(new THREE.TubeGeometry(c, 24, .2, 10), barkMat); tr.castShadow = true; g.add(tr);
    for (let i = 0; i < 13; i++) {
      const a = i / 13 * TAU + hash(seed + i), droop = .25 + .45 * hash(seed * 3 + i), L = 2.6 + hash(i + seed) * .9;
      const fg = new THREE.BufferGeometry(), v = [], id = [];
      const n = 14;
      for (let k = 0; k <= n; k++) {
        const u = k / n, w = .42 * Math.sin(Math.PI * Math.min(1, u * 1.15)) + .02;
        const px = u * L, py = .9 * u - droop * 3 * u * u;
        v.push(px, py, -w, px, py + .05, 0, px, py, w);
        if (k) { const b = (k - 1) * 3; id.push(b, b + 3, b + 1, b + 1, b + 3, b + 4, b + 1, b + 4, b + 2, b + 2, b + 4, b + 5); }
      }
      fg.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); fg.setIndex(id); fg.computeVertexNormals();
      const f = new THREE.Mesh(fg, frondMat); f.castShadow = true; f.position.copy(top); f.rotation.y = a; g.add(f);
    }
    world.add(g); palms.push(g); return g;
  }
  for (const [x, z, s] of (opts.palms ?? [])) palm(x, z, s, x * .31 + z);
  // scattered dry shrubs and stones for scale
  const shrubMat = procedural(new THREE.MeshStandardMaterial({ color: 0x6b6a3a, roughness: 1 }), { color: `diffuseColor.rgb *= .7 + .5*snoise(vObj*9.);`, height: `snoise(vObj*14.)`, strength: .02 });
  const stoneMat = procedural(new THREE.MeshStandardMaterial({ color: 0x9a7b5c, roughness: 1 }), { color: `diffuseColor.rgb *= .8 + .3*snoise(vObj*4.);`, height: `snoise(vObj*8.)`, strength: .02 });
  for (let i = 0; i < 70; i++) {
    const x = -40 + hash(i * 2.3) * 110, z = -45 + hash(i * 5.9) * 38;
    if (Math.abs(z) < 4 && Math.abs(x) < 6) continue;
    const isShrub = hash(i * 7.1) > .45;
    const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 3), isShrub ? shrubMat : stoneMat);
    const s = isShrub ? .3 + .6 * hash(i) : .15 + .4 * hash(i * 3);
    m.scale.set(s * 1.4, s * (isShrub ? .8 : .55), s);
    m.position.set(x, duneHeight(x, z) + s * .2, z); m.castShadow = true; m.receiveShadow = true; world.add(m);
  }
  // oasis pool
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1, 64), mats.water); pool.rotation.x = -Math.PI / 2;
  const [ox, oz, orad] = opts.oasis ?? [30, -1, 4];
  pool.position.set(ox, .03, oz); pool.scale.set(orad, orad * 1.15, 1); pool.receiveShadow = true; world.add(pool);
  const rim = new THREE.Mesh(new THREE.RingGeometry(.92, 1.06, 64), new THREE.MeshStandardMaterial({ color: 0x8a6a45, roughness: 1 }));
  rim.rotation.x = -Math.PI / 2; rim.position.set(ox, .02, oz); rim.scale.set(orad, orad * 1.15, 1); world.add(rim);
  return { world, sandMat, palms, pool };
}
