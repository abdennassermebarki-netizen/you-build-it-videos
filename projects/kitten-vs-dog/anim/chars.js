import { S, cel, ell, tube, fur, smooth, stroke, fillp, hull, clipTo, marks, ik, xf, trace, C, clamp, lerp, ss, LINE } from "./draw.js";
export const K = { white: "#fbf3e2", dark: "#4a3a34", stripe: "#2b211f", orange: "#d98a45", pink: "#e9a198", iris: "#f2c531", iris2: "#c8831a", strap: "#dd6f8c" };
export const D = { base: "#b4602c", light: "#d68a4a", cream: "#e8b67c", deep: "#7c3a1c", muzzle: "#5b3526", nose: "#231a1b" };
const turn = (yaw, pitch) => { const a = yaw * 1.05, b = pitch * .6, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); return (u, v, d) => { const x = u * ca + d * sa, z = -u * sa + d * ca; return [x, v * cb - z * sb]; }; };

// ---------- KITTEN HEAD ----------  yaw -1 left..1 right, pitch + = looks up
export function kittenHead({ x, y, s = 1, rot = 0, yaw = 0, pitch = 0, ear = 0, eye = 1, pupil = .35, fierce = .5, mouth = 0, smile = 0, happy = 0, look = [0, 0], wet = 0, sx = 1, sy = 1, sweat = 0 }) {
  const P0 = turn(yaw, pitch), cr = Math.cos(rot), sr = Math.sin(rot);
  const W = ([a, b]) => { a *= s * sx; b *= s * sy; return [x + a * cr - b * sr, y + a * sr + b * cr]; };
  const P = (u, v, d = Math.sqrt(Math.max(0, 9800 - u * u - v * v))) => W(P0(u, v, d)), L = (a) => a.map((q) => P(...q)), w = s;
  const jaw = mouth * 30;
  const skull = smooth([[-50, -76], [0, -82], [50, -76], [88, -34], [99, 12], [84, 54], [44, 82 + jaw * .5], [0, 92 + jaw], [-44, 82 + jaw * .5], [-84, 54], [-99, 12], [-88, -34]].map(([a, b]) => W([a * (1 - .07 * Math.abs(yaw)) + yaw * 12, b - pitch * 12])));
  const head = wet ? fur(skull, { step: 26 * w, len: 30 * w, seed: 5, sway: 2, lean: -.4, skip: .1 }) : fur(skull, { step: 40 * w, len: 13 * w, seed: 3, sway: 1, skip: .3, from: .18, to: .75 });
  const e = (sd) => { // ears
    const f = clamp(ear), b1 = [sd * 24, -74, 20], b2 = [sd * 88, -32, 0], tip = [sd * lerp(84, 156, f), lerp(-158, -62, f), lerp(0, -20, f)], m1 = [sd * lerp(44, 92, f), lerp(-122, -98, f), 20], m2 = [sd * lerp(100, 134, f), lerp(-96, -34, f), 0];
    const o = smooth([b1, m1, tip, m2, b2, [sd * 50, -30, 10]].map((q) => P(...q))); const c = P(sd * lerp(66, 90, f), lerp(-84, -56, f), 10);
    return { o, i: o.map((q) => [lerp(c[0], q[0], .66), lerp(c[1], q[1], .66)]) };
  };
  const el = e(-1), er = e(1);
  cel([el.o], { fill: K.dark }); fillp(el.i, K.pink); cel([er.o], { fill: K.orange }); fillp(er.i, K.pink);
  for (const [o, sd] of [[el, -1], [er, 1]]) for (let i = 0; i < 4; i++) { const a = P(sd * (34 + i * 13), -66 + i * 7, 30), b = P(sd * (48 + i * 13) + sd * ear * 24, -106 + i * 12 + ear * 26, 30); stroke([a, [lerp(a[0], b[0], .5) + 3 * sd * w, lerp(a[1], b[1], .5)], b], 3.4 * w, K.white); }
  // face: dark tabby on one side, orange on the other, white blaze and muzzle
  const capL = smooth(L([[-8, -98], [-18, -60], [-16, -34], [-26, -22], [-30, 4], [-62, 26], [-96, 34], [-130, 0], [-110, -90], [-50, -120]]));
  const capR = smooth(L([[14, -98], [18, -62], [22, -30], [40, -24], [56, 2], [78, 22], [100, 22], [130, -10], [110, -90], [50, -120]]));
  cel([head], { fill: K.white, sh: [-8 * w, -12 * w], patches: [{ p: capL, c: K.dark }, { p: capR, c: K.orange }] });
  clipTo([head], () => {
    for (const q of [[[-30, -92], [-32, -66], [-28, -48]], [[-50, -84], [-52, -60], [-46, -44]], [[-70, -66], [-70, -48], [-64, -36]], [[-98, 4], [-80, 8], [-64, 4]], [[-96, 22], [-82, 23], [-70, 18]]]) stroke(smooth(L(q), false), 6.5 * w, K.stripe);
    for (const q of [[[34, -90], [36, -66], [32, -50]], [[56, -80], [56, -60], [50, -46]], [[98, 4], [84, 8], [72, 4]]]) stroke(smooth(L(q), false), 6 * w, "#a95c26");
  });
  // eyes
  for (const sd of [-1, 1]) {
    const cx = sd * 43, cy = -2, up = [], lo = [], n = 14, o = eye * (1 - happy);
    for (let i = 0; i <= n; i++) {
      const q = i / n * 2 - 1, k = Math.pow(1 - q * q, .62), tl = -sd * q * 0 - q * 7; // q=-1 inner, 1 outer
      const lid = -24 * k * o + fierce * (1 - q) * 9 * Math.min(1, k * 1.6) * (o > .05 ? 1 : 0);
      up.push([cx + sd * q * 29, cy + tl + Math.min(lid, 15 * k * o - 1), 82 - Math.abs(q) * 8]); lo.push([cx + sd * q * 29, cy + tl + 15 * k * o, 82 - Math.abs(q) * 8]);
    }
    const U = L(up), Lo = L(lo), shape = [...U, ...Lo.slice().reverse()];
    if (happy > .5 || eye < .12) { const a = []; for (let i = 0; i <= 10; i++) { const q = i / 5 - 1; a.push([cx + q * 27, cy + (happy > .5 ? 1 : -1) * (q * q * 13 - 6), 82]); } stroke(L(a), 6 * w, "#1d1413"); continue; }
    fillp(shape, K.iris); 
    clipTo([shape], () => {
      const c = P(cx + look[0] * 9, cy - 3 + look[1] * 7, 84), r = 24 * w;
      const g = S.ctx.createRadialGradient(c[0], c[1] + 8 * w, 2, c[0], c[1], r * 1.25); g.addColorStop(0, "#ffe774"); g.addColorStop(.55, K.iris); g.addColorStop(1, K.iris2); if (!S.ink) { S.ctx.fillStyle = g; trace([shape]); S.ctx.fill(); }
      fillp(ell(c[0], c[1], Math.max(2.2, 20 * pupil * Math.cos(yaw * .7)) * w, 21 * w * lerp(.96, .75, 1 - Math.min(1, pupil * 1.5)), rot), "#15100f", 1);
      if (!S.ink) { S.ctx.save(); S.ctx.translate(0, 8 * w); S.ctx.fillStyle = "rgba(70,30,10,.38)"; S.ctx.beginPath(); S.ctx.rect(-4000, -4000, 9000, 9000); shape.forEach((q, i) => i ? S.ctx.lineTo(...q) : S.ctx.moveTo(...q)); S.ctx.closePath(); S.ctx.fill("evenodd"); S.ctx.restore(); }
      fillp(ell(c[0] - 8 * w, c[1] - 9 * w, 5.6 * w, 6.6 * w), "#ffffff"); fillp(ell(c[0] + 8 * w, c[1] + 8 * w, 2.8 * w, 3 * w), "#fff6cf");
    });
    stroke(Lo, 2.4 * w, "#1d1413"); stroke([...U, P(cx + sd * 38, cy - 12, 70)], 6.2 * w, "#1d1413");
  }
  // muzzle, nose, mouth, whiskers
  const top = P(0, 46, 102);
  if (mouth > .06) {
    const m = smooth([[-22, 46, 92], [-10, 50, 100], [0, 47, 103], [10, 50, 100], [22, 46, 92], [19, 56 + jaw * .9, 90], [0, 62 + jaw * 1.45, 94], [-19, 56 + jaw * .9, 90]].map((q) => P(...q)));
    fillp(m, "#6d1f2b", 1); clipTo([m], () => { const t = P(0, 66 + jaw * 1.25, 94); fillp(ell(t[0], t[1], 15 * w, 13 * w), "#ea8a8c"); });
    for (const q of [-14, 14]) fillp(L([[q - 4, 47, 99], [q + 4, 47, 99], [q, 59, 99]]), "#ffffff"); stroke(m, 2.6 * w, LINE, true);
  } else stroke(smooth(L([[-24, 42 - smile * 9, 92], [-14, 52, 98], [0, 46, 102], [14, 52, 98], [24, 42 - smile * 9, 92]]), false), 2.6 * w, LINE);
  stroke([P(0, 36, 106), top], 2.2 * w, LINE);
  const nose = smooth(L([[-11, 25, 104], [0, 23, 107], [11, 25, 104], [5, 34, 108], [0, 37, 108], [-5, 34, 108]])); fillp(nose, "#e58a86"); stroke(nose, 1.8 * w, LINE, true);
  for (const sd of [-1, 1]) for (let i = 0; i < 3; i++) stroke(smooth(L([[sd * 32, 40 + i * 7, 88], [sd * 84, 30 + i * 15, 70], [sd * 138, 24 + i * 24 + Math.sin(S.t * 6 + i) * 3, 40]]), false), 1.3 * w, S.ink ? LINE : "#fffdf5");
  if (sweat) { const q = P(74, -46 + sweat * 34, 40); fillp(smooth([[q[0], q[1] - 22 * w], [q[0] + 10 * w, q[1]], [q[0], q[1] + 10 * w], [q[0] - 10 * w, q[1]]]), "#bfe6f5"); stroke(smooth([[q[0], q[1] - 22 * w], [q[0] + 10 * w, q[1]], [q[0], q[1] + 10 * w], [q[0] - 10 * w, q[1]]]), 2 * w, "#3f6c80", true); }
  return { P, W };
}

