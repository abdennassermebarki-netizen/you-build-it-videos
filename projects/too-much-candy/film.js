// Momo Ate Too Much Candy! 19.2s seamless loop, 40 beats at 125 BPM (one beat = 0.48s).
// Everything is a pure function of t.
import { ExplainerStage } from "/core/runtime/stage.js";
import { c, setCtx, INK, TAU, PI, sin, cos, abs, min, max, lerp, clamp, seg, ramp, hash, back, boing, kf, kf2, paint, ell, rr, line, at, star, sparkle, candy, bristo, momoHead, bib, paw, pawArm, SKIN, LILAC } from "../bristo-momo/cast.js";

const DUR = 19.2, B = 0.48;
const beat = (t, n = 1) => sin((TAU * t) / (B * n));
const within = (t, a, b) => t >= a && t < b;
const exp0 = (u) => (u < 0 ? 0 : Math.exp(-u * 9));
const un = (t) => (t > 12 ? t - DUR : t); // time around the loop point, so the candy stream runs straight through it

/* ---------- TIMELINE ---------- */
const T = { rush: 3.36, ache: 5.28, run: 6.72, kick: 7.68, dance: 13.44, pose: 16.32, back: 17.28, relapse: 18.24 };
const FOOD = [["water", 9.6], ["apple", 10.56], ["carrot", 11.52], ["banana", 12.48]]; // arrival at the mouth
const CAM = [[0, 540, 1050, 1.08], [3.2, 540, 1040, 1.1], [3.5, 520, 990, 1.2], [5.1, 520, 990, 1.24], [5.7, 480, 1010, 1.2], [6.7, 480, 1010, 1.23], [7.2, 540, 1050, 1.06], [9.0, 540, 1060, 1.08], [9.6, 550, 1040, 1.14], [12.6, 550, 1040, 1.18], [13.5, 540, 1050, 1.04], [16.1, 540, 1050, 1.06], [16.5, 540, 1000, 1.18], [17.1, 540, 1000, 1.18], [17.6, 540, 1050, 1.02], [18.2, 540, 1050, 1.02], [18.7, 540, 1050, 1.08], [19.2, 540, 1050, 1.08]];
const mx = (t) => kf(t, [[0, 465], [8.0, 465], [8.8, 540], [17.0, 540], [17.5, 465], [19.2, 465]]);
const belly = (t) => {
  let g = kf(un(t), [[-1, 0], [0, 0.25], [3.36, 1], [9.7, 1], [10.2, 0.84], [13.44, 0.8]]);
  if (within(t, T.dance, 18.2)) { g = 0.8; for (let i = 0; i < 5; i++) g -= 0.16 * back(seg(t, T.dance + (i + 1) * B, T.dance + (i + 1) * B + 0.2)); }
  return g + (un(t) < 3.4 && un(t) > -0.9 ? 0.035 * beat(t, 0.5) : 0) + 0.06 * boing(t, T.ache, 5, 2.2);
};

