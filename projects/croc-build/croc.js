// Crocodile rig (anatomy and skin in one rig, so the skin can sweep over it), zebra, river.
import { THREE, hash, procedural, strand, MURK } from "./common.js";

const TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

export const HINGE = [1.0, .24, 0];
export const TAIL0 = -.75, TAILSEG = .32, NTAIL = 6;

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
export function crocMaterials(base) {
  const P = (m, o) => procedural(m, o);
  const skin = P(new THREE.MeshStandardMaterial({ color: 0x4a4f2c, roughness: .78 }), {
    color: `
      vec3 an = abs(vObjN);
      vec2 q = an.y > .6 ? vObj.xz*vec2(15.,12.) : (an.z > an.x ? vObj.xy*vec2(15.,17.) : vObj.zy*vec2(15.,17.));
      vec2 c = fract(q + vec2(.5*floor(q.y), 0.)); float edge = min(min(c.x,1.-c.x), min(c.y,1.-c.y));
      float belly = smoothstep(-.2, -.7, vObjN.y);
      vec3 top = mix(vec3(.17,.19,.1), vec3(.32,.33,.17), .5 + .5*snoise(vObj*4.));
      vec3 bot = vec3(.66,.6,.42);
      diffuseColor.rgb = mix(top, bot, belly) * (.72 + .35*smoothstep(.0,.18,edge));
      float scaleH = smoothstep(.0,.16,edge) + .3*snoise(vObj*60.);
      float spot = smoothstep(.55,.75, snoise(vObj*3.5+2.)); diffuseColor.rgb *= 1. - .35*spot*(1.-belly);`,
    height: `scaleH`,
    strength: .004
  });
  const bone = base.bone;
  const tooth = P(new THREE.MeshStandardMaterial({ color: 0xf2ead2, roughness: .3 }), { color: `diffuseColor.rgb *= .92 + .08*snoise(vObj*90.);` });
  const eye = P(new THREE.MeshPhysicalMaterial({ color: 0xc8b23a, roughness: .12, clearcoat: 1 }), {
    color: `
      vec3 e = normalize(vObj);
      float pupil = smoothstep(.1,.06, abs(e.x)) * step(.2, e.z);
      float iris = .6 + .4*snoise(vObj*160.);
      diffuseColor.rgb = mix(vec3(.72,.6,.16)*iris, vec3(.02), pupil);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.35,.3,.1), smoothstep(.2,-.3,e.z));`
  });
  const heart = P(new THREE.MeshPhysicalMaterial({ color: 0xa3152a, roughness: .3, clearcoat: .8, clearcoatRoughness: .2 }), {
    uniforms: { uHoleR: { value: 0 } },
    color: `float v = smoothstep(.06,.0,abs(snoise(vObj*vec3(18.,9.,18.))));
      diffuseColor.rgb = mix(diffuseColor.rgb*(.85+.25*snoise(vObj*30.)), vec3(.95,.82,.6), .55*v);`,
    height: `snoise(vObj*40.)`, strength: .001
  });
  const lung = P(new THREE.MeshPhysicalMaterial({ color: 0xe59aa0, roughness: .55, transparent: true, opacity: .55, depthWrite: false }), { color: `diffuseColor.rgb *= .85 + .25*snoise(vObj*25.);` });
  const flap = P(new THREE.MeshPhysicalMaterial({ color: 0xe0707c, roughness: .5, clearcoat: .3, side: THREE.DoubleSide }), { color: `diffuseColor.rgb *= .85 + .2*snoise(vObj*40.);`, height: `snoise(vObj*40.)`, strength: .002 });
  const mouth = P(new THREE.MeshPhysicalMaterial({ color: 0xc87a74, roughness: .4, clearcoat: .6, side: THREE.DoubleSide }), { color: `diffuseColor.rgb *= .8 + .25*snoise(vObj*30.);` });
  const zebra = P(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85 }), {
    uniforms: { uLeg: { value: 0 } },
    color: `
      float s = uLeg > .5 ? sin(vObj.y*60. + 2.*snoise(vObj*3.)) : sin(vObj.x*24. + 5.*sin(vObj.y*3.2) + 1.5*snoise(vObj*2.));
      float st = smoothstep(-.15,.15,s);
      diffuseColor.rgb = mix(vec3(.05,.045,.04), vec3(.93,.9,.85), st) * (.92 + .1*snoise(vObj*40.));`,
    height: `snoise(vObj*vec3(120.,240.,120.))`, strength: .0015
  });
  const zebraLeg = zebra.clone(); zebraLeg.onBeforeCompile = zebra.onBeforeCompile; zebraLeg.customProgramCacheKey = () => "zleg";
  const zebraLegMat = P(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85 }), {
    color: `float s = sin(vObj.y*55. + 1.5*snoise(vObj*3.)); float st = smoothstep(-.15,.15,s);
      diffuseColor.rgb = mix(vec3(.05,.045,.04), vec3(.93,.9,.85), st);
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.08,.07,.06), smoothstep(-.9,-.94,vObj.y));`,
    height: `snoise(vObj*vec3(120.,240.,120.))`, strength: .0015
  });
  const dark = P(new THREE.MeshStandardMaterial({ color: 0x141210, roughness: .6 }), {});
  const water = procedural(new THREE.MeshPhysicalMaterial({ color: 0x51663a, roughness: .08, metalness: 0, clearcoat: 1, transparent: true, opacity: .62, side: THREE.DoubleSide, depthWrite: false }), {
    uniforms: { uT: { value: 0 } },
    color: `diffuseColor.rgb *= .85 + .2*snoise(vec3(vWorld.xz*.3, uT*.2));`,
    height: `snoise(vec3(vWorld.xz*1.6 + vec2(uT*.35, uT*.2), uT*.4)) + .5*snoise(vec3(vWorld.xz*4.2 - vec2(uT*.5, 0.), uT*.7))`, strength: .02
  });
  const HOLE = { uHoleC: MURK.uHoleC, uHoleR: MURK.uHoleR };
  const muscleBody = (dir, scale = 1) => {
    const m = procedural(new THREE.MeshPhysicalMaterial({ color: 0xa8242f, roughness: .36, clearcoat: .55, clearcoatRoughness: .3, side: THREE.DoubleSide }), {
      uniforms: { uDir: { value: new THREE.Vector3(...dir).normalize() }, uS: { value: scale } },
      color: `
        vec3 pp = vObj * uS;
        float along = dot(pp, uDir); vec3 across = pp - uDir*along;
        float f = 1. - abs(snoise(across*42. + uDir*along*1.2));
        float f2 = 1. - abs(snoise(across*90. + uDir*along*2.5 + 3.));
        float groove = smoothstep(.06, .0, abs(snoise(pp*vec3(2.2,5.,4.)+1.7)));
        vec3 red = mix(vec3(.4,.04,.07), vec3(.86,.26,.28), .2 + .5*f*f + .2*f2);
        red = mix(red, vec3(.25,.02,.04), groove*.8);
        float tendon = smoothstep(.55,.8, snoise(pp*vec3(1.5,3.,3.)+5.)) * .5;
        diffuseColor.rgb = mix(red, vec3(.9,.82,.72), tendon);
        if (!gl_FrontFacing) diffuseColor.rgb = vec3(.32,.04,.06);`,
      height: `(1. - abs(snoise((vObj*uS - uDir*dot(vObj*uS,uDir))*42. + uDir*dot(vObj*uS,uDir)*1.2))) - 2.5*smoothstep(.06,.0,abs(snoise(vObj*uS*vec3(2.2,5.,4.)+1.7)))`,
      strength: .005
    });
    return m;
  };
  for (const m of [skin, base.bone, base.strand]) m.side = THREE.DoubleSide;
  const mBody = muscleBody([1, 0, 0]), mTail = muscleBody([1, 0, 0], 1.3), mLeg = muscleBody([0, 1, 0], 2.), mHead = muscleBody([1, .2, 0], 1.6);
  return { ...base, skin, tooth, eye, heart, lung, flap, mouth, zebra, zebraLegMat, dark, water, mBody, mTail, mLeg, mHead, HOLE };
}

