// Builds every organic mesh for the 3D elephant film from signed distance
// fields, using surface nets, and writes compact binaries for the page.
// Units are metres. Elephant: x forward, y up, z to its left. Ground at y = 0.
import fs from "node:fs";
import path from "node:path";

const OUT = new URL("./models/", import.meta.url).pathname;
fs.mkdirSync(OUT, { recursive: true });

// ---------- SDF primitives ----------
const len = (x, y, z) => Math.sqrt(x*x + y*y + z*z);
function ell(px, py, pz, cx, cy, cz, rx, ry, rz) {
  const x = px - cx, y = py - cy, z = pz - cz;
  const k0 = len(x/rx, y/ry, z/rz), k1 = len(x/(rx*rx), y/(ry*ry), z/(rz*rz));
  return k1 === 0 ? -Math.min(rx, ry, rz) : k0*(k0 - 1)/k1;
}
function rcone(px, py, pz, a, b, r1, r2) {
  const bax = b[0]-a[0], bay = b[1]-a[1], baz = b[2]-a[2];
  const l2 = bax*bax + bay*bay + baz*baz, rr = r1 - r2, a2 = l2 - rr*rr, il2 = 1/l2;
  const pax = px-a[0], pay = py-a[1], paz = pz-a[2];
  const y = pax*bax + pay*bay + paz*baz, z = y - l2;
  const xx = pax*l2 - bax*y, xy = pay*l2 - bay*y, xz = paz*l2 - baz*y;
  const x2 = xx*xx + xy*xy + xz*xz, y2 = y*y*l2, z2 = z*z*l2;
  const k = Math.sign(rr)*rr*rr*x2;
  if (Math.sign(z)*a2*z2 > k) return Math.sqrt(x2 + z2)*il2 - r2;
  if (Math.sign(y)*a2*y2 < k) return Math.sqrt(x2 + y2)*il2 - r1;
  return (Math.sqrt(x2*a2*il2) + y*rr)*il2 - r1;
}
function cyl(px, py, pz, cx, cy, cz, r, h, round = 0) {
  const dx = Math.hypot(px-cx, pz-cz) - r + round, dy = Math.abs(py-cy) - h + round;
  return Math.min(Math.max(dx, dy), 0) + Math.hypot(Math.max(dx, 0), Math.max(dy, 0)) - round;
}
function smin(a, b, k) { const h = Math.max(k - Math.abs(a-b), 0)/k; return Math.min(a, b) - h*h*k*.25; }
function smax(a, b, k) { return -smin(-a, -b, k); }
const sminAll = (k, ...d) => d.reduce((a, b) => smin(a, b, k));
// chain of tapered segments through points with radii
function chain(px, py, pz, pts, rads) {
  let d = 1e9;
  for (let i = 0; i < pts.length - 1; i++) d = Math.min(d, rcone(px, py, pz, pts[i], pts[i+1], rads[i], rads[i+1]));
  return d;
}
// Worley F1 with deterministic jitter
function hash3(x, y, z) {
  let h = (x*374761393 + y*668265263 + z*2147483647) | 0;
  h = (h ^ (h >>> 13)) * 1274126177 | 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function worley(px, py, pz, jitter = .8) {
  const ix = Math.floor(px), iy = Math.floor(py), iz = Math.floor(pz);
  let best = 1e9;
  for (let k = -1; k <= 1; k++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
    const cx = ix+i, cy = iy+j, cz = iz+k;
    const fx = cx + .5 + jitter*(hash3(cx, cy, cz) - .5);
    const fy = cy + .5 + jitter*(hash3(cx+17, cy+5, cz+3) - .5);
    const fz = cz + .5 + jitter*(hash3(cx+7, cy+31, cz+11) - .5);
    const d = len(px-fx, py-fy, pz-fz);
    if (d < best) best = d;
  }
  return best;
}

// ---------- Surface nets ----------
function surfaceNets(f, min, max, h) {
  const nx = Math.ceil((max[0]-min[0])/h) + 1, ny = Math.ceil((max[1]-min[1])/h) + 1, nz = Math.ceil((max[2]-min[2])/h) + 1;
  const F = new Float32Array(nx*ny*nz);
  const I = (i, j, k) => i + nx*(j + ny*k);
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++)
    F[I(i, j, k)] = f(min[0] + i*h, min[1] + j*h, min[2] + k*h);
  const cx = nx-1, cy = ny-1, cz = nz-1;
  const CV = new Int32Array(cx*cy*cz).fill(-1);
  const C = (i, j, k) => i + cx*(j + cy*k);
  const pos = [];
  const corners = [[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]];
  const edges = [];
  for (let c = 0; c < 8; c++) for (const bit of [1, 2, 4]) if (!(c & bit)) edges.push([c, c | bit]);
  const v = new Float32Array(8);
  for (let k = 0; k < cz; k++) for (let j = 0; j < cy; j++) for (let i = 0; i < cx; i++) {
    let mask = 0;
    for (let c = 0; c < 8; c++) { v[c] = F[I(i + corners[c][0], j + corners[c][1], k + corners[c][2])]; if (v[c] < 0) mask |= 1 << c; }
    if (mask === 0 || mask === 255) continue;
    let sx = 0, sy = 0, sz = 0, n = 0;
    for (const [a, b] of edges) {
      if ((v[a] < 0) === (v[b] < 0)) continue;
      const t = v[a]/(v[a] - v[b]);
      sx += corners[a][0] + t*(corners[b][0]-corners[a][0]);
      sy += corners[a][1] + t*(corners[b][1]-corners[a][1]);
      sz += corners[a][2] + t*(corners[b][2]-corners[a][2]);
      n++;
    }
    CV[C(i, j, k)] = pos.length/3;
    pos.push(min[0] + (i + sx/n)*h, min[1] + (j + sy/n)*h, min[2] + (k + sz/n)*h);
  }
  const idx = [];
  const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (flip) idx.push(a, c, b, a, d, c); else idx.push(a, b, c, a, c, d); };
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const inside = F[I(i, j, k)] < 0;
    if (i < cx && j > 0 && k > 0 && j < ny && k < nz && (F[I(i+1, j, k)] < 0) !== inside)
      quad(CV[C(i, j-1, k-1)], CV[C(i, j, k-1)], CV[C(i, j, k)], CV[C(i, j-1, k)], !inside);
    if (j < cy && i > 0 && k > 0 && (F[I(i, j+1, k)] < 0) !== inside)
      quad(CV[C(i-1, j, k-1)], CV[C(i-1, j, k)], CV[C(i, j, k)], CV[C(i, j, k-1)], !inside);
    if (k < cz && i > 0 && j > 0 && (F[I(i, j, k+1)] < 0) !== inside)
      quad(CV[C(i-1, j-1, k)], CV[C(i, j-1, k)], CV[C(i, j, k)], CV[C(i-1, j, k)], !inside);
  }
  // normals from the field gradient; orient each triangle to match
  const nrm = new Float32Array(pos.length), e = h*.5;
  for (let q = 0; q < pos.length; q += 3) {
    const [x, y, z] = [pos[q], pos[q+1], pos[q+2]];
    let gx = f(x+e, y, z) - f(x-e, y, z), gy = f(x, y+e, z) - f(x, y-e, z), gz = f(x, y, z+e) - f(x, y, z-e);
    const l = len(gx, gy, gz) || 1;
    nrm[q] = gx/l; nrm[q+1] = gy/l; nrm[q+2] = gz/l;
  }
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t]*3, b = idx[t+1]*3, c = idx[t+2]*3;
    const ux = pos[b]-pos[a], uy = pos[b+1]-pos[a+1], uz = pos[b+2]-pos[a+2];
    const wx = pos[c]-pos[a], wy = pos[c+1]-pos[a+1], wz = pos[c+2]-pos[a+2];
    const tx = uy*wz - uz*wy, ty = uz*wx - ux*wz, tz = ux*wy - uy*wx;
    if (tx*(nrm[a]+nrm[b]+nrm[c]) + ty*(nrm[a+1]+nrm[b+1]+nrm[c+1]) + tz*(nrm[a+2]+nrm[b+2]+nrm[c+2]) < 0) {
      const s = idx[t+1]; idx[t+1] = idx[t+2]; idx[t+2] = s;
    }
  }
  return { pos: new Float32Array(pos), nrm, idx: new Uint32Array(idx) };
}