/* ---------- SET ---------- */
function park(t) {
  c.fillStyle = "#7fd6ff"; c.fillRect(-900, -600, 2900, 2000); c.fillStyle = "#b5ebff"; c.fillRect(-900, 620, 2900, 700);
  at(150, 260, (TAU * t) / DUR, 1, 1, () => { for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; line([[cos(a) * 112, sin(a) * 112], [cos(a) * 146, sin(a) * 146]], 16, "#ffd23a"); } });
  ell(150, 260, 86); paint("#ffe14d", 9);
  for (const [x, y, s, k] of [[830, 230, 1.1, 0], [1250, 420, 0.9, 1], [-260, 470, 1, 2], [520, 90, 0.7, 3]]) { const dx = 22 * sin((TAU * t) / 9.6 + k); c.fillStyle = "#fff"; for (const [a, b, r] of [[-70, 8, 42], [0, -14, 60], [70, 6, 44], [0, 22, 46]]) { ell(x + dx + a * s, y + b * s, r * s); c.fill(); } }
  for (const [x, y, rx, ry, col] of [[-80, 1200, 620, 330, "#7fdc6d"], [1150, 1220, 700, 380, "#6bcf63"]]) { ell(x, y, rx, ry); paint(col, 9); }
  for (const [x, y, s] of [[60, 1010, 1], [1290, 960, 1.15], [-330, 1000, 1.1]]) at(x, y, 0.015 * beat(t, 8), s, s, () => { rr(-24, 0, 48, 190, 14); paint("#b8703d", 9); for (const pass of [0, 1]) for (const [a, b, r] of [[-72, -20, 72], [72, -20, 72], [0, -92, 92], [0, 0, 78]]) { ell(a, b, r + (pass ? 0 : 9)); c.fillStyle = pass ? "#3fb768" : INK; c.fill(); } c.fillStyle = "#62d083"; ell(-28, -118, 34, 24, -0.4); c.fill(); });
  c.beginPath(); c.moveTo(-900, 1330); c.quadraticCurveTo(540, 1250, 2000, 1330); c.lineTo(2000, 2700); c.lineTo(-900, 2700); c.closePath(); paint("#9be86a", 10);
  c.beginPath(); c.moveTo(-900, 1800); c.quadraticCurveTo(540, 1740, 2000, 1800); c.lineTo(2000, 2700); c.lineTo(-900, 2700); c.closePath(); c.fillStyle = "#84d957"; c.fill();
  for (const [x, y] of [[70, 1470], [1010, 1440], [990, 1800], [60, 1830], [1300, 1600], [-240, 1620], [470, 1850]]) for (const d of [-14, 0, 14]) line([[x + d, y], [x + d * 1.7, y - 28 + abs(d) * 0.5]], 8, "#5dbb3f");
  for (const [x, y, col] of [[150, 1440, "#ff8fc0"], [905, 1840, "#ffffff"], [-120, 1500, "#ffd23a"], [1210, 1480, "#ff8fc0"]]) { for (let i = 0; i < 5; i++) { ell(x + cos((i * TAU) / 5) * 15, y + sin((i * TAU) / 5) * 15, 11); c.fillStyle = col; c.fill(); } ell(x, y, 9); c.fillStyle = "#ff9b1a"; c.fill(); }
}
const shadow = (x, y, w) => { ell(x, y, w, w * 0.17); c.fillStyle = "rgba(20,80,40,.22)"; c.fill(); };

/* ---------- FOOD ---------- */
function face(x, y, s, happy) {
  for (const k of [-1, 1]) { ell(x + k * 12 * s, y, 6 * s, 8 * s); c.fillStyle = INK; c.fill(); ell(x + k * 12 * s - 2 * s, y - 3 * s, 2.4 * s); c.fillStyle = "#fff"; c.fill(); if (!happy) line([[x + k * 5 * s, y - 11 * s], [x + k * 20 * s, y - 17 * s]], 5 * s, INK); }
  c.beginPath(); if (happy) c.arc(x, y + 9 * s, 9 * s, 0.2, PI - 0.2); else c.arc(x, y + 21 * s, 9 * s, PI + 0.3, TAU - 0.3); c.lineWidth = 5 * s; c.strokeStyle = INK; c.lineCap = "round"; c.stroke();
}
function sweet(k, x, y, rot, s, grumpy) {
  at(x, y, rot, s, s, () => {
    if (k % 5 < 3) candy(k % 5, 0, 0);
    else if (k % 5 === 3) { for (const d of [-1, 1]) { c.beginPath(); c.moveTo(d * 28, 0); c.lineTo(d * 66, -26); c.lineTo(d * 58, 0); c.lineTo(d * 66, 26); c.closePath(); paint("#8ee7ff", 7); } ell(0, 0, 38, 32); paint("#2fa6ee", 8); for (const d of [-14, 8]) line([[d, -22], [d + 8, 22]], 8, "#bdeaff"); }
    else { ell(0, 0, 40); paint("#fff", 8); c.save(); c.clip(); for (let i = 0; i < 5; i++) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 44, (i * TAU) / 5, (i * TAU) / 5 + 0.62); c.closePath(); c.fillStyle = "#ff3e55"; c.fill(); } c.restore(); }
    if (grumpy) face(0, -4, 1, false);
  });
}
function snack(kind, x, y, rot, s, o = {}) {
  at(x, y, rot, s, s, () => {
    if (kind === "apple") { line([[2, -44], [12, -76]], 11, INK); at(34, -68, 0.5, 1, 1, () => { ell(0, 0, 25, 13); paint("#53c94c", 6); }); c.beginPath(); c.moveTo(0, -44); c.bezierCurveTo(40, -72, 84, -34, 64, 22); c.bezierCurveTo(50, 66, 20, 66, 0, 54); c.bezierCurveTo(-20, 66, -50, 66, -64, 22); c.bezierCurveTo(-84, -34, -40, -72, 0, -44); c.closePath(); paint("#ff4b4b", 9); ell(-38, -16, 9, 16, 0.3); c.fillStyle = "rgba(255,255,255,.7)"; c.fill(); if (o.face) face(4, 2, 1.1, true); }
    if (kind === "carrot") { for (const a of [-0.5, 0, 0.5]) at(0, -62, a, 1, 1, () => { ell(0, -32, 13, 36); paint("#53c94c", 7); }); c.beginPath(); c.moveTo(-40, -48); c.quadraticCurveTo(0, -78, 40, -48); c.quadraticCurveTo(36, 30, 0, 86); c.quadraticCurveTo(-36, 30, -40, -48); c.closePath(); paint("#ff8f2b", 9); line([[-30, 6], [-12, 8]], 6, "#d8690f"); line([[10, 36], [20, 30]], 6, "#d8690f"); if (o.face) face(2, -26, 1, true); }
    if (kind === "banana") { c.beginPath(); c.moveTo(-74, -40); c.quadraticCurveTo(-62, 56, 40, 48); c.quadraticCurveTo(78, 42, 84, 16); c.quadraticCurveTo(20, 18, -8, -14); c.quadraticCurveTo(-34, -40, -46, -58); c.closePath(); paint("#ffdb3a", 9); line([[-60, -48], [-68, -66]], 15, INK); if (o.face) face(-14, 14, 0.9, true); }
    if (kind === "water") { const lv = o.level ?? 1; c.beginPath(); c.moveTo(-50, -72); c.lineTo(-40, 66); c.lineTo(40, 66); c.lineTo(50, -72); c.closePath(); paint("#e9fbff", 0); c.save(); c.clip(); c.rotate(-rot); c.fillStyle = "#45b5f2"; c.fillRect(-140, 78 - 126 * lv, 280, 300); c.restore(); c.beginPath(); c.moveTo(-50, -72); c.lineTo(-40, 66); c.lineTo(40, 66); c.lineTo(50, -72); c.closePath(); paint(null, 9); line([[-26, -40], [-22, 30]], 8, "rgba(255,255,255,.8)"); }
  });
}