// ---------------- Rig ----------------
function mesh(g, m, cast = true) { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; }
function tube(pts, r, mat, seg = 16) {
  const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  return mesh(new THREE.TubeGeometry(c, seg, r, 8), mat);
}
const LEGS = { FL: [.62, .16, .27, 1], FR: [.62, .16, -.27, 1], RL: [-.5, .17, .29, 0], RR: [-.5, .17, -.29, 0] };

export function buildCroc(G, mats) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const ana = [], skin = [];
  const A = o => { ana.push(o); return o; }, S = o => { skin.push(o); return o; };
  // spine
  const spine = new THREE.CatmullRomCurve3([[.98, .3, 0], [.5, .36, 0], [0, .37, 0], [-.5, .35, 0], [-.78, .3, 0]].map(p => new THREE.Vector3(...p)));
  const NV = 22, verts = new THREE.InstancedMesh(G.vertebra, mats.bone, NV); verts.castShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < NV; i++) {
    const u = i / (NV - 1), p = spine.getPointAt(u), tg = spine.getTangentAt(u);
    q.setFromUnitVectors(up, new THREE.Vector3(-tg.y, tg.x, 0).normalize()); sc.set(.32, .3, .32);
    m4.compose(p, q, sc); verts.setMatrixAt(i, m4);
  }
  body.add(A(verts));
  // ribs and belly ribs
  for (let i = 0; i < 11; i++) {
    const x = .62 - i * .1;
    for (const s of [1, -1]) {
      body.add(A(tube([[x, .34, .04 * s], [x - .02, .32, .22 * s], [x - .05, .22, .33 * s], [x - .06, .1, .29 * s], [x - .05, .04, .16 * s]], .011, mats.bone, 18)));
      if (i > 3) body.add(A(tube([[x - .04, .03, .15 * s], [x, .015, .06 * s], [x + .03, .01, 0]], .007, mats.bone, 8)));
    }
  }
  // back armour: rows of bony plates (osteoderms)
  const plateGeo = new THREE.BoxGeometry(.075, .02, .065, 2, 1, 2);
  { const pp = plateGeo.attributes.position; for (let i = 0; i < pp.count; i++) { const x = pp.getX(i), z = pp.getZ(i); pp.setY(i, pp.getY(i) + (Math.abs(z) < .01 ? .012 : 0) - (x * x + z * z) * 2); } plateGeo.computeVertexNormals(); }
  const NP = 4 * 18, plates = new THREE.InstancedMesh(plateGeo, mats.bone, NP); plates.castShadow = true;
  let k = 0;
  for (let i = 0; i < 18; i++) for (const zz of [-.135, -.05, .05, .135]) {
    const x = .82 - i * .088, p = spine.getPointAt(clamp((.98 - x) / 1.76));
    m4.compose(new THREE.Vector3(x, p.y + .075 - Math.abs(zz) * .3, zz), q.setFromEuler(new THREE.Euler(zz * 2, 0, 0)), sc.set(1, 1, 1));
    plates.setMatrixAt(k++, m4);
  }
  body.add(A(plates));
  // girdles
  for (const s of [1, -1]) {
    const scp = A(mesh(new THREE.SphereGeometry(1, 20, 12), mats.bone)); scp.scale.set(.06, .1, .015); scp.position.set(.62, .26, .25 * s); scp.rotation.x = .5 * s; body.add(scp);
    const il = A(mesh(new THREE.SphereGeometry(1, 20, 12), mats.bone)); il.scale.set(.09, .06, .03); il.position.set(-.5, .26, .2 * s); body.add(il);
  }
  // organs: lungs and the heart
  const lungs = [];
  for (const s of [1, -1]) { const lg = A(mesh(new THREE.SphereGeometry(1, 24, 16), mats.lung, false)); lg.scale.set(.32, .09, .1); lg.position.set(.2, .24, .14 * s); body.add(lg); lungs.push(lg); }
  const heartG = new THREE.Group(); heartG.position.set(.5, .16, 0); body.add(heartG);
  const heart = A(mesh(G.heart, mats.heart)); heart.rotation.z = -.3; heart.userData.s = 2.1; heartG.add(heart);
  for (const [a, b] of [[[0, .1, 0], [.15, .2, 0]], [[-.02, .1, .02], [-.2, .24, .05]], [[-.02, .1, -.02], [-.2, .24, -.05]]]) heartG.add(A(tube([a, [(a[0] + b[0]) / 2, b[1], (a[2] + b[2]) / 2], b], .012, mats.heart, 10)));
  // body muscles
  const BS = (s) => {
    const z = v => v * s;
    return [
      [[[.95, .3, z(.1)], [.5, .34, z(.15)], [0, .35, z(.17)], [-.55, .33, z(.15)], [-.8, .28, z(.12)]], .045, .4],
      [[[.9, .22, z(.18)], [.4, .26, z(.27)], [-.1, .27, z(.29)], [-.6, .24, z(.25)], [-.8, .2, z(.17)]], .045, .4],
      [[[.8, .1, z(.17)], [.3, .1, z(.27)], [-.2, .1, z(.28)], [-.65, .11, z(.2)]], .04, .4],
      [[[1.0, .27, z(.12)], [.85, .25, z(.2)], [.68, .2, z(.26)]], .05],
      [[[.75, .3, z(.14)], [.68, .2, z(.26)], [.62, .12, z(.3)]], .05],
      [[[-.3, .3, z(.17)], [-.45, .2, z(.27)], [-.5, .12, z(.32)]], .06],
      [[[-.7, .3, z(.12)], [-.6, .2, z(.24)], [-.52, .12, z(.32)]], .055]
    ];
  };
  for (const s of [1, -1]) for (const [pts, r, lo] of BS(s)) body.add(A(strand(mats.strand, pts, r, { min: lo })));
  { const mb = A(mesh(G.skinTorso, mats.mBody)); mb.scale.set(.985, .965, .975); mb.position.y = .006; body.add(mb); }
  body.add(S(mesh(G.skinTorso, mats.skin)));

  // head and jaw
  const head = new THREE.Group(); head.position.set(...HINGE); body.add(head);
  head.add(A(mesh(G.skull, mats.bone)));
  head.add(S(mesh(G.skinHead, mats.skin)));
  for (const s of [1, -1]) {   // neck and cheek muscle masses wrapping the back of the skull
    const nk = A(mesh(new THREE.SphereGeometry(1, 32, 20), mats.mHead)); nk.scale.set(.2, .13, .17); nk.position.set(-.1, .06, .07 * s); head.add(nk);
  }
  const jaw = new THREE.Group(); head.add(jaw);
  jaw.add(A(mesh(G.jaw, mats.bone)));
  jaw.add(S(mesh(G.skinJaw, mats.skin)));
  // mouth lining, so an open mouth reads as a mouth
  const palate = mesh(new THREE.PlaneGeometry(.8, .26, 8, 4), mats.mouth, false); palate.rotation.x = Math.PI / 2; palate.position.set(.4, -.022, 0);
  { const pp = palate.geometry.attributes.position; for (let i = 0; i < pp.count; i++) { const u = (pp.getX(i) + .4) / .8; pp.setY(i, pp.getY(i) * lerp(1.15, .45, u)); } }
  head.add(palate);
  const tongue = mesh(new THREE.SphereGeometry(1, 24, 12), mats.mouth, false); tongue.scale.set(.35, .02, .1); tongue.position.set(.3, -.055, 0); jaw.add(tongue);
  // jaw muscles: they grow for the bite
  const jawMuscles = new THREE.Group(); head.add(jawMuscles);
  for (const s of [1, -1]) {
    jawMuscles.add(A(strand(mats.strand, [[-.06, .1, .12 * s], [-.08, .02, .16 * s], [-.04, -.06, .16 * s]], .05)));
    jawMuscles.add(A(strand(mats.strand, [[.04, .1, .14 * s], [0, .02, .18 * s], [.02, -.07, .17 * s]], .045)));
    jawMuscles.add(A(strand(mats.strand, [[-.14, .06, .1 * s], [-.12, -.03, .14 * s], [-.06, -.08, .15 * s]], .04)));
    head.add(A(strand(mats.strand, [[-.3, .12, .1 * s], [-.15, .12, .12 * s], [0, .13, .1 * s]], .04)));   // neck to skull
  }
  // throat valve: a fold from the roof of the mouth and one from the tongue base meet and seal the throat
  const flapG = new THREE.Group(); flapG.position.set(.1, -.025, 0); head.add(flapG);
  const flapBox = new THREE.BoxGeometry(.028, .085, .2, 1, 4, 4); flapBox.translate(0, -.0425, 0);
  { const pp = flapBox.attributes.position; for (let i = 0; i < pp.count; i++) { const y = pp.getY(i); pp.setX(i, pp.getX(i) * (1 - .5 * -y / .085)); } flapBox.computeVertexNormals(); }
  const flapTop = mesh(flapBox, mats.flap, false); flapG.add(flapTop);
  const flapLowG = new THREE.Group(); flapLowG.position.set(.1, -.03, 0); jaw.add(flapLowG);
  const flapLow = mesh(flapBox, mats.flap, false); flapLow.rotation.z = Math.PI; flapLowG.add(flapLow);
  // the throat: a tube running back from the mouth
  const gullet = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[.12, -.06, 0], [-.05, -.06, 0], [-.3, -.05, 0], [-.6, -.06, 0]].map(p => new THREE.Vector3(...p))), 20, .045, 12), mats.mouth, false);
  head.add(gullet);
  // teeth
  const toothGeo = new THREE.ConeGeometry(1, 1, 10); toothGeo.translate(0, -.5, 0);
  const teeth = [];
  const addTooth = (parent, x, z, len, dir) => {
    const tt = mesh(toothGeo, mats.tooth); tt.scale.set(len * .2, len, len * .2); tt.position.set(x, -.02, z); tt.rotation.x = dir < 0 ? 0 : Math.PI;
    tt.rotation.z = .1; parent.add(tt); teeth.push(tt); return tt;
  };
  for (let i = 0; i < 16; i++) {
    const u = i / 15, x = lerp(.05, .84, u), z = lerp(.16, .055, Math.pow(u, .9));
    const len = (.03 + .025 * Math.sin(u * 9) ** 2) * (i === 3 || i === 9 ? 1.5 : 1);
    for (const s of [1, -1]) addTooth(head, x, z * s, len, -1);
  }
  for (let i = 0; i < 14; i++) {
    const u = i / 13, x = lerp(.1, .82, u), z = lerp(.14, .05, Math.pow(u, .9)) * .92;
    const len = (.028 + .02 * Math.sin(u * 7) ** 2) * (i === 12 ? 1.6 : 1);
    for (const s of [1, -1]) { const tt = addTooth(jaw, x, z * s, len, 1); tt.position.y = -.035; }
  }
  // the tooth that breaks and grows back (upper jaw, camera side)
  const bigTooth = addTooth(head, .55, .088, .075, -1);
  const newTooth = addTooth(head, .55, .088, .075, -1); newTooth.scale.setScalar(.0001);
  // eyes and nostrils: they move from the sides to the top of the head
  const eyes = [], nostrils = [];
  for (const s of [1, -1]) {
    const eg = new THREE.Group(); head.add(eg);
    const ey = mesh(new THREE.SphereGeometry(.034, 28, 20), mats.eye); ey.scale.z = s; eg.add(ey);
    const lid = S(mesh(new THREE.SphereGeometry(.04, 24, 12, 0, TAU, 0, Math.PI * .42), mats.skin)); lid.position.y = .004; eg.add(lid);
    eyes.push({ g: eg, s });
    const ng = new THREE.Group(); head.add(ng);
    const n = mesh(new THREE.SphereGeometry(1, 16, 10), mats.dark, false); n.scale.set(.016, .007, .011); ng.add(n);
    nostrils.push({ g: ng, s, n });
  }
  // tail: a chain of segments
  const tail = [];
  let parent = body;
  for (let i = 0; i < NTAIL; i++) {
    const g = new THREE.Group(); g.position.set(i === 0 ? TAIL0 : -TAILSEG, i === 0 ? .2 : 0, 0); parent.add(g);
    const r = lerp(.2, .045, i / NTAIL), r1 = lerp(.2, .045, (i + 1) / NTAIL);
    { const mt = A(mesh(G["skinTail" + i], mats.mTail)); mt.scale.set(1, .96, .95); g.add(mt); }
    g.add(S(mesh(G["skinTail" + i], mats.skin)));
    for (let j = 0; j < 3; j++) {
      const v = A(mesh(G.vertebra, mats.bone)); v.position.set(-j * TAILSEG / 3 - .05, .02, 0); v.rotation.z = Math.PI / 2 * 0; v.scale.setScalar(.28 * lerp(r, r1, j / 3) / .2); g.add(v);
    }
    for (const s of [1, -1]) {
      g.add(A(strand(mats.strand, [[.02, r * .45, r * .32 * s], [-TAILSEG / 2, lerp(r, r1, .5) * .5, lerp(r, r1, .5) * .38 * s], [-TAILSEG - .02, r1 * .45, r1 * .32 * s]], r * .42, { min: .7 })));
      g.add(A(strand(mats.strand, [[.02, -r * .4, r * .32 * s], [-TAILSEG / 2, -lerp(r, r1, .5) * .45, lerp(r, r1, .5) * .36 * s], [-TAILSEG - .02, -r1 * .4, r1 * .32 * s]], r * .42, { min: .7 })));
      for (let j = 0; j < 4; j++) {   // crest plates
        const pl = A(mesh(plateGeo, mats.bone)); pl.position.set(-j * TAILSEG / 4 - .03, lerp(r, r1, j / 4) * 1.02, .03 * s); pl.scale.set(.8, 1.4, .5); pl.rotation.x = .4 * s; g.add(pl);
      }
    }
    tail.push(g); parent = g;
  }
  // legs
  const legs = {};
  for (const key of ["FL", "FR", "RL", "RR"]) {
    const [x, y, z, front] = LEGS[key], s = Math.sign(z);
    const upper = new THREE.Group(); upper.position.set(x, y, z); body.add(upper);
    const lower = new THREE.Group(); lower.position.set(0, -.26, 0); upper.add(lower);
    const foot = new THREE.Group(); foot.position.set(0, -.2, 0); lower.add(foot);
    const b1 = A(mesh(G.longBone, mats.bone)); b1.scale.set(.32, .26, .32); upper.add(b1);
    const b2 = A(mesh(G.longBone, mats.bone)); b2.scale.set(.24, .2, .24); lower.add(b2);
    upper.add(A(strand(mats.strand, [[-.04, .02, 0], [-.05, -.12, 0], [-.02, -.24, 0]], .05)));
    upper.add(A(strand(mats.strand, [[.04, .02, 0], [.05, -.12, 0], [.02, -.24, 0]], .045)));
    lower.add(A(strand(mats.strand, [[-.02, 0, 0], [-.03, -.1, 0], [-.01, -.19, 0]], .035, { min: .4 })));
    { const a1 = A(mesh(G.skinUpperLeg, mats.mLeg)); a1.scale.setScalar(.96); upper.add(a1); const a2 = A(mesh(G.skinLowerLeg, mats.mLeg)); a2.scale.setScalar(.95); lower.add(a2); }
    { const kn = A(mesh(new THREE.SphereGeometry(.045, 16, 12), mats.bone)); kn.position.y = -.26; upper.add(kn); }
    upper.add(S(mesh(G.skinUpperLeg, mats.skin))); lower.add(S(mesh(G.skinLowerLeg, mats.skin)));
    foot.add(A(mesh(front ? G.footFront : G.footRear, mats.bone)));
    foot.add(S(mesh(front ? G.footFront : G.footRear, mats.skin)));
    legs[key] = { upper, lower, foot, s, front };
  }

  // sweep planes: skin where x > sweep (in the croc's frame), anatomy behind it
  const pSkin = new THREE.Plane(new THREE.Vector3(1, 0, 0), 0), pAna = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);
  for (const m of new Set(ana.map(o => o.material))) m.clippingPlanes = [pAna];
  for (const m of new Set(skin.map(o => o.material))) m.clippingPlanes = [pSkin];

  const st = { swim: null, tuck: 1, jaw: 0, eyesTop: 1, noseTop: 1, flap: 0, bite: 0, beat: 0, tooth: 0, skin: 9, sway: .25, headUp: 0 };
  const _v = new THREE.Vector3();
  function pose(t, o = {}) {
    Object.assign(st, o);
    // swimming: the tail sweeps side to side, the head counter-sways a little
    const ph = st.swim === null ? t * .6 : st.swim;
    for (let i = 0; i < NTAIL; i++) tail[i].rotation.y = st.sway * (.35 + .65 * i / NTAIL) * Math.sin(ph * TAU - i * .7);
    body.rotation.y = -st.sway * .12 * Math.sin(ph * TAU + .6);
    // jaw opens down, head lifts a little
    jaw.rotation.z = -st.jaw * .75;
    head.rotation.z = st.jaw * .12 + st.headUp;
    // bite: jaw muscles swell
    jawMuscles.scale.setScalar(1 + .55 * st.bite);
    jawMuscles.position.set(-.02 * st.bite, 0, 0);
    // the throat flap swings shut
    // open: both folds lie flat along the mouth; shut: they swing upright and meet in the middle
    flapG.rotation.z = lerp(1.45, -st.jaw * .75 * .5, st.flap);
    flapLowG.rotation.z = lerp(-1.45, st.jaw * .75 * .5, st.flap);
    flapLowG.scale.y = flapG.scale.y = lerp(1, 1 + 1.6 * st.jaw, st.flap);
    // heart beat (0..1 pulse)
    const b = st.beat, hs = heart.userData.s; heart.scale.set(hs * (1 + .16 * b), hs * (1 - .1 * b), hs * (1 + .16 * b));
    // eyes and nostrils move from the sides to the top
    for (const e of eyes) {
      const k = st.eyesTop;
      e.g.position.set(lerp(.2, .14, k), lerp(.05, .135, k), e.s * lerp(.17, .08, k));
      e.g.rotation.x = e.s * lerp(-1.1, -.35, k);
    }
    for (const n of nostrils) {
      const k = st.noseTop;
      n.g.position.set(lerp(.92, .84, k), lerp(.02, .095, k), n.s * lerp(.04, .022, k));
      n.g.rotation.z = lerp(1.3, 0, k);
    }
    // legs: tucked back along the body when swimming, sprawled when standing
    for (const key in legs) {
      const L = legs[key], u = st.tuck;
      L.upper.rotation.set(L.s * lerp(1.15, .5, u), 0, lerp(L.front ? .2 : -.2, L.front ? -1.3 : -1.5, u));
      L.lower.rotation.set(-L.s * lerp(1.0, .3, u), 0, lerp(0, .4, u));
      L.foot.rotation.set(L.s * lerp(-.1, .2, u), 0, lerp(0, .5, u));
    }
    // tooth: 0..1 breaks and falls, 1..2 the new tooth grows in
    const tk = st.tooth % 2;
    const fall = clamp(tk * 1.6);
    bigTooth.visible = tk < .95;
    bigTooth.position.set(.55 + fall * .05, -.02 - fall * fall * .25, .088 + fall * .06);
    bigTooth.rotation.set(Math.PI * 0, 0, .1 + fall * 2.2);
    const grow = clamp((st.tooth - 1) % 2) * (st.tooth >= 1 ? 1 : 0);
    const g2 = Math.max(.001, grow); newTooth.scale.set(.015 * g2, .075 * g2, .015 * g2);
    if (st.tooth >= 2) { bigTooth.visible = false; newTooth.scale.set(.015, .075, .015); }
    const sx = root.position.x + st.skin; pSkin.constant = -sx; pAna.constant = sx;
    root.updateMatrixWorld(true);
  }
  const world = (obj, x = 0, y = 0, z = 0) => obj.localToWorld(_v.set(x, y, z)).clone();
  return { root, body, head, jaw, tail, legs, heartG, lungs, flapLowG, eyes, nostrils, flapG, bigTooth, newTooth, pose, st, world };
}

