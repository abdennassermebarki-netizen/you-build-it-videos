// 3D runtime for the anatomical elephant film: materials, rigs and the savanna.
import * as THREE from "three";

export { THREE };
const TAU = Math.PI * 2;
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }

// ---------------- Mesh loading ----------------
export async function loadModels(base) {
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
  return { geos, hips: man.hips };
}

// ---------------- Shader noise ----------------
export const NOISE = `
vec3 mod289(vec3 x){return x-floor(x*(1./289.))*289.;}
vec4 mod289(vec4 x){return x-floor(x*(1./289.))*289.;}
vec4 permute(vec4 x){return mod289(((x*34.)+1.)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-.85373472095314*r;}
float snoise(vec3 v){
  const vec2 C=vec2(1./6.,1./3.); const vec4 D=vec4(0.,.5,1.,2.);
  vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
  vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
  vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
  i=mod289(i);
  vec4 p=permute(permute(permute(i.z+vec4(0.,i1.z,i2.z,1.))+i.y+vec4(0.,i1.y,i2.y,1.))+i.x+vec4(0.,i1.x,i2.x,1.));
  float n_=.142857142857; vec3 ns=n_*D.wyz-D.xzx;
  vec4 j=p-49.*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.*x_);
  vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.-abs(x)-abs(y);
  vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
  vec4 s0=floor(b0)*2.+1.; vec4 s1=floor(b1)*2.+1.; vec4 sh=-step(h,vec4(0.));
  vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
  vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
  p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
  vec4 m=max(.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.); m=m*m;
  return 42.*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
}
vec3 bumpNormal(vec3 n, float h, float k){
  vec3 dpdx=dFdx(-vViewPosition), dpdy=dFdy(-vViewPosition);
  float hx=dFdx(h), hy=dFdy(h);
  vec3 r1=cross(dpdy,n), r2=cross(n,dpdx);
  float det=dot(dpdx,r1);
  vec3 grad=sign(det)*(hx*r1+hy*r2);
  return normalize(abs(det)*n-grad*k);
}`;