/* ---------- CANDY MACHINE ---------- */
const machineX = (t) => (t < T.kick ? 892 : t < 12 ? 892 + 900 * seg(t, T.kick, 8.5) ** 1.2 : lerp(1500, 892, back(seg(t, T.back, 17.86))));
function machine(t) {
  const x = machineX(t); if (x > 1480) return;
  const on = un(t) > -0.96 && un(t) < 3.0, roll = t > T.kick ? 0.2 * (t < 12 ? ramp(t, T.kick, 7.95) : -(1 - ramp(t, 17.5, 17.9))) : 0, sh = on ? 5 * sin(t * TAU / 0.12) : 0;
  shadow(x, 1590, 150);
  at(x + sh, 1580, roll, 1, 1 + (on ? 0.02 * beat(t, 0.5) : 0), () => {
    for (const d of [-78, 78]) { ell(d, -8, 30); paint("#454062", 9); ell(d, -8, 10); c.fillStyle = "#cfd3ea"; c.fill(); }
    c.beginPath(); c.moveTo(-92, -470); c.lineTo(92, -470); c.lineTo(122, -36); c.lineTo(-122, -36); c.closePath(); paint("#ff4b6b", 10);
    c.save(); c.clip(); c.fillStyle = "rgba(120,0,50,.2)"; c.fillRect(52, -480, 90, 470); c.fillStyle = "#ffd23a"; c.fillRect(-140, -120, 280, 34); c.restore();
    ell(0, -290, 58); paint("#ffd23a", 9); at(0, -290, un(t) > -0.96 && un(t) < 3.2 ? (t * TAU) / 0.96 : 0, 1, 1, () => { rr(-46, -12, 92, 24, 12); paint("#fff", 8); });
    rr(-190, -520, 150, 62, 24); paint("#ffd23a", 9); ell(-186, -489, 16, 30); paint("#7a1431", 7); // spout
    ell(0, -625, 138); paint("#e6fbff", 10); c.save(); ell(0, -625, 133); c.clip();
    for (let i = 0; i < 19; i++) { const row = Math.floor(i / 5), j = on ? 7 * abs(sin(t * TAU / 0.48 + i * 1.7)) : 0; sweet(i, -108 + (i % 5) * 54 + (row % 2) * 24, -528 - row * 48 - j, hash(i) * 6, 0.68); } c.restore();
    c.beginPath(); c.arc(0, -625, 108, PI * 1.08, PI * 1.42); c.lineWidth = 17; c.strokeStyle = "rgba(255,255,255,.85)"; c.stroke();
    rr(-104, -782, 208, 44, 20); paint("#ff4b6b", 9); ell(0, -798, 26, 22); paint("#ffd23a", 8);
  });
}
const SPOUT = [698, 1091];
const mouth = (t) => [mx(t) + 5, 742];
function candyStream(t) {
  const q = un(t);
  for (let k = -5; k <= 12; k++) { const t0 = k * 0.24 - 0.48 + 0.24, u = (q - t0) / 0.48; if (u <= 0 || u >= 1) continue; const m = mouth(t); sweet(k + 10, lerp(SPOUT[0], m[0] + 26 * sin(k), u), lerp(SPOUT[1], m[1], u) - 330 * sin(u * PI), u * 7 + k, 1.25 - 0.35 * seg(u, 0.75, 1)); }
}