const manifest = {};
function save(name, f, min, max, h) {
  const t0 = Date.now();
  const m = surfaceNets(f, min, max, h);
  const buf = Buffer.concat([Buffer.from(m.pos.buffer), Buffer.from(m.nrm.buffer), Buffer.from(m.idx.buffer)]);
  fs.writeFileSync(path.join(OUT, name + ".bin"), buf);
  manifest[name] = { verts: m.pos.length/3, tris: m.idx.length/3 };
  console.log(name, manifest[name], (Date.now() - t0) + "ms");
}

// ---------- Elephant ----------
const HIPS = { FL: [1.05, 1.95, .5], FR: [1.05, 1.95, -.5], RL: [-1.3, 2.0, .5], RR: [-1.3, 2.0, -.5] };
function elephantBody(x, y, z) {
  const az = Math.abs(z);
  const torso = ell(x, y, z, .1, 2.2, 0, 1.8, 1.0, .98);
  const shoulder = ell(x, y, z, .95, 2.45, 0, 1.0, .88, .9);
  const withers = ell(x, y, z, .8, 2.9, 0, .7, .38, .6);
  const rump = ell(x, y, z, -1.25, 2.35, 0, .85, .95, .88);
  const hip = ell(x, y, z, -1.15, 2.82, 0, .6, .38, .55);
  const belly = ell(x, y, z, 0, 1.78, 0, 1.35, .55, .9);
  const fthigh = ell(x, y, az, 1.05, 1.72, .5, .5, .75, .4);
  const rthigh = ell(x, y, az, -1.3, 1.78, .5, .58, .82, .43);
  const neck = rcone(x, y, z, [1.4, 2.55, 0], [2.0, 2.68, 0], .8, .7);
  const head = ell(x, y, z, 2.25, 2.78, 0, .62, .85, .62);
  const brow = ell(x, y, z, 2.42, 3.18, 0, .46, .4, .5);
  const jaw = ell(x, y, z, 2.32, 2.25, 0, .5, .45, .46);
  const trunkBase = rcone(x, y, z, [2.68, 2.62, 0], [2.95, 2.02, 0], .37, .29);
  const temple = ell(x, y, az, 2.38, 2.88, .48, .25, .22, .12); // slight temple hollow is carved below
  let d = sminAll(.32, torso, shoulder, withers, rump, hip, belly, fthigh, rthigh, neck, head, brow, jaw, trunkBase);
  d = smax(d, -ell(x, y, az, 2.42, 2.82, .66, .2, .18, .12), .08) ; // temple hollow
  // backbone ridge
  d = smin(d, rcone(x, y, z, [-1.6, 2.95, 0], [.9, 3.12, 0], .14, .16) + .02, .25);
  return d + 0*temple;
}
save("eleBody", elephantBody, [-2.4, .85, -1.25], [3.25, 3.75, 1.25], .028);