// Adds object/world position varyings and lets each material inject colour and bump code.
export const MURK = { uMurkOn: { value: 0 }, uMurkCol: { value: new THREE.Color(0x2c3b22) }, uWaterY: { value: 0 }, uHoleC: { value: new THREE.Vector3(0, -99, 0) }, uHoleR: { value: 0 } };
export function procedural(mat, { color = "", height = "0.", strength = 0, uniforms = {} } = {}) {
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, MURK, uniforms);
    const uni = Object.keys(uniforms).filter(k => !(k in MURK)).map(k => {
      const v = uniforms[k].value;
      const ty = typeof v === "number" ? "float" : v.isVector3 ? "vec3" : v.isColor ? "vec3" : "float";
      return `uniform ${ty} ${k};`;
    }).join("\n");
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vObj; varying vec3 vWorld; varying vec3 vObjN;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvObj = position; vObjN = normal;\n#ifdef USE_INSTANCING\nvWorld = (modelMatrix*instanceMatrix*vec4(position,1.)).xyz;\n#else\nvWorld = (modelMatrix*vec4(position,1.)).xyz;\n#endif");
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vObj; varying vec3 vWorld; varying vec3 vObjN;\nuniform float uMurkOn; uniform vec3 uMurkCol; uniform float uWaterY; uniform vec3 uHoleC; uniform float uHoleR;\n" + uni + NOISE)
      .replace("#include <tonemapping_fragment>", "gl_FragColor.rgb = mix(gl_FragColor.rgb, uMurkCol, clamp((uWaterY - vWorld.y) * .75 + .25*step(vWorld.y, uWaterY), 0., .8) * uMurkOn * step(vWorld.y, uWaterY));\n#include <tonemapping_fragment>")
      .replace("#include <color_fragment>", "#include <color_fragment>\nif (uHoleR > 0. && vWorld.z > uHoleC.z && length(vWorld.xy - uHoleC.xy) < uHoleR) discard;\n" + color + "\nif (!gl_FrontFacing) diffuseColor.rgb *= .45;")
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{ float hgt = ${height}; normal = bumpNormal(normal, hgt, ${strength.toFixed(4)}); }`);
  };
  mat.customProgramCacheKey = () => color + height + strength;
  return mat;
}

// ---------------- Materials ----------------
export function makeMaterials() {
  const muscle = (dir) => procedural(new THREE.MeshPhysicalMaterial({
    color: 0xb02a36, roughness: .38, clearcoat: .45, clearcoatRoughness: .35
  }), {
    uniforms: { uDir: { value: new THREE.Vector3(...dir).normalize() } },
    color: `
      float along = dot(vObj, uDir);
      vec3 across = vObj - uDir*along;
      float f = 1. - abs(snoise(across*38. + uDir*along*1.5));
      float g = snoise(vObj*3.);
      diffuseColor.rgb = mix(vec3(.47,.07,.10), vec3(.86,.33,.35), .25 + .55*f*f + .12*g);`,
    height: `(1. - abs(snoise((vObj - uDir*dot(vObj,uDir))*38. + uDir*dot(vObj,uDir)*1.5)))`,
    strength: .006
  });
  const bone = procedural(new THREE.MeshStandardMaterial({ color: 0xeadcc0, roughness: .55 }), {
    color: `float n = snoise(vObj*6.); diffuseColor.rgb *= .9 + .08*n; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.82,.72,.55), .25*smoothstep(.2,.8,snoise(vObj*1.7+4.)));`,
    height: `snoise(vObj*40.)*.5 + snoise(vObj*9.)`, strength: .0012
  });
  const skin = procedural(new THREE.MeshStandardMaterial({ color: 0x6d6964, roughness: .93 }), {
    color: `float n1 = snoise(vObj*2.2), n2 = snoise(vObj*9.);
      diffuseColor.rgb *= .85 + .12*n1 + .05*n2;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.42,.34,.27), smoothstep(1.2, .1, vWorld.y)*.5);`,
    height: `pow(1. - abs(snoise(vObj*vec3(6.,15.,6.))), 2.)*.65 + pow(1. - abs(snoise(vObj*vec3(14.,6.,14.)+3.)), 2.)*.4 + .12*snoise(vObj*45.)`,
    strength: .0035
  });
  const ear = procedural(new THREE.MeshPhysicalMaterial({ color: 0xd88d86, roughness: .45, clearcoat: .3, side: THREE.DoubleSide }), {
    color: `float v1 = abs(snoise(vObj*vec3(3.2,5.5,3.2)));
      float v2 = abs(snoise(vObj*vec3(7.,11.,7.)+2.));
      float vein = max(smoothstep(.07,.0,v1), .7*smoothstep(.05,.0,v2));
      diffuseColor.rgb = mix(diffuseColor.rgb*(.9+.1*snoise(vObj*4.)), vec3(.62,.07,.1), vein);`,
    height: `-max(smoothstep(.07,.0,abs(snoise(vObj*vec3(3.2,5.5,3.2)))), .7*smoothstep(.05,.0,abs(snoise(vObj*vec3(7.,11.,7.)+2.))))`,
    strength: .002
  });
  const ivory = new THREE.MeshStandardMaterial({ color: 0xf1e8d2, roughness: .3 });
  const eye = new THREE.MeshPhysicalMaterial({ color: 0x1a0f0a, roughness: .1, clearcoat: 1 });
  const fat = procedural(new THREE.MeshPhysicalMaterial({ color: 0xf2c25e, roughness: .5, clearcoat: .4 }), {
    color: `diffuseColor.rgb *= .9 + .15*snoise(vObj*18.);`, height: `snoise(vObj*22.)`, strength: .002
  });
  const cavity = new THREE.MeshStandardMaterial({ color: 0x5c1420, roughness: .6, transparent: true, opacity: .62, depthWrite: false });
  const marrow = new THREE.MeshPhysicalMaterial({ color: 0xc0303a, roughness: .4, clearcoat: .5 });
  const fur = procedural(new THREE.MeshStandardMaterial({ color: 0x8f7b6a, roughness: 1 }), {
    color: `diffuseColor.rgb *= .85 + .2*snoise(vObj*30.);`, height: `snoise(vObj*vec3(160.,60.,160.))`, strength: .002
  });
  const pink = new THREE.MeshStandardMaterial({ color: 0xe8a0a8, roughness: .6 });
  const whale = procedural(new THREE.MeshPhysicalMaterial({ color: 0x5b7c95, roughness: .35, clearcoat: .6 }), {
    color: `float belly = smoothstep(.2,-.9,vObj.y);
      diffuseColor.rgb = mix(diffuseColor.rgb*(.85+.2*snoise(vObj*.9)), vec3(.78,.84,.88), belly*.7);
      float groove = smoothstep(.5,1.,sin(vObj.z*14.))*belly*smoothstep(11.,4.,vObj.x);
      diffuseColor.rgb *= 1. - .25*groove;`,
    height: `.3*snoise(vObj*2.)`, strength: .001
  });
  const strand = strandMaterial();
  const stone = procedural(new THREE.MeshStandardMaterial({ color: 0xd7b98c, roughness: .85 }), {
    color: `diffuseColor.rgb *= .85 + .12*snoise(vObj*3.) + .06*snoise(vObj*17.);`,
    height: `snoise(vObj*9.) + .4*snoise(vObj*30.)`, strength: .003
  });
  return { stone, strand, muscle, bone, skin, ear, ivory, eye, fat, cavity, marrow, fur, pink, whale };
}

// ---------------- Muscle strands ----------------
// Fusiform tubes along a curve: fibres run lengthwise and both ends turn to tendon.
export function strandMaterial() {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xb02a36, roughness: .36, clearcoat: .5, clearcoatRoughness: .3 });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec3 aUV; varying vec3 vUV; varying vec3 vWorld;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvUV = aUV; vWorld = (modelMatrix*vec4(position,1.)).xyz;");
    Object.assign(sh.uniforms, MURK);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vUV; varying vec3 vWorld;\nuniform float uMurkOn; uniform vec3 uMurkCol; uniform float uWaterY; uniform vec3 uHoleC; uniform float uHoleR;\n" + NOISE)
      .replace("#include <tonemapping_fragment>", "gl_FragColor.rgb = mix(gl_FragColor.rgb, uMurkCol, clamp((uWaterY - vWorld.y) * .75 + .25*step(vWorld.y, uWaterY), 0., .8) * uMurkOn * step(vWorld.y, uWaterY));\n#include <tonemapping_fragment>")
      .replace("#include <color_fragment>", `#include <color_fragment>
        if (uHoleR > 0. && vWorld.z > uHoleC.z && length(vWorld.xy - uHoleC.xy) < uHoleR) discard;
        float fib = 1. - abs(snoise(vec3(vUV.x*2.5, vUV.y*34., vUV.z)));
        float fib2 = 1. - abs(snoise(vec3(vUV.x*5., vUV.y*70., vUV.z+7.)));
        vec3 red = mix(vec3(.33,.02,.05), vec3(.8,.18,.2), .15 + .55*fib*fib + .25*fib2*fib2);
        float tendon = smoothstep(.16,.03,vUV.x) + smoothstep(.84,.97,vUV.x);
        diffuseColor.rgb = mix(red, vec3(.93,.86,.76), clamp(tendon,0.,1.));`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
        { float hgt = (1. - abs(snoise(vec3(vUV.x*2.5, vUV.y*34., vUV.z)))) + .5*(1. - abs(snoise(vec3(vUV.x*5., vUV.y*70., vUV.z+7.))));
          normal = bumpNormal(normal, hgt, .004); }`);
  };
  m.customProgramCacheKey = () => "strand";
  return m;
}
let strandSeed = 0;
export function strand(mat, pts, rMax, o = {}) {
  const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
  const seg = o.seg ?? 28, rad = o.rad ?? 14;
  const g = new THREE.TubeGeometry(curve, seg, 1, rad, false);
  const pos = g.attributes.position, uvs = new Float32Array(pos.count * 3);
  const seed = (strandSeed++) * 3.7;
  const lo = o.min ?? .22, flat = o.flat ?? 1;
  for (let i = 0; i <= seg; i++) {
    const u = i / seg, c = curve.getPointAt(u);
    const r = rMax * (lo + (1 - lo) * Math.pow(Math.sin(Math.PI * Math.min(1, Math.max(0, u))), .7));
    for (let j = 0; j <= rad; j++) {
      const k = i * (rad + 1) + j;
      pos.setXYZ(k, c.x + (pos.getX(k) - c.x) * r, c.y + (pos.getY(k) - c.y) * r, c.z + (pos.getZ(k) - c.z) * r * flat);
      uvs[k * 3] = u; uvs[k * 3 + 1] = j / rad; uvs[k * 3 + 2] = seed;
    }
  }
  g.setAttribute("aUV", new THREE.BufferAttribute(uvs, 3));
  g.computeVertexNormals();
  const ms = new THREE.Mesh(g, mat); ms.castShadow = true; ms.receiveShadow = true;
  return ms;
}
// [points, max radius] in each frame
const LEG_STRANDS = {
  FU: [[[[-.16,.12,0],[-.2,-.4,0],[-.12,-.92,0]], .19], [[[-.04,.05,.14],[-.08,-.4,.16],[-.03,-.86,.1]], .14],
       [[[.15,.08,.03],[.17,-.4,.04],[.1,-.86,.02]], .13], [[[.04,-.15,-.14],[.07,-.5,-.15],[.05,-.9,-.08]], .12],
       [[[.02,.28,.17],[.08,-.1,.2],[.06,-.52,.16]], .14]],
  FL: [[[[.1,.02,.06],[.11,-.35,.07],[.08,-.72,.05]], .1], [[[-.1,.02,0],[-.11,-.35,0],[-.06,-.72,0]], .11],
       [[[0,0,-.11],[0,-.35,-.12],[0,-.7,-.08]], .09], [[[0,-.05,.13],[.03,-.38,.14],[.02,-.7,.1]], .08]],
  RU: [[[[-.28,.22,.1],[-.3,-.35,.1],[-.1,-.97,.05]], .24], [[[-.34,.1,-.06],[-.33,-.45,-.06],[-.15,-1.02,-.05]], .18],
       [[[.2,.05,.06],[.2,-.45,.06],[.12,-.97,.05]], .2], [[[0,0,-.16],[.02,-.45,-.17],[0,-.92,-.12]], .14],
       [[[-.08,.15,.2],[-.06,-.4,.22],[-.02,-.9,.12]], .15]],
  RL: [[[[-.13,.02,0],[-.15,-.3,0],[-.06,-.72,0]], .14], [[[.08,0,.06],[.09,-.35,.06],[.06,-.72,.04]], .1],
       [[[0,0,-.11],[0,-.35,-.12],[0,-.7,-.08]], .09]]
};
function bodyStrands(side) {
  const z = (v) => v * side;
  return [
    // shoulder over the scapula, fanning down to the humerus
    [[[.92,2.88,z(.78)],[.98,2.4,z(.86)],[1.02,1.98,z(.68)]], .15], [[[1.08,2.92,z(.8)],[1.12,2.4,z(.88)],[1.1,1.96,z(.7)]], .15],
    [[[1.25,2.86,z(.78)],[1.27,2.4,z(.86)],[1.2,1.98,z(.68)]], .14], [[[1.38,2.75,z(.72)],[1.38,2.35,z(.8)],[1.28,2.02,z(.64)]], .12],
    [[[1.45,3.02,z(.2)],[1.3,2.86,z(.62)],[1.1,2.55,z(.84)]], .1],
    // latissimus across the ribs
    [[[.1,2.9,z(.42)],[.5,2.55,z(.86)],[.95,2.12,z(.74)]], .11, .5],
    // rump: gluteals and hamstring heads
    [[[-1.05,2.92,z(.5)],[-1.25,2.5,z(.72)],[-1.32,1.98,z(.66)]], .2], [[[-1.45,2.9,z(.45)],[-1.6,2.45,z(.66)],[-1.55,1.98,z(.6)]], .19],
    [[[-.85,2.82,z(.55)],[-1.0,2.4,z(.74)],[-1.15,2.0,z(.66)]], .15], [[[-1.75,2.7,z(.3)],[-1.85,2.3,z(.45)],[-1.62,1.9,z(.5)]], .15],
    // long back muscles
    [[[1.35,2.86,z(.2)],[.3,2.92,z(.24)],[-.8,2.86,z(.24)],[-1.65,2.7,z(.2)]], .13, .3],
    [[[1.2,2.7,z(.34)],[.3,2.74,z(.42)],[-.7,2.7,z(.42)],[-1.4,2.6,z(.36)]], .1, .3],
    // neck
    [[[2.0,3.0,z(.24)],[1.6,2.95,z(.36)],[1.15,2.8,z(.38)]], .17], [[[2.0,2.7,z(.3)],[1.6,2.6,z(.42)],[1.15,2.45,z(.44)]], .16],
    [[[2.05,2.42,z(.22)],[1.65,2.3,z(.36)],[1.2,2.15,z(.4)]], .14],
    // flank
    [[[1.0,1.6,z(.56)],[0,1.42,z(.66)],[-1.0,1.68,z(.58)]], .1, .4], [[[.9,1.85,z(.8)],[-.1,1.72,z(.86)],[-1.1,1.95,z(.7)]], .08, .4],
    // head: temporal and masseter
    [[[2.12,3.22,z(.38)],[2.3,2.95,z(.46)],[2.36,2.62,z(.44)]], .12], [[[2.3,2.66,z(.4)],[2.42,2.4,z(.4)],[2.48,2.2,z(.34)]], .11]
  ];
}