/* ---------- MOMO ---------- */
const HL = [[0, -285, 1080, -0.35], [3.2, -285, 1080, -0.35], [3.5, -325, 960, -0.4], [5.2, -325, 960, -0.4], [5.55, -262, 1335, 0.75], [8.9, -262, 1335, 0.75], [9.3, -300, 1090, -0.2], [13.2, -300, 1090, -0.2], [13.5, -330, 1010, -0.2], [16.2, -330, 1010, -0.2], [16.45, -345, 860, 0.35], [17.1, -345, 860, 0.35], [17.5, -270, 1130, -0.1], [18.1, -270, 1130, -0.1], [18.4, -285, 1080, -0.35], [19.2, -285, 1080, -0.35]];
const HR = [[0, 262, 1300, 0.35], [3.2, 262, 1300, 0.35], [3.5, 325, 960, 0.4], [5.2, 325, 960, 0.4], [5.55, 262, 1335, -0.75], [8.9, 262, 1335, -0.75], [9.2, 300, 1090, 0.2], [9.55, 150, 800, -0.35], [10.05, 150, 800, -0.35], [10.35, 300, 1090, 0.2], [13.2, 300, 1090, 0.2], [13.5, 330, 1010, 0.2], [16.2, 330, 1010, 0.2], [16.45, 345, 860, -0.35], [17.1, 345, 860, -0.35], [17.5, 262, 1300, 0.35], [19.2, 262, 1300, 0.35]];
function body(t) {
  const X = mx(t), rush = ramp(t, T.rush, T.rush + 0.15) * (1 - ramp(t, 5.12, T.ache)), dance = ramp(t, T.dance - 0.1, T.dance + 0.1) * (1 - ramp(t, 16.2, T.pose)), g = belly(t);
  const dx = rush * 11 * sin(t * 71) + dance * 34 * beat(t, 4), dy = -rush * 34 * abs(beat(t, 1)) - dance * 52 * abs(beat(t, 2)) - 70 * sin(seg(t, 16.1, 16.4) * PI);
  return { X: X + dx, dx, dy, rush, dance, g, groan: ramp(t, T.ache, 5.6) * (1 - ramp(t, 9.6, 10.1)) };
}
function handOf(t, s, b) {
  let [x, y, r] = kf2(t, s < 0 ? HL : HR);
  x = b.X + x + s * 58 * b.g * ramp(t, 5.3, 5.6) * (1 - ramp(t, 8.9, 9.2)); y += b.dy + 8 * beat(t + s * 0.12, 2);
  if (b.rush) { y += b.rush * 120 * sin(t * 26 + (s > 0 ? PI : 0)); r += b.rush * 0.4 * sin(t * 26); }
  if (b.dance) { y += b.dance * s * 170 * beat(t, 2); r += b.dance * 0.35 * beat(t, 2); }
  if (within(t, 10.4, 13.2)) y -= 30 * abs(beat(t, 2));
  return { x, y, r, s };
}
function torso(t, b) {
  const { X, dy, g } = b;
  shadow(X, 1612, 330 + 70 * g);
  for (const s of [-1, 1]) { const lift = b.dance * max(0, s * beat(t, 4)) * 60 + b.rush * max(0, s * beat(t, 1)) * 40; ell(X + s * (165 + 30 * g), 1560 - lift + min(0, dy * 0.3), 118, 62); paint(SKIN, 11); for (const k of [-1, 0, 1]) { ell(X + s * (165 + 30 * g) + k * 50, 1590 - lift + min(0, dy * 0.3), 23, 20); paint("#eadcff", 7); } }
  rr(X - 178, 700 + dy, 356, 330, 90); paint(SKIN, 11); // neck
  ell(X, 1215 + dy, 292 + 62 * g, 335 + 12 * g); paint(SKIN, 11);
  rr(X - 172, 840 + dy, 344, 160, 60); c.fillStyle = SKIN; c.fill();
  const by = 1275 + dy + 12 * g, rx = 205 + 128 * g, ry = 215 + 78 * g;
  ell(X, by, rx, ry); paint(LILAC, g > 0.3 ? 9 : 0); ell(X - rx * 0.5, by - ry * 0.45, 24 + 20 * g, 13 + 9 * g, -0.6); c.fillStyle = "rgba(255,255,255,.65)"; c.fill();
  tummy(t, X, by + 14, g);
}
function tummy(t, x, y, g) { // cartoon porthole showing what is inside
  const s = back(seg(t, 5.5, 5.8)) * (1 - ramp(t, 13.2, 13.42)); if (s <= 0.01) return;
  at(x, y, 0.04 * boing(t, T.ache, 5, 1.5), s, s, () => {
    const R = 172; ell(0, 0, R + 20); paint("#ffd23a", 9); ell(0, 0, R); paint("#ff9ab8", 9); c.save(); ell(0, 0, R - 4); c.clip();
    const lv = ramp(t, 9.65, 10.2); if (lv) { c.beginPath(); c.moveTo(-R, R); for (let i = 0; i <= 12; i++) c.lineTo(-R + (i * R) / 6, R - 190 * lv + 9 * sin(i * 1.2 + t * 7)); c.lineTo(R, R); c.closePath(); c.fillStyle = "#62c6f7"; c.fill(); }
    for (let i = 0; i < 8; i++) { const k = 1 - ramp(t, 9.8 + i * 0.09, 10.15 + i * 0.09); if (k <= 0) continue; const a = i * 2.4, w = t * (TAU / 0.96); sweet(i, cos(a) * 98 * Math.sqrt(i / 7) + 24 * sin(w + i * 1.3), sin(a) * 92 * Math.sqrt(i / 7) - 34 * abs(sin(w + i * 0.9)) + 14, 0.5 * sin(w + i), 0.98 * k, true); }
    [["apple", 10.75, -78, 46], ["carrot", 11.71, 6, -26], ["banana", 12.67, 76, 62]].forEach(([k, t0, px, py], i) => { const u = back(seg(t, t0, t0 + 0.25)); if (t >= t0) snack(k, px, lerp(-150, py, u) - 14 * abs(beat(t + i * 0.1, 2)), 0.18 * beat(t + i * 0.2, 2), 0.86, { face: true }); });
    c.restore(); c.beginPath(); c.arc(0, 0, R - 26, PI * 1.1, PI * 1.38); c.lineWidth = 13; c.strokeStyle = "rgba(255,255,255,.75)"; c.stroke();
  });
}
function momoState(t, b) {
  const q = un(t), gob = q > -0.96 && q < 3.36, blink = (a) => 1 - sin(seg(t, a, a + 0.2) * PI);
  let o = kf(t, [[3.36, 0.3], [3.5, 0.7], [5.1, 0.7], [5.3, 0.1], [9.1, 0.12], [13.3, 0.15], [13.5, 0.55], [16.2, 0.5], [16.4, 0.42], [17.4, 0.4], [17.8, 0.12], [18.0, 0.12], [18.2, 0.8]]);
  if (gob) o = 0.58 + 0.27 * cos((TAU * t) / 0.24);
  let chew = 0; for (const [, t0] of FOOD) { o = max(o, 0.85 * ramp(t, t0 - 0.36, t0 - 0.12) * (1 - ramp(t, t0 + (t0 < 10 ? 0.4 : 0), t0 + (t0 < 10 ? 0.5 : 0.08)))); if (t0 > 10 && within(t, t0 + 0.08, t0 + 0.6)) chew = abs(sin(((t - t0 - 0.08) * TAU) / 0.35)); }
  const lookX = kf(t, [[0, 0.75], [3.3, 0.75], [5.3, 0], [7.2, 0.1], [7.7, 0.9], [8.3, 1], [9.0, 0.5], [13.2, 0.5], [13.5, 0], [17.3, 0], [17.55, 0.9], [19.2, 0.75]]), lookY = kf(t, [[0, -0.1], [3.3, -0.1], [5.4, 0.9], [7.2, 0.9], [7.7, 0.4], [9, 0.8], [12.9, 0.6], [13.5, 0], [17.5, 0.2], [19.2, -0.1]]);
  const happy = within(t, 10.66, 11.0) || within(t, 11.62, 11.95) || within(t, 12.58, 13.1) || within(t, 13.9, 15.9) || within(t, 16.4, 17.2) ? 1 : 0;
  return { dx: 0, dy: 6 * beat(t, 1), rot: 0.05 * b.dance * beat(t, 4) + b.groan * 0.05 * beat(t, 8) + b.rush * 0.04 * sin(t * 40), o, happy, brow: b.groan, look: [lookX, lookY], dark: 0, clean: [1, 1, 1, 1, 1, 1], eye: b.groan > 0.5 ? min(0.58, blink(6.4)) : min(blink(1.6), blink(8.4)), pl: chew * 0.9 + (gob ? 0.4 + 0.25 * beat(t, 0.5) : 0), pr: chew ? 0.9 * (1 - chew) : gob ? 0.4 - 0.25 * beat(t, 0.5) : 0, ear: b.rush * 0.2 * sin(t * 50) };
}
const headExtras = (t, b) => () => { // drawn in head space: pinwheel eyes in the rush, green cheeks in the ache
  if (b.rush > 0.5) for (const s of [-1, 1]) { const ex = 540 + s * 128, ey = 545; ell(ex, ey, 88, 104); paint("#fff", 10); c.save(); c.clip(); c.beginPath(); for (let a = 0; a < 21; a += 0.25) c.lineTo(ex + cos(a * 0.9 - s * t * 15) * a * 4.4, ey + sin(a * 0.9 - s * t * 15) * a * 5); c.lineWidth = 17; c.lineCap = "round"; c.strokeStyle = s < 0 ? "#ff4fa0" : "#2fa6ee"; c.stroke(); c.restore(); }
  if (b.groan > 0.02) { c.globalAlpha = b.groan; for (const s of [-1, 1]) { ell(540 + s * 352, 812, 54, 42); c.fillStyle = "#9fdc5c"; c.fill(); } c.globalAlpha = 1; }
};
function momo(t) {
  const b = body(t), L = handOf(t, -1, b), R = handOf(t, 1, b), sy = 1010 + b.dy;
  torso(t, b);
  at(b.X, 130 + b.dy, 0, 0.72, 0.72, () => { c.translate(-540, -250); bib(); momoHead(momoState(t, b), () => {}, headExtras(t, b)); });
  pawArm(L, b.X - 262, sy); pawArm(R, b.X + 262, sy);
  paw(L); paw(R);
}