// legs: pivot at the hip (upper) and at the knee (lower); y down the leg
save("legUpperF", (x, y, z) => smin(rcone(x, y, z, [0, .15, 0], [0, -.95, 0], .42, .3), ell(x, y, z, 0, -.95, 0, .32, .3, .3), .1), [-.5, -1.3, -.5], [.5, .6, .5], .02);
save("legUpperR", (x, y, z) => smin(rcone(x, y, z, [0, .15, 0], [0, -1.0, 0], .47, .32), ell(x, y, z, 0, -1.0, 0, .34, .3, .32), .1), [-.55, -1.35, -.55], [.55, .65, .55], .02);
function lowerLeg(x, y, z, L) {
  const shin = rcone(x, y, z, [0, .05, 0], [.02, -L + .2, 0], .3, .27);
  const foot = cyl(x, y, z, .05, -L + .12, 0, .34, .12, .06);
  const flare = ell(x, y, z, .05, -L + .2, 0, .36, .16, .35);
  return sminAll(.12, shin, foot, flare);
}
save("legLowerF", (x, y, z) => lowerLeg(x, y, z, 1.0), [-.45, -1.05, -.45], [.5, .4, .45], .018);
save("legLowerR", (x, y, z) => lowerLeg(x, y, z, 1.0), [-.45, -1.05, -.45], [.5, .4, .45], .018);
save("nail", (x, y, z) => ell(x, y, z, 0, 0, 0, .055, .05, .065), [-.08, -.08, -.08], [.08, .08, .08], .008);
// ear, left side: lies in the x-y plane, cupped
save("ear", (x, y, z) => {
  const zz = z - .09*((x + .4)*(x + .4)) - .05*((y + .3)*(y + .3));
  const lobe1 = ell(x, y, zz, -.45, -.3, 0, .62, .82, .045);
  const lobe2 = ell(x, y, zz, -.2, .08, 0, .45, .38, .045);
  const lobe3 = ell(x, y, zz, -.3, -.95, 0, .28, .32, .04);
  const root = ell(x, y, zz, 0, -.25, 0, .12, .45, .09);
  return sminAll(.12, lobe1, lobe2, lobe3, root);
}, [-1.2, -1.45, -.25], [.25, .65, .25], .018);
save("tusk", (x, y, z) => chain(x, y, z, [[0,0,0],[.22,-.2,.04],[.52,-.27,.08],[.82,-.12,.08],[.98,.06,.05]], [.09,.085,.07,.045,.012]), [-.15, -.45, -.15], [1.1, .2, .25], .01);
save("tail", (x, y, z) => smin(chain(x, y, z, [[0,0,0],[-.12,-.5,0],[-.16,-1.05,0]], [.07,.045,.03]), ell(x, y, z, -.17, -1.15, 0, .05, .14, .05), .04), [-.3, -1.35, -.12], [.12, .1, .12], .012);