// ---------- KITTEN BODY (side view, faces left; fx=-1 faces right) ----------
export function kittenArm(a, b, s, { bend = 1, col = K.white, spot = 0, curl = 0, l = 62, lw = 2.4 } = {}) {
  const [e, f] = ik(a, b, l * s, l * s, bend), d = Math.atan2(f[1] - e[1], f[0] - e[0]), t = tube([a, e, f], [25 * s, 17 * s, 15 * s]), px = f[0] + Math.cos(d) * 7 * s, py = f[1] + Math.sin(d) * 7 * s, paw = ell(px, py, 23 * s, 18 * s, d);
  cel([t, paw], { fill: col, sh: [-5 * s, -7 * s], lw, patches: spot ? [{ p: smooth([t.at(.18, -1.2), t.at(.5, -1.2), t.at(.56, .1), t.at(.3, .5), t.at(.12, 0)]), c: K.dark }] : [] });
  for (const k of [-.45, .15]) { const q = (r) => [px + Math.cos(d) * r * s - Math.sin(d) * k * 17 * s, py + Math.sin(d) * r * s + Math.cos(d) * k * 17 * s]; stroke([q(11), q(20)], 2 * s, LINE); }
  return [px, py];
}
function hind(h, f, s, col, spot) {
  const hock = [f[0] + 24 * s, f[1] - 38 * s], [kn] = ik(h, hock, 62 * s, 62 * s, 1), t = tube([h, kn, hock, [f[0] + 4 * s, f[1] - 6 * s]], [50 * s, 34 * s, 14 * s, 14 * s]);
  cel([t, ell(f[0] - 6 * s, f[1] - 3 * s, 25 * s, 13 * s)], { fill: col, sh: [-7 * s, -10 * s], patches: spot ? [{ p: smooth([t.at(0, -1.3), t.at(.45, -1.3), t.at(.55, 0), t.at(.35, .6), t.at(0, 1.3)]), c: spot }] : [] });
}
export function kitten({ hip, sho, head, s = 1, f1, f2, b1, b2, tail = 0, arch = 0, arms = null, wet = 0, tailUp = .6, puff = 0 }) {
  const c = S.ctx, mid = [(hip[0] + sho[0]) / 2, (hip[1] + sho[1]) / 2 - arch * s];
  const tl = [hip, [hip[0] + 58 * s, hip[1] - 8 * s], [hip[0] + 104 * s, hip[1] - 52 * tailUp * s + 10], [hip[0] + (112 + 26 * Math.sin(tail)) * s, hip[1] - 120 * tailUp * s], [hip[0] + (100 + 62 * Math.sin(tail + .8)) * s, hip[1] - 178 * tailUp * s]], tt = tube(tl, [20 * s, 17 * s, (17 + puff * 14) * s, (17 + puff * 18) * s, 9 * s]);
  cel([puff ? fur(tt, { step: 14 * s, len: 16 * s, seed: 8 }) : tt], { fill: K.dark, patches: [{ p: smooth([tt.at(.78, -1.4), tt.at(.78, 1.4), tt.at(1, 1.6), tt.at(1, -1.6)]), c: K.white }] });
  hind([hip[0] - 4 * s, hip[1] + 6 * s], b2, s, "#e4d6c6"); if (!arms) kittenArm([sho[0] - 6 * s, sho[1] + 16 * s], f2, s, { col: "#e4d6c6", bend: -1 });
  const body = tube([[hip[0] + 8 * s, hip[1]], mid, sho], [58 * s, 55 * s, 48 * s]), neck = tube([sho, [lerp(sho[0], head.x, .75), lerp(sho[1], head.y, .75) + 14 * s]], [46 * s, 38 * s]);
  const A = body.at, bf = fur(body, { step: 34 * s, len: 11 * s, seed: 11, skip: .35, sway: 1 });
  cel([bf, neck], { fill: K.white, sh: [-8 * s, -18 * s], patches: [{ p: smooth([A(0, 1.5), A(.3, 1.5), A(.36, .5), A(.28, -.1), A(.1, -.2), A(-.1, .5)]), c: K.orange }, { p: smooth([A(.36, 1.5), A(.62, 1.4), A(.92, 1.5), A(.9, .5), A(.74, .05), A(.55, .25), A(.42, .4)]), c: K.dark }] });
  clipTo([body], () => { for (const q of [.48, .6, .72, .84]) stroke(smooth([A(q, 1.1), A(q + .02, .7), A(q - .01, .42)], false), 6 * s, K.stripe); });
  hind([hip[0] + 4 * s, hip[1] + 8 * s], b1, s, K.white, K.orange);
  if (!arms) kittenArm([sho[0] + 4 * s, sho[1] + 18 * s], f1, s, { bend: -1, spot: 1 });
  const nk = [lerp(sho[0], head.x, .42), lerp(sho[1], head.y, .42)], ang = Math.atan2(head.y - sho[1], head.x - sho[0]) + Math.PI / 2, q = (r) => [nk[0] + Math.cos(ang) * r * s, nk[1] + Math.sin(ang) * r * s + (1 - (r / 44) ** 2) * 12 * s]; const st = [-44, -22, 0, 22, 44].map(q); stroke(smooth(st, false), 13 * s, "#8c3550"); stroke(smooth(st, false), 9 * s, K.strap);
  if (arms) arms();
  kittenHead({ s: s * .78, wet, ...head });
}

