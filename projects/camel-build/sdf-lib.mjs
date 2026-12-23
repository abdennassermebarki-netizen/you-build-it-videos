// Builds every organic mesh for the 3D elephant film from signed distance
// fields, using surface nets, and writes compact binaries for the page.
// Units are metres. Elephant: x forward, y up, z to its left. Ground at y = 0.
import fs from "node:fs";
import path from "node:path";

let OUT = null;
export function setOut(d){ OUT = d; fs.mkdirSync(OUT,{recursive:true}); }
export function writeManifest(extra={}){ fs.writeFileSync(path.join(OUT,"models.json"), JSON.stringify({...extra, meshes: manifest}, null, 1)); }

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


export { len, ell, rcone, cyl, smin, smax, sminAll, chain, worley, hash3, surfaceNets, save, manifest };