// ---------- Bones (generic long bone, length 1 along y from 0 to -1) ----------
save("longBone", (x, y, z) => {
  const shaft = rcone(x, y, z, [0, -.12, 0], [0, -.88, 0], .095, .085);
  const top1 = ell(x, y, z, -.06, -.07, 0, .12, .09, .13), top2 = ell(x, y, z, .07, -.06, 0, .1, .08, .12);
  const bot1 = ell(x, y, z, -.05, -.93, .05, .1, .08, .09), bot2 = ell(x, y, z, .05, -.93, -.05, .1, .08, .09);
  return sminAll(.06, shaft, top1, top2, bot1, bot2);
}, [-.25, -1.1, -.25], [.25, .1, .25], .008);
save("smallBone", (x, y, z) => smin(rcone(x, y, z, [0, 0, 0], [0, -1, 0], .22, .18), smin(ell(x, y, z, 0, 0, 0, .3, .2, .3), ell(x, y, z, 0, -1, 0, .26, .18, .26), .1), .1), [-.4, -1.3, -.4], [.4, .3, .4], .02);
save("vertebra", (x, y, z) => sminAll(.03, cyl(x, y, z, 0, 0, 0, .12, .07, .03), rcone(x, y, z, [0, 0, 0], [0, .28, 0], .05, .025), rcone(x, y, z, [0, 0, -.02], [0, .02, .2], .04, .02), rcone(x, y, z, [0, 0, .02], [0, .02, -.2], .04, .02)), [-.2, -.15, -.3], [.2, .35, .3], .012);
save("skull", (x, y, z) => {
  // elephant skull in head coordinates (centre ~ head centre), cut open at z = 0
  const az = Math.abs(z);
  let d = sminAll(.18,
    ell(x, y, z, 0, .25, 0, .55, .62, .5),          // cranium dome
    ell(x, y, z, .25, -.1, 0, .42, .55, .42),       // face
    ell(x, y, az, .32, -.45, .22, .16, .32, .14),   // tusk sockets
    ell(x, y, z, -.05, -.55, 0, .32, .25, .3));     // jaw
  d = smax(d, -ell(x, y, az, .38, .05, .44, .14, .12, .2), .05); // eye orbit
  const inner = d + .045;
  const cells = worley(x*11, y*11, z*11, .7)/11 - .036;  // air cells
  d = smax(d, -smax(inner, -cells, .01), .008);
  return smax(d, z, .004); // open the near half
}, [-.7, -.95, -.65], [.85, 1.0, .05], .0085);
save("spongyDisk", (x, y, z) => {
  const disk = cyl(x, y, z, 0, 0, 0, 1, .16, .03);
  const holes = worley(x*7, y*7, z*7, .8)/7 - .05;
  const core = Math.hypot(x, z) - .84;
  return smax(disk, -smax(-holes, core, .02), .015);
}, [-1.05, -.22, -1.05], [1.05, .22, 1.05], .012);