// ---------- DOG HEAD ----------
export function dogHead({ x, y, s = 1, rot = 0, yaw = 0, pitch = 0, lid = .35, mouth = 0, smile = .5, happy = 0, look = [0, 0], tongue = 0, mane = 1, ear = 0, cross = 0 }) {
  const P0 = turn(yaw, pitch), cr = Math.cos(rot), sr = Math.sin(rot), w = s, W = ([a, b]) => [x + (a * cr - b * sr) * s, y + (a * sr + b * cr) * s], P = (u, v, d = Math.sqrt(Math.max(0, 11000 - u * u - v * v))) => W(P0(u, v, d)), L = (a) => a.map((q) => P(...q)), Lw = Math.max(2.2, 2 * s);
  if (mane) { const m = fur(ell(x - yaw * 22 * s, y + 42 * s, 158 * s, 166 * s, 0, 46), { step: 40 * s, len: 30 * s, seed: 21, sway: 4 * s, lean: .65, skip: .08 }); cel([m], { fill: D.base, sh: [-16 * s, -24 * s], lw: Lw }); clipTo([m], () => { marks(46, 4, [x - 170 * s, y - 60 * s, x + 170 * s, y + 200 * s], (a, b) => Math.atan2(b - y + 40 * s, a - x), 62 * s, D.light); marks(30, 9, [x - 170 * s, y - 30 * s, x + 170 * s, y + 210 * s], (a, b) => Math.atan2(b - y + 40 * s, a - x), 58 * s, D.deep); }); }
  for (const sd of [-1, 1]) { const tip = [sd * (106 + ear * 40), -166 + ear * 80, -10], o = smooth(L([[sd * 26, -86, 20], [sd * 66, -142 + ear * 50, 10], tip, [sd * 122, -104 + ear * 50, -10], [sd * 104, -38, 0], [sd * 50, -40, 20]])); cel([fur(o, { step: 24 * s, len: 14 * s, seed: 31 + sd, skip: .2 })], { fill: D.base, lw: Lw }); const c = P(sd * 82, -88 + ear * 20, 10); fillp(o.map((q) => [lerp(c[0], q[0], .6), lerp(c[1], q[1], .6)]), D.deep);  }
  const jaw = mouth * 74, skull = smooth([[0, -104], [56, -94], [98, -44], [112, 16], [96, 70], [50, 104], [0, 112], [-50, 104], [-96, 70], [-112, 16], [-98, -44], [-56, -94]].map(([a, b]) => W([a * (1 - .06 * Math.abs(yaw)) + yaw * 10, b - pitch * 10])));
  cel([fur(skull, { step: 30 * s, len: 22 * s, seed: 41, skip: .15, from: .05, to: .95, sway: 2 * s })], { fill: D.base, sh: [-10 * s, -14 * s], lw: Lw * .7, line: D.deep, patches: [{ p: smooth(L([[-84, 20], [-60, 66], [-20, 90], [20, 90], [60, 66], [84, 20], [110, 90], [0, 130], [-110, 90]])), c: D.light }] });
  clipTo([skull], () => { marks(20, 12, [x - 90 * s, y - 100 * s, x + 90 * s, y - 30 * s], () => -Math.PI / 2 + rot, 40 * s, D.light); marks(10, 15, [x - 90 * s, y - 95 * s, x + 90 * s, y - 40 * s], () => -Math.PI / 2 + rot, 34 * s, D.deep); });
  // lower jaw first, then the snout on top
  const a = P(0, 42, 74), b = P(0, 50, 168), jb = P(0, 62 + jaw, 150 - mouth * 30), ja = P(0, 72 + jaw * .35, 70);
  if (mouth > .04) {
    const cav = smooth(L([[-44, 56, 84], [-38, 62, 150], [38, 62, 150], [44, 56, 84], [36, 66 + jaw * .7, 120], [0, 78 + jaw * 1.06, 140 - mouth * 30], [-36, 66 + jaw * .7, 120]])), jw = smooth(L([[-50, 58, 74], [-40, 74 + jaw * .8, 120], [-22, 92 + jaw * 1.06, 142 - mouth * 30], [22, 92 + jaw * 1.06, 142 - mouth * 30], [40, 74 + jaw * .8, 120], [50, 58, 74], [0, 40, 90]]));
    cel([jw], { fill: D.muzzle, lw: Lw }); fillp(cav, "#4a141d", 1);
    clipTo([cav], () => { const q = P(0, 76 + jaw * .86, 134 - mouth * 22); fillp(ell(q[0], q[1], 27 * s, (16 + jaw * .36) * s, rot), "#e88a92"); stroke([q, P(0, 60 + jaw * .5, 120)], 3 * s, "#b9566a"); for (const u of [-27, 27]) fillp(L([[u - 6, 76 + jaw * .9, 132 - mouth * 26], [u + 6, 76 + jaw * .9, 132 - mouth * 26], [u, 54 + jaw * .8, 132 - mouth * 26]]), "#fff8ea"); });
  }
  const ring = (rx, ry, v, d) => Array.from({ length: 12 }, (_, q) => P(Math.cos(q * .5236) * rx, v + Math.sin(q * .5236) * ry, d)), sn = smooth(hull([...ring(46, 30, 32, 96), ...ring(44, 29, 36, 130), ...ring(33, 27, 38, 164)]), true, 4);
  cel([sn], { fill: D.muzzle, sh: [-7 * s, -11 * s], lw: Lw * .9, line: "#3a1f16", patches: [{ p: smooth(hull([...ring(30, 14, 6, 100), ...ring(22, 12, 14, 160)]), true, 3), c: "#7d4a2e" }] });
  if (mouth > .04) for (const u of [-24, 24]) fillp(L([[u - 6, 60, 162], [u + 6, 60, 162], [u, 80, 162]]), "#fff8ea");
  const ml = [[-52, 48 - smile * 12, 84], [-40, 64, 126], [-20, 68, 162], [0, 60, 173], [20, 68, 162], [40, 64, 126], [52, 48 - smile * 12, 84]]; clipTo([sn], () => stroke(smooth(L(ml), false), 3.8 * w, "#1f1213")); stroke([P(0, 40, 178), P(0, 60, 173)], 3 * w, "#1f1213");
  const n0 = P(0, 22, 178), np = smooth([[-25, -11], [0, -17], [25, -11], [21, 7], [0, 19], [-21, 7]].map(([p, q]) => [n0[0] + (p * Math.cos(yaw * .5) * cr - q * sr) * s, n0[1] + (p * sr + q * cr) * s])); cel([np], { fill: D.nose, shade: null, lw: Lw * .6 }); fillp(ell(n0[0] - 6 * s, n0[1] - 8 * s, 9 * s, 3.6 * s, rot), "#8d8086"); for (const u of [-9, 9]) fillp(ell(n0[0] + u * s, n0[1] + 4 * s, 4 * s, 3.4 * s), "#070505", 1);
  for (const sd of [-1, 1]) { // calm, sleepy eyes
    const cx = sd * 47, cy = -22, q = P(cx, cy, 92), br = P(cx - sd * 2, cy - 32, 90); fillp(ell(br[0], br[1], 17 * s, 9 * s, rot + sd * .3), D.cream);
    if (happy > .5 || lid > .93) { const r = []; for (let i = 0; i <= 10; i++) { const u = i / 5 - 1; r.push([cx + u * 24, cy + (happy > .5 ? u * u * 14 - 6 : 6 - u * u * 7), 92]); } stroke(smooth(L(r), false), 6.5 * s, "#1f1213"); continue; }
    const o = [], up = []; for (let i = 0; i <= 12; i++) { const u = i / 6 - 1, k = Math.sqrt(1 - u * u); up.push([cx + u * 24, cy - 19 * k * (1 - lid * 1.35), 92]); o.push([cx + u * 24, cy + 17 * k, 92]); }
    const U = L(up), eyeP = [...U, ...L(o).reverse()]; fillp(eyeP, "#f6ead6"); clipTo([eyeP], () => { const e = P(cx + look[0] * 9 - sd * cross * 11, cy + look[1] * 8 + cross * 5, 92); fillp(ell(e[0], e[1], 18 * s, 18.5 * s), "#5a2f1b"); fillp(ell(e[0], e[1], 11 * s, 11.5 * s), "#150d0c", 1); fillp(ell(e[0] - 6 * s, e[1] - 7 * s, 5 * s, 5 * s), "#ffffff"); }); stroke(L(o), 3 * s, "#1f1213"); stroke(U, 6.5 * s, "#1f1213");
  }
  return { P, nose: n0, mouthPt: P(0, 70 + jaw * .8, 138 - mouth * 20) };
}

