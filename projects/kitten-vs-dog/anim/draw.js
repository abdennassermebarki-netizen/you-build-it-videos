// Cel-shading toolkit: every shape is a polygon, so groups can share one outline.
import { createRng, clamp, lerp } from "/core/runtime/motion.js";
export { clamp, lerp };
export const S = { ctx: null, ink: false, t: 0 };
export const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const mix = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
export const LINE = "#33221c";

export function smooth(pts, closed = true, n = 7) {
  const o = [], L = pts.length, g = (i) => closed ? pts[(i + L) % L] : pts[clamp(i, 0, L - 1)];
  for (let i = 0; i < (closed ? L : L - 1); i++) {
    const [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)];
    for (let j = 0; j < n; j++) {
      const t = j / n, f = (k) => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t * t * t);
      o.push([f(0), f(1)]);
    }
  }
  if (!closed) o.push(pts[L - 1]);
  return o;
}
export function orient(p) {
  let a = 0; for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length]; a += p[i][0] * q[1] - q[0] * p[i][1]; }
  return a < 0 ? p.slice().reverse() : p;
}
export const ell = (x, y, rx, ry, rot = 0, n = 30) => Array.from({ length: n }, (_, i) => {
  const a = i / n * Math.PI * 2, u = Math.cos(a) * rx, v = Math.sin(a) * ry;
  return [x + u * Math.cos(rot) - v * Math.sin(rot), y + u * Math.sin(rot) + v * Math.cos(rot)];
});
// A limb: smooth centre line with changing thickness. .at(s, r) gives a point on its surface.
export function tube(pts, rad, n = 8) {
  const c = smooth(pts, false, n), N = c.length, l = [], r = [];
  const R = (s) => { const k = s * (rad.length - 1), i = Math.min(rad.length - 2, Math.floor(k)); const u = k - i; return lerp(rad[i], rad[i + 1], u * u * (3 - 2 * u)); };
  const nr = (i) => { const a = c[Math.max(0, i - 1)], b = c[Math.min(N - 1, i + 1)], d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / d, (b[0] - a[0]) / d]; };
  for (let i = 0; i < N; i++) { const q = nr(i), w = R(i / (N - 1)); l.push([c[i][0] + q[0] * w, c[i][1] + q[1] * w]); r.push([c[i][0] - q[0] * w, c[i][1] - q[1] * w]); }
  const cap = (i, sgn) => { const q = nr(i), w = R(i / (N - 1)), a0 = Math.atan2(q[1], q[0]); return Array.from({ length: 7 }, (_, j) => { const a = a0 + (sgn > 0 ? -1 : 1) * 0 - (j + 1) / 8 * Math.PI + (sgn > 0 ? 0 : Math.PI); return [c[i][0] + Math.cos(a) * w, c[i][1] + Math.sin(a) * w]; }); };
  const p = orient([...l, ...cap(N - 1, 1), ...r.reverse(), ...cap(0, -1)]);
  p.at = (s, v) => { const i = Math.round(clamp(s) * (N - 1)), q = nr(i), w = R(s) * v; return [c[i][0] + q[0] * w, c[i][1] + q[1] * w]; };
  return p;
}
// Turn a smooth outline into fur: soft overlapping clumps that rise, lean and drop back.
export function fur(poly, { step = 30, len = 14, lean = .8, seed = 1, sway = 2, skip = .15, from = 0, to = 1 } = {}) {
  const p = orient(poly), n = p.length, r = createRng(seed), o = [], cum = [0];
  for (let i = 0; i < n; i++) { const b = p[(i + 1) % n]; cum.push(cum[i] + Math.hypot(b[0] - p[i][0], b[1] - p[i][1])); }
  const T = cum[n]; let seg = 0;
  const at = (d) => { while (seg < n - 1 && cum[seg + 1] < d) seg++; while (seg > 0 && cum[seg] > d) seg--; const a = p[seg], b = p[(seg + 1) % n], L = cum[seg + 1] - cum[seg] || 1, k = (d - cum[seg]) / L; return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), (b[0] - a[0]) / L, (b[1] - a[1]) / L]; };
  const count = Math.max(3, Math.round(T / (step * 1.5))), w = Array.from({ length: count }, () => .55 + r() * .9), W = w.reduce((a, b) => a + b, 0); let d = 0;
  for (let c = 0; c < count; c++) {
    const cw = w[c] / W * T, q = (d + cw / 2) / T, on = r() > skip && q >= from && q <= to, h = on ? len * (.6 + .7 * r()) : 0, ph = Math.sin(S.t * 4 + c * .9 + seed) * sway * (on ? 1 : 0), m = on ? 7 : 5;
    for (let i = 0; i < m; i++) { const u = i / m, [x, y, tx, ty] = at(d + cw * u), out = h * Math.pow(u, 1.5), al = (h * lean * .9 + ph) * u * u; o.push([x + ty * out + tx * al, y - tx * out + ty * al]); }
    if (on) { const [x, y, tx, ty] = at(d + cw * .995); o.push([x + ty * h * 1.08 + tx * (h * lean * 1.25 + ph), y - tx * h * 1.08 + ty * (h * lean * 1.25 + ph)]); const b = at(Math.min(T, d + cw * 1.06)); o.push([b[0] + b[3] * h * .12, b[1] - b[2] * h * .12]); }
    d += cw;
  }
  return o;
}
export const xf = (p, x, y, s = 1, rot = 0, fx = 1) => { const c = Math.cos(rot), n = Math.sin(rot), o = p.map(([a, b]) => { a *= s * fx; b *= s; return [x + a * c - b * n, y + a * n + b * c]; }); return o; };
export function hull(p) { p = p.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const f = (q) => { const o = []; for (const c of q) { while (o.length > 1 && (o.at(-1)[0] - o.at(-2)[0]) * (c[1] - o.at(-2)[1]) - (o.at(-1)[1] - o.at(-2)[1]) * (c[0] - o.at(-2)[0]) <= 0) o.pop(); o.push(c); } o.pop(); return o; }; return [...f(p), ...f(p.reverse())]; }
export function trace(polys) { const c = S.ctx; c.beginPath(); for (const p of polys) { p.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); } }
const lum = (col) => { const m = /^#(..)(..)(..)/.exec(col); return m ? (parseInt(m[1], 16) * .3 + parseInt(m[2], 16) * .59 + parseInt(m[3], 16) * .11) : 128; };
export const C = (col, forceDark) => S.ink ? (forceDark || lum(col) < 100 ? "#0b0b0b" : "#ffffff") : col;

// Paint a group of polygons as one cel: shared outline, patches, one hard shadow tone.
export function cel(polys, { fill, shade = "rgba(120,92,110,.36)", sh = [-9, -13], patches = [], lw = 2.4, line = LINE, noShade = [] } = {}) {
  const c = S.ctx; polys = polys.map(orient); c.lineJoin = "round"; c.lineCap = "round";
  if (lw) { trace(polys); c.strokeStyle = C(line, 1); c.lineWidth = lw * 2 * (S.ink ? 2.2 : 1); c.stroke(); }
  trace(polys); c.fillStyle = C(fill); c.fill();
  c.save(); trace(polys); c.clip();
  for (const q of patches) { trace([orient(q.p)]); c.fillStyle = C(q.c); c.fill(); }
  polys.forEach((p, i) => {
    if (noShade.includes(i) || !shade) return;
    c.save(); trace([p]); c.clip(); c.beginPath(); c.rect(-4000, -4000, 9000, 9000);
    p.forEach((q, j) => j ? c.lineTo(q[0] + sh[0], q[1] + sh[1]) : c.moveTo(q[0] + sh[0], q[1] + sh[1])); c.closePath();
    c.fillStyle = S.ink ? "#0b0b0b" : shade; if (!S.ink || i === 0) c.fill("evenodd"); c.restore();
  });
  c.restore();
}
export function stroke(pts, w, col = LINE, closed = false) {
  const c = S.ctx; c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); if (closed) c.closePath();
  c.strokeStyle = S.ink ? "#0b0b0b" : col; c.lineWidth = w * (S.ink ? 1.6 : 1); c.lineCap = "round"; c.lineJoin = "round"; c.stroke();
}
export const fillp = (p, col, dark) => { trace([p]); S.ctx.fillStyle = C(col, dark); S.ctx.fill(); };
export function clipTo(polys, fn) { S.ctx.save(); trace(polys.map(orient)); S.ctx.clip(); fn(); S.ctx.restore(); }
// Hard-edged fur marks inside a shape: small leaf shapes following a direction.
export function marks(n, seed, box, dir, size, col) {
  const r = createRng(seed), c = S.ctx; c.fillStyle = S.ink ? "#0b0b0b" : col; c.beginPath();
  for (let i = 0; i < n; i++) {
    const x = lerp(box[0], box[2], r()), y = lerp(box[1], box[3], r()), a = dir(x, y) + (r() - .5) * .5 + Math.sin(S.t * 2.2 + x * .02 + y * .013) * .05, h = size * (.6 + .9 * r()), w = h * (.1 + .07 * r()), cs = Math.cos(a), sn = Math.sin(a);
    c.moveTo(x, y); c.quadraticCurveTo(x + cs * h * .4 - sn * w, y + sn * h * .4 + cs * w, x + cs * h, y + sn * h); c.quadraticCurveTo(x + cs * h * .45 + sn * w * .6, y + sn * h * .45 - cs * w * .6, x, y);
  }
  c.fill();
}
export function ik(a, b, l1, l2, bend) {
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1; const m = (l1 + l2) * .995; const k = Math.min(d, m);
  const e = [a[0] + dx / d * k, a[1] + dy / d * k], q = (l1 * l1 - l2 * l2 + k * k) / (2 * k), h = Math.sqrt(Math.max(0, l1 * l1 - q * q)) * bend;
  return [[a[0] + dx / d * q - dy / d * h, a[1] + dy / d * q + dx / d * h], e];
}