// ---------------- Gait ----------------
export const SWING = .35, AMP = .28, LEGLEN = 2;
const GAIT = { RL: 0, FL: .25, RR: .5, FR: .75 };
export function legPose(phase, key) {
  if (phase === null || phase === undefined) return { a: 0, bend: 0, down: true };
  const f = ((phase + GAIT[key]) % 1 + 1) % 1;
  if (f < SWING) {
    const u = f / SWING, e = u * u * (3 - 2 * u);
    return { a: lerp(-AMP, AMP, e), bend: Math.sin(Math.PI * u) * .32, down: false };
  }
  const u = (f - SWING) / (1 - SWING);
  return { a: lerp(AMP, -AMP, u), bend: 0, down: true };
}
export const walkSpeed = (T) => 2 * LEGLEN * Math.sin(AMP) / ((1 - SWING) * T);

// ---------------- Rigs ----------------
function mesh(g, m, cast = true) { const o = new THREE.Mesh(g, m); o.castShadow = cast; o.receiveShadow = true; return o; }

function makeTube(mat) {
  const o = new THREE.Mesh(new THREE.BufferGeometry(), mat);
  o.castShadow = true; o.receiveShadow = true;
  o.userData.update = (pts, r0, r1) => {
    const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
    const seg = 48, rad = 20;
    const tube = new THREE.TubeGeometry(curve, seg, 1, rad, false);
    const pos = tube.attributes.position;
    for (let i = 0; i <= seg; i++) {
      const u = i / seg, c = curve.getPointAt(u), r = lerp(r0, r1, Math.pow(u, .8));
      for (let j = 0; j <= rad; j++) {
        const k = i * (rad + 1) + j;
        pos.setXYZ(k, c.x + (pos.getX(k) - c.x) * r, c.y + (pos.getY(k) - c.y) * r, c.z + (pos.getZ(k) - c.z) * r);
      }
    }
    tube.computeVertexNormals();
    o.geometry.dispose();
    o.geometry = tube;
  };
  return o;
}