/* ---------- TRAY, TOSSES, BURSTS ---------- */
const trayX = (t) => (t < 11 ? lerp(1500, 800, back(seg(t, 8.45, 9.0))) : lerp(800, 1500, ramp(t, 12.55, 13.1)));
const tossed = (k) => FOOD[k][1] - 0.46;
function tray(t) {
  if (!within(t, 8.45, 13.1)) return; const x = trayX(t); shadow(x, 1842, 185);
  [[-104, 0], [-28, 1], [52, 2], [116, 3]].forEach(([d, k]) => { if (t < tossed(k)) snack(FOOD[k][0], x + d, [1734, 1750, 1726, 1760][k] - 8 * abs(beat(t + k * 0.12, 2)), 0, 0.98); });
  ell(x, 1816, 186, 36); paint("#ffffff", 9); ell(x, 1810, 146, 21); c.fillStyle = "#cfe6ff"; c.fill();
}
function tosses(t) {
  FOOD.forEach(([k, t0], i) => {
    const u = seg(t, tossed(i), t0), m = mouth(t); if (u <= 0) return;
    if (u < 1) return snack(k, lerp(800, m[0] + (i ? 0 : 60), u), lerp(1640, m[1] - (i ? 0 : 12), u) - 280 * sin(u * PI), i ? u * TAU : -0.9 * ramp(u, 0.6, 1), 1.15);
    if (!i && t < 10.2) { const v = seg(t, t0, 10.02), f = ramp(t, 10.02, 10.2); snack("water", m[0] + 60 + 420 * f, m[1] - 12 + 300 * f * f, -0.9 - 0.55 * v, 1.15 * (1 - f) + 0.01, { level: 1 - 0.95 * v }); }
  });
}
function burst(t, t0, x, y, n, cols, R = 260, g = 420) {
  const u = seg(t, t0, t0 + 0.7); if (u <= 0 || u >= 1) return;
  for (let i = 0; i < n; i++) { const a = -PI * (0.05 + (0.9 * (i + hash(i * 5.1 + t0))) / n), v = R * (0.6 + 0.6 * hash(i * 2.3 + t0)); ell(x + cos(a) * v * u, y + sin(a) * v * u + g * u * u, (8 + 9 * hash(i)) * (1 - u * 0.7)); paint(cols[i % cols.length], 5); }
}

