// The series character: one guy whose yellow shirt number is the challenge day. Drawn in code; every function depends only on its arguments.
// const G = makeGuy(ctx); G.setBody(0..1); G.man(depth, t, opts) side push-up; G.front(f, num, mood, act) standing; G.face(mood).
import { clamp, lerp, Easing, TAU } from "/core/runtime/motion.js";
export function makeGuy(ctx) {
const INK = "#1E1A26", RED = "#FF3B3B", GREEN = "#2BD673", HOT = "#FF7A1A";
const on = (t, a, d = 0.3, e = Easing.easeOutCubic) => e(clamp((t - a) / d, 0, 1)), step = (t, f = 12) => Math.floor(t * f + 1e-6) / f, btw = (t, a, b) => t >= a && t < b;
const at = (x, y, sx, sy, r, fn) => { ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(sx, sy); fn(); ctx.restore(); };
const fillS = (c, w = 0, o = INK) => { ctx.fillStyle = c; ctx.fill(); if (w) { ctx.strokeStyle = o; ctx.lineWidth = w; ctx.lineJoin = ctx.lineCap = "round"; ctx.stroke(); } };
const ell = (x, y, a, b, c, w = 0, o = INK) => { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0, a), Math.max(0, b), 0, 0, TAU); fillS(c, w, o); };
const rr = (x, y, w, h, r, c, lw = 0, o = INK) => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); fillS(c, lw, o); };
const poly = (p, c, w = 0, o = INK) => { ctx.beginPath(); p.forEach((q, i) => (i ? ctx.lineTo(...q) : ctx.moveTo(...q))); ctx.closePath(); fillS(c, w, o); };
const line = (p, c, w) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = ctx.lineJoin = "round"; ctx.beginPath(); ctx.moveTo(...p[0]); if (p.length === 3) ctx.quadraticCurveTo(...p[1], ...p[2]); else p.slice(1).forEach((q) => ctx.lineTo(...q)); ctx.stroke(); };
const word = (s, x, y, size, c) => { ctx.fillStyle = c; ctx.font = `800 ${size}px Inter, system-ui, sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(s, x, y); };
const lg = (x0, y0, x1, y1, ...c) => { const q = ctx.createLinearGradient(x0, y0, x1, y1); c.forEach((k, i) => q.addColorStop(i / (c.length - 1), k)); return q; };
const glow = (x, y, r, c, a = 1) => { const q = ctx.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = q; ctx.fillRect(x - r, y - r, r * 2, r * 2); };
const hash = (i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }, io = (u) => Easing.easeInOutCubic(clamp(u, 0, 1)), wave = (t, p) => (1 - Math.cos((t / p) * TAU)) / 2;
// ---------- timing ----------
// ---------- the body, side view ----------
const SK = ["#E3AC80", "#C98A5C", "#9C6340"], SD = ["#B37A52", "#99623F", "#74472E"], HP = Math.PI / 2;
const ST = [[-60, 27, 20], [-15, 47, 48], [50, 57, 74], [110, 57, 73], [165, 50, 57], [220, 43, 46], [262, 51, 45], [305, 67, 47], [345, 62, 51], [400, 47, 50], [460, 36, 42], [520, 30, 34], [560, 37, 27], [610, 41, 25], [670, 28, 21], [735, 19, 19], [775, 18, 18]];
const cr = (a, b, c, d, u) => 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u);
let BF = 0.5; const setBody = (f) => { BF = f; }, AK = () => lerp(0.8, 1.2, BF);
const wid0 = (s, k) => { let i = 0; while (i < ST.length - 2 && s > ST[i + 1][0]) i++; const g = (j) => ST[clamp(j, 0, ST.length - 1)][k]; return cr(g(i - 1), g(i), g(i + 1), g(i + 2), clamp((s - ST[i][0]) / (ST[i + 1][0] - ST[i][0]), 0, 1)); };
const wid = (s, k) => { const v = wid0(s, k); return k === 2 ? v + 30 * (1 - BF) * Math.exp(-(((s - 205) / 52) ** 2)) + 9 * BF * Math.exp(-(((s - 70) / 48) ** 2)) : v + 9 * (BF - 0.4) * Math.exp(-(((s - 60) / 70) ** 2)); };
const fore = (S, up) => { const h = Math.max(4, -24 - S[1]), E = [S[0] + Math.sqrt(Math.max(0, up * up - h * h)), -24]; return { E, H: [E[0] + 142, -8] }; }; // plank arms: elbow and forearm flat on the floor
function pose(u, o = {}) { if (o.kn) return kneel(u, o); const wl = o.wl; // feet at x=0 on the floor, hands at o.hb above it; o.sag drops the hips
  const hb = o.hb || 0, th = wl ? lerp(1.22, 1.06, u) : o.pl ? lerp(0.139, 0.02, u) : lerp(hb ? 0.668 : 0.328, hb ? 0.34 : 0.036, u), d = [Math.cos(th), -Math.sin(th)], A = wl ? [0, -46] : [26 * u, -78], q = (l, s = 0) => [A[0] + d[0] * l, A[1] + d[1] * l + s], sag = o.sag || 0, Sh = q(760), Hp = q(478, sag), K = q(240, sag * 0.42), H = wl ? [560, -700] : [hb ? 694 : 716, -hb - 8];
  const up = lerp(168, 128, u), fo = lerp(150, 146, u), D = clamp(Math.hypot(H[0] - Sh[0], H[1] - Sh[1]), 20, up + fo - 0.5), a = Math.acos(clamp((up * up + D * D - fo * fo) / (2 * up * D), -1, 1)), g = Math.atan2(H[1] - Sh[1], H[0] - Sh[0]), E = [Sh[0] + Math.cos(g + a) * up, Sh[1] + Math.sin(g + a) * up];
  const J = [[Sh[0] * 2 - Hp[0], Sh[1] * 2 - Hp[1] + sag * 0.5], Sh, Hp, K, A, [A[0] * 2 - K[0], A[1] * 2 - K[1]]], cut = [0, 282, 520, 760];
  const C = (s) => { const i = s < 282 ? 0 : s < 520 ? 1 : 2, v = (s - cut[i]) / (cut[i + 1] - cut[i]); return [0, 1].map((k) => cr(J[i][k], J[i + 1][k], J[i + 2][k], J[i + 3][k], v)); };
  const P = (s, off) => { const a = C(s - 3), b = C(s + 3), m = Math.hypot(b[0] - a[0], b[1] - a[1]), c = C(s); return [c[0] - ((b[1] - a[1]) / m) * off, c[1] + ((b[0] - a[0]) / m) * off]; }; // off > 0 is the back
  if (o.pl) return { A, K, Hp, S: Sh, ...fore(Sh, 162), P, th, u };
  return { A, K, Hp, S: Sh, E, H, P: (s, off) => P(s, off), th, u, wl };
}
function kneel(u, o = {}) { // easier version: knees on the mat, shins up
  const th = o.pl ? 0.29 : lerp(0.56, 0.1, u), d = [Math.cos(th), -Math.sin(th)], K = [212 + 20 * u, -36], A = [K[0] - 196, -132], q = (l) => [K[0] + d[0] * l, K[1] + d[1] * l], Sh = q(520), Hp = q(238), H = [706, -8], up = lerp(168, 128, u), fo = lerp(150, 146, u), D = clamp(Math.hypot(H[0] - Sh[0], H[1] - Sh[1]), 20, up + fo - 0.5), a = Math.acos(clamp((up * up + D * D - fo * fo) / (2 * up * D), -1, 1)), g = Math.atan2(H[1] - Sh[1], H[0] - Sh[0]), E = [Sh[0] + Math.cos(g + a) * up, Sh[1] + Math.sin(g + a) * up];
  const J = [[Sh[0] * 2 - Hp[0], Sh[1] * 2 - Hp[1]], Sh, Hp, K, A, [A[0] * 2 - K[0], A[1] * 2 - K[1]]], cut = [0, 282, 520, 760], C = (s) => { const i = s < 282 ? 0 : s < 520 ? 1 : 2, v = (s - cut[i]) / (cut[i + 1] - cut[i]); return [0, 1].map((k) => cr(J[i][k], J[i + 1][k], J[i + 2][k], J[i + 3][k], v)); };
  return { A, K, Hp, S: Sh, ...(o.pl ? fore(Sh, 162) : { E, H }), th, u, kn: 1, P: (s, off) => { const a = C(s - 3), b = C(s + 3), m = Math.hypot(b[0] - a[0], b[1] - a[1]), c = C(s); return [c[0] - ((b[1] - a[1]) / m) * off, c[1] + ((b[0] - a[0]) / m) * off]; } };
}
const strip = (p, a, b, back, front, n = 26) => { const q = new Path2D(), v = []; for (let i = 0; i <= n; i++) { const s = lerp(a, b, i / n); v.push(p.P(s, back(s, i / n))); } for (let i = n; i >= 0; i--) { const s = lerp(a, b, i / n); v.push(p.P(s, front(s, i / n))); } v.forEach((k, i) => (i ? q.lineTo(...k) : q.moveTo(...k))); q.closePath(); return q; };
const inkP = (p, c, w = 7, o = INK) => { ctx.lineJoin = ctx.lineCap = "round"; if (w) { ctx.strokeStyle = o; ctx.lineWidth = w * 2; ctx.stroke(p); } ctx.fillStyle = c; ctx.fill(p); };
function limbP(a, b, ra, rm, rb) { const d = Math.atan2(b[1] - a[1], b[0] - a[0]), l = Math.hypot(b[0] - a[0], b[1] - a[1]), p = new Path2D(); p.arc(0, 0, ra, HP, -HP); p.bezierCurveTo(l * 0.3, -rm * 1.08, l * 0.5, -rm, l, -rb); p.arc(l, 0, rb, -HP, HP); p.bezierCurveTo(l * 0.5, rm, l * 0.3, rm * 1.08, 0, ra); p.closePath(); const q = new Path2D(); q.addPath(p, new DOMMatrix().translate(a[0], a[1]).rotate((d * 180) / Math.PI)); return q; }
function shoe(A, u, c) { at(A[0], A[1], 1, 1, 0.1 - 0.16 * u, () => { ctx.beginPath(); ctx.moveTo(22, -16); ctx.lineTo(-20, -20); ctx.quadraticCurveTo(-42, -14, -38, 14); ctx.quadraticCurveTo(-30, 48, -12, 74); ctx.quadraticCurveTo(10, 82, 44, 78); ctx.quadraticCurveTo(54, 62, 34, 52); ctx.quadraticCurveTo(22, 20, 22, -16); ctx.closePath(); fillS(c[0], 7); line([[-37, 10], [-30, 46], [-11, 73]], c[1], 10); line([[2, 18], [22, 12]], INK, 4); line([[6, 34], [27, 28]], INK, 4); }); }
const sh1 = (p, u, c) => (p.wl ? at(p.A[0], p.A[1], 1, 1, -1.5, () => shoe([0, 0], 0.6, c)) : p.kn ? at(p.A[0], p.A[1], 1, 1, 1.05, () => shoe([0, 0], u, c)) : shoe(p.A, u, c));
const hand = (H, c) => { ctx.beginPath(); ctx.moveTo(H[0] - 20, H[1] - 16); ctx.quadraticCurveTo(H[0] + 14, H[1] - 20, H[0] + 56, H[1]); ctx.quadraticCurveTo(H[0] + 62, H[1] + 9, H[0] + 50, H[1] + 9); ctx.lineTo(H[0] - 20, H[1] + 9); ctx.quadraticCurveTo(H[0] - 30, H[1] - 4, H[0] - 20, H[1] - 16); ctx.closePath(); fillS(c, 6); for (const i of [0, 1]) line([[H[0] + 24 + i * 13, H[1] - 1 + i * 2], [H[0] + 30 + i * 13, H[1] + 7]], INK, 3); };
function head(p, t, o) { // drawn upright facing right, then laid along the spine
  const n = p.P(-52, 4), c = p.P(-134, 10 + (o.look || 0) * 26 - (o.wall ? 50 : 0)), r = HP - p.th - 0.12 - (o.look || 0) * 0.35; const nk = limbP(p.P(-4, 8), [lerp(n[0], c[0], 0.55), lerp(n[1], c[1], 0.55)], 40, 35, 33); inkP(nk, lg(0, n[1] - 40, 0, n[1] + 40, ...SK));
  at(c[0], c[1], 1.24, 1.24, r, () => {
    const f = new Path2D("M-26 52C-60 34 -70 -14 -52 -44C-30 -76 28 -76 46 -44C50 -34 50 -24 48 -14L64 12Q64 20 53 21L57 30L51 36L55 44L47 51Q50 66 36 69C16 72 2 62 -8 52Z"); inkP(f, lg(-60, 0, 60, 0, SK[0], SK[1], SK[2]), 6);
    ctx.fillStyle = "rgba(45,28,30,.3)"; ctx.fill(new Path2D("M-10 22C2 34 20 34 34 26L55 42L47 51Q50 66 36 69C16 72 2 62 -8 52Z")); // short beard
    const C = [[-52, -2, 17], [-60, -28, 20], [-54, -58, 25], [-30, -82, 27], [2, -92, 28], [32, -80, 25], [44, -56, 18]]; for (const [x, y, r] of C) ell(x, y, r + 5, r + 5, INK); for (const [x, y, r] of C) ell(x, y, r, r, "#33262A"); poly([[-58, -20], [-46, -70], [0, -84], [40, -62], [38, -44], [8, -42], [-8, -12], [-24, 14], [-46, 14]], "#33262A"); for (const [x, y, r] of C) { ctx.beginPath(); ctx.arc(x, y, r * 0.55, 3.4, 5.6); ctx.strokeStyle = "#6B5048"; ctx.lineWidth = 5; ctx.stroke(); }
    ell(-8, 6, 11, 16, SK[1], 5); line([[-11, 0], [-5, 6], [-10, 12]], SK[2], 4); line([[27, -26 - (o.pain ? -5 : 0)], [48, -24 + (o.pain ? 4 : 0)]], "#241A1E", 8);
    if ((t + 0.4) % 2.9 < 0.1 || o.pain) line([[31, -11], [45, -9]], INK, 5); else { ell(39, -11, 8, 7, "#fff", 3); ell(42, -11, 4, 5, INK); } if (o.pain) { rr(38, 29, 16, 10, 3, "#fff", 4); } else if (o.puff) ell(53, 35, 6, 6, "#5A1F24", 3); else line([[38, 35], [51, 36]], INK, 4);
  });
  return c;
}
function muscle(path, a, c, lines) { if (a <= 0.01) return; ctx.save(); ctx.globalAlpha *= a; ctx.shadowColor = c; ctx.shadowBlur = 26; ctx.fillStyle = c; ctx.fill(path); ctx.shadowBlur = 0; ctx.clip(path); lines(); ctx.restore(); }
function sidePatch(p, s0, s1, side, depth, a, c, t) { const k = side > 0 ? 1 : 2, e = (s) => side * wid(s, k) * 0.94, path = strip(p, s0, s1, (s) => e(s), (s, f) => e(s) * (1 - depth * Math.sin(Math.PI * clamp(f, 0.02, 0.98)) ** 0.6), 18); muscle(path, a * (0.82 + 0.18 * Math.sin(t * 7)), c, () => { for (let i = 1; i < 5; i++) { ctx.strokeStyle = "rgba(255,235,190,.6)"; ctx.lineWidth = 3.5; ctx.beginPath(); for (let j = 0; j <= 10; j++) { const s = lerp(s0, s1, j / 10); ctx[j ? "lineTo" : "moveTo"](...p.P(s, e(s) * (1 - depth * (i / 5) * Math.sin((Math.PI * j) / 10) ** 0.6))); } ctx.stroke(); } }); }
function man(u, t, o = {}) {
  const p = pose(u, o), m = o.m || {}, whole = strip(p, -44, 772, (s) => wid(s, 1), (s) => -wid(s, 2), 70);
  if (o.ghost !== undefined) { ctx.save(); ctx.globalAlpha *= o.ghost; ctx.fillStyle = "rgba(255,59,59,.35)"; ctx.strokeStyle = RED; ctx.lineWidth = 6; ctx.setLineDash([18, 14]); ctx.fill(whole); ctx.stroke(whole); ctx.restore(); return p; }
  // far arm and leg, in shade
  ctx.save(); ctx.translate(20, -9); if (o.lift) { const h = p.P(440, 0), k = [lerp(p.K[0], h[0] - 200, o.lift), lerp(p.K[1], h[1] - 40, o.lift)], a = [lerp(p.A[0], h[0] - 415, o.lift), lerp(p.A[1], h[1] - 112, o.lift)]; at(a[0], a[1], 1, 1, 0.35 * o.lift, () => shoe([0, 0], u, ["#B9B7C2", "#8E8B9C"])); const lo = limbP(k, a, 38, 36, 21); inkP(limbP(h, k, 46, 46, 38), SD[1]); inkP(lo, SD[1]); ctx.fillStyle = SD[1]; ctx.fill(limbP(h, k, 46, 46, 38)); } else { sh1(p, u, ["#B9B7C2", "#8E8B9C"]); inkP(strip(p, 380, 760, (s) => wid(s, 1) * 0.95, (s) => -wid(s, 2) * 0.95), SD[1]); } ctx.restore(); ctx.save(); ctx.translate(26, -7); const fa = limbP(p.S, p.E, 38 * AK(), 33 * AK(), 25 * AK()), fb = limbP(p.E, p.H, 27 * AK(), 26 * AK(), 15); inkP(fa, SD[1]); inkP(fb, SD[1]); ctx.fillStyle = SD[1]; ctx.fill(fa); hand(p.H, SD[1]); ctx.restore();
  const hc = head(p, t, o); sh1(p, u, ["#FFFFFF", "#FF7A1A"]);
  const mid = p.P(280, 0); inkP(whole, lg(mid[0], mid[1] - 80, mid[0] + 10, mid[1] + 75, ...SK)); ctx.save(); ctx.clip(whole);
  const soft = "rgba(110,62,38,.55)", cv = (a, b, c, w = 5) => line([p.P(...a), p.P(...b), p.P(...c)], soft, w); cv([128, -72], [118, -34], [70, -20]); cv([60, 40], [130, 6], [212, 8]); for (const s of [160, 188, 216]) cv([s, -60], [s + 3, -34], [s + 2, -22], 4); cv([540, 6], [600, 12], [660, 4]); cv([30, 50], [70, 34], [90, 10], 4); ctx.restore();
  const top = strip(p, -6, 250, (s) => wid(s, 1) + 3, (s) => -wid(s, 2) - 3); inkP(top, lg(mid[0], mid[1] - 90, mid[0], mid[1] + 75, "#FFE066", "#FFC61F", "#E39B00"));
  const nc = p.P(168, 2); at(nc[0], nc[1], 1, 1, -p.th, () => { ctx.font = "900 " + (String(o.num).length > 2 ? 78 : 92) + "px Inter, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = "#18234D"; ctx.fillText(String(o.num || 1), 0, 4); });
  sidePatch(p, 22, 134, -1, 0.8, m.chest || 0, HOT, t); sidePatch(p, 146, 250, -1, 0.62, m.abs || 0, HOT, t); sidePatch(p, 150, 262, 1, 0.55, m.back || 0, RED, t);
  const sh = strip(p, 238, 428, (s, f) => wid(s, 1) + 3 + f * 7, (s, f) => -wid(s, 2) - 3 - f * 7); inkP(sh, lg(mid[0], mid[1] - 80, mid[0], mid[1] + 75, "#33478F", "#24346F", "#18234D")); ctx.save(); ctx.clip(sh); line([p.P(238, 70), p.P(238, 0), p.P(238, -60)], "#FFC21F", 16); line([p.P(262, 0), p.P(345, 2), p.P(430, -2)], "#FFC21F", 11); ctx.restore(); sidePatch(p, 262, 352, 1, 0.9, m.glutes || 0, HOT, t);
  const ua = limbP(p.S, p.E, 45 * AK(), 37 * AK(), 27 * AK()), fr = limbP(p.E, p.H, 29 * AK(), 29 * AK(), 16), sg = lg(p.S[0] - 50, p.S[1] - 40, p.S[0] + 40, p.S[1] + 60, ...SK); inkP(fr, sg); (p.wl ? at(p.H[0], p.H[1], 1, 1, -HP, () => hand([0, 0], SK[1])) : hand(p.H, SK[1])); inkP(ua, sg); ctx.fillStyle = sg; ctx.fill(fr); WB(p.E, p.H, fr); (p.wl ? at(p.H[0], p.H[1], 1, 1, -HP, () => hand([0, 0], SK[1])) : hand(p.H, SK[1]));
  const dx = p.E[0] - p.S[0], dy = p.E[1] - p.S[1], sd = Math.sign(dx * (p.H[1] - p.S[1]) - dy * (p.H[0] - p.S[0])) || 1, l = Math.hypot(dx, dy), N = [(dy / l) * sd, (-dx / l) * sd], tr = new Path2D(), q = (f, w) => [p.S[0] + dx * f + N[0] * w, p.S[1] + dy * f + N[1] * w]; tr.moveTo(...q(0.22, 8)); tr.quadraticCurveTo(...q(0.3, 40), ...q(0.55, 35)); tr.quadraticCurveTo(...q(0.85, 30), ...q(0.98, 14)); tr.quadraticCurveTo(...q(0.6, 2), ...q(0.22, 8)); line([q(0.24, 4), q(0.6, 0), q(0.92, 10)], soft, 4); line([q(0.28, -30), q(0.36, -6), q(0.26, 26)], soft, 4);
  muscle(tr, (m.tri || 0) * (0.82 + 0.18 * Math.sin(t * 7)), HOT, () => { for (const w of [10, 18, 26]) line([q(0.25, w), q(0.6, w + 2), q(0.95, w - 4)], "rgba(255,235,190,.6)", 3.5); });
  if (o.sweat) for (let i = 0; i < 3; i++) { const v = (t * 1.1 + i * 0.33) % 1; ell(hc[0] + 20 - i * 22, hc[1] + 56 + v * v * 90, 5, 8, `rgba(150,215,255,${1 - v})`, 3, `rgba(30,60,90,${1 - v})`); }
  if (o.puff && !o.pain) for (let i = 0; i < 3; i++) ell(hc[0] + 30 + i * 20, hc[1] + 78 + i * 12, 9 + i * 4, 7 + i * 3, "rgba(255,255,255,.75)");
  return p;
}
function WB(a, b, path) { const f = (v) => [lerp(a[0], b[0], v), lerp(a[1], b[1], v)]; ctx.save(); ctx.clip(path); ctx.lineCap = "butt"; for (const [c, p, q] of [[INK, 0.68, 0.96], ["#FFFFFF", 0.73, 0.91]]) { ctx.strokeStyle = c; ctx.lineWidth = 120; ctx.beginPath(); ctx.moveTo(...f(p)); ctx.lineTo(...f(q)); ctx.stroke(); } ctx.restore(); }
// ---------- standing side view: a squat, facing right. u = 0 up .. 1 thighs level with the floor. o.heel lifts the heels (the mistake), o.arms 0..1 raises the arms ----------
const flat = (A, c, r = 0) => at(A[0], A[1], 1.3, 1.3, r, () => { rr(-26, -44, 52, 38, 8, "#FFFFFF", 6); inkP(new Path2D("M-38 -14Q0 -26 34 -14Q64 4 78 22L78 38L-44 38Q-48 10 -38 -14Z"), c[0], 6); ctx.fillStyle = c[1]; ctx.fillRect(-43, 23, 119, 13); line([[0, -6], [28, -2]], INK, 5); });
function sqPose(u, o = {}) { // o.wall: a wall sit. The feet stay 225 in front of the wall; u = 0 slid up (easier), 1 thighs level, 2 sitting on the floor
  if (o.wall) { const A = [0, -50], y = u < 1 ? lerp(405, 238, u) : lerp(238, 26, u - 1), Hp = [-225, A[1] - y], D = Math.hypot(225, y), h = Math.sqrt(Math.max(0, 236 * 236 - (D / 2) ** 2)), K = [Hp[0] / 2 + (y / D) * h, (A[1] + Hp[1]) / 2 - (225 / D) * h]; return sqEnd({ A, K, Hp, a3: 0, u, h: 0 }, o); }
  const h = o.heel || 0, a1 = lerp(0.04, 0.5, u) + 0.32 * h, a2 = lerp(0.05, 1.5, u) - 0.12 * h, a3 = lerp(0.04, 0.6, u) + (o.lean || 0), A = [0 + 14 * h, -50 - 34 * h], K = [A[0] + 236 * Math.sin(a1), A[1] - 236 * Math.cos(a1)], Hp = [K[0] - 236 * Math.sin(a2), K[1] - 236 * Math.cos(a2)]; return sqEnd({ A, K, Hp, a3, u, h }, o);
}
function sqEnd({ A, K, Hp, a3, u, h }, o) {
  const d = [Math.sin(a3), -Math.cos(a3)], S = [Hp[0] + d[0] * 262, Hp[1] + d[1] * 262];
  const g = lerp(0.12, 1.5, o.arms ?? clamp(u * 1.5, 0, 1)), E = [S[0] + 142 * Math.sin(g - 0.16), S[1] + 142 * Math.cos(g - 0.16)], H = [E[0] + 136 * Math.sin(g + 0.14), E[1] + 136 * Math.cos(g + 0.14)];
  return { A, K, Hp, S, E, H, th: HP - a3, u, h, P: (s, off) => [S[0] - d[0] * s + d[1] * off, S[1] - d[1] * s - d[0] * off] };
}
function squat(u, t, o = {}) {
  const p = sqPose(u, o), m = o.m || {}, tr = lerp(48, 78, BF), kr = lerp(36, 47, BF), cr2 = lerp(36, 53, BF), sg = (q) => lg(q[0] - 60, q[1] - 40, q[0] + 60, q[1] + 60, ...SK), r = 0.42 * p.h;
  const legs = (c, cs, sh) => { flat(p.A, sh, r); const lo = limbP(p.K, p.A, kr, cr2, 26), hi = limbP(p.Hp, p.K, tr, tr * 0.96, kr); join([lo, c], [hi, c]); const cut = [lerp(p.Hp[0], p.K[0], 0.56), lerp(p.Hp[1], p.K[1], 0.56)]; inkP(limbP(p.Hp, cut, tr + 5, tr + 8, tr * 0.95 + 7), cs); return hi; };
  const arm = (c, w) => { const a = limbP(p.S, p.E, 45 * AK(), 38 * AK(), 27 * AK()), b = limbP(p.E, p.H, 28 * AK(), 29 * AK(), 17), g = Math.atan2(p.H[1] - p.E[1], p.H[0] - p.E[0]); join([a, c], [b, c]); WB(p.E, p.H, b); at(p.H[0], p.H[1], 0.92, 0.92, g + HP, () => { rr(-29, -44, 58, 58, 22, w, 6); for (const i of [-1, 0, 1]) line([[i * 13, -38], [i * 13, -18]], INK, 4); }); };
  ctx.save(); ctx.translate(34, -10); legs(SD[1], "#1B2856", ["#B9B7C2", "#8E8B9C"]); arm(SD[1], SD[1]); ctx.restore();
  const hc = head(p, t, o), mid = p.P(140, 0), top = strip(p, -36, 262, (s) => wid(s, 1) * 0.98 + 3, (s) => -wid(s, 2) * 0.98 - 3); inkP(top, lg(mid[0] + 75, mid[1], mid[0] - 75, mid[1], "#FFE066", "#FFC61F", "#E39B00"));
  sidePatch(p, 150, 250, -1, 0.62, m.abs || 0, HOT, t); const nc = p.P(128, 14); at(nc[0], nc[1], 1, 1, HP - p.th, () => { ctx.font = "900 " + (String(o.num).length > 2 ? 58 : 82) + "px Inter, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = "#18234D"; ctx.fillText(String(o.num || 1), 0, 4); });
  const hi = legs(sg(p.K), lg(p.Hp[0], p.Hp[1] - 80, p.Hp[0], p.Hp[1] + 80, "#33478F", "#24346F", "#18234D"), ["#FFFFFF", HOT]), w0 = p.P(236, 48), w1 = p.P(236, -48); line([w0, w1], "#FFC21F", 14);
  const D = Math.atan2(p.K[1] - p.Hp[1], p.K[0] - p.Hp[0]), pt = (f, off) => [lerp(p.Hp[0], p.K[0], f) + Math.sin(D) * off, lerp(p.Hp[1], p.K[1], f) - Math.cos(D) * off], ln = (a, b, c) => line([a, b, c], "rgba(255,235,190,.6)", 3.5); line([pt(0.02, 0), pt(0.52, 0)], "#FFC21F", 10);
  const quad = new Path2D(); quad.moveTo(...pt(0.1, tr * 0.6)); quad.quadraticCurveTo(...pt(0.45, tr * 1.25), ...pt(0.94, kr * 0.7)); quad.quadraticCurveTo(...pt(0.6, -4), ...pt(0.1, tr * 0.15)); quad.closePath(); muscle(quad, (m.quads || 0) * (0.82 + 0.18 * Math.sin(t * 7)), HOT, () => { for (const k of [0.3, 0.5, 0.7]) ln(pt(0.12, tr * k), pt(0.5, tr * k * 1.2), pt(0.92, kr * k)); });
  const gl = new Path2D(); gl.ellipse(p.Hp[0] + Math.cos(D + 2.5) * tr * 0.42, p.Hp[1] + Math.sin(D + 2.5) * tr * 0.42, tr * 0.6, tr * 0.52, D, 0, TAU); muscle(gl, (m.glutes || 0) * (0.82 + 0.18 * Math.sin(t * 7)), HOT, () => {});
  const soft = "rgba(110,62,38,.55)", C = (f, off) => { const q = Math.atan2(p.A[1] - p.K[1], p.A[0] - p.K[0]); return [lerp(p.K[0], p.A[0], f) + Math.sin(q) * off, lerp(p.K[1], p.A[1], f) - Math.cos(q) * off]; }; line([C(0.14, -kr * 0.35), C(0.36, -cr2 * 0.5), C(0.6, -cr2 * 0.3)], soft, 5); if (BF > 0.35) line([pt(0.66, tr * 0.2), pt(0.8, tr * 0.42), pt(0.92, tr * 0.1)], soft, 5);
  arm(sg(p.S), SK[0]); if (o.sweat) for (let i = 0; i < 3; i++) { const v = (t * 1.1 + i * 0.33) % 1; ell(hc[0] + 70 - i * 60, hc[1] - 20 + v * v * 110, 6, 9, `rgba(150,215,255,${1 - v})`, 3, `rgba(30,60,90,${1 - v})`); }
  return p;
}
const join = (...L) => { L.forEach(([p, c]) => inkP(p, c)); L.forEach(([p, c]) => { ctx.fillStyle = c; ctx.fill(p); }); };
function face(m) { // front head, centre at 0,0
  for (const k of [-1, 1]) ell(k * 82, 6, 15, 24, SK[1], 6);
  inkP(new Path2D("M-78 -40C-84 40 -62 84 -34 104Q0 120 34 104C62 84 84 40 78 -40C70 -108 -70 -108 -78 -40Z"), lg(-70, -90, 70, 100, SK[0], SK[1]), 7);
  ctx.fillStyle = "rgba(45,28,30,.26)"; ctx.fill(new Path2D("M-78 14C-60 44 -40 40 -30 36Q0 26 30 36C40 40 60 44 78 14C74 60 58 88 34 104Q0 120 -34 104C-58 88 -74 60 -78 14Z"));
  const C = [[-80, -52, 24], [-78, -88, 30], [-48, -120, 34], [0, -134, 36], [48, -120, 34], [78, -88, 30], [80, -52, 24], [-34, -78, 25], [2, -82, 26], [38, -78, 25]]; for (const [x, y, r] of C) ell(x, y, r + 6, r + 6, INK); for (const [x, y, r] of C) ell(x, y, r, r, "#33262A"); ell(0, -96, 70, 30, "#33262A"); for (const [x, y, r] of C) { ctx.beginPath(); ctx.arc(x, y, r * 0.55, 3.4, 5.6); ctx.strokeStyle = "#6B5048"; ctx.lineWidth = 5; ctx.lineCap = "round"; ctx.stroke(); }
  for (const k of [-1, 1]) {
    if (m === "pain") { line([[k * 50, -14], [k * 22, 0], [k * 50, 10]].flatMap((v, i) => (i === 1 ? [v, v] : [v])), INK, 6); line([[k * 56, -36], [k * 14, -20]], "#241A1E", 10); }
    else if (m === "sleep") { line([[k * 52, -6], [k * 34, 10], [k * 16, -6]], INK, 7); line([[k * 56, -36], [k * 34, -44], [k * 14, -36]], "#241A1E", 9); }
    else if (m === "win") { line([[k * 50, 4], [k * 34, -16], [k * 18, 4]], INK, 7); line([[k * 54, -30], [k * 34, -42], [k * 14, -32]], "#241A1E", 10); }
    else { const b = m === "shock", w = m === "worry"; ell(k * 34, -4, b ? 25 : 22, b ? 27 : 21, "#fff", 5); ell(k * 32 + (w ? 5 : 0), w ? 2 : -2, b ? 7 : 12, b ? 8 : 14, INK); if (!b) ell(k * 32 + 4 + (w ? 5 : 0), w ? -4 : -8, 4, 5, "#fff"); if (w) { line([[k * 58, -30], [k * 34, -42], [k * 14, -50]], "#241A1E", 11); continue; } line(b ? [[k * 56, -38], [k * 34, -50], [k * 14, -46]] : [[k * 60, -34], [k * 38, -40], [k * 12, -28]], "#241A1E", 12); }
  }
  line([[-4, 6], [-13, 32], [8, 34]], "rgba(110,62,38,.6)", 5);
  if (m === "pain") { rr(-32, 54, 64, 24, 8, "#fff", 5); line([[-30, 66], [30, 66]], INK, 3); for (const x of [-12, 8]) line([[x, 56], [x, 76]], INK, 3); for (const [x, y] of [[-104, -10], [106, -28], [98, 40]]) { ctx.beginPath(); ctx.moveTo(x, y - 20); ctx.quadraticCurveTo(x + 14, y + 4, x, y + 10); ctx.quadraticCurveTo(x - 14, y + 4, x, y - 20); fillS("#8FD8FF", 4); } }
  else if (m === "shock") ell(0, 68, 15, 19, "#5A1F24", 5);
  else if (m === "win") { inkP(new Path2D("M-38 50Q0 60 38 50Q32 90 0 90Q-32 90 -38 50Z"), "#5A1F24", 4); ctx.fillStyle = "#fff"; ctx.fill(new Path2D("M-34 53Q0 62 34 53L30 65Q0 72 -30 65Z")); }
  else if (m === "sleep") ell(0, 66, 10, 8, "#5A1F24", 4);
  else if (m === "worry") line([[-24, 70], [0, 54], [24, 70]], INK, 7);
  else { line([[-22, 62], [6, 74], [32, 54]], INK, 6); }
}
function fist(x, y, r, k) { at(x, y, k, 1, r, () => { rr(-32, -42, 64, 62, 22, SK[0], 7); for (const i of [0, 1, 2]) line([[-14 + i * 15, -38], [-14 + i * 15, -14]], INK, 4); at(8, -4, 1, 1, 0, () => rr(-36, -8, 52, 22, 11, SK[0], 5)); }); }
function front(f, num, mood, act) { // f = 0 (day 1) .. 1 (day 365): shoulders, arms, waist and legs change, the head never does
  const soft = "rgba(110,62,38,.6)", L = (a, b) => lerp(a, b, f), sw = L(126, 180), ar = L(35, 62), wa = L(118, 112), th = L(54, 76), drop = L(26, 0), belly = L(26, 0);
  for (const k of [-1, 1]) { const A = [k * 82, 700], K = [k * 74, 520], lc = lg(k * 76 - 60, 0, k * 76 + 60, 0, ...SK); join([limbP(K, A, L(37, 47), L(38, 52), 27), lc], [limbP([k * 60, 330], K, th, th * 0.92, L(38, 48)), lc]); line([[k * 52, 516], [k * 74, 536], [k * 98, 516]], soft, 5);
    rr(k * 82 - 32, 660, 64, 56, 8, "#FFFFFF", 8); at(k * 86, 742, k * 1.12, 1.12, 0, () => { inkP(new Path2D("M-38 -36Q0 -48 34 -36Q64 -8 74 22L74 36L-44 36Q-48 0 -38 -36Z"), "#FFFFFF", 7); ctx.fillStyle = HOT; ctx.fillRect(-42, 20, 114, 15); line([[-14, -18], [24, -14]], INK, 6); }); }
  inkP(limbP([0, -190], [0, -270], L(42, 52), L(38, 48), L(38, 48)), SK[1]);
  const arm = (k, E, H, hand) => { const S = [k * (sw - 22), -120 + drop], up = limbP(S, E, ar, ar * 0.98, ar * 0.66), lo = limbP(E, H, ar * 0.68, ar * 0.76, L(22, 27)), c = lg(S[0] - 70, -150, S[0] + 70, 120, ...SK); join([up, c], [lo, c]); WB(E, H, lo); hand(H); return [lo, c, E, H, hand]; };
  let late = null;
  if (act === "slump") { for (const k of [-1, 1]) arm(k, [k * 158, 78], [k * 162, 244], (H) => fist(H[0], H[1] + 26, Math.PI, -k)); }
  if (act === "hip") { arm(1, [212, 70], [196, 236], (H) => fist(H[0], H[1] + 26, Math.PI, -1)); late = arm(-1, [-236, 46], [-136, 190], (H) => fist(H[0] + 8, H[1] + 8, 2.2, 1)); }
  if (act === "side") { arm(1, [sw + 138, -100], [sw + 134, -262], (H) => fist(H[0], H[1] - 20, 0, 1)); late = arm(-1, [-236, 46], [-136, 190], (H) => fist(H[0] + 8, H[1] + 8, 2.2, 1)); } // side plank: lay the whole figure down with a rotation of about 1.36
  if (act === "flex") { for (const k of [-1, 1]) { arm(k, [k * 306, -92], [k * 262, -262], (H) => fist(H[0] - k * 4, H[1] - 34, -0.12 * k, k)); line([[k * 214, -166], [k * 250, -184], [k * 280, -156]], soft, 6); } }
  if (act?.bar !== undefined) for (const k of [-1, 1]) { const S = [k * (sw - 22), -120 + drop], H = [k * 262, act.bar + 26], dx = H[0] - S[0], dy = H[1] - S[1], d = Math.hypot(dx, dy), a = 236, h = Math.sqrt(Math.max(0, a * a - (d / 2) ** 2)), nx = (-dy / d) * k, ny = (dx / d) * k; arm(k, [S[0] + dx / 2 + nx * h * k * k, S[1] + dy / 2 + ny * h], H, (q) => fist(q[0], q[1] - 26, 0, k)); } // hands stay on a bar at height act.bar
  const side = (k) => `C${k * 62} -204 ${k * (sw - 50)} ${-198 + drop} ${k * sw} ${-172 + drop}`, y0 = -172 + drop;
  const T = new Path2D(`M-46 -236C-58 -204 ${-(sw - 50)} ${-198 + drop} ${-sw} ${y0}C${-sw - 14} ${y0 + 40} ${-sw + 6} ${y0 + 90} ${-sw + 22} ${y0 + 112}C${-sw + 26} 30 ${-wa - belly} 80 ${-wa - belly} 160C${-wa - belly} 220 -116 260 -118 320L118 320C116 260 ${wa + belly} 220 ${wa + belly} 160C${wa + belly} 80 ${sw - 26} 30 ${sw - 22} ${y0 + 112}C${sw - 6} ${y0 + 90} ${sw + 14} ${y0 + 40} ${sw} ${y0}C${sw - 50} ${-198 + drop} 58 -204 46 -236Z`); inkP(T, lg(-150, -200, 130, 250, ...SK));
  ctx.save(); ctx.clip(T); const V = new Path2D(`M-104 -260L-60 -260Q-60 -150 0 -148Q60 -150 60 -260L104 -260Q${sw - 66} -90 ${sw + 10} -44L260 -30L260 262L-260 262L-260 -30L${-sw - 10} -44Q${-(sw - 66)} -90 -104 -260Z`); inkP(V, lg(-140, -160, 130, 240, "#FFE066", "#FFC61F", "#EBA400"), 4); ctx.restore(); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.stroke(T);
  if (f > 0.6) for (const k of [-1, 1]) line([[k * 120, 78], [k * 70, 104], [k * 14, 88]], "rgba(150,95,0,.55)", 6); if (belly > 14) line([[-70, 214], [0, 232], [70, 214]], "rgba(150,95,0,.5)", 6);
  ctx.font = "900 " + (num > 99 ? 136 : 158) + "px Inter, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = "#18234D"; ctx.fillText(String(num), 0, f > 0.6 ? 0 : 60);
  inkP(new Path2D("M-120 240L120 240C134 310 142 384 146 452L14 456L0 372L-14 456L-146 452C-142 384 -134 310 -120 240Z"), lg(-120, 230, 130, 460, "#33478F", "#24346F", "#18234D"), 8); for (const k of [-1, 1]) line([[k * 118, 272], [k * 130, 360], [k * 134, 442]], "#FFC21F", 13);
  if (late) { inkP(late[0], late[1]); ctx.fillStyle = late[1]; ctx.beginPath(); ctx.arc(late[2][0], late[2][1], ar * 0.64, 0, TAU); ctx.fill(); WB(late[2], late[3], late[0]); late[4](late[3]); }
  at(0, -360 + drop * 0.6, 1.3, 1.3, act === "slump" ? 0.07 : 0, () => face(mood));
}
return { ctx, on, step, btw, at, fillS, ell, rr, poly, line, word, lg, glow, hash, io, wave, SK, SD, HP, cr, wid, setBody, pose, strip, inkP, limbP, shoe, hand, head, muscle, sidePatch, man, squat, sqPose, WB, join, face, fist, front, INK, RED, GREEN, HOT };
}