// ---------- Mouse (metres, body ~0.1; scaled in the page) ----------
save("mouseBody", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.06,
    ell(x, y, z, 0, .33, 0, .5, .3, .28), ell(x, y, z, -.22, .3, 0, .36, .29, .31),
    ell(x, y, z, .48, .38, 0, .25, .21, .2), rcone(x, y, z, [.6, .37, 0], [.8, .32, 0], .13, .045),
    ell(x, y, az, .4, .62, .15, .035, .15, .13));
}, [-.65, .0, -.4], [.9, .82, .4], .009);
save("mouseLeg", (x, y, z) => smin(rcone(x, y, z, [0, 0, 0], [0, -.2, 0], .05, .032), ell(x, y, z, .03, -.21, 0, .06, .025, .035), .02), [-.1, -.28, -.1], [.12, .08, .1], .006);
save("mouseTail", (x, y, z) => chain(x, y, z, [[0,0,0],[-.3,-.05,0],[-.6,-.2,.05],[-.85,-.28,.12],[-1.05,-.26,.2]], [.035,.03,.024,.018,.01]), [-1.15, -.4, -.1], [.08, .08, .3], .008);

// ---------- Blue whale (metres, length ~25) ----------
save("whale", (x, y, z) => {
  const az = Math.abs(z);
  const body = sminAll(.9,
    ell(x, y, z, 3.0, 0, 0, 3.3, 1.45, 1.9), ell(x, y, z, 8, .1, 0, 5, 2.0, 2.1),
    ell(x, y, z, 14, 0, 0, 5, 1.6, 1.7), ell(x, y, z, 19, .05, 0, 4, .95, 1.0),
    ell(x, y, z, 22.6, .05, 0, 2.1, .45, .48));
  const fluke = ell(x, y, z, 24.2, .05, 0, 1.05, .12, 3.0);
  const flipper = ell(x, y, az, 6.5, -1.1, 2.0, 1.7, .14, .55);
  const dorsal = ell(x, y, z, 18.4, .95, 0, .55, .35, .08);
  return sminAll(.35, body, fluke, flipper, dorsal);
}, [-.6, -2.4, -3.4], [25.6, 2.5, 3.4], .1);

fs.writeFileSync(path.join(OUT, "models.json"), JSON.stringify({ hips: HIPS, meshes: manifest }, null, 1));