// ---------------- Zebra ----------------
export function buildZebra(G, mats) {
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  body.add(mesh(G.zebraBody, mats.zebra));
  const neck = new THREE.Group(); neck.position.set(.6, 1.2, 0); body.add(neck);
  neck.add(mesh(G.zebraNeck, mats.zebra));
  const head = new THREE.Group(); head.position.set(.36, .44, 0); neck.add(head);
  head.add(mesh(G.zebraHead, mats.zebra));
  for (const s of [1, -1]) { const e = mesh(new THREE.SphereGeometry(.022, 16, 12), mats.dark); e.position.set(.1, .02, .075 * s); head.add(e); }
  const muzzle = mesh(new THREE.SphereGeometry(1, 16, 12), mats.dark); muzzle.scale.set(.06, .05, .055); muzzle.position.set(.47, -.2, 0); head.add(muzzle);
  const legs = [];
  for (const [x, z] of [[.48, .14], [.48, -.14], [-.52, .15], [-.52, -.15]]) {
    const g = new THREE.Group(); g.position.set(x, .98, z); body.add(g);
    g.add(mesh(G.zebraLeg, mats.zebraLegMat)); legs.push({ g, front: x > 0 });
  }
  const tl = tube([[-.85, 1.15, 0], [-.92, .9, 0], [-.93, .62, 0]], .022, mats.zebra); body.add(tl);
  function pose(t, o = {}) {
    const d = o.drink ?? 0, alarm = o.alarm ?? 0, kick = o.kick ?? 0;
    neck.rotation.z = lerp(0, -1.5, d) * (1 - alarm) + alarm * .15;
    head.rotation.z = lerp(0, -.35, d) * (1 - alarm) + (d > .5 ? .06 * Math.sin(t * 9) * d * (1 - alarm) : 0);
    body.rotation.z = kick * .25 * Math.max(0, Math.sin(t * 7));
    for (const L of legs) L.g.rotation.z = L.front ? -.12 * d * (1 - alarm) : kick * .6 * Math.max(0, Math.sin(t * 7));
    body.position.y = -.05 * d * (1 - alarm);
    tl.rotation.x = .2 * Math.sin(t * 2.3);
  }
  return { root, body, neck, head, pose };
}