// ---------- SITTING DOG (faces right) ----------
export function dogSit({ x = 0, y = 0, s = 1, head = {}, wag = 0, hit = 0, hitY = 740, breathe = 0 }) {
  const c = S.ctx; c.save(); c.translate(x, y); c.scale(s, s);
  const w = Math.sin(wag), tl = tube([[60, 930], [-40, 960], [-90, 900 - 30 * w], [-70 + 30 * w, 790 - 20 * w], [-20 + 60 * w, 730]], [44, 56, 66, 58, 16]); cel([fur(tl, { step: 26, len: 32, seed: 51, sway: 6 })], { fill: D.light, sh: [-14, -22] });
  const b = breathe * 5, dent = hit * 22, body = smooth([[150, 380], [60, 470], [-6 - b, 620], [-28 - b, 800], [-10, 940], [60, 1010], [200, 1016], [330, 1000], [352, 900], [392 + b - dent * .3, 800], [404 + b - dent, hitY], [388 + b, 620], [340, 480], [250, 400]]);
  const leg = (q, col) => { const t = tube([[q[0] - 14, 780], [q[0], 900], [q[1], 996]], [58, 40, 31]), p = ell(q[1] + 16, 1002, 50, 24); cel([fur(t, { step: 30, len: 15, seed: 61 + q[0], skip: .3 }), p], { fill: col, sh: [-10, -12] }); for (const k of [6, 26, 44]) stroke([[q[1] + k, 1000], [q[1] + k + 3, 1018]], 3, LINE); };
  leg([346, 352], "#8f4a22");
  const bf = fur(body, { step: 34, len: 30, seed: 71, sway: 4 + hit * 14, lean: 1, skip: .1 }); cel([bf], { fill: D.base, sh: [-26, -34], patches: [{ p: smooth([[260, 430], [390, 520], [440, 740], [400, 900], [300, 940], [236, 820], [224, 600]]), c: D.light }, { p: smooth([[320, 540], [420, 600], [440, 760], [390, 880], [330, 860], [298, 700]]), c: D.cream }] });
  clipTo([bf], () => { const dir = (a, e) => 1.5 + (a - 200) * -.0012 + hit * .5 * Math.sin(e * .05 + S.t * 50); marks(60, 3, [-20, 460, 300, 960], dir, 74, D.light); marks(60, 5, [-20, 460, 420, 980], dir, 70, D.deep); marks(34, 6, [250, 520, 420, 900], dir, 64, "#f3cb97"); });
  const h = fur(smooth([[30, 820], [110, 770], [200, 830], [222, 930], [190, 1010], [50, 1016], [-20, 960], [-16, 880]]), { step: 30, len: 20, seed: 81, skip: .2 }); cel([h], { fill: D.base, sh: [-16, -24] }); clipTo([h], () => marks(26, 7, [0, 790, 210, 1000], () => 1.3, 56, D.light)); cel([ell(196, 1004, 62, 22)], { fill: D.base }); for (const k of [20, 40]) stroke([[196 + k, 1002], [199 + k, 1018]], 3, LINE);
  leg([272, 280], D.base);
  const r = dogHead({ x: 250, y: 330, s: 1.02, ...head }); c.restore(); return r;
}