function trunkPoints(t, sway = 0, curl = 0) {
  const s1 = Math.sin(t * 1.1) * .6 + sway, s2 = Math.sin(t * .8 + 1) * .5;
  return [[2.92, 2.12, 0], [3.1, 1.55, 0], [3.08 + .1 * s1, .95, .08 * s2], [3.16 + .18 * s1, .5 + .25 * curl, .14 * s2], [3.38 + .12 * s1 - .2 * curl, .32 + .45 * curl, .16 * s2]];
}

export function buildElephant(M, mats, kind = "anatomy") {
  const { geos, hips } = M;
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const A = kind === "anatomy";
  const legs = {};
  const parts = {};
  if (A) {
    // skull, jaw muscles, eyes
    const skull = mesh(geos.skullFull, mats.bone); skull.position.set(2.32, 2.86, 0); skull.scale.setScalar(.9); body.add(skull);
    for (const s of [1, -1]) {
      const ey = mesh(new THREE.SphereGeometry(.06, 20, 14), mats.eye); ey.position.set(2.66, 2.91, .38 * s); body.add(ey);
    }
    parts.skull = skull;
    // spine with tall processes over the withers
    const spineCurve = new THREE.CatmullRomCurve3([[1.95, 2.85, 0], [1.4, 2.97, 0], [.6, 3.0, 0], [-.6, 2.92, 0], [-1.4, 2.86, 0], [-1.9, 2.66, 0], [-2.1, 2.2, 0], [-2.22, 1.6, 0]].map(p => new THREE.Vector3(...p)));
    const NV = 46;
    const verts = new THREE.InstancedMesh(geos.vertebra, mats.bone, NV);
    verts.castShadow = true;
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    for (let i = 0; i < NV; i++) {
      const u = i / (NV - 1), p = spineCurve.getPointAt(u), tg = spineCurve.getTangentAt(u);
      const tail = u > .78;
      const tall = tail ? .3 : 1 + 1.6 * Math.exp(-Math.pow((u - .25) / .12, 2));
      const s = tail ? lerp(.9, .35, (u - .78) / .22) : 1;
      q.setFromUnitVectors(up, new THREE.Vector3(-tg.y, tg.x, 0).normalize());
      sc.set(s * 1.1, s * tall, s * 1.1);
      m4.compose(p, q, sc);
      verts.setMatrixAt(i, m4);
    }
    body.add(verts);
    // ribs
    for (let i = 0; i < 19; i++) {
      const x = 1.25 - i * .1, f = i / 18;
      const endY = lerp(1.38, 1.95, Math.pow(f, 1.4)), endZ = lerp(.16, .7, f);
      for (const s of [1, -1]) {
        const pts = [[x, 2.88, .1 * s], [x - .05, 2.78, .6 * s], [x - .14, 2.38, .93 * s], [x - .2, 1.9, .86 * s], [x - .16, endY, endZ * s]];
        const curve = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)));
        const r = mesh(new THREE.TubeGeometry(curve, 24, .038, 8), mats.bone);
        body.add(r);
      }
    }
    const st = mesh(geos.sternum, mats.bone); st.position.set(1.15, 1.42, 0); body.add(st);
    const pel = mesh(geos.pelvis, mats.bone); pel.position.set(-1.3, 2.55, 0); body.add(pel);
    for (const s of [1, -1]) {
      const scp = mesh(geos.scapula, mats.bone); scp.position.set(1.12, 2.42, .78 * s); scp.rotation.z = .25; scp.scale.z = s; body.add(scp);
    }
    // organs seen through the open ribcage
    const cav = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), mats.cavity);
    cav.position.set(.15, 2.15, 0); cav.scale.set(1.3, .6, .62); body.add(cav);
    // body muscles as fibre strands
    for (const s of [1, -1]) for (const [pts, r, lo] of bodyStrands(s)) body.add(strand(mats.strand, pts, r, { min: lo }));
    parts.trunk = makeTube(mats.muscle([0, 1, 0]));
  } else {
    body.add(mesh(geos.eleBody, mats.skin));
    for (const s of [1, -1]) {
      const ey = mesh(new THREE.SphereGeometry(.055, 20, 14), mats.eye); ey.position.set(2.69, 2.88, .43 * s); body.add(ey);
    }
    const tail = mesh(geos.tail, mats.skin); tail.position.set(-2.05, 2.65, 0); body.add(tail); parts.tail = tail;
    parts.trunk = makeTube(mats.skin);
  }
  body.add(parts.trunk);
  for (const s of [1, -1]) {
    const tk = mesh(geos.tusk, mats.ivory); tk.position.set(2.62, 2.25, .26 * s); tk.rotation.y = -s * .25; tk.scale.z = s; body.add(tk);
    const er = new THREE.Group(); er.position.set(2.02, 2.98, .5 * s); er.scale.z = s; body.add(er);
    er.add(mesh(geos.ear, A ? mats.ear : mats.skin));
    parts["ear" + (s > 0 ? "L" : "R")] = er;
  }
  // legs
  for (const key of ["FL", "FR", "RL", "RR"]) {
    const front = key[0] === "F";
    const hip = hips[key];
    const upper = new THREE.Group(); upper.position.set(...hip); body.add(upper);
    const knee = front ? -.95 : -1.0;
    const lower = new THREE.Group(); lower.position.set(0, knee, 0); upper.add(lower);
    if (A) {
      const b1 = mesh(geos.longBone, mats.bone); b1.scale.set(front ? 1.6 : 1.8, -knee, front ? 1.6 : 1.8); upper.add(b1);
      for (const [pts, r] of LEG_STRANDS[front ? "FU" : "RU"]) upper.add(strand(mats.strand, pts.map(p => [p[0], p[1], p[2] * Math.sign(hip[2])]), r));
      const b2 = mesh(geos.longBone, mats.bone); b2.scale.set(1.45, .74, 1.45); lower.add(b2);
      for (const [pts, r] of LEG_STRANDS[front ? "FL" : "RL"]) lower.add(strand(mats.strand, pts.map(p => [p[0], p[1], p[2] * Math.sign(hip[2])]), r));
      lower.add(mesh(geos.footBones, mats.bone));
      const pad = mesh(geos.fatPad, mats.fat); lower.add(pad); parts["pad" + key] = pad;
    } else {
      upper.add(mesh(front ? geos.legUpperF : geos.legUpperR, mats.skin));
      lower.add(mesh(front ? geos.legLowerF : geos.legLowerR, mats.skin));
    }
    for (let i = 0; i < 4; i++) {
      const a = (i - 1.5) * .42;
      const n = mesh(geos.nail, mats.ivory); n.position.set(.05 + Math.cos(a) * .33, -.95, Math.sin(a) * .33); lower.add(n);
    }
    legs[key] = { upper, lower };
  }
  root.add(body);
  function pose(t, phase = null, o = {}) {
    const res = {};
    for (const key of Object.keys(legs)) {
      const p = legPose(phase, key);
      legs[key].upper.rotation.z = p.a + p.bend;
      legs[key].lower.rotation.z = -2 * p.bend;
      res[key] = p;
    }
    body.position.y = phase === null ? 0 : .035 * Math.sin(phase * TAU * 2);
    body.rotation.x = phase === null ? 0 : .012 * Math.sin(phase * TAU);
    const flap = (kind === 'anatomy' ? .55 : .18) + .1 * Math.sin(t * 1.4);
    parts.earL.rotation.y = flap; parts.earR.rotation.y = flap;
    parts.trunk.userData.update(trunkPoints(t, o.trunkSway || 0, o.curl || 0), .27, .085);
    if (parts.tail) parts.tail.rotation.x = .15 * Math.sin(t * 2);
    return res;
  }
  return { root, body, legs, parts, pose };
}