/* ---------- BRISTO ---------- */
const G0 = [205, 1705], G1 = [745, 1690], G2 = [815, 1715];
const run = (t, dir) => { const a = t * 26; return { fl: [-26 + 34 * sin(a), -max(0, cos(a)) * 30], fr: [26 - 34 * sin(a), -max(0, -cos(a)) * 30], rot: dir * 0.14 }; };
const shocked = (t) => { const f = beat(t, 1); return { x: G0[0], y: G0[1], s: 0.95, face: "oh", eye: 1.2, brow: 1, spread: 1, look: [0.7, -0.8], hl: [-104 - 8 * f, -252 + 22 * f], hr: [104 - 8 * f, -252 - 22 * f], rot: 0.03 * f }; };
function bristoState(t) {
  const f = beat(t, 1), h = beat(t, 2);
  if (t < T.rush) return shocked(t);
  if (t < T.ache) { const u = abs(f); return { x: G0[0] + 9 * sin(t * 40), y: G0[1] - 96 * u, s: 0.95, face: "strain", eye: 1.15, brow: 1, spread: 1, look: [0.8, -0.8], hl: [-112, -210 - 40 * u], hr: [112, -210 - 40 * u], fl: [-40, -10 * u], fr: [40, -22 * u] }; }
  if (t < T.run) return { x: G0[0], y: G0[1], s: 0.95, face: t < 6.2 ? "oh" : "strain", eye: 1.1, brow: t < 6.2 ? 1 : -1, look: [0.9, t < 6.2 ? -0.7 : 0], hl: t < 6.2 ? [-50, -190] : [-92, -100], hr: t < 6.2 ? [50, -190] : [92, -100] };
  if (t < 7.4) return { x: lerp(G0[0], 660, ramp(t, T.run, 7.4)), y: G0[1], s: 0.95, face: "strain", brow: -1, look: [1, 0], hl: [-90, -110], hr: [90, -120], ...run(t, 1) };
  if (t < T.kick + 0.06) { const u = seg(t, 7.4, T.kick); return { x: lerp(660, 700, u), y: lerp(1705, 1590, u) - 70 * sin(u * PI), s: 0.95, face: "strain", brow: -1, look: [1, 0], flip: 1, rot: -0.5 * u, fr: [lerp(26, 118, u), lerp(0, -70, u)], fl: [-40, -20], hl: [-112, -200], hr: [60, -230] }; }
  if (t < 8.16) { const u = seg(t, T.kick + 0.06, 8.16); return { x: lerp(700, G1[0], u), y: lerp(1590, G1[1], u * u) - 60 * sin(u * PI), s: 0.95, flip: 1, rot: -0.5 - (TAU - 0.5) * ramp(u, 0, 1), face: "open", brow: -0.5, hl: [-112, -230], hr: [112, -230] }; }
  if (t < 12.6) {
    let p = 0; FOOD.forEach((_, i) => { p = max(p, ramp(t, tossed(i) - 0.16, tossed(i) + 0.04) * (1 - ramp(t, tossed(i) + 0.16, tossed(i) + 0.4))); });
    return { x: G1[0], y: G1[1] - 34 * p, s: 0.95, sq: 1 + 0.08 * p - 0.25 * exp0(t - 8.16) * cos((t - 8.16) * 22), face: p > 0.3 ? "open" : "smile", brow: -0.3, look: [p > 0.3 || t > 9.4 ? -0.8 : 0.9, p > 0.3 || t > 9.4 ? -1 : 0], hl: [-92, -110 - 50 * p], hr: t < 9.0 ? [116, -170 + 20 * f] : [lerp(116, 40, p), lerp(-110, -285, p)] };
  }
  if (t < T.dance) return { x: lerp(G1[0], G2[0], ramp(t, 12.6, 13.3)), y: G1[1], s: 0.95, face: "open", look: [-0.6, -0.8], hl: [-90, -130], hr: [90, -130], ...run(t, 1) };
  if (t < T.pose) { const sp = ramp(t, 14.88, 15.36); return { x: G2[0] + 24 * beat(t, 4), y: G2[1] - 62 * abs(beat(t, 2)), s: 0.95, flip: sp > 0 && sp < 1, rot: 0.1 * beat(t, 4) + TAU * sp, face: "open", eye: h > 0 ? 1 : 0, brow: -0.3, hl: [-112, -170 - 85 * h], hr: [112, -170 + 85 * h], fl: [-30, -30 * max(0, h)], fr: [30, -30 * max(0, -h)], blow: 0.6 * beat(t, 4) }; }
  if (t < 16.8) return { x: G2[0], y: G2[1], s: 0.95, sq: 1 - 0.25 * exp0(t - T.pose) * cos((t - T.pose) * 22), face: "open", eye: 0, hl: [-116, -236], hr: [116, -236] };
  if (t < 17.5) return { x: lerp(G2[0], G0[0], ramp(t, 16.8, 17.5)), y: G0[1], s: 0.95, face: "open", look: [-0.7, 0], hl: [-90, -130], hr: [90, -130], ...run(t, -1) };
  if (t < T.relapse) return { x: G0[0], y: G0[1] - 30 * abs(f), s: 0.95, face: "open", eye: 0, hl: [-104, -240], hr: [104, -240] };
  const k = ramp(t, T.relapse, T.relapse + 0.16), q = shocked(t), g = (a, b) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
  return { ...q, y: q.y - 80 * sin(seg(t, T.relapse, T.relapse + 0.34) * PI), spread: k, hl: g([-104, -240], q.hl), hr: g([104, -240], q.hr) };
}