// ---------------- River ----------------
export function bankX(z) { return 3.6 + .9 * Math.sin(z * .23 + .4) + .4 * Math.sin(z * .61); }
export function terrainH(x, z) {
  const d = x - bankX(z);
  const near = d > 0 ? .02 + .22 * (1 - Math.exp(-d * .9)) + .15 * Math.sin(x * .3 + z * .2) * clamp(d / 6) : lerp(.02, -1.7, clamp(-d / 2.4) ** .8);
  const far = lerp(-1.7, .4, clamp((-z - 26) / 6)) + .6 * Math.sin(x * .07) * clamp((-z - 30) / 10);
  return Math.max(near, far);
}
export function buildRiver(mats, savanna, opts = {}) {
  const world = new THREE.Group();
  const mudMat = procedural(new THREE.MeshStandardMaterial({ color: 0x7a6040, roughness: .95 }), {
    color: `float n = snoise(vec3(vWorld.xz*.3, 0.)), m = snoise(vec3(vWorld.xz*2.1, 4.));
      vec3 dry = mix(vec3(.58,.45,.27), vec3(.75,.6,.36), .5+.35*n+.15*m);
      vec3 wet = mix(vec3(.24,.19,.12), vec3(.36,.28,.17), .5+.4*m);
      diffuseColor.rgb = mix(wet, dry, smoothstep(.03, .25, vWorld.y));`,
    height: `snoise(vec3(vWorld.xz*7., 1.)) + .4*snoise(vec3(vWorld.xz*25., 2.))`, strength: .004
  });
  const seg = 280, size = 160;
  const g = new THREE.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2);
  const pp = g.attributes.position;
  for (let i = 0; i < pp.count; i++) { const x = pp.getX(i) + 10, z = pp.getZ(i) - 20; pp.setX(i, x); pp.setZ(i, z); pp.setY(i, terrainH(x, z)); }
  g.computeVertexNormals();
  const ground = new THREE.Mesh(g, mudMat); ground.receiveShadow = true; world.add(ground);
  // water
  const water = new THREE.Mesh(new THREE.PlaneGeometry(400, 400, 1, 1), mats.water); water.rotation.x = -Math.PI / 2; water.position.y = 0; water.renderOrder = 2; world.add(water);
  // grass and reeds
  const blade = new THREE.BufferGeometry();
  blade.setAttribute("position", new THREE.Float32BufferAttribute([-.025, 0, 0, .025, 0, 0, -.018, .45, .02, .018, .45, .02, 0, 1, .08], 3));
  blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]); blade.computeVertexNormals();
  const time = { value: 0 };
  const grassMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: THREE.DoubleSide });
  grassMat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = time;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float uTime;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vec4 wp = instanceMatrix * vec4(0.,0.,0.,1.);
        float sway = sin(uTime*1.7 + wp.x*.35 + wp.z*.2)*.5 + sin(uTime*3.1 + wp.x*1.3)*.2;
        transformed.x += sway * .12 * position.y * position.y; transformed.z += sway * .05 * position.y;`);
  };
  const N = opts.grass ?? 60000;
  const grass = new THREE.InstancedMesh(blade, grassMat, N); grass.receiveShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), col = new THREE.Color();
  let n = 0;
  for (let i = 0; n < N && i < N * 6; i++) {
    const cl = Math.floor(i / 7);
    const cx = -20 + hash(cl * 3.1) * 70, cz = -60 + hash(cl * 7.7) * 66;
    const x = cx + (hash(i * 1.3) - .5) * .5, z = cz + (hash(i * 2.9) - .5) * .5;
    const y = terrainH(x, z), d = x - bankX(z);
    const reed = d > -.9 && d < .5 && z > -26 && (z < -3.5 || z > 7);
    if (y < .02 && !reed) continue;
    if (!reed && z > -3 && z < 7 && d < 2.6 && hash(i * 1.7) > .12) continue;
    const h = reed ? 1.3 + hash(i * 5.3) * 1.1 : .35 + .7 * hash(i * 5.3);
    e.set((hash(i * 4.1) - .5) * .4, hash(i * 6.7) * TAU, (hash(i * 8.3) - .5) * .4); q.setFromEuler(e);
    m4.compose(new THREE.Vector3(x, Math.max(y, -.4), z), q, new THREE.Vector3(reed ? 1.1 : 1 + hash(i) * .6, h, 1));
    grass.setMatrixAt(n, m4);
    const kk = hash(i * 9.1);
    if (reed) col.setRGB(lerp(.36, .55, kk), lerp(.42, .55, kk), lerp(.16, .25, kk)); else col.setRGB(lerp(.74, .95, kk), lerp(.56, .78, kk), lerp(.25, .42, kk * kk));
    grass.setColorAt(n, col); n++;
  }
  grass.count = n;
  world.add(grass);
  // acacias on both banks
  const trees = [];
  for (const [x, z, s] of (opts.trees ?? [])) { const tr = savanna.acacia(x, z, s, x * .37 + z); tr.position.y = terrainH(x, z) - .05; trees.push(tr); world.add(tr); }
  return { world, water, time, trees, ground };
}