export function buildMouse(M, mats) {
  const { geos } = M;
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  body.add(mesh(geos.mouseBody, mats.fur));
  const tail = mesh(geos.mouseTail, mats.pink); tail.position.set(-.5, .3, 0); body.add(tail);
  for (const s of [1, -1]) {
    const e = mesh(new THREE.SphereGeometry(.045, 16, 12), mats.eye); e.position.set(.62, .45, .13 * s); body.add(e);
    const ein = mesh(new THREE.SphereGeometry(1, 16, 12), mats.pink); ein.scale.set(.015, .11, .09); ein.position.set(.43, .63, .16 * s); body.add(ein);
  }
  const nose = mesh(new THREE.SphereGeometry(.035, 12, 10), mats.pink); nose.position.set(.82, .32, 0); body.add(nose);
  const legs = [];
  for (const [x, z] of [[.3, .16], [.3, -.16], [-.3, .18], [-.3, -.18]]) {
    const g = new THREE.Group(); g.position.set(x, .22, z); root.add(g);
    g.add(mesh(geos.mouseLeg, mats.fur));
    legs.push({ g, side: Math.sign(z) });
  }
  function pose(t, drop = 0) {
    body.position.y = -.16 * drop;
    body.scale.set(1 + .08 * drop, 1 - .12 * drop, 1 + .1 * drop);
    legs.forEach(({ g, side }) => { g.rotation.x = side * 1.35 * drop; g.position.y = .22 - .12 * drop; });
    tail.rotation.y = .25 * Math.sin(t * 3);
  }
  return { root, pose };
}