function scene(t) {
  park(t); machine(t); momo(t);
  candyStream(t);
  const b = bristoState(t); shadow(b.x, 1715, 70);
  if (b.flip) { b.x -= 190 * sin(b.rot); b.y -= 190 * (1 - cos(b.rot)); } // spin about the middle, not the feet
  bristo(b);
  tray(t); tosses(t);
  const M = mouth(t); FOOD.slice(1).forEach(([, t0], i) => burst(t, t0, M[0], M[1] + 20, 9, [["#ff4b4b", "#fff3d6"], ["#ff8f2b", "#ffc06b"], ["#ffdb3a", "#fff6c9"]][i], 250));
  burst(t, T.kick, 815, 1450, 14, ["#ff4fa0", "#ffc21a", "#3fd14a", "#2fa6ee"], 430, 560);
  if (within(t, T.kick, T.kick + 0.2)) { star(815, 1450, 150 * back(seg(t, T.kick, T.kick + 0.1)), 9, 0.55, t); paint("#fff27a", 10); }
  if (within(t, 10.6, 17.3)) for (let i = 0; i < 7; i++) { const u = (t / 0.96 + i / 7) % 1, a = i * 2.51; sparkle(mx(t) + cos(a) * (400 + 40 * u), 860 + sin(a) * 440, 42 * sin(u * PI) * ramp(t, 13.5, 13.9) * (1 - ramp(t, 17, 17.3)), i % 2 ? "#ffffff" : "#fff27a"); }
}

const stage = new ExplainerStage({ id: "too-much-candy", title: "Momo Ate Too Much Candy!", duration: DUR, fps: 30, aspect: "9:16", chapters: [], captions: [], events: [] });
stage.start((screenT, st) => {
  const t = ((screenT % DUR) + DUR) % DUR;
  setCtx(st.ctx); c.clearRect(0, 0, st.W, st.H); c.save();
  const [x, y, z] = kf2(t, CAM), base = st.isPortrait ? 1 : 0.6, k = 9 * exp0((t - T.kick) * 0.6) + 5 * body(t).rush;
  c.translate(st.W / 2, st.H / 2); c.scale(z * base, z * base); c.translate(-x + k * sin(t * 83), -y + k * cos(t * 71));
  scene(t); c.restore();
});