// ---------------- Savanna ----------------
export function buildSavanna(mats, opts = {}) {
  const world = new THREE.Group();
  const groundMat = procedural(new THREE.MeshStandardMaterial({ color: 0xc19a55, roughness: 1 }), {
    color: `float n = snoise(vec3(vWorld.xz*.18, 0.)); float m = snoise(vec3(vWorld.xz*1.3, 4.));
      diffuseColor.rgb = mix(vec3(.62,.47,.26), vec3(.84,.68,.38), .5+.35*n+.15*m);`,
    height: `snoise(vec3(vWorld.xz*6., 1.))`, strength: .002
  });
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), groundMat);
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; world.add(ground);
  // grass blades (instanced, swaying)
  const blade = new THREE.BufferGeometry();
  const bp = [-.025, 0, 0, .025, 0, 0, -.018, .45, .02, .018, .45, .02, 0, 1, .08];
  blade.setAttribute("position", new THREE.Float32BufferAttribute(bp, 3));
  blade.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4]);
  blade.computeVertexNormals();
  const time = { value: 0 };
  const grassMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .9, side: THREE.DoubleSide });
  grassMat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = time;
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform float uTime;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vec4 wp = instanceMatrix * vec4(0.,0.,0.,1.);
        float sway = sin(uTime*1.7 + wp.x*.35 + wp.z*.2)*.5 + sin(uTime*3.1 + wp.x*1.3)*.2;
        transformed.x += sway * .14 * position.y * position.y;
        transformed.z += sway * .05 * position.y;`);
  };
  const N = opts.grass ?? 70000;
  const area = opts.area ?? [-30, 80, -14, 14];
  const grass = new THREE.InstancedMesh(blade, grassMat, N);
  grass.receiveShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), col = new THREE.Color();
  for (let i = 0; i < N; i++) {
    const cl = Math.floor(i / 9);
    const cx = lerp(area[0], area[1], hash(cl * 3.1)), cz = lerp(area[2], area[3], Math.pow(hash(cl * 7.7), .8));
    const x = cx + (hash(i * 1.3) - .5) * .5, z = cz + (hash(i * 2.9) - .5) * .5;
    let h = .45 + .75 * hash(i * 5.3);
    for (const [qx, qz, qr, qh] of (opts.clear ?? [])) {
      const d = Math.hypot(x - qx, z - qz);
      if (d < qr) h *= lerp(qh, 1, smooth(.55, 1, d / qr));
    }
    if (h < .2) h = 0;
    e.set((hash(i * 4.1) - .5) * .5, hash(i * 6.7) * TAU, (hash(i * 8.3) - .5) * .5);
    q.setFromEuler(e);
    m4.compose(new THREE.Vector3(x, 0, z), q, new THREE.Vector3((1 + hash(i) * .6) * Math.min(1, h * 1.6), h, 1));
    grass.setMatrixAt(i, m4);
    const k = hash(i * 9.1);
    col.setRGB(lerp(.74, .95, k), lerp(.56, .78, k), lerp(.25, .42, k * k));
    grass.setColorAt(i, col);
  }
  world.add(grass);
  // acacia trees
  const barkMat = new THREE.MeshStandardMaterial({ color: 0x5a4330, roughness: 1 });
  const leafMat = procedural(new THREE.MeshStandardMaterial({ color: 0x5f7a32, roughness: .95, flatShading: false }), {
    color: `diffuseColor.rgb *= .75 + .35*snoise(vObj*3.);`, height: `snoise(vObj*6.)`, strength: .004
  });
  function acacia(x, z, s, seed) {
    const g = new THREE.Group();
    const trunk = (a, b, r) => {
      const v = new THREE.Vector3().subVectors(b, a);
      const c = new THREE.Mesh(new THREE.CylinderGeometry(r * .7, r, v.length(), 8), barkMat);
      c.position.copy(a).addScaledVector(v, .5);
      c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize());
      c.castShadow = true; g.add(c);
    };
    const base = new THREE.Vector3(0, 0, 0), fork = new THREE.Vector3(.2, 3.2, 0);
    trunk(base, fork, .28);
    const tops = [];
    for (let i = 0; i < 4; i++) {
      const a = i / 4 * TAU + seed;
      const tip = new THREE.Vector3(fork.x + Math.cos(a) * 2.4, 5.2 + hash(seed + i) * .8, Math.sin(a) * 2.0);
      trunk(fork, tip, .14); tops.push(tip);
    }
    for (let i = 0; i < 7; i++) {
      const tip = tops[i % 4];
      const geo = new THREE.IcosahedronGeometry(1, 3);
      const p = geo.attributes.position;
      for (let k = 0; k < p.count; k++) {
        const v = new THREE.Vector3().fromBufferAttribute(p, k);
        const n = 1 + .18 * Math.sin(v.x * 5 + seed) * Math.sin(v.z * 4 + i);
        p.setXYZ(k, v.x * n, v.y * n, v.z * n);
      }
      geo.computeVertexNormals();
      const c = new THREE.Mesh(geo, leafMat);
      c.scale.set(2.2 + hash(seed + i * 3) * 1.2, .55, 1.9 + hash(seed + i * 5));
      c.position.set(tip.x + (hash(i + seed) - .5) * 1.5, tip.y + .3 + hash(i * 2 + seed) * .4, tip.z + (hash(i * 3 + seed) - .5) * 1.5);
      c.castShadow = true; g.add(c);
    }
    g.position.set(x, 0, z); g.scale.setScalar(s); world.add(g);
    return g;
  }
  const trees = [];
  for (const [x, z, s] of (opts.trees ?? [[-18, -26, 1.1], [14, -40, 1.3], [38, -30, 1.0], [62, -55, 1.4], [-45, -60, 1.2], [5, -90, 1.5], [90, -80, 1.3]])) trees.push(acacia(x, z, s, x * .37));
  // low hills on the horizon
  const hillMat = new THREE.MeshStandardMaterial({ color: 0x8aa0a8, roughness: 1 });
  for (let i = 0; i < 6; i++) {
    const h = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), hillMat);
    h.scale.set(60 + hash(i) * 60, 6 + hash(i + 3) * 8, 20);
    h.position.set(-150 + i * 70, -2, -220 - hash(i + 9) * 40);
    world.add(h);
  }
  return { world, time, trees, acacia };
}

export function makeLights(scene) {
  const hemi = new THREE.HemisphereLight(0xc9defa, 0xb48c58, 1.25);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1dc, 3.1);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  const c = sun.shadow.camera; c.left = -7; c.right = 7; c.top = 7; c.bottom = -7; c.near = 1; c.far = 60;
  sun.shadow.bias = -.0004; sun.shadow.normalBias = .03;
  scene.add(sun); scene.add(sun.target);
  const dir = new THREE.Vector3(-.45, 1, .55).normalize();
  return { hemi, sun, aim(x, y, z) { sun.target.position.set(x, y, z); sun.position.set(x + dir.x * 25, y + dir.y * 25, z + dir.z * 25); } };
}

// ---------------- Painted sky (2D) ----------------
let _clouds = null;
function cloudSprites() {
  if (_clouds) return _clouds;
  _clouds = [];
  for (let n = 0; n < 4; n++) {
    const c = document.createElement("canvas"); c.width = 700; c.height = 320;
    const x = c.getContext("2d");
    x.filter = "blur(3px)";
    const puffs = [];
    for (let k = 0; k < 26; k++) {
      const u = hash(n * 31 + k * 1.7);
      const px = 120 + u * 460, base = 250;
      const dome = Math.sin(u * Math.PI);
      const r = 30 + 55 * dome * (.6 + .4 * hash(n + k * 5.3));
      const py = base - r * .55 - dome * 70 * hash(n * 7 + k);
      puffs.push([px, Math.min(py, base - r * .4), r]);
    }
    puffs.sort((a, b) => b[1] - a[1]);
    for (const [px, py, r] of puffs) {          // shaded underside first
      const g = x.createRadialGradient(px, py + r * .35, r * .2, px, py + r * .2, r * 1.05);
      g.addColorStop(0, "rgba(196,212,228,1)"); g.addColorStop(1, "rgba(196,212,228,0)");
      x.fillStyle = g; x.beginPath(); x.arc(px, py + r * .2, r * 1.05, 0, TAU); x.fill();
    }
    for (const [px, py, r] of puffs) {          // sunlit tops
      const g = x.createRadialGradient(px - r * .3, py - r * .45, r * .05, px, py, r);
      g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.6, "rgba(250,252,255,.95)"); g.addColorStop(1, "rgba(236,243,250,0)");
      x.fillStyle = g; x.beginPath(); x.arc(px, py, r, 0, TAU); x.fill();
    }
    x.filter = "none";
    x.globalCompositeOperation = "destination-out";
    const fb = x.createLinearGradient(0, 230, 0, 300); fb.addColorStop(0, "rgba(0,0,0,0)"); fb.addColorStop(1, "rgba(0,0,0,1)");
    x.fillStyle = fb; x.fillRect(0, 230, 700, 90);
    _clouds.push(c);
  }
  return _clouds;
}
export function paintSky(ctx, W, H, t, horizonY, opts = {}) {
  const g = ctx.createLinearGradient(0, 0, 0, horizonY);
  g.addColorStop(0, "#2f7fd0"); g.addColorStop(.6, "#79b6e6"); g.addColorStop(1, "#d9ecf3");
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const sx = W * (opts.sunX ?? .22), sy = H * (opts.sunY ?? .02);
  const glow = ctx.createRadialGradient(sx, sy, 0, sx, sy, Math.max(W, H) * .55);
  glow.addColorStop(0, "rgba(255,250,225,1)"); glow.addColorStop(.12, "rgba(255,244,205,.75)"); glow.addColorStop(1, "rgba(255,240,200,0)");
  ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
  const S = Math.min(W, H) / 1080;
  const sprites = cloudSprites();
  for (let i = 0; i < 8; i++) {
    const span = W + 900 * S;
    const cx = ((hash(i * 4.3) * span + t * (8 + hash(i) * 8) * S) % span) - 450 * S;
    const cy = horizonY * (.1 + .72 * hash(i * 2.2));
    const sc = (.55 + hash(i * 6.1) * .7) * S * (1.25 - .6 * cy / horizonY);
    const sp = sprites[i % sprites.length];
    ctx.drawImage(sp, cx - sp.width * sc / 2, cy - sp.height * sc * .7, sp.width * sc, sp.height * sc);
  }
  for (let i = 0; i < 0; i++) {
    const span = W + 800 * S;
    const cx = ((hash(i * 4.3) * span + t * (6 + hash(i) * 6) * S) % span) - 400 * S;
    const cy = horizonY * (.12 + .7 * hash(i * 2.2));
    const sc = (.6 + hash(i * 6.1) * .8) * S * (1.2 - .5 * cy / horizonY);
    for (let k = 0; k < 9; k++) {
      const px = cx + (k - 4) * 42 * sc + (hash(i * 9 + k) - .5) * 30 * sc;
      const r = (40 + 46 * Math.sin((k + .5) / 9 * Math.PI) + hash(k + i) * 20) * sc;
      const py = cy - r * .35;
      const cg = ctx.createRadialGradient(px - r * .25, py - r * .35, r * .1, px, py, r);
      cg.addColorStop(0, "rgba(255,255,255,1)"); cg.addColorStop(.7, "rgba(246,249,252,.97)"); cg.addColorStop(1, "rgba(214,226,238,.0)");
      ctx.fillStyle = cg; ctx.beginPath(); ctx.arc(px, py, r, 0, TAU); ctx.fill();
    }
    ctx.fillStyle = "rgba(205,220,235,.55)";
    ctx.beginPath(); ctx.ellipse(cx, cy + 6 * sc, 200 * sc, 16 * sc, 0, 0, TAU); ctx.fill();
  }
  const hz = ctx.createLinearGradient(0, horizonY - 120 * S, 0, horizonY);
  hz.addColorStop(0, "rgba(230,240,240,0)"); hz.addColorStop(1, "rgba(236,238,228,.85)");
  ctx.fillStyle = hz; ctx.fillRect(0, horizonY - 120 * S, W, 120 * S);
}
export function paintRays(ctx, W, H, t, opts = {}) {
  const sx = W * (opts.sunX ?? .22), sy = H * (opts.sunY ?? .02), R = Math.hypot(W, H);
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  for (let i = 0; i < 14; i++) {
    const a = .25 + i * .11 + .02 * Math.sin(t * .4 + i);
    const w = .025 + .03 * hash(i * 3.3);
    const al = (.06 + .08 * hash(i * 1.7)) * (opts.strength ?? 1) * (.8 + .2 * Math.sin(t * .7 + i * 2));
    const gr = ctx.createLinearGradient(sx, sy, sx + Math.cos(a) * R, sy + Math.sin(a) * R);
    gr.addColorStop(0, `rgba(255,248,220,${al})`); gr.addColorStop(.7, "rgba(255,248,220,0)");
    ctx.fillStyle = gr;
    ctx.beginPath(); ctx.moveTo(sx, sy);
    ctx.lineTo(sx + Math.cos(a - w) * R, sy + Math.sin(a - w) * R);
    ctx.lineTo(sx + Math.cos(a + w) * R, sy + Math.sin(a + w) * R);
    ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
// Blurred foreground grass, like a long lens close to the ground.
let _fg = null;
export function paintForegroundGrass(ctx, W, H, t, opts = {}) {
  const top = H * (opts.top ?? .84), k = 5, reach = top - (H - top) * .9;
  if (!_fg || _fg.W !== W || _fg.top !== top) {
    const c = document.createElement("canvas"); c.width = Math.ceil(W / k) + 20; c.height = Math.ceil((H - reach) / k) + 4;
    const x = c.getContext("2d"); x.scale(1 / k, 1 / k); x.translate(0, -reach);
    paintGrassStrokes(x, W, H, top);
    _fg = { c, W, top, reach };
  }
  const sway = Math.sin(t * 1.3) * 6;
  ctx.save(); ctx.imageSmoothingQuality = "high"; ctx.globalAlpha = opts.alpha ?? 1;
  ctx.drawImage(_fg.c, -40 + sway, _fg.reach, W + 80, H - _fg.reach + 20);
  ctx.restore();
}
function paintGrassStrokes(ctx, W, H, top) {
  const S = W / 1080, t = 0;
  ctx.save();
  const g = ctx.createLinearGradient(0, top, 0, H);
  g.addColorStop(0, "rgba(176,132,62,0)"); g.addColorStop(.35, "rgba(160,118,52,.85)"); g.addColorStop(1, "rgba(120,86,38,1)");
  ctx.fillStyle = g; ctx.fillRect(0, top, W, H - top);
  for (let i = 0; i < 170; i++) {
    const x = hash(i * 3.7) * W, base = H + 20, h = (H - top) * (.6 + 1.2 * Math.pow(hash(i * 5.1), 1.5));
    const sway = Math.sin(t * 1.6 + i) * 18 * S;
    const k = hash(i * 7.3);
    ctx.strokeStyle = `rgba(${Math.round(lerp(150, 236, k))},${Math.round(lerp(108, 190, k))},${Math.round(lerp(48, 100, k))},.85)`;
    ctx.lineWidth = (4 + 7 * hash(i)) * S;
    ctx.beginPath(); ctx.moveTo(x, base);
    ctx.quadraticCurveTo(x + sway * .4, base - h * .5, x + sway + (hash(i * 9) - .5) * 40 * S, base - h);
    ctx.stroke();
  }
  ctx.restore();
}

// ---------------- Renderer ----------------
export function makeRenderer(W, H, o = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: o.aa ?? true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.setClearColor(0x000000, 0);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  return renderer;
}
